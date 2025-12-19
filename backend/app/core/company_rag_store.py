from langchain_chroma import Chroma
from app.core.embeddings import embedder

PERSIST_DIR = "chroma_store"
COMPANY_DOC_COLLECTION = "company_docs"

def get_company_vectorstore():
    return Chroma(
        collection_name=COMPANY_DOC_COLLECTION,
        embedding_function=embedder,
        persist_directory=PERSIST_DIR,
    )
