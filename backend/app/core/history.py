from app.db.redis_client import redis_client
import redis.asyncio as redis
from app.core.config import settings

async def save_message(session_id: str, role: str, content: str):
    """
    Append a message to conversation history.
    Stored format: 'role:content'
    """
    await redis_client.rpush(session_id, f"{role}:{content}")


async def list_sessions():
    """
    List all session IDs that have conversation history.
    Returns sessions with their first message preview.
    """
    # Get all keys (session IDs) - filter out cost keys
    keys = await redis_client.keys("session-*")
    
    sessions = []
    for key in keys:
        # Skip cost keys
        if ":cost" in key:
            continue
            
        # Get the first message to use as title preview
        history = await redis_client.lrange(key, 0, 0)  # Get first message only
        title = "New Chat"
        if history:
            first_msg = history[0]
            # Parse "user:content" format
            if ":" in first_msg:
                _, content = first_msg.split(":", 1)
                # Truncate for title
                title = content[:50] + "..." if len(content) > 50 else content
        
        sessions.append({
            "id": key,
            "title": title
        })
    
    # Sort by session ID (which includes timestamp) - newest first
    sessions.sort(key=lambda x: x["id"], reverse=True)
    return sessions


async def delete_session(session_id: str):
    """Delete a specific session and its cost data."""
    await redis_client.delete(session_id)
    await redis_client.delete(f"session:{session_id}:cost")


async def get_history(session_id: str):
    """
    Returns list of messages as: ["user:Hi", "assistant:Hello"]
    """
    return await redis_client.lrange(session_id, 0, -1)


async def clear_history(session_id: str):
    await redis_client.delete(session_id)


async def add_session_cost(session_id: str, amount: float):
    key = f"session:{session_id}:cost"
    await redis_client.incrbyfloat(key, amount)

async def get_session_cost(session_id: str) -> float:
    key = f"session:{session_id}:cost"
    value = await redis_client.get(key)
    return float(value) if value else 0.0
