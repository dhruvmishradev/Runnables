import streamlit as st
import threading
import queue
import time
import os
import requests
from dotenv import load_dotenv

# Load default environment variables if present
load_dotenv()

# Streamlit Page Configuration
st.set_page_config(
    page_title="City Assistant Agent",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (CSS Injection)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* Global styling overrides */
    .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background: radial-gradient(circle at 50% 0%, #181d28 0%, #0b0f17 100%) !important;
        color: #f3f4f6;
    }

    /* Modern Minimalist Header */
    .premium-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 1.5rem 2rem;
        background: rgba(22, 27, 34, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 18px;
        margin-bottom: 2rem;
        backdrop-filter: blur(12px);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
    }
    
    .header-logo-group {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .header-logo-icon {
        font-size: 2rem;
        background: linear-gradient(135deg, #a78bfa 0%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1;
    }
    
    .premium-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 1.8rem;
        margin: 0;
        letter-spacing: -0.5px;
        background: linear-gradient(135deg, #c084fc 0%, #6366f1 50%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .premium-subtitle {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.9rem;
        color: #9ca3af;
        margin: 0;
        font-weight: 400;
    }

    /* Premium Chat bubble designs */
    div[data-testid="stChatMessage"] {
        background-color: rgba(17, 24, 39, 0.45) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 16px !important;
        padding: 1.25rem 1.5rem !important;
        margin-bottom: 1.2rem !important;
        backdrop-filter: blur(12px) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    div[data-testid="stChatMessage"]:hover {
        border-color: rgba(167, 139, 250, 0.2) !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2) !important;
        transform: translateY(-1px);
    }

    /* System tool execution logs */
    .tool-execution-box {
        background-color: rgba(10, 15, 26, 0.6);
        border: 1px solid rgba(56, 189, 248, 0.15);
        border-left: 4px solid #38bdf8;
        padding: 0.75rem 1rem;
        border-radius: 4px 12px 12px 4px;
        margin: 0.5rem 0;
        font-size: 0.9rem;
    }

    .tool-title {
        font-weight: 600;
        color: #38bdf8;
        margin-bottom: 0.25rem;
    }

    .tool-content {
        font-family: 'JetBrains Mono', monospace;
        color: #9ca3af;
        white-space: pre-wrap;
    }

    /* Interactive approval card styling */
    .approval-container {
        background: linear-gradient(145deg, rgba(31, 41, 55, 0.8), rgba(17, 24, 39, 0.9));
        border: 1px solid rgba(167, 139, 250, 0.25);
        border-radius: 18px;
        padding: 1.75rem;
        margin: 1.5rem 0;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.3), 0 0 20px rgba(167, 139, 250, 0.05);
        position: relative;
        overflow: hidden;
    }
    
    .approval-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: linear-gradient(to bottom, #c084fc, #38bdf8);
    }

    .approval-title {
        color: #fbcfe8;
        font-weight: 700;
        font-size: 1.2rem;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .approval-details {
        font-size: 0.95rem;
        margin-bottom: 1rem;
        color: #d1d5db;
        line-height: 1.5;
    }

    /* Custom sidebar elements */
    .sidebar-title {
        font-size: 1.2rem;
        font-weight: 700;
        margin-bottom: 1rem;
        color: #f3f4f6;
        letter-spacing: -0.2px;
    }

    .badge {
        padding: 0.25rem 0.5rem;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        display: inline-block;
        margin-left: 0.5rem;
    }

    .badge-ok {
        background-color: rgba(16, 185, 129, 0.1);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.2);
    }

    .badge-missing {
        background-color: rgba(239, 68, 68, 0.1);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.2);
    }
    
    /* Example card clickable buttons */
    .example-btn {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        padding: 0.6rem 1rem;
        border-radius: 10px;
        cursor: pointer;
        transition: all 0.2s ease;
        text-align: left;
        width: 100%;
        margin-bottom: 0.5rem;
        color: #9ca3af;
    }
    .example-btn:hover {
        background: rgba(167, 139, 250, 0.08);
        border-color: rgba(167, 139, 250, 0.3);
        color: #f3f4f6;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Render Custom Header Card
st.markdown(
    """
    <div class="premium-header">
        <div class="header-logo-group">
            <div class="header-logo-icon">🏙️</div>
            <div>
                <h1 class="premium-title">City Assistant AI</h1>
                <p class="premium-subtitle">Your interactive explorer for real-time weather & city updates</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Sidebar Configuration
with st.sidebar:
    st.markdown('<div class="sidebar-title">🔑 Credentials & Setup</div>', unsafe_allow_html=True)
    
    # Check loaded keys in environment
    mistral_env_ok = bool(os.getenv("MISTRAL_API_KEY"))
    weather_env_ok = bool(os.getenv("OPENWEATHER_API_KEY"))
    tavily_env_ok = bool(os.getenv("TAVILY_API_KEY"))
    
    st.markdown(
        f"""
        <div style="font-size:0.85rem; margin-bottom: 1.5rem; color:#8b949e;">
            Env Setup:<br>
            • Mistral API Key: {"<span class='badge badge-ok'>Loaded</span>" if mistral_env_ok else "<span class='badge badge-missing'>Missing</span>"}<br>
            • OpenWeather API Key: {"<span class='badge badge-ok'>Loaded</span>" if weather_env_ok else "<span class='badge badge-missing'>Missing</span>"}<br>
            • Tavily API Key: {"<span class='badge badge-ok'>Loaded</span>" if tavily_env_ok else "<span class='badge badge-missing'>Missing</span>"}
        </div>
        """, 
        unsafe_allow_html=True
    )
    
    st.markdown("### Override Keys")
    mistral_key = st.text_input(
        "Mistral AI Key",
        value=os.getenv("MISTRAL_API_KEY", ""),
        type="password",
        help="Model: mistral-small-2506"
    )
    weather_key = st.text_input(
        "OpenWeather Key",
        value=os.getenv("OPENWEATHER_API_KEY", ""),
        type="password",
        help="For city weather lookups"
    )
    tavily_key = st.text_input(
        "Tavily API Key",
        value=os.getenv("TAVILY_API_KEY", ""),
        type="password",
        help="For city news queries"
    )
    
    # Store override credentials
    api_keys = {
        "MISTRAL_API_KEY": mistral_key,
        "OPENWEATHER_API_KEY": weather_key,
        "TAVILY_API_KEY": tavily_key
    }
    
    st.markdown("---")
    st.markdown('<div class="sidebar-title">📍 Try Examples</div>', unsafe_allow_html=True)
    examples = [
        "What is the weather and news in London?",
        "Give me weather details of Tokyo and search news.",
        "Check weather in Mumbai and fetch local news updates."
    ]
    
    example_clicked = None
    for ex in examples:
        if st.button(ex, key=ex, use_container_width=True):
            example_clicked = ex
            
    st.markdown("---")
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.session_state.status_log = []
        st.session_state.pending_approval = None
        st.session_state.agent_running = False
        st.session_state.agent_finished = False
        st.rerun()

# State Initialization
if "messages" not in st.session_state:
    st.session_state.messages = []
if "status_log" not in st.session_state:
    st.session_state.status_log = []
if "pending_approval" not in st.session_state:
    st.session_state.pending_approval = None
if "agent_running" not in st.session_state:
    st.session_state.agent_running = False
if "agent_finished" not in st.session_state:
    st.session_state.agent_finished = False
if "current_turn_tools" not in st.session_state:
    st.session_state.current_turn_tools = []

# Background agent execution target
def run_agent_thread(user_input, status_q, approval_q, approval_resp_q, env_keys):
    # Apply thread API keys override
    for key, value in env_keys.items():
        if value:
            os.environ[key] = value
            
    # Verification of key availability
    if not os.getenv("MISTRAL_API_KEY"):
        status_q.put({"type": "error", "content": "MISTRAL_API_KEY is not set. Please provide it in the sidebar or env."})
        return

    from langchain_mistralai import ChatMistralAI
    from langchain.tools import tool
    from langchain_core.messages import ToolMessage
    from langchain_core.runnables import RunnableLambda
    from tavily import TavilyClient
    from langchain.agents import create_agent
    from langchain.agents.middleware import wrap_tool_call

    # Initialize tools inside thread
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
        
        # 1. Post to approval queue
        approval_q.put((request.tool_call["id"], tool_name, tool_args))
        
        # 2. Block until main thread releases with approval/denial response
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

    try:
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
        
    except Exception as general_err:
        status_q.put({"type": "error", "content": str(general_err)})


# Render Message History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "tools" in msg and msg["tools"]:
            for tool_log in msg["tools"]:
                with st.expander(f"🛠️ Executed Tool: {tool_log['name']}", expanded=False):
                    st.markdown(f"**Arguments:** `{tool_log['args']}`")
                    st.markdown(f"**Response:**\n\n```text\n{tool_log['result']}\n```")

# Determine user input source
prompt = st.chat_input("Ask about weather, news or general query in a city...")
if example_clicked:
    prompt = example_clicked

# Start Agent Process on Prompt Submission
if prompt and not st.session_state.agent_running:
    # 1. Update session variables
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.status_log = []
    st.session_state.current_turn_tools = []
    st.session_state.pending_approval = None
    st.session_state.agent_running = True
    st.session_state.agent_finished = False
    
    # 2. Setup threads and queues
    st.session_state.status_q = queue.Queue()
    st.session_state.approval_q = queue.Queue()
    st.session_state.approval_resp_q = queue.Queue()
    
    # Create background worker
    agent_thread = threading.Thread(
        target=run_agent_thread,
        args=(
            prompt,
            st.session_state.status_q,
            st.session_state.approval_q,
            st.session_state.approval_resp_q,
            api_keys
        )
    )
    # Start thread
    st.session_state.agent_thread = agent_thread
    agent_thread.start()
    st.rerun()

# Main processing block for active agent session
if st.session_state.agent_running:
    # Containers to display outputs dynamically
    status_box = st.empty()
    logs_expander_placeholder = st.empty()
    
    # Loop and monitor queues while thread works
    while st.session_state.agent_running:
        # Drain status logs
        while not st.session_state.status_q.empty():
            msg = st.session_state.status_q.get()
            
            if msg["type"] == "status":
                st.session_state.status_log.append(msg["content"])
            elif msg["type"] == "tool_start":
                # Save details of the tool being called
                st.session_state.current_turn_tools.append({
                    "name": msg["name"],
                    "args": msg["args"],
                    "result": "Pending response..."
                })
            elif msg["type"] == "tool_end":
                # Find matching tool call in current turn and update its result
                for item in st.session_state.current_turn_tools:
                    if item["name"] == msg["name"] and item["result"] == "Pending response...":
                        item["result"] = msg["result"]
                        break
            elif msg["type"] == "result":
                # Append final result
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": msg["content"],
                    "tools": list(st.session_state.current_turn_tools)
                })
                st.session_state.agent_running = False
                st.session_state.agent_finished = True
            elif msg["type"] == "error":
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"❌ An error occurred:\n\n```\n{msg['content']}\n```"
                })
                st.session_state.agent_running = False
                st.session_state.agent_finished = True
        
        # Check if agent requires tool call approval
        if not st.session_state.approval_q.empty():
            tool_id, tool_name, tool_args = st.session_state.approval_q.get()
            st.session_state.pending_approval = {
                "id": tool_id,
                "name": tool_name,
                "args": tool_args
            }
            # Terminate this execution sweep to render the approval UI
            break
            
        # Check thread health
        if not st.session_state.agent_thread.is_alive() and st.session_state.agent_running:
            st.session_state.agent_running = False
            
        # Update live logs/spinner in containers
        with status_box:
            st.info("🕒 Agent in progress... checking logs below for live status updates.")
            
        with logs_expander_placeholder:
            with st.expander("🛠️ Execution Log Timeline", expanded=True):
                for log in st.session_state.status_log:
                    st.markdown(f"- {log}")
                    
        time.sleep(0.15)
        
    st.rerun()

# Interactive Tool Approval Card
if st.session_state.pending_approval:
    app_info = st.session_state.pending_approval
    
    st.markdown(
        f"""
        <div class="approval-container">
            <div class="approval-title">⚠️ Action Required: Tool Call Approval</div>
            <div class="approval-details">
                The agent is requesting permission to execute the following tool:<br><br>
                <b>Tool Name:</b> <code style="color:#f0f6fc; background:#21262d; padding:2px 6px; border-radius:4px;">{app_info['name']}</code><br>
                <b>Arguments:</b> <code style="color:#f0f6fc; background:#21262d; padding:2px 6px; border-radius:4px;">{app_info['args']}</code>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Approve & Run Tool", use_container_width=True):
            # Send YES response to background thread
            st.session_state.approval_resp_q.put(True)
            st.session_state.pending_approval = None
            st.session_state.agent_running = True
            st.rerun()
            
    with col2:
        if st.button("❌ Deny Call", use_container_width=True):
            # Send NO response to background thread
            st.session_state.approval_resp_q.put(False)
            st.session_state.pending_approval = None
            st.session_state.agent_running = True
            st.rerun()

# Display loading indicator if waiting
if st.session_state.agent_running and not st.session_state.pending_approval:
    st.markdown('<div class="dot-flashing" style="margin: 20px auto;"></div>', unsafe_allow_html=True)