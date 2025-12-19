from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List

from app.core.admin_ingestion import ingest_company_file
from app.core.company_rag_store import get_company_vectorstore

router = APIRouter(prefix="/admin", tags=["admin"])


class AdminIngestResponse(BaseModel):
    chunks_stored: int


class DocumentInfo(BaseModel):
    filename: str
    chunk_count: int


class DeleteDocumentRequest(BaseModel):
    filename: str


class DeleteDocumentResponse(BaseModel):
    deleted_chunks: int
    message: str


@router.post("/upload", response_model=AdminIngestResponse)
async def upload_company_document(file: UploadFile = File(...)):
    chunks = await ingest_company_file(file)
    return AdminIngestResponse(chunks_stored=chunks)


@router.get("/documents", response_model=List[DocumentInfo])
async def list_company_documents():
    """List all uploaded company documents with their chunk counts."""
    vs = get_company_vectorstore()
    collection = vs._collection
    
    # Get all documents from the collection
    results = collection.get(include=["metadatas"])
    
    if not results or not results.get("metadatas"):
        return []
    
    # Count chunks per document
    doc_counts = {}
    for metadata in results["metadatas"]:
        source = metadata.get("source", "unknown")
        doc_counts[source] = doc_counts.get(source, 0) + 1
    
    return [
        DocumentInfo(filename=filename, chunk_count=count)
        for filename, count in sorted(doc_counts.items())
    ]


@router.post("/documents/delete", response_model=DeleteDocumentResponse)
async def delete_company_document(request: DeleteDocumentRequest):
    """Delete all chunks associated with a specific document."""
    vs = get_company_vectorstore()
    collection = vs._collection
    
    # Get all documents with matching source
    results = collection.get(
        where={"source": request.filename},
        include=["metadatas"]
    )
    
    if not results or not results.get("ids"):
        raise HTTPException(status_code=404, detail=f"Document '{request.filename}' not found")
    
    # Delete all matching chunks
    chunk_ids = results["ids"]
    collection.delete(ids=chunk_ids)
    
    return DeleteDocumentResponse(
        deleted_chunks=len(chunk_ids),
        message=f"Successfully deleted {len(chunk_ids)} chunks from '{request.filename}'"
    )
