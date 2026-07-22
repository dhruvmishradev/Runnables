from dotenv import load_dotenv
load_dotenv()

from langchain_mistralai import ChatMistralAI
from langchain.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
from rich import print

# 1 Creating a Tool

@tool
def get_text_length(text: str) -> int:
    """Returns the number of characters in a given text."""
    return len(text)

# name extract and you can also call now

tools = {
    "get_text_length": get_text_length
}

# 2 LLM

llm = ChatMistralAI(model="mistral-small-2506")

# 3 Bind the tool to the LLM

llm_with_tool = llm.bind_tools([get_text_length])

message = []

prompt = input("You: ")

query = HumanMessage(
    content=prompt      # <-- FIXED (removed "prompt")
)

message.append(query)

result = llm_with_tool.invoke(message)

message.append(result)

if result.tool_calls:

    tool_name = result.tool_calls[0]["name"]

    tool_result = tools[tool_name].invoke(result.tool_calls[0]["args"])   

    tool_message = ToolMessage(                                           
        content=str(tool_result),
        tool_call_id=result.tool_calls[0]["id"]
    )

    message.append(tool_message)


result = llm_with_tool.invoke(message)

print(result.content)