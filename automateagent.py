# First step - Loading all the Libraries
from dotenv import load_dotenv
load_dotenv()          # Load all API Keys from .env file

import os
import requests

from langchain_mistralai import ChatMistralAI
from langchain.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.runnables import RunnableLambda
from tavily import TavilyClient
from rich import print
from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call

# ============================================================
# Now lets create some tools
# Weather tool
# This tool is used to get the current weather of any city.
# ============================================================

@tool
def get_weather(city: str) -> str:
    """Get Current Weather of a City"""

    # Get OpenWeather API Key from .env
    API_KEY = os.getenv("OPENWEATHER_API_KEY")

    # If API key is not found
    if not API_KEY:
        return "OPENWEATHER_API_KEY not found in .env"

    # OpenWeather API URL
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={API_KEY}&units=metric"

    # Send GET Request
    response = requests.get(url)

    # Convert response into JSON
    data = response.json()


    # If API returns an error
    if str(data.get("cod")) != "200":
        return f"Error: {data.get('message', 'could not fetch weather')}"

    # Extract temperature
    temp = data["main"]["temp"]

    # Extract weather description
    desc = data["weather"][0]["description"]

    # Return weather information
    return f"Weather in {city}: {desc}, {temp}°C"


# ============================================================
# Tavily News Tool
# This tool is used to search the latest news of any city.
# ============================================================

# Create Tavily Client
tavily_client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)


@tool
def get_news(city: str) -> str:
    """Get latest news about the City"""

    # Search latest news
    response = tavily_client.search(
        query=f"latest news in {city}",
        search_depth="basic",
        max_results=3
    )

    # Get all results
    results = response.get("results", [])

    # If no news found
    if not results:
        return f"No news found for {city}"

    # Store all news here
    news_list = []

    # Loop through every news article
    for r in results:

        title = r.get("title", "No title")
        url = r.get("url", "")
        snippet = r.get("content", "")

        # Add each news article into the list
        news_list.append(
            f"{title}\n"
            f"{snippet[:100]}\n"
            f"{url}"
        )

    # Return all news
    return f"Latest news in {city}:\n\n" + "\n\n".join(news_list)


llm = ChatMistralAI(model="mistral-small-2506")

@wrap_tool_call
def human_approval(request, handler):
    """Ask for human approval before every tool call."""
    tool_name = request.tool_call["name"]
    confirm = input(f"Agent wants to call '{tool_name}'. Approve? (yes/no): ")

    if confirm.lower() != "yes":
        return ToolMessage(
            content="Tool call denied by user.",
            tool_call_id=request.tool_call["id"]
        )

    return handler(request)

agent = create_agent(
    llm,
    tools=[get_weather, get_news],
    system_prompt="you are a helpful city assistant.",
    middleware=[human_approval]
)

# Convert the agent into a runnable chain using LangChain Expression Language (LCEL)
# It takes user input (string), invokes the agent, and extracts the bot's response content
runnable_agent = (
    RunnableLambda(lambda user_input: {"messages": [{"role": "user", "content": user_input}]})
    | agent
    | RunnableLambda(lambda result: result["messages"][-1].content)
)

print("City Agent | type exit to quit")

while True:
    user_input = input("You : ")
    if user_input.lower() == "exit":
        break
    result = runnable_agent.invoke(user_input)
    print("bot : ", result)