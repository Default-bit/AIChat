from app.core.rag_store import get_doc_vectorstore

# Skip RAG search for trivial queries (greetings, etc.)
SKIP_PATTERNS = [
    "hello", "hi", "hey", "good morning", "good evening", "good afternoon",
    "how are you", "what's up", "thanks", "thank you", "bye", "goodbye",
    "ok", "okay", "yes", "no", "sure", "cool", "nice", "great",
]


async def document_context(query: str, session_id: str, k: int = 4) -> str:
    """
    Retrieve relevant chunks from uploaded documents for the given session.
    Returns a Markdown-formatted summary of the top-k chunks.
    """
    query_lower = query.lower().strip()
    
    # Skip RAG for trivial queries
    if any(query_lower.startswith(p) or query_lower == p for p in SKIP_PATTERNS):
        return "No relevant document context found."

    vs = get_doc_vectorstore()

    results = vs.similarity_search(
        query=query,
        k=k,
        filter={"session_id": session_id},
    )

    if not results:
        return "No relevant document context found."

    parts = []
    for i, doc in enumerate(results, start=1):
        source = doc.metadata.get("source", "unknown")
        snippet = doc.page_content[:700]
        parts.append(
            f"### Document {i} (source: {source})\n\n{snippet}"
        )

    return "\n\n".join(parts)
