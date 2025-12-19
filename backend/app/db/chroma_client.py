"""ChromaDB client for vector storage (long-term memory and document embeddings)."""

import chromadb

chroma_client = chromadb.PersistentClient(path="chroma_store")

memory_collection = chroma_client.get_or_create_collection(
    name="long_term_memory",
    metadata={"hnsw:space": "cosine"}
)
