import os
import tempfile
from typing import List

from fastapi import UploadFile
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.rag_store import get_doc_vectorstore


async def ingest_file(file: UploadFile, session_id: str) -> int:
    """
    Ingest a single uploaded file into the documents vector store.
    Returns number of chunks stored.
    """

    # 1. Save uploaded file to a temp path
    suffix = os.path.splitext(file.filename or "")[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    # 2. Choose loader based on extension
    if suffix in [".txt", ".md"]:
        loader = TextLoader(tmp_path, encoding="utf-8")
    elif suffix == ".pdf":
        loader = PyPDFLoader(tmp_path)
    else:
        # fallback: treat as text
        loader = TextLoader(tmp_path, encoding="utf-8")

    docs = loader.load()

    # 3. Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    split_docs = splitter.split_documents(docs)

    # 4. Add metadata (session/tenant awareness)
    for d in split_docs:
        d.metadata = d.metadata or {}
        d.metadata["session_id"] = session_id
        d.metadata["source"] = file.filename

    # 5. Store in Chroma
    vs = get_doc_vectorstore()
    vs.add_documents(split_docs)

    # 6. Clean up temp file
    os.remove(tmp_path)

    return len(split_docs)
