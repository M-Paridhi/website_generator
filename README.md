# AutoMETHic-Web 🤖→🌐

> **Natural language → live website in under 60 seconds**
> A 5-agent LangGraph pipeline that designs, codes, debugs, and deploys full web apps from a single prompt.

---

## Architecture

```
User Prompt
    │
    ▼
┌─────────────────┐
│   Orchestrator  │  Plans design spec + dev spec
└────────┬────────┘
         │  (parallel)
    ┌────┴─────┐
    ▼           ▼
┌────────┐  ┌───────────┐
│Designer│  │ Developer │
│UI Plan │  │  Code Gen │
└────┬───┘  └─────┬─────┘
     │             │
     └──────┬──────┘
            ▼
      ┌──────────┐
      │ Debugger │  Fixes all code errors
      └─────┬────┘
            ▼
      ┌──────────┐
      │ Deployer │  GitHub push → CI/CD → Live URL
      └──────────┘
```

## Setup

### 1. Clone and install

```bash
git clone https://github.com/yourname/automethic-web
cd automethic-web
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

You need:
- **OpenAI API key** — for all LLM calls (GPT-4o)
- **GitHub Personal Access Token** — with `repo` scope (to create repos + push files)
- **GitHub username** — your GitHub handle
- **Vercel token** — for CI/CD deployment (optional, but needed for live URLs)

### 3. Run the pipeline directly (CLI)

```bash
python pipeline.py "Build a SaaS landing page for a productivity app called FocusFlow"
```

### 4. Run the API server

```bash
cd api
uvicorn server:app --reload --port 8000
```

API docs at: http://localhost:8000/docs

### 5. Open the frontend

Open `frontend/index.html` in a browser (update `API_BASE` in the script to point to your server).

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/generate` | Start a generation job |
| `GET`  | `/status/{job_id}` | Poll job status |
| `GET`  | `/result/{job_id}` | Get final result |
| `GET`  | `/health` | Health check |

### Example

```bash
# Start a job
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Build a restaurant website with a menu and contact form"}'

# Returns: {"job_id": "abc123", "status": "pending", ...}

# Poll status
curl http://localhost:8000/status/abc123

# Get result
curl http://localhost:8000/result/abc123
```

---

## Project Structure

```
automethic-web/
├── agents/
│   ├── __init__.py
│   ├── orchestrator.py   # Plans design + dev specs
│   ├── designer.py       # UI layout, component system
│   ├── developer.py      # Generates HTML/CSS/JS
│   ├── debugger.py       # Reviews + fixes code
│   └── deployer.py       # GitHub push + CI/CD
├── api/
│   └── server.py         # FastAPI REST API
├── frontend/
│   └── index.html        # Web UI
├── .github/
│   └── workflows/
│       └── deploy.yml    # GitHub Actions CI/CD
├── pipeline.py           # LangGraph orchestration
├── state.py              # Shared AppState TypedDict
├── requirements.txt
├── .env.example
└── README.md
```

---

## Vercel Setup for CI/CD

1. Install Vercel CLI: `npm i -g vercel`
2. Run `vercel` in a test project to get your Org ID + Project ID
3. Add these secrets to your GitHub repo:
   - `VERCEL_TOKEN`
   - `VERCEL_ORG_ID`
   - `VERCEL_PROJECT_ID`

When the Deployer agent pushes code to GitHub, the Actions workflow fires automatically and your site is live within ~30–45 seconds.

---

## Extending the System

- **Add a React agent**: Branch in the Orchestrator based on `tech_stack`
- **Add a Database agent**: Inject after Developer for backend projects
- **Add retry logic**: Wrap agents in a retry decorator if LLM output fails JSON parse
- **Streaming**: Use LangGraph's `stream()` instead of `invoke()` to get real-time agent updates
- **Memory**: Pass previous generations into Orchestrator context for iteration

---

## Tech Stack

- **LangGraph** — agent state machine + parallelism
- **LangChain + OpenAI** — LLM calls (GPT-4o)
- **FastAPI** — REST API server
- **PyGithub** — GitHub repo creation + file push
- **GitHub Actions** — CI/CD trigger on push
- **Vercel** — static site hosting + deployment