from langchain_huggingface import HuggingFaceEmbeddings

# You may choose any HF embedding model:
embedder = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

async def embed_text(text: str):
    return embedder.embed_query(text)
