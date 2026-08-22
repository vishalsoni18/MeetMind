https://github.com/user-attachments/assets/3494f477-e43b-48ed-bb2a-6f33e4580af6



<div align="center">

# 🧠 MeetMind
### Enterprise-Grade AI Meeting Intelligence & Summarization Engine

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI_0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React_18_+_Vite-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Styling-Tailwind_AMOLED-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Whisper STT](https://img.shields.io/badge/Audio_STT-OpenAI_Whisper-orange?style=for-the-badge&logo=openai&logoColor=white)](https://openai.com/)
[![Dual Provider](https://img.shields.io/badge/AI_Engine-Groq_%7C_OpenAI-7C3AED?style=for-the-badge&logo=openai&logoColor=white)](https://groq.com/)
[![Tests](https://img.shields.io/badge/Tests-35%2F35_Passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](LICENSE)

<p align="center">
  <b>Transform multi-speaker meeting recordings into structured, actionable intelligence in seconds.</b><br/>
  High-fidelity transcription • Structured executive summaries • Timestamped speaker diarization • Decision logs • Action-item tracking
</p>

[Quick Start](#-quick-start) • [Architecture](#-architecture) • [Features](#-core-features) • [Prompt Engineering](#-prompt-engineering--ai-pipeline) • [API Reference](#-api-documentation) • [Testing](#-testing--quality-assurance)

---

</div>

## 📌 Executive Overview

**MeetMind** is a full-stack, AI-powered meeting intelligence system architected to automate post-meeting workflows. By combining state-of-the-art **Speech-to-Text (Whisper)** with **Structured Reasoning LLMs (GPT / Llama)**, MeetMind ingests meeting audio in various formats and delivers deterministic, structured meeting assets:

* 📝 **High-Precision Transcription:** Accurate STT with automatic formatting.
* 🎙️ **Speaker Diarization:** Multi-speaker turn-taking attribution with estimated timestamps (`[MM:SS] Speaker: ...`).
* 📊 **Concise Executive Summaries:** Core context without conversational fluff.
* 🎯 **Confirmed Decisions Log:** Distinctly separates finalized agreements from general deliberations.
* ✅ **Action Items Matrix:** Concrete tasks mapped to explicit **Owners**, **Deadlines**, and **Priority Levels** (`High`, `Medium`, `Low`).
* ❓ **Open Questions & Blockers:** Unresolved inquiries and deployment risks flagged for follow-up.
* 🗄️ **Persistent Storage & History:** Async SQLite database with instant retrieval, search preview, and deletion.

---

## 🏗️ Architecture & Processing Pipeline

MeetMind follows a clean, decoupled **Client-Server Architecture** optimized for reliability, async I/O throughput, and error resilience.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            REACT CLIENT (SPA)                               │
│              Dark AMOLED Theme • Vite • Tailwind • Lucide Icons             │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ HTTP multipart/form-data
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           FASTAPI ASYNC BACKEND                             │
│                                                                             │
│  ┌──────────────────────┐   ┌────────────────────────┐   ┌───────────────┐ │
│  │ 1. Audio Validation  │──►│ 2. Whisper STT Engine  │──►│ 3. Speaker    │ │
│  │ MIME, Ext & 50MB Cap │   │ (Groq / OpenAI STT)    │   │   Diarization │ │
│  └──────────────────────┘   └────────────────────────┘   └───────┬───────┘ │
│                                                                  │         │
│  ┌──────────────────────┐   ┌────────────────────────┐           │         │
│  │ 5. Pydantic Parser   │◄──│ 4. Structured LLM Gen  │◄──────────┘         │
│  │ Strict Schema & Norm │   │ Prompt-Engineered JSON │                     │
│  └──────────┬───────────┘   └────────────────────────┘                     │
│             │                                                              │
│             ▼                                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │ 6. Storage Layer: SQLite (SQLAlchemy 2.0 Async + Aiosqlite)          │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

### End-to-End Execution Flow:
1. **Client-Side Validation:** Ensures audio format (`.mp3`, `.wav`, `.m4a`, `.webm`, `.ogg`, `.flac`) and size limits (< 50MB).
2. **FastAPI Upload Endpoint:** Accepts file stream, checks file signatures, writes to isolated temporary buffer.
3. **Whisper Transcription Service:** Dispatches audio payload to Whisper STT (`whisper-large-v3-turbo` / `whisper-1`).
4. **Speaker Diarization Module:** Segments dialogue into turn-by-turn timestamped dialogue when enabled.
5. **Context Window Chunking (Long Meetings):** Splits large transcripts (>6,000 tokens) with 500-character overlaps, summarizes chunks independently, and de-duplicates merged entities.
6. **Structured LLM Generation:** Enforces strict JSON output schema at temperature `0.2` for factual accuracy.
7. **Pydantic Normalization & Persistence:** Validates missing fields with fallback defaults (`Unassigned`, `Not specified`), stores records in SQLite, and returns typed responses.

---

## ⚡ Core Features

| Feature | Description |
|---|---|
| **Dual AI Engine** | Seamlessly supports **Groq** (100% Free, ultra-fast) or **OpenAI** via `.env` configuration. |
| **Dark AMOLED UI** | Pure pitch-black (`#000000`) canvas with glassmorphism, glowing micro-borders, and high-contrast typography. |
| **Action Items Table** | Displays tasks with priority badges, owner avatars, and explicit deadlines. |
| **Speaker Diarization** | Labels speakers (`[00:12] Sarah: ...`) with color-coded badges and full transcript expansion. |
| **Audio File Support** | Supports MP3, WAV, M4A, WebM, OGG, and FLAC up to 50 MB. |
| **Long Audio Chunking** | Overlapping window algorithm safely processes long meetings without exceeding token budgets. |
| **Meeting Management** | Browse historical meetings, view summaries, inspect status, and delete records. |
| **Comprehensive Tests** | 35 unit and integration tests with 100% mocked external calls. |

---

## 🧠 Prompt Engineering & AI Pipeline

The system prompt is isolated in [`backend/prompts/meeting_summary.txt`](backend/prompts/meeting_summary.txt) to decouple prompt iteration from application code.

### Key Prompt Design Principles:

1. **Deterministic JSON Schema Enforcement:**
   * Uses OpenAI/Groq API `response_format={"type": "json_object"}`.
   * Mandates strict JSON with no markdown preamble or postscript.
2. **Explicit Fallback Constraints (Anti-Hallucination):**
   * If an action item owner is unstated: output `"Unassigned"`.
   * If a deadline is not specified: output `"Not specified"`.
   * Priority levels are strictly restricted to `"High"`, `"Medium"`, or `"Low"`.
3. **Decisions vs. Discussion Segregation:**
   * The prompt explicitly instructs the LLM to separate *agreed outcomes* from *ongoing debates*, preventing noise in decision logs.
4. **Low Temperature Sampling (`0.2`):**
   * High factual fidelity and reproducibility across repeated executions.
5. **Defensive Parsing Layer (`utils/json_parser.py`):**
   * Normalizes common LLM quirks (e.g. action items returned as plain strings, alternative key casing, null values).

---

## 🛠️ Tech Stack

```
Frontend:
├── React 18 (Component Architecture & Hooks)
├── Vite (Sub-second HMR & Production Bundler)
├── Tailwind CSS (Custom AMOLED Theme & Responsive Grid)
├── Lucide React (Pixel-perfect Feather Icons)
└── Axios / Fetch (Custom Typed API Client)

Backend:
├── Python 3.12+ / 3.14
├── FastAPI (Asynchronous Web Framework)
├── Uvicorn (ASGI Production Server)
├── SQLAlchemy 2.0 (Modern Async ORM)
├── aiosqlite (Async SQLite Driver)
├── Pydantic v2 (Validation & Settings Management)
└── OpenAI Python SDK (Whisper & Chat Completions)

Testing:
├── pytest & pytest-asyncio
└── httpx (Async HTTP Test Client)
```

---

## 🚀 Quick Start

### Prerequisites
* **Python 3.11+** (or Python 3.14)
* **Node.js 18+** & **npm**
* An API Key from **[Groq (Free)](https://console.groq.com/keys)** or **[OpenAI](https://platform.openai.com/api-keys)**

---

### 1. Clone & Setup Environment

```bash
git clone https://github.com/YOUR_USERNAME/meetmind.git
cd meetmind
```

Configure your environment variables:
```bash
cp .env.example backend/.env
```

Edit `backend/.env` with your preferred provider:

#### Option A: Groq (Recommended — 100% Free, No Credit Card)
```env
GROQ_API_KEY=gsk_your_groq_key_here
STT_MODEL=whisper-large-v3-turbo
LLM_MODEL=openai/gpt-oss-120b
ENABLE_DIARIZATION=true
```

#### Option B: OpenAI
```env
OPENAI_API_KEY=sk-your_openai_key_here
OPENAI_MODEL=gpt-4o-mini
STT_MODEL=whisper-1
ENABLE_DIARIZATION=true
```

---

### 2. Backend Setup & Launch

```bash
cd backend
python -m venv .venv

# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
python -m pip install -r requirements.txt

# Start FastAPI server
python -m uvicorn main:app --reload --port 8000
```
> Backend API: **http://localhost:8000**  
> Interactive Swagger Documentation: **http://localhost:8000/docs**

---

### 3. Frontend Setup & Launch

Open a second terminal window:

```bash
cd frontend
npm install
npm run dev
```
> Web Application: **http://localhost:5173**

---

## 🧪 Testing & Quality Assurance

MeetMind includes an automated test suite verifying all critical paths, input validations, and error handling without making real API calls.

```bash
cd backend
python -m pytest tests/ -v
```

### Test Coverage Overview (35 Passing Tests):
* **`tests/test_validation.py` (15 tests):** File size boundaries (50MB), empty files, valid/invalid audio extensions, MIME types, transcript length checks.
* **`tests/test_json_parser.py` (8 tests):** Valid JSON parsing, missing fields handling, string list normalizers, fallback defaults.
* **`tests/test_api.py` (12 tests):** POST `/api/meetings/` with mock Whisper/LLM, GET all meetings, GET by ID, DELETE endpoint, 404/422/502/500 error propagation.

---

## 📡 REST API Documentation

### `POST /api/meetings/`
Upload an audio file to initiate transcription and summarization.

**Request:** `multipart/form-data`
* `file`: Binary audio file (`.mp3`, `.wav`, `.m4a`, `.webm`, `.ogg`, `.flac` — max 50 MB)

**Response (`201 Created`):**
```json
{
  "id": 1,
  "filename": "sprint_planning.wav",
  "status": "completed",
  "transcript": "Alex: We need to deploy the payment gateway by Friday...",
  "diarized_transcript": "[00:00] Alex: We need to deploy the payment gateway by Friday.\n[00:12] Sarah: I will finish the Stripe webhook handler by Thursday.",
  "executive_summary": "The team agreed on the v2.4 release schedule, prioritizing Stripe integration over PayPal.",
  "key_topics": [
    "Payment Gateway Integration",
    "Database Migration",
    "SSL Certificate Renewal"
  ],
  "key_decisions": [
    "Defer PayPal integration to Sprint 5 and focus solely on Stripe",
    "Schedule 15-minute maintenance window on Sunday at 2:00 AM"
  ],
  "action_items": [
    {
      "task": "Complete Stripe webhook handler and signature verification",
      "owner": "Sarah",
      "deadline": "Thursday 4:00 PM",
      "priority": "High"
    },
    {
      "task": "Follow up with DevOps to renew wildcard SSL certificate",
      "owner": "Alex",
      "deadline": "Wednesday",
      "priority": "High"
    }
  ],
  "open_questions": [
    "Will the database upgrade require offline downtime?"
  ],
  "risks_or_blockers": [
    "SSL certificate on webhook endpoint expires next week"
  ],
  "created_at": "2026-08-20T01:34:31.258Z"
}
```

### Other Endpoints:
* `GET /api/meetings/` — Fetch list of processed meetings (paginated: `limit`, `offset`).
* `GET /api/meetings/{id}` — Retrieve full details and structured analysis for a specific meeting.
* `DELETE /api/meetings/{id}` — Permanently delete a meeting record.
* `GET /health` — Service health check.

---

## 🎙️ Included Sample Meeting Audio

Ready-to-use sample audio files are provided in `sample_data/`:

| File | Description | Speakers |
|---|---|---|
| `sample_data/two_speaker_meeting_1min.wav` | ~1.5 min discussion on Stripe integration & DB maintenance | **Alex & Sarah** |
| `sample_data/meeting_recording_1min.wav` | Multi-topic sprint review with deployment planning | **Alice, Bob, Priya, Marcus** |

---

## 🔒 Security & Best Practices

* **No Hardcoded Secrets:** All credentials are kept in `.env` (excluded from git via `.gitignore`).
* **CORS Protection:** Configured in `backend/main.py` to allow only authorized frontend origins.
* **Input Sanitization:** File size limits, extension whitelisting, and memory-safe streaming to temporary disk files.
* **Safe Temp Cleanup:** Audio buffers are deleted immediately after processing.

---

## ⚖️ License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for details.
