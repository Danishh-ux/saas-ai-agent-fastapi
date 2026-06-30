from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.agents.core_agent import AdvancedAgent

app = FastAPI(
    title="Nova AI: SaaS Automation Service",
    description="Enterprise backend engine managing stateful session memory and autonomous tool execution loops for LogiFlow AI.",
    version="1.0.0"
)

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    session_id: str
    response: str

@app.get("/")
async def root_status():
    return {"status": "online", "engine": "FastAPI + Google GenAI (Gemini)"}

@app.post("/chat", response_model=ChatResponse)
async def process_chat_message(payload: ChatRequest):
    if not payload.session_id.strip() or not payload.message.strip():
        raise HTTPException(status_code=400, detail="Parameters 'session_id' and 'message' cannot be blank.")
    
    try:
        agent = AdvancedAgent(session_id=payload.session_id)
        agent_reply = await agent.chat(user_message=payload.message)
        
        return ChatResponse(session_id=payload.session_id, response=agent_reply)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Pipeline Failure: {str(e)}")