import asyncio
import json
from typing import Dict, List
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessage
from openai import BaseModel
from agent import create_AIagent

app = FastAPI()

# CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent_executor = create_AIagent()

class ChatRequest(BaseModel):
    message: str
    conversation_id: str = "default"


class ChatMessage(BaseModel):
    role: str
    content: str

conversations: Dict[str, List[Dict]] = {}

async def generate_response(message: str, conversation_id: str):
    """Generate streaming response from agent"""

    # Get conversation history
    history = conversations.get(conversation_id, [])

    # Convert to LangChain format
    langchain_history = []
    for msg in history:
        if msg["role"] == "user":
            langchain_history.append(HumanMessage(content=msg["content"]))
        else:
            langchain_history.append(AIMessage(content=msg["content"]))

    # Add new user message
    langchain_history.append(HumanMessage(content=message))

    # Stream response from agent
    full_response = ""

    try:
        # Get response
        response = agent_executor.invoke({"messages": langchain_history})
        agent_response = response["messages"][-1].content

        # Simulate streaming by yielding character by character
        for char in agent_response:
            full_response += char
            yield f"data: {json.dumps({'content': char, 'done': False})}\n\n"
            await asyncio.sleep(0.02)  # Simulate typing delay

        # Send done signal
        yield f"data: {json.dumps({'content': '', 'done': True})}\n\n"

        # Save to conversation history
        if conversation_id not in conversations:
            conversations[conversation_id] = []
        conversations[conversation_id].append(
            {"role": "user", "content": message})
        conversations[conversation_id].append(
            {"role": "agent", "content": full_response})

    except Exception as e:
        error_msg = f"Error: {str(e)}"
        yield f"data: {json.dumps({'content': error_msg, 'done': True, 'error': True})}\n\n"


@app.post('/api/chat/stream')
async def chat_stream(request: ChatRequest):
    """Stream chat responses using Server-Sent Events"""
    return StreamingResponse(
        generate_response(request.message, request.conversation_id),
        media_type="text/event-stream"
    )

@app.get('/api/conversation/{conversation_id}')
async def get_conversation(conversation_id: str):
    """Get conversation history"""
    return {"messages": conversations.get(conversation_id, [])}


@app.delete('/api/conversation/{conversation_id}')
async def clear_conversation(conversation_id: str):
    """Clear conversation history"""
    if conversation_id in conversations:
        del conversations[conversation_id]
    return {"status": "cleared"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
