import os
import queue
import threading
import time
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from dotenv import load_dotenv

# Ensure env is loaded
load_dotenv()

router = APIRouter()

def run_agent_thread(user_input, status_q, approval_q, approval_resp_q, env_keys):
    # Override environment keys inside the thread
    for key, val in env_keys.items():
        if val:
            os.environ[key] = val
            
    # Verify Mistral API Key
    if not os.getenv("MISTRAL_API_KEY"):
        status_q.put({"type": "error", "content": "MISTRAL_API_KEY is not set. Please provide it in the UI."})
        return

    try:
        import requests
        from langchain_mistralai import ChatMistralAI
        from langchain.tools import tool
        from langchain_core.messages import ToolMessage
        from langchain_core.runnables import RunnableLambda
        from tavily import TavilyClient
        from langchain.agents import create_agent
        from langchain.agents.middleware import wrap_tool_call

        @tool
        def get_weather(city: str) -> str:
            """Get Current Weather of a City"""
            API_KEY = os.getenv("OPENWEATHER_API_KEY")
            if not API_KEY:
                return "OPENWEATHER_API_KEY not found in env."
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={API_KEY}&units=metric"
            response = requests.get(url)
            data = response.json()
            if str(data.get("cod")) != "200":
                # Try without IN suffix if error
                url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
                response = requests.get(url)
                data = response.json()
                if str(data.get("cod")) != "200":
                    return f"Error: {data.get('message', 'could not fetch weather')}"
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            return f"Weather in {city}: {desc}, {temp}°C"

        @tool
        def get_news(city: str) -> str:
            """Get latest news about the City"""
            TAVILY_KEY = os.getenv("TAVILY_API_KEY")
            if not TAVILY_KEY:
                return "TAVILY_API_KEY not found in env."
            tavily_client = TavilyClient(api_key=TAVILY_KEY)
            response = tavily_client.search(
                query=f"latest news in {city}",
                search_depth="basic",
                max_results=3
            )
            results = response.get("results", [])
            if not results:
                return f"No news found for {city}"
            news_list = []
            for r in results:
                title = r.get("title", "No title")
                url = r.get("url", "")
                snippet = r.get("content", "")
                news_list.append(f"{title}\n{snippet[:100]}\n{url}")
            return f"Latest news in {city}:\n\n" + "\n\n".join(news_list)

        @wrap_tool_call
        def human_approval(request, handler):
            tool_name = request.tool_call["name"]
            tool_args = request.tool_call.get("args", {})
            
            # Post to approval queue
            approval_q.put((request.tool_call["id"], tool_name, tool_args))
            
            # Block until released by websocket thread
            approved = approval_resp_q.get()
            
            if not approved:
                status_q.put({"type": "status", "content": f"🚫 Tool call '{tool_name}' denied by user."})
                return ToolMessage(
                    content="Tool call denied by user.",
                    tool_call_id=request.tool_call["id"]
                )
                
            status_q.put({"type": "status", "content": f"⚡ Executing '{tool_name}'..."})
            status_q.put({"type": "tool_start", "name": tool_name, "args": tool_args})
            
            try:
                res = handler(request)
                status_q.put({"type": "status", "content": f"✨ Tool '{tool_name}' finished."})
                status_q.put({"type": "tool_end", "name": tool_name, "result": res.content})
                return res
            except Exception as err:
                status_q.put({"type": "status", "content": f"⚠️ Tool execution failed: {err}"})
                return ToolMessage(
                    content=f"Error executing tool: {str(err)}",
                    tool_call_id=request.tool_call["id"]
                )

        llm = ChatMistralAI(model="mistral-small-2506")
        
        agent = create_agent(
            llm,
            tools=[get_weather, get_news],
            system_prompt="you are a helpful city assistant.",
            middleware=[human_approval]
        )
        
        runnable_agent = (
            RunnableLambda(lambda user_input: {"messages": [{"role": "user", "content": user_input}]})
            | agent
            | RunnableLambda(lambda result: result["messages"][-1].content)
        )
        
        status_q.put({"type": "status", "content": "🤔 Thinking and structuring plan..."})
        res_text = runnable_agent.invoke(user_input)
        status_q.put({"type": "result", "content": res_text})
        
    except Exception as e:
        status_q.put({"type": "error", "content": str(e)})


@router.websocket("/chat")
async def chat_websocket(websocket: WebSocket):
    await websocket.accept()
    
    status_q = queue.Queue()
    approval_q = queue.Queue()
    approval_resp_q = queue.Queue()
    
    agent_thread = None
    
    try:
        # Wait for initial configuration message
        init_data = await websocket.receive_json()
        if init_data.get("type") != "start":
            await websocket.send_json({"type": "error", "content": "Invalid initial message type."})
            await websocket.close()
            return
            
        query = init_data.get("query")
        keys = init_data.get("keys", {})
        
        # Start background agent thread
        agent_thread = threading.Thread(
            target=run_agent_thread,
            args=(query, status_q, approval_q, approval_resp_q, keys)
        )
        agent_thread.start()
        
        while agent_thread.is_alive() or not status_q.empty() or not approval_q.empty():
            # 1. Check status queue and stream messages to client
            while not status_q.empty():
                msg = status_q.get()
                await websocket.send_json(msg)
                
            # 2. Check approval queue
            if not approval_q.empty():
                tool_call_id, tool_name, tool_args = approval_q.get()
                await websocket.send_json({
                    "type": "approval_request",
                    "tool_call_id": tool_call_id,
                    "name": tool_name,
                    "args": tool_args
                })
                
                # Block websocket read loop until approval response is received
                approved_response = None
                while approved_response is None:
                    # Wait for websocket message from client
                    try:
                        client_msg = await websocket.receive_json()
                        if client_msg.get("type") == "approval_response" and client_msg.get("tool_call_id") == tool_call_id:
                            approved_response = client_msg.get("approved")
                        elif client_msg.get("type") == "cancel":
                            # Terminate thread
                            approved_response = False
                    except WebSocketDisconnect:
                        # User disconnected while we were waiting for approval
                        approval_resp_q.put(False)
                        raise
                        
                # Resume agent thread with the response
                approval_resp_q.put(approved_response)
                
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        # Client closed connection
        if agent_thread and agent_thread.is_alive():
            # Release thread queue to avoid locking it forever
            approval_resp_q.put(False)
    except Exception as e:
        await websocket.send_json({"type": "error", "content": str(e)})
        if agent_thread and agent_thread.is_alive():
            approval_resp_q.put(False)
