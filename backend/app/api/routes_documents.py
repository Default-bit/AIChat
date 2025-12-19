from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel

from app.core.ingestion import ingest_file

router = APIRouter(prefix="/documents", tags=["documents"])


class IngestResponse(BaseModel):
    chunks_stored: int


@router.post("/upload", response_model=IngestResponse)
async def upload_document(
    session_id: str = Form(...),
    file: UploadFile = File(...),
):
    """
    Upload a document for the given session.
    The file will be chunked & embedded into the docs vector store.
    """

    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    chunks = await ingest_file(file, session_id=session_id)

    return IngestResponse(chunks_stored=chunks)
