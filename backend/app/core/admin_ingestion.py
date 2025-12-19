import os
import tempfile

from fastapi import UploadFile
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.company_rag_store import get_company_vectorstore


async def ingest_company_file(file: UploadFile) -> int:
    suffix = os.path.splitext(file.filename or "")[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    if suffix in [".txt", ".md"]:
        loader = TextLoader(tmp_path, encoding="utf-8")
    elif suffix == ".pdf":
        loader = PyPDFLoader(tmp_path)
    else:
        loader = TextLoader(tmp_path, encoding="utf-8")

    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    split_docs = splitter.split_documents(docs)

    for d in split_docs:
        d.metadata = {"source": file.filename}

    vs = get_company_vectorstore()
    vs.add_documents(split_docs)

    os.remove(tmp_path)
    return len(split_docs)
