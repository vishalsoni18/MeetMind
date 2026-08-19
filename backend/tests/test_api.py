"""
Integration tests for the Meeting REST API.
All OpenAI API calls are mocked — no real API key is needed.
"""

from __future__ import annotations

import io
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from database.database import Base, get_db
from main import app

# ---------------------------------------------------------------------------
# In-memory SQLite for tests
# ---------------------------------------------------------------------------

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = async_sessionmaker(bind=test_engine, expire_on_commit=False)


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    """Create all tables before each test and drop them after."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

MOCK_TRANSCRIPT = (
    "Alice: We need to deploy the application by Friday. "
    "Bob: I'll prepare the deployment documentation. "
    "Alice: Great. We also need to review the CI/CD pipeline. "
    "Bob: I can do that by end of week too. "
    "Alice: Any blockers? "
    "Bob: The staging environment isn't provisioned yet — that's a blocker."
)

MOCK_ANALYSIS_JSON = json.dumps({
    "executive_summary": "The team discussed deployment plans for Friday and assigned tasks.",
    "key_topics": ["Deployment", "CI/CD pipeline", "Staging environment"],
    "key_decisions": ["Deploy application by Friday"],
    "action_items": [
        {
            "task": "Prepare deployment documentation",
            "owner": "Bob",
            "deadline": "Friday",
            "priority": "High",
        }
    ],
    "open_questions": [],
    "risks_or_blockers": ["Staging environment is not yet provisioned"],
})


def make_audio_file(name: str = "meeting.mp3", size: int = 1024) -> tuple:
    """Return a (files, data) tuple suitable for httpx multipart upload."""
    content = b"\x00" * size
    return ("file", (name, io.BytesIO(content), "audio/mpeg"))


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


# ---------------------------------------------------------------------------
# POST /api/meetings
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_create_meeting_success(client):
    """Full pipeline mock: transcription → analysis → stored."""
    with (
        patch(
            "routes.meetings.transcribe_audio",
            new=AsyncMock(return_value=MOCK_TRANSCRIPT),
        ),
        patch(
            "routes.meetings.diarize_audio",
            new=AsyncMock(return_value=None),
        ),
        # Patch _get_client so no real API key is needed
        patch(
            "services.summarization._get_client_and_model",
            return_value=(MagicMock(), "mock-model"),
        ),
        patch(
            "services.summarization._call_llm",
            new=AsyncMock(return_value=MOCK_ANALYSIS_JSON),
        ),
    ):
        response = await client.post(
            "/api/meetings/",
            files=[make_audio_file()],
        )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "completed"
    assert data["transcript"] == MOCK_TRANSCRIPT
    assert "executive_summary" in data
    assert len(data["action_items"]) == 1
    assert data["action_items"][0]["owner"] == "Bob"


@pytest.mark.asyncio
async def test_create_meeting_invalid_extension(client):
    """PDF file should be rejected with 422."""
    response = await client.post(
        "/api/meetings/",
        files=[("file", ("document.pdf", io.BytesIO(b"data"), "application/pdf"))],
    )
    assert response.status_code == 422
    assert "Unsupported" in response.json()["detail"]


@pytest.mark.asyncio
async def test_create_meeting_empty_file(client):
    """Empty file should be rejected with 422."""
    response = await client.post(
        "/api/meetings/",
        files=[("file", ("empty.mp3", io.BytesIO(b""), "audio/mpeg"))],
    )
    assert response.status_code == 422
    assert "empty" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_create_meeting_transcription_failure(client):
    """Transcription error should mark meeting failed and return 422."""
    from utils.validation import TranscriptionError

    with (
        patch(
            "routes.meetings.transcribe_audio",
            new=AsyncMock(side_effect=TranscriptionError("Transcription failed")),
        ),
        patch("routes.meetings.diarize_audio", new=AsyncMock(return_value=None)),
    ):
        response = await client.post(
            "/api/meetings/",
            files=[make_audio_file()],
        )

    assert response.status_code == 422
    assert "Transcription failed" in response.json()["detail"]


# ---------------------------------------------------------------------------
# GET /api/meetings
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_meetings_empty(client):
    response = await client.get("/api/meetings/")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_list_meetings_after_upload(client):
    with (
        patch("routes.meetings.transcribe_audio", new=AsyncMock(return_value=MOCK_TRANSCRIPT)),
        patch("routes.meetings.diarize_audio", new=AsyncMock(return_value=None)),
        patch("services.summarization._get_client_and_model", return_value=(MagicMock(), "mock-model")),
        patch("services.summarization._call_llm", new=AsyncMock(return_value=MOCK_ANALYSIS_JSON)),
    ):
        await client.post("/api/meetings/", files=[make_audio_file()])

    response = await client.get("/api/meetings/")
    assert response.status_code == 200
    meetings = response.json()
    assert len(meetings) == 1
    assert meetings[0]["filename"] == "meeting.mp3"


# ---------------------------------------------------------------------------
# GET /api/meetings/{id}
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_meeting_not_found(client):
    response = await client.get("/api/meetings/9999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_meeting_by_id(client):
    with (
        patch("routes.meetings.transcribe_audio", new=AsyncMock(return_value=MOCK_TRANSCRIPT)),
        patch("routes.meetings.diarize_audio", new=AsyncMock(return_value=None)),
        patch("services.summarization._get_client_and_model", return_value=(MagicMock(), "mock-model")),
        patch("services.summarization._call_llm", new=AsyncMock(return_value=MOCK_ANALYSIS_JSON)),
    ):
        create_resp = await client.post("/api/meetings/", files=[make_audio_file()])

    meeting_id = create_resp.json()["id"]
    response = await client.get(f"/api/meetings/{meeting_id}")
    assert response.status_code == 200
    assert response.json()["id"] == meeting_id


# ---------------------------------------------------------------------------
# DELETE /api/meetings/{id}
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_delete_meeting(client):
    with (
        patch("routes.meetings.transcribe_audio", new=AsyncMock(return_value=MOCK_TRANSCRIPT)),
        patch("routes.meetings.diarize_audio", new=AsyncMock(return_value=None)),
        patch("services.summarization._get_client_and_model", return_value=(MagicMock(), "mock-model")),
        patch("services.summarization._call_llm", new=AsyncMock(return_value=MOCK_ANALYSIS_JSON)),
    ):
        create_resp = await client.post("/api/meetings/", files=[make_audio_file()])

    meeting_id = create_resp.json()["id"]
    delete_resp = await client.delete(f"/api/meetings/{meeting_id}")
    assert delete_resp.status_code == 204

    get_resp = await client.get(f"/api/meetings/{meeting_id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_nonexistent_meeting(client):
    response = await client.delete("/api/meetings/9999")
    assert response.status_code == 404
