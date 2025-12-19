from functools import lru_cache
from langchain_chroma import Chroma
from app.core.embeddings import embedder


PERSIST_DIR = "chroma_store"
DOC_COLLECTION_NAME = "documents"


@lru_cache(maxsize=1)
def get_doc_vectorstore() -> Chroma:
    """
    Chroma vector store for uploaded documents.
    Uses the same DB directory as long-term memory,
    but a different collection name.
    """
    vs = Chroma(
        collection_name=DOC_COLLECTION_NAME,
        embedding_function=embedder,
        persist_directory=PERSIST_DIR,
    )
    return vs
