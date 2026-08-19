"""
Meeting API routes — all endpoints under /api/meetings.

The full processing pipeline is executed here:
  1. Validate uploaded audio.
  2. Save a 'processing' record to the DB.
  3. Run transcription (OpenAI Whisper).
  4. Optionally run speaker diarization.
  5. Validate transcript.
  6. Run LLM summarisation.
  7. Persist the analysis.
  8. Return the complete meeting object.
"""

from __future__ import annotations

import logging
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from database.database import get_db
from models.schemas import MeetingListItem, MeetingResponse
from services import storage
from services.diarization import diarize_audio
from services.summarization import summarize_transcript
from services.transcription import transcribe_audio
from utils.validation import (
    AudioValidationError,
    JSONParseError,
    SummarizationError,
    TranscriptionError,
    validate_audio_file,
    validate_transcript,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# POST /api/meetings   — Upload & process a meeting
# ---------------------------------------------------------------------------

@router.post(
    "/",
    response_model=MeetingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and process a meeting audio file",
)
async def create_meeting(
    file: Annotated[UploadFile, File(description="Audio file (MP3, WAV, M4A, WebM, OGG, FLAC)")],
    db: AsyncSession = Depends(get_db),
) -> MeetingResponse:
    """
    Full end-to-end processing pipeline for a meeting audio file.

    Returns the processed meeting including transcript, summary, and action items.
    """
    # ── Step 1: Read & validate the uploaded file ──────────────────────────
    file_contents = await file.read()
    try:
        validate_audio_file(
            filename=file.filename or "unknown",
            file_size_bytes=len(file_contents),
            content_type=file.content_type,
        )
    except AudioValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    # ── Step 2: Create a DB record (status = processing) ───────────────────
    meeting = await storage.create_meeting(
        db,
        filename=file.filename or "upload",
        file_size_bytes=len(file_contents),
    )

    # ── Steps 3-7: Run the pipeline (errors update DB status = failed) ─────
    try:
        # Save file to a temporary location for the APIs that need a file path
        with tempfile.NamedTemporaryFile(
            suffix=Path(file.filename or "upload").suffix,
            delete=False,
        ) as tmp:
            tmp.write(file_contents)
            tmp_path = Path(tmp.name)

        # Step 3: Transcription
        logger.info("[Meeting %d] Starting transcription …", meeting.id)
        transcript = await transcribe_audio(tmp_path)

        # Step 4: Optional diarization
        diarized = await diarize_audio(tmp_path, transcript)

        # Step 5: Validate transcript
        validate_transcript(transcript)

        # Persist transcript before LLM call
        await storage.update_transcript(
            db, meeting, transcript=transcript, diarized_transcript=diarized
        )

        # Step 6: LLM summarisation (use diarized transcript when available)
        analysis_input = diarized if diarized else transcript
        logger.info("[Meeting %d] Starting summarisation …", meeting.id)
        analysis = await summarize_transcript(analysis_input)

        # Step 7: Persist analysis
        await storage.update_analysis(db, meeting, analysis)

        # Clean up temp file
        tmp_path.unlink(missing_ok=True)

    except AudioValidationError as exc:
        await storage.mark_failed(db, meeting, str(exc))
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    except TranscriptionError as exc:
        await storage.mark_failed(db, meeting, str(exc))
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except SummarizationError as exc:
        await storage.mark_failed(db, meeting, str(exc))
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    except JSONParseError as exc:
        await storage.mark_failed(db, meeting, str(exc))
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    except Exception as exc:  # noqa: BLE001
        error_msg = "An unexpected error occurred during processing."
        logger.exception("[Meeting %d] Unexpected error: %s", meeting.id, exc)
        await storage.mark_failed(db, meeting, error_msg)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg,
        ) from exc

    return MeetingResponse.model_validate(meeting)


# ---------------------------------------------------------------------------
# GET /api/meetings   — List meeting history
# ---------------------------------------------------------------------------

@router.get(
    "/",
    response_model=list[MeetingListItem],
    summary="List all processed meetings (newest first)",
)
async def list_meetings(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
) -> list[MeetingListItem]:
    meetings = await storage.list_meetings(db, limit=limit, offset=offset)
    return [MeetingListItem.from_meeting(m) for m in meetings]


# ---------------------------------------------------------------------------
# GET /api/meetings/{id}   — Fetch a single meeting
# ---------------------------------------------------------------------------

@router.get(
    "/{meeting_id}",
    response_model=MeetingResponse,
    summary="Get a specific meeting by ID",
)
async def get_meeting(
    meeting_id: int,
    db: AsyncSession = Depends(get_db),
) -> MeetingResponse:
    meeting = await storage.get_meeting(db, meeting_id)
    if meeting is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Meeting with id={meeting_id} not found.",
        )
    return MeetingResponse.model_validate(meeting)


# ---------------------------------------------------------------------------
# DELETE /api/meetings/{id}   — Delete a meeting
# ---------------------------------------------------------------------------

@router.delete(
    "/{meeting_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a meeting",
)
async def delete_meeting(
    meeting_id: int,
    db: AsyncSession = Depends(get_db),
) -> None:
    deleted = await storage.delete_meeting(db, meeting_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Meeting with id={meeting_id} not found.",
        )
