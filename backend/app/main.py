from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agents.core_agent import AdvancedAgent

app = FastAPI(
    title="Nova AI: Customer Support Agent",
    description="LLM support agent with RAG over a knowledge base, tool calling and per-session memory.",
    version="1.1.0",
)
# Lets the Flutter web build (served from another port) call the API during development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    response: str


class HistoryMessage(BaseModel):
    role: str
    content: str


@app.get("/")
async def root_status():
    return {"status": "online", "engine": "FastAPI + Google GenAI (Gemini)"}


@app.post("/chat", response_model=ChatResponse)
async def process_chat_message(payload: ChatRequest):
    if not payload.session_id.strip() or not payload.message.strip():
        raise HTTPException(status_code=400, detail="Parameters 'session_id' and 'message' cannot be blank.")

    try:
        agent = AdvancedAgent(session_id=payload.session_id)
        agent_reply = await agent.chat(user_message=payload.message.strip())
        return ChatResponse(session_id=payload.session_id, response=agent_reply)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")


@app.get("/history/{session_id}", response_model=list[HistoryMessage])
async def get_chat_history(session_id: str):
    """Returns the visible messages of a session so a client can restore the conversation."""
    return await AdvancedAgent(session_id=session_id).get_history()
