# This code in manually write 
# First step - Loading all the Libraries
from dotenv import load_dotenv
load_dotenv()          # Load all API Keys from .env file

import os
import requests

from langchain_mistralai import ChatMistralAI
from langchain.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
from tavily import TavilyClient
from rich import print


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
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    # Send GET Request
    response = requests.get(url)

    # Convert response into JSON
    data = response.json()

    # Print API response for debugging
    print("DEBUG:", data)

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
            f"{snippet}\n"
            f"{url}"
        )

    # Return all news
    return f"Latest news in {city}:\n\n" + "\n\n".join(news_list)


# Test News Tool
print(get_news.invoke({"city": "Bhopal"}))

# ============================================================
# Create LLM
# This is the AI model that will decide whether to answer
# directly or call a tool.
# ============================================================

llm = ChatMistralAI(model="mistral-small-2506")


# ============================================================
# Store all tools inside a dictionary
# Key = Tool Name
# Value = Tool Function
# ============================================================

tools = {
    "get_weather": get_weather,
    "get_news": get_news
}


# ============================================================
# Bind tools with the LLM
# This allows the LLM to use the tools whenever required.
# ============================================================

llm_with_tool = llm.bind_tools([get_weather, get_news])


# ============================================================
# Agent Loop - Very Important
# messages stores the complete conversation history.
# ============================================================

messages = []

print("City Intelligence System")
print("Type Exit to quit")


while True:

    # Take user input
    user_input = input("You : ")

    # Exit condition
    if user_input.lower() == "exit":
        break

    # Store Human Message
    messages.append(
        HumanMessage(content=user_input)
    )

    # Keep asking the model until it gives the final answer
    while True:

        # Invoke the LLM
        result = llm_with_tool.invoke(messages)

        # Save AI response
        messages.append(result)

        # ----------------------------------------------------
        # If Tool is Required
        # ----------------------------------------------------

        if result.tool_calls:

            for tool_call in result.tool_calls:

                # Tool Name
                tool_name = tool_call["name"]

                # Human in the Loop
                confirm = input(
                    f"Agent wants to call '{tool_name}'. Approve (Yes/No): "
                )

                if confirm.lower() == "no":

                    print(
                        "Tool call denied. I cannot get the latest information."
                    )

                    messages.append(
                        ToolMessage(
                            content="Tool execution denied by user.",
                            tool_call_id=tool_call["id"]
                        )
                    )

                    continue

                # Execute Tool
                tool_result = tools[tool_name].invoke(
                    tool_call["args"]
                )

                # Add Tool Result into Messages
                messages.append(
                    ToolMessage(
                        content=tool_result,
                        tool_call_id=tool_call["id"]
                    )
                )

            # Ask LLM again after tool execution
            continue

        # ----------------------------------------------------
        # Final Answer
        # ----------------------------------------------------

        print("\nFinal Answer:\n")
        print(result.content)
        print("\n" + "=" * 50 + "\n")

        break


# ============================================================
# Flow of the Agent
#
# User Input
#      ↓
# LLM decides whether tool is required
#      ↓
# Tool Executes
#      ↓
# ToolMessage added to conversation
#      ↓
# LLM generates Final Answer
# ============================================================
            



