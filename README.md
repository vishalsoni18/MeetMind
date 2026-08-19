# MeetMind — AI Meeting Intelligence

> Transform your meeting recordings into structured, actionable intelligence using OpenAI Whisper and GPT.

---

## Overview

MeetMind is a full-stack web application that accepts meeting audio files and automatically produces:

- ✅ Accurate **text transcripts** via OpenAI Whisper
- ✅ Concise **executive summaries**
- ✅ **Key topics** discussed
- ✅ Confirmed **decisions** (separated from discussion)
- ✅ **Action items** with owners, deadlines, and priorities
- ✅ **Open questions** left unresolved
- ✅ **Risks and blockers** identified
- ✅ Full **meeting history** with search and delete
- ✅ Optional **speaker diarization** for labeled transcripts

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        React Frontend                        │
│          (Vite + Tailwind CSS — localhost:5173)              │
└──────────────────────────┬──────────────────────────────────┘
                           │ REST API (JSON)
┌──────────────────────────▼──────────────────────────────────┐
│                    FastAPI Backend                           │
│                    (localhost:8000)                          │
│                                                             │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │ Audio       │  │ Transcription│  │  Summarisation   │   │
│  │ Validation  │→ │   Service    │→ │    Service       │   │
│  └─────────────┘  │ (Whisper)    │  │   (GPT-4o-mini)  │   │
│                   └──────────────┘  └──────────────────┘   │
│                                              │               │
│                   ┌──────────────────────────▼───────┐      │
│                   │         SQLite Database           │      │
│                   │         (meetmind.db)             │      │
│                   └──────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

---

## Features

| Feature | Description |
|---|---|
| Drag & Drop Upload | Drop any audio file onto the upload zone |
| Audio Validation | Format + size checks on frontend and backend |
| Real Transcription | OpenAI Whisper (`whisper-1`) |
| AI Analysis | GPT-4o-mini with structured JSON output |
| Action Items Table | Task / Owner / Deadline / Priority |
| Speaker Diarization | Optional — labels speakers in transcript |
| Meeting History | Browse, view, and delete past meetings |
| Processing Status | Step-by-step feedback during analysis |
| Responsive UI | Works on mobile and desktop |
| Copy Transcript | One-click clipboard copy |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS |
| Backend | Python 3.12+, FastAPI |
| Transcription | OpenAI Whisper (`whisper-1`) |
| Summarisation | OpenAI GPT-4o-mini |
| Database | SQLite (via SQLAlchemy + aiosqlite) |
| Validation | Pydantic v2 |
| Testing | pytest, pytest-asyncio, httpx |

---

## Project Structure

```
meetmind/
├── backend/
│   ├── main.py                   # FastAPI app entry point
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── routes/
│   │   └── meetings.py           # All /api/meetings endpoints
│   ├── services/
│   │   ├── transcription.py      # OpenAI Whisper integration
│   │   ├── summarization.py      # GPT-4o-mini + chunking
│   │   ├── diarization.py        # Optional speaker labeling
│   │   └── storage.py            # SQLite CRUD helpers
│   ├── models/
│   │   ├── meeting.py            # SQLAlchemy ORM model
│   │   └── schemas.py            # Pydantic request/response schemas
│   ├── prompts/
│   │   └── meeting_summary.txt   # LLM system prompt
│   ├── database/
│   │   └── database.py           # Engine, session, init
│   ├── utils/
│   │   ├── validation.py         # Audio + transcript validators
│   │   └── json_parser.py        # LLM response normaliser
│   └── tests/
│       ├── test_validation.py
│       ├── test_json_parser.py
│       └── test_api.py
├── frontend/
│   ├── src/
│   │   ├── components/           # Reusable UI components
│   │   ├── pages/                # Home and Meeting detail pages
│   │   ├── services/api.js       # API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── tailwind.config.js
│   └── vite.config.js
├── sample_data/
│   └── sample_meeting.py         # Demo transcript
├── .env.example
├── .gitignore
└── README.md
```

---

## Setup Instructions

### Prerequisites

- Python 3.11 or 3.12 (recommended) — or Python 3.14 with extra steps below
- Node.js 18+
- An [OpenAI API key](https://platform.openai.com/api-keys)

> **Python 3.14 note:** Pydantic v2 requires a pre-release build on Python 3.14.
> Run `python -m pip install pydantic --pre` before the other packages.

---

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/meetmind.git
cd meetmind
```

### 2. Configure environment variables

```bash
cp .env.example backend/.env
```

Open `backend/.env` and add your API key (choose either **Groq (100% Free)** or **OpenAI**):

#### Option A: Groq (Recommended — 100% Free, No Credit Card)
```env
GROQ_API_KEY=gsk_...your-free-groq-key...
STT_MODEL=whisper-large-v3-turbo
LLM_MODEL=openai/gpt-oss-120b
```
> Get a free key at [console.groq.com/keys](https://console.groq.com/keys) (instant, no card required).

#### Option B: OpenAI
```env
OPENAI_API_KEY=sk-...your-openai-key...
OPENAI_MODEL=gpt-4o-mini
STT_MODEL=whisper-1
```

### 3. Set up the Python environment

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

> If using Python 3.14, install pydantic first:
> ```bash
> python -m pip install pydantic --pre
> ```

```bash
python -m pip install -r requirements.txt
```

### 4. Start the FastAPI backend

```bash
uvicorn main:app --reload --port 8000
```

The API will be available at: http://localhost:8000  
Interactive docs: http://localhost:8000/docs

### 5. Set up the frontend

```bash
cd ../frontend
npm install
```

### 6. Start the React frontend

```bash
npm run dev
```

The app will open at: **http://localhost:5173**

---

## API Documentation

### `POST /api/meetings/`
Upload and process an audio meeting file.

**Request:** `multipart/form-data`
- `file` — audio file (MP3, WAV, M4A, WebM, OGG, FLAC) — max 50 MB

**Response:** `201 Created`
```json
{
  "id": 1,
  "filename": "standup.mp3",
  "status": "completed",
  "transcript": "Alice: We need to deploy...",
  "executive_summary": "The team discussed...",
  "key_topics": ["Deployment", "CI/CD"],
  "key_decisions": ["Deploy by Friday"],
  "action_items": [
    { "task": "Write deployment docs", "owner": "Bob", "deadline": "Friday", "priority": "High" }
  ],
  "open_questions": ["What is the rollback strategy?"],
  "risks_or_blockers": ["Staging not provisioned"],
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Error responses:**
- `422` — unsupported format, empty file, or failed transcription
- `502` — LLM API failure

---

### `GET /api/meetings/`
Return all meetings (newest first).

**Query params:** `limit` (default 50), `offset` (default 0)

---

### `GET /api/meetings/{id}`
Return a specific meeting by ID.

**Error:** `404` if not found.

---

### `DELETE /api/meetings/{id}`
Delete a meeting.

**Response:** `204 No Content`

---

### `GET /health`
Health check endpoint.

---

## Prompt Engineering

The LLM prompt lives in `backend/prompts/meeting_summary.txt` and is deliberately separate from code so it can be revised without touching the application logic.

**Key design decisions:**

1. **JSON-only output** — the prompt instructs the model to return only valid JSON with no markdown or preamble. Combined with `response_format={"type": "json_object"}`, this eliminates the most common source of parse errors.

2. **Explicit fallback values** — the prompt mandates `"Unassigned"` for missing owners and `"Not specified"` for missing deadlines, preventing the LLM from hallucinating plausible-sounding but incorrect values.

3. **Decisions vs discussion rule** — the prompt explicitly separates `key_decisions` (final, agreed outcomes) from general discussion, reducing noise in the output.

4. **Low temperature (0.2)** — factual extraction requires determinism, not creativity.

5. **Pydantic validation** — the raw JSON from the LLM is validated against the `MeetingAnalysis` schema before being stored. The `json_parser.py` module also normalizes common LLM deviations (string lists, alternative field names, missing fields).

---

## Long Meeting Handling

When a transcript exceeds ~6,000 tokens (~24,000 characters), the summarisation service automatically:

1. **Splits** the transcript into overlapping chunks (500-character overlap preserves context across boundaries).
2. **Analyses each chunk** independently with the LLM.
3. **Merges** the results — topics, decisions, questions, and risks are de-duplicated; action items are combined.

This keeps the application well within the context limits of any GPT model without requiring RAG, vector databases, or complex infrastructure.

---

## Optional Features

### Speaker Diarization

Enable by setting `ENABLE_DIARIZATION=true` in your `.env` file.

Requires:
```bash
pip install pyannote.audio
```
And a HuggingFace token with access to the PyAnnote models:
```
PYANNOTE_TOKEN=hf_...
```

When enabled, the transcript will include speaker labels and timestamps:
```
[00:02] Speaker 1: We need to finalise the deployment plan.
[00:15] Speaker 2: I'll handle the CI/CD configuration.
```

**The core pipeline works fully without diarization.** If diarization fails for any reason, the application falls back to the plain transcript automatically.

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

No OpenAI API key is required — all external API calls are mocked.

Test coverage:
- `test_validation.py` — audio and transcript validation (15 tests)
- `test_json_parser.py` — LLM output normalisation and validation (8 tests)
- `test_api.py` — API endpoint integration tests (10 tests)

---

## Supported Audio Formats

| Format | Extension | Notes |
|---|---|---|
| MP3 | `.mp3` | Most common |
| WAV | `.wav` | Uncompressed |
| M4A | `.m4a` | iPhone recordings |
| WebM | `.webm` | Browser recordings |
| OGG | `.ogg` | Open source |
| FLAC | `.flac` | Lossless |

Maximum file size: **50 MB**

---

## Limitations

- **Transcription accuracy** depends on audio quality. Background noise, accents, and low bitrate recordings will reduce accuracy.
- **Speaker diarization** is optional and requires a HuggingFace token. Without it, speaker attribution in action items relies on the LLM inferring ownership from context.
- **Very long meetings** (>1 hour) are chunked, which may result in a merged summary that is slightly less coherent than a single-pass analysis.
- **External API dependency** — the application requires an active OpenAI API key and internet connectivity to function.
- **No real-time transcription** — files must be fully uploaded before processing begins.

---

## Future Improvements

- 🎙️ **Speaker identification by name** — resolve speaker labels to real names using the meeting context
- 📅 **Calendar integration** — export action items to Google Calendar or Outlook
- 📄 **PDF/Markdown export** — download meeting summaries as formatted documents
- 📧 **Email action items** — automatically send tasks to owners
- 🌐 **Multi-language support** — Whisper supports 99 languages
- ⚡ **Real-time transcription** — stream audio and show live transcript
- 🔍 **Meeting search** — full-text search across all meeting transcripts
- 📊 **Team analytics** — track action item completion rates over time

---

## Demo

🎬 **Demo Video:** [Link placeholder — add after recording]

---

## Screenshots

| Upload Screen | Processing | Results |
|---|---|---|
| *(See demo video)* | *(See demo video)* | *(See demo video)* |

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## Author

Built for the placement drive assignment — MeetMind demonstrates AI integration, clean architecture, and production-quality engineering.
