from fastapi import APIRouter
import json

from fastapi.responses import HTMLResponse
from app.core.history import get_session_cost
from app.core.logging_state import metrics

router = APIRouter(prefix="/monitor", tags=["monitor"])


@router.get("/logs/{session_id}")
async def get_logs_for_session(session_id: str):
    """
    Return all logs in current log file matching this session_id.
    For simplicity, read logs from uvicorn stdout captured file.
    """
    LOG_PATH = "server.log"

    try:
        with open(LOG_PATH, "r") as f:
            lines = f.readlines()

        filtered = [
            json.loads(line)
            for line in lines
            if session_id in line
        ]

        return filtered

    except FileNotFoundError:
        return {"error": "No log file configured."}


@router.get("/metrics/{session_id}")
async def metrics_for_session(session_id: str):
    return {
        "session_id": session_id,
        "requests": metrics.get(session_id, {}).get("requests", 0),
        "avg_latency_ms": metrics.get(session_id, {}).get("avg_latency_ms", 0),
        "total_tokens": metrics.get(session_id, {}).get("total_tokens", 0),
        "total_cost": await get_session_cost(session_id),
    }


@router.get("/dashboard/{session_id}", response_class=HTMLResponse)
async def dashboard(session_id: str):
    cost = await get_session_cost(session_id)
    m = metrics.get(session_id, {})

    html = f"""
    <html>
    <head><title>Session Dashboard</title></head>
    <body>
        <h1>Session: {session_id}</h1>
        <h2>Metrics</h2>
        <ul>
            <li>Total requests: {m.get("requests", 0)}</li>
            <li>Average latency: {m.get("avg_latency_ms", 0):.2f} ms</li>
            <li>Total tokens: {m.get("total_tokens", 0)}</li>
            <li>Total cost: ${cost:.4f}</li>
        </ul>
    </body>
    </html>
    """

    return HTMLResponse(html)
