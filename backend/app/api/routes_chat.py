from fastapi import APIRouter
from pydantic import BaseModel
from app.core.agent import Agent
from app.core.history import get_history, clear_history, list_sessions, delete_session
from app.core.memory import get_all_memories
from app.core.logging_config import setup_logging
logger = setup_logging()

router = APIRouter(prefix="/chat", tags=["chat"])
agent = Agent()


class ChatRequest(BaseModel):
    message: str
    session_id: str
    user_id: str | None = None
    model: str | None = None
    temperature: float = 0.7
    top_p: float = 1.0
    top_k: int = 50
    thinking_mode: bool | None = False


class ChatResponse(BaseModel):
    answer: str
    model: str
    latency_ms: float
    total_tokens: int
    cost: float
    session_cost: float
    history: list[str]


class HistoryResponse(BaseModel):
    session_id: str
    history: list[str]


class ClearHistoryResponse(BaseModel):
    message: str
    session_id: str


class SessionItem(BaseModel):
    id: str
    title: str


class SessionsListResponse(BaseModel):
    sessions: list[SessionItem]


@router.post("/completion", response_model=ChatResponse)
async def completion(request: ChatRequest):

    logger.info(
        "request_received",
        session_id=request.session_id,
        model=request.model,
        thinking_mode=request.thinking_mode,
    )

    llm_result = await agent.run(
        session_id=request.session_id,
        user_id=request.user_id,
        user_message=request.message,
        model=request.model,
        temperature=request.temperature,
        top_p=request.top_p, 
        top_k=request.top_k,
        thinking_mode=request.thinking_mode,
    )

    return ChatResponse(
        answer=llm_result["answer"],
        model=llm_result["model"],
        latency_ms=llm_result["latency_ms"],
        total_tokens=llm_result["total_tokens"],
        cost=llm_result.get("cost", 0.0),
        session_cost=llm_result.get("session_cost", 0.0),
        history=await get_history(request.session_id),
    )


@router.get("/history/{session_id}", response_model=HistoryResponse)
async def get_session_history(session_id: str):
    """Retrieve conversation history for a session."""
    history = await get_history(session_id)
    return HistoryResponse(session_id=session_id, history=history)


@router.delete("/history/{session_id}", response_model=ClearHistoryResponse)
async def delete_session_history(session_id: str):
    """Clear conversation history for a session."""
    await clear_history(session_id)
    return ClearHistoryResponse(
        message=f"History cleared for session {session_id}",
        session_id=session_id
    )


@router.get("/sessions", response_model=SessionsListResponse)
async def get_sessions():
    """List all chat sessions with their titles."""
    sessions = await list_sessions()
    return SessionsListResponse(sessions=sessions)


@router.delete("/sessions/{session_id}")
async def remove_session(session_id: str):
    """Delete a specific session."""
    await delete_session(session_id)
    return {"message": f"Session {session_id} deleted"}


@router.get("/memory/{user_id}")
async def get_user_memories(user_id: str):
    """Get all memories stored for a specific user (for debugging)."""
    memories = await get_all_memories(user_id)
    return {"user_id": user_id, "memories": memories, "count": len(memories)}
