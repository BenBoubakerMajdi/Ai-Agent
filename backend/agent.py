from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from tools import calculator_tool, time_tool

def create_AIagent():
    """Create and return the AI agent"""
    model=ChatOllama(model="llama3.1", temperature=0.2)
    tools=[time_tool, calculator_tool]
    
    system_message = """You are a helpful AI assistant.
    Available tools:
        - calculator (for math)
        - time_tool (for current time/date)
    Answer naturally. Use tools when needed. Don't mention tools in responses."""
    
    return create_agent(model, tools)