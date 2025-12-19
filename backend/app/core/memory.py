from app.db.chroma_client import memory_collection
from app.core.embeddings import embed_text
import uuid

# Default user ID for anonymous users
DEFAULT_USER_ID = "anonymous"


async def should_write_memory(user_message: str, assistant_reply: str) -> bool:
    """
    Rule-based memory trigger.
    Later: upgrade to LLM-based memory importance scoring.
    """
    # All triggers lowercase since we lowercase the message
    triggers = [
        # Identity & names
        "my name is", "call me", "i'm called",
        # Personal facts
        "my age", "i am ", "years old", "my birthday", "born in", "born on",
        # Preferences
        "i prefer", "i like", "i love", "i enjoy", "i hate", "i dislike", "my favorite",
        # Work & goals
        "my goal is", "i work on", "i work at", "my job", "my profession", "my career",
        # Location
        "i live in", "i'm from", "my address", "my city", "my country",
        # Contact
        "my email", "my phone", "my number",
        # Personal details
        "my hobby", "my hobbies", "my pet", "my car", "my home",
        # Family
        "my family", "my wife", "my husband", "my girlfriend", "my boyfriend",
        "my kids", "my children", "my son", "my daughter", "my parents",
        # Other personal facts
        "i study", "my school", "my university", "my major"
    ]

    msg = user_message.lower()

    return any(t in msg for t in triggers)


async def write_memory(user_id: str, memory_text: str, session_id: str | None = None):
    """
    Write a memory fact to long-term storage.
    Memory is stored per user_id for cross-session persistence.
    """
    user_id = user_id or DEFAULT_USER_ID
    embedding = await embed_text(memory_text)

    metadata = {"user_id": user_id}
    if session_id:
        metadata["session_id"] = session_id

    memory_collection.add(
        ids=[str(uuid.uuid4())],
        embeddings=[embedding],
        documents=[memory_text],
        metadatas=[metadata],
    )


async def retrieve_memory(user_message: str, user_id: str, k: int = 5) -> list[str]:
    """
    Retrieve relevant memories for a user based on semantic similarity.
    Searches across all sessions for this user.
    """
    user_id = user_id or DEFAULT_USER_ID
    embedding = await embed_text(user_message)

    results = memory_collection.query(
        query_embeddings=[embedding],
        n_results=k,
        where={"user_id": user_id},
    )

    return [doc for doc_list in results["documents"] for doc in doc_list]


async def get_all_memories(user_id: str) -> list[str]:
    """
    Get all stored memories for a user (for debugging/display).
    """
    user_id = user_id or DEFAULT_USER_ID
    
    results = memory_collection.get(
        where={"user_id": user_id},
    )
    
    return results.get("documents", [])
