import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_chat import router as chat_router
from app.api.routes_stream import router as stream_router
from app.api.routes_documents import router as documents_router
from app.api.routes_admin_docs import router as admin_docs_router
from app.api.routes_monitor import router as monitor_router
from prometheus_fastapi_instrumentator import Instrumentator
from app.core.logging_config import setup_logging

logger = setup_logging()

app = FastAPI(
    title="AIChat",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Instrumentator().instrument(app).expose(app)

@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}

# Include chat routes
app.include_router(chat_router)
app.include_router(stream_router)
app.include_router(documents_router)
app.include_router(admin_docs_router)
app.include_router(monitor_router)
