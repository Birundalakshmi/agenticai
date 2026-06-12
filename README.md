# Autonomous Software Development Team

An Agentic AI system that functions as an autonomous software development team. Submit a natural language requirement (e.g., *"Build a restaurant website"*) and the system automatically generates a complete, working website project with source code, live preview, test reports, documentation, and a downloadable ZIP package.

## Architecture

```
User Request
     ↓
Requirement Agent  →  Structured JSON specification
     ↓
UI Designer Agent  →  Theme, layout, components
     ↓
Developer Agent    →  Complete source code (React + Vite + Tailwind)
     ↓
Tester Agent       →  Syntax & build validation
     ↓
Fix Agent          →  Error repair (loop up to N retries)
     ↓
Documentation Agent → README, installation, architecture docs
     ↓
Preview + ZIP Export
```

## Tech Stack

| Layer | Technology |
|-------|------------|
| Orchestration UI | React, Tailwind CSS, Vite |
| API Server | Python, FastAPI |
| Agent Framework | LangGraph |
| LLM | Groq (recommended) or Google Gemini |
| Database | SQLite |
| Packaging | Python ZipFile |

## Supported Generated Technologies

- **Frontend:** HTML, CSS, JavaScript, React (Vite + Tailwind)
- **Database:** SQLite (optional backend)

## Prerequisites

- Python 3.11+
- Node.js 18+ (for UI and generated project previews)
- [Groq API key](https://console.groq.com/keys) (recommended) or [Google Gemini API key](https://aistudio.google.com/apikey)

## Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and set your Groq API key (recommended):

```
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_your_key_here
LLM_MODE=balanced
```

Use `LLM_MODE=off` for template-only generation with zero API calls.

Start the API server:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000** in your browser.

### 3. Generate a Website

1. Enter a description like *"Build a restaurant website"*
2. Click **Generate Website**
3. Watch the agent pipeline progress in real time
4. Review requirements, design, code, tests, and documentation
5. Open **Live Preview** or **Download ZIP**

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/generate` | Start project generation |
| GET | `/api/projects` | List all projects |
| GET | `/api/projects/{id}` | Get project status & outputs |
| GET | `/api/projects/{id}/files` | Get generated source files |
| GET | `/api/projects/{id}/download` | Download project ZIP |
| WS | `/api/ws/{id}` | Real-time agent status updates |
| GET | `/health` | Health check |

## Code Verification Loop

The Tester and Fix agents run in a loop:

1. Generate code
2. Validate file structure and syntax
3. Run `npm install` + `npm run build` (if Node.js available)
4. If errors found → Fix Agent repairs code → retest
5. Repeat until success or `MAX_FIX_RETRIES` (default: 3)

## Project Structure

```
agent-final-pro/
├── backend/
│   ├── app/
│   │   ├── agents/          # 6 specialized AI agents
│   │   ├── api/             # FastAPI routes
│   │   ├── graph/           # LangGraph workflow
│   │   ├── models/          # SQLAlchemy models
│   │   ├── services/        # Preview, ZIP, validation
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── llm.py           # Gemini integration
│   │   └── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/                # Orchestration dashboard
├── generated_projects/      # Output projects (auto-created)
└── README.md
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | — | Required. Google Gemini API key |
| `GEMINI_MODEL` | `gemini-2.0-flash` | LLM model name |
| `MAX_FIX_RETRIES` | `3` | Max fix loop iterations |
| `GENERATED_PROJECTS_DIR` | `../generated_projects` | Output directory |
| `PORT` | `8000` | API server port |

## License

MIT
