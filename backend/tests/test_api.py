"""
Integration tests for FastAPI endpoints.
"""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock
from app.main import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_returns_ok(self):
        """Health endpoint should return status ok."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")
        
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestChatEndpoints:
    """Tests for chat-related endpoints."""

    @pytest.mark.asyncio
    async def test_get_history_empty_session(self):
        """Should return empty history for new session."""
        with patch('app.api.routes_chat.get_history', new_callable=AsyncMock) as mock_history:
            mock_history.return_value = []
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/chat/history/test-session-new")
        
            assert response.status_code == 200
            data = response.json()
            assert "session_id" in data
            assert "history" in data

    @pytest.mark.asyncio
    async def test_get_sessions_list(self):
        """Should return list of sessions."""
        with patch('app.api.routes_chat.list_sessions', new_callable=AsyncMock) as mock_sessions:
            mock_sessions.return_value = [{"id": "session-1", "title": "Test"}]
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/chat/sessions")
        
            assert response.status_code == 200
            data = response.json()
            assert "sessions" in data
            assert isinstance(data["sessions"], list)

    @pytest.mark.asyncio
    async def test_clear_history(self):
        """Should clear history for a session."""
        with patch('app.api.routes_chat.clear_history', new_callable=AsyncMock) as mock_clear:
            mock_clear.return_value = None
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.delete("/chat/history/test-session-clear")
        
            assert response.status_code == 200
            data = response.json()
            assert "message" in data


class TestMonitorEndpoints:
    """Tests for monitoring endpoints."""

    @pytest.mark.asyncio
    async def test_metrics_endpoint(self):
        """Should return metrics for a session."""
        with patch('app.api.routes_monitor.get_session_cost', new_callable=AsyncMock) as mock_cost:
            mock_cost.return_value = 0.0
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/monitor/metrics/test-session")
        
            assert response.status_code == 200
            data = response.json()
            assert "session_id" in data
            assert "total_cost" in data

    @pytest.mark.asyncio
    async def test_dashboard_endpoint(self):
        """Should return HTML dashboard."""
        with patch('app.api.routes_monitor.get_session_cost', new_callable=AsyncMock) as mock_cost:
            mock_cost.return_value = 0.0
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/monitor/dashboard/test-session")
        
            assert response.status_code == 200
            assert "text/html" in response.headers["content-type"]


class TestStreamEndpoint:
    """Tests for streaming endpoint."""

    @pytest.mark.asyncio
    async def test_stream_requires_body(self):
        """Stream endpoint should require request body."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post("/chat/stream")
        
        # Should fail validation without body
        assert response.status_code == 422
