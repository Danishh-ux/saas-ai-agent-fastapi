# Nova AI – LLM Customer Support Agent

A full-stack AI support assistant: a **Flutter** app talks to a **FastAPI** backend, where a **Google Gemini** agent answers questions using **retrieval-augmented generation (RAG)** over a support knowledge base and remembers each conversation in **MongoDB**.

<p>
  <img src="docs/screenshots/flutter_welcome.jpg" width="260" alt="Welcome screen with suggested questions">
  &nbsp;
  <img src="docs/screenshots/flutter_chat.jpg" width="260" alt="Chat with answers from the knowledge base">
</p>

## Features

- **Agent with tool calling:** Gemini 2.5 Flash decides when to call a `search_knowledge_base` tool; the backend runs the tool and feeds the results back (up to 3 rounds per message).
- **RAG:** 500 support Q&A pairs are embedded with Sentence-Transformers (`all-MiniLM-L6-v2`) and stored in ChromaDB. The top 3 matches ground each answer, and the prompt tells the model not to invent anything.
- **Conversation memory:** every message, tool call and tool result is stored per session in MongoDB (async Motor), so follow-up questions work.
- **Flutter app:** Material 3 chat UI with light/dark themes, suggested questions, typing indicator, error states, a "new conversation" button, and history restored on restart.
- **Tests:** pytest for the API and agent loop (Gemini mocked); Flutter unit and widget tests for the API client, state and UI.

## Architecture

```
Flutter app ──HTTP──▶ FastAPI (/chat, /history)
                          │
                          ▼
                   Agent loop (Gemini 2.5 Flash)
                     │                  │
        search_knowledge_base      chat history
                     ▼                  ▼
          ChromaDB + MiniLM         MongoDB
```

## Tech stack

| Layer | Tools |
|-------|-------|
| Mobile/web client | Flutter, Dart, `http`, `shared_preferences` |
| API | Python, FastAPI, Pydantic, Uvicorn |
| AI | Google Gemini API (`google-genai`), function calling |
| Retrieval | ChromaDB, Sentence-Transformers |
| Storage | MongoDB (Motor, async) |
| Testing | pytest, flutter_test |

## Run it locally

**Requirements:** Python 3.11+, MongoDB running locally, Flutter 3.x, a [Gemini API key](https://aistudio.google.com/apikey).

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env           # then add your GEMINI_API_KEY
python -m app.utils.ingest_data    # builds the vector database (first run only)
uvicorn app.main:app --reload
```

The API docs are at http://localhost:8000/docs.

### 2. Flutter app

```bash
cd mobile
flutter pub get
flutter run -d chrome --dart-define=API_BASE_URL=http://localhost:8000
```

On the Android emulator, use `API_BASE_URL=http://10.0.2.2:8000`.

### 3. Tests

```bash
cd backend && pytest
cd mobile && flutter test
```

## API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/chat` | `{ "session_id": "...", "message": "..." }` → `{ "session_id": "...", "response": "..." }` |
| `GET` | `/history/{session_id}` | The session's user and assistant messages |
| `GET` | `/` | Health check |

## Project structure

```
backend/
├── app/
│   ├── main.py               # FastAPI routes
│   ├── config.py             # Settings from .env
│   ├── agents/core_agent.py  # Agent loop, tool calls, memory
│   ├── agents/prompts.py     # System prompt
│   ├── tools/rag_search.py   # Vector search tool
│   └── utils/ingest_data.py  # Builds the ChromaDB index
├── data/support_data.csv     # Knowledge base (question, answer, category)
└── tests/
mobile/                       # Flutter app (see mobile/README.md)
```
