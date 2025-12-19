"""Streaming chat endpoint using Server-Sent Events (SSE)."""

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import json
from app.core.agent import Agent


class StreamChatRequest(BaseModel):
    message: str
    session_id: str
    user_id: str | None = None
    model: str | None = None
    temperature: float = 0.7
    top_p: float = 1.0
    top_k: int = 50
    thinking_mode: bool = False


router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/stream")
async def stream_chat(request: StreamChatRequest):

    session_id = request.session_id
    user_id = request.user_id
    user_message = request.message
    model = request.model
    temperature = request.temperature
    top_p = request.top_p
    top_k = request.top_k
    thinking_mode = request.thinking_mode

    agent = Agent()

    async def event_generator():
        async for item in agent.stream(
            session_id=session_id,
            user_id=user_id,
            user_message=user_message,
            model=model,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            thinking_mode=thinking_mode,
        ):
            if isinstance(item, dict):
                yield f"data: {json.dumps(item)}\n\n"
            else:
                yield f"data: {json.dumps({'type': 'text', 'content': item})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
