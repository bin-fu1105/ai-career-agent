# AI Career Agent

An AI career assistant with **tool calling**. It searches live jobs through Adzuna (`search_jobs`), compares a user’s background to a target role (`analyze_skill_gap`), and answers resume, interview, and career-planning questions without inventing openings.

**React → FastAPI → DeepSeek Agent (OpenAI-compatible SDK) → Tools** (`search_jobs`, `analyze_skill_gap`).

## Features

- **Tool-calling agent** — DeepSeek (`deepseek-chat`) decides which tool to call (`tool_choice: auto`) and can use both tools in one turn
- **`search_jobs` tool** — live Adzuna listings (company, title, location, URL, salary when present)
- **`analyze_skill_gap` tool** — deterministic have / missing / priority comparison against a target role (no extra LLM call inside the tool)
- **Structured API response** — `answer`, `jobs[]`, `tool_calls[]`, and `request_id` on every search
- **AgentTrace UI** — frontend shows which tools ran and with what arguments
- **ExamplePrompts UI** — one-click examples for jobs, skill gap, and interview advice
- **JobCard UI** — live Adzuna cards when `jobs` is non-empty; empty search results show a “no listings” state
- **Career Q&A** — interview prep and resume advice without forcing a job search
- **Health check** — `GET /health` reports missing `DEEPSEEK_API_KEY` / Adzuna keys
- **Tests** — 25 mocked tests for agent routing, API contract, health, Adzuna parsing, and skill-gap (no live DeepSeek or Adzuna)
- **Docker deployment** — single service: FastAPI hosts the React `dist` build

## Architecture

```
┌─────────────┐     POST /career/search      ┌─────────────┐
│  React UI   │ ───────────────────────────► │   FastAPI   │
│  AgentTrace │     GET  /health             │   main.py   │
│  JobCard    │                              └──────┬──────┘
└─────────────┘                                     │
                                                    ▼
                                             ┌─────────────┐
                                             │ DeepSeek    │
                                             │ Agent       │
                                             │ (tool use)  │
                                             └──────┬──────┘
                                                    │
                              ┌─────────────────────┴─────────────────────┐
                              ▼                                           ▼
                     ┌─────────────────┐                       ┌─────────────────────┐
                     │ search_jobs     │                       │ analyze_skill_gap   │
                     │ (Adzuna API)    │                       │ (keyword catalog)   │
                     └─────────────────┘                       └─────────────────────┘
```

| Layer | Path | Role |
| --- | --- | --- |
| API | `backend/main.py` | `POST /career/search`, `GET /health`, validation, CORS, optional `dist` hosting |
| Agent | `backend/agent.py` | DeepSeek via OpenAI-compatible SDK, system prompt, tool dispatch |
| Tool | `backend/tools/job_search.py` | Adzuna job search |
| Tool | `backend/tools/skill_gap.py` | Skill gap analyzer |
| UI | `frontend/src/App.jsx` | Question input, loading/error, Markdown answer |
| UI | `frontend/src/AgentTrace.jsx` | Tools used for the last request |
| UI | `frontend/src/ExamplePrompts.jsx` | Example questions |
| UI | `frontend/src/JobCard.jsx` | Job cards from `jobs[]` |

## Engineering decisions

- **LLM routes, tools execute.** The model chooses tools. Job listings come from Adzuna. Skill-gap output comes from a keyword catalog. The model is not the source of job facts.
- **Do not invent openings.** The system prompt requires `search_jobs` before answering job-search questions. `jobs[]` is taken from the tool result, not parsed out of model prose.
- **Deterministic skill gap.** `analyze_skill_gap` does not call the LLM. That keeps the comparison cheap, testable, and stable.
- **OpenAI-compatible client, DeepSeek backend.** `openai` SDK with `base_url=https://api.deepseek.com` and `model=deepseek-chat`. Provider swap stays in the client init, not in the agent loop.
- **One tool round.** First completion may call tools. Tool results go back for a second completion that produces `answer`. The second call does not call tools again. This is a deliberate, easy-to-test loop — not LangGraph or a multi-agent stack.
- **Structured observability.** Each `/career/search` gets a `request_id` (body + `X-Request-ID`). Logs emit `agent_start`, `tool_call`, `error`, and `completion`. The DeepSeek client uses a 30s timeout.
- **Fail visibly, not silently.** `/health` returns `503` and names missing env vars. Startup logs the same check. The process still starts so the health endpoint can report the problem.
- **Single-service Docker.** Node builds the React app; Python serves `frontend/dist` and the API on one port. Secrets are passed at run time, not baked into the image.

## Tech stack

- **LLM:** DeepSeek (`deepseek-chat`) through the official OpenAI Python SDK
- **Backend:** Python, FastAPI, Uvicorn
- **Job data:** Adzuna Jobs API (UK / `gb` endpoint)
- **Frontend:** React, Vite, axios, react-markdown
- **Packaging:** Docker multi-stage build (Node build + Python runtime)

## Environment variables

Copy the example file and add your keys (never commit `.env`):

```bash
cp .env.example .env
```

| Variable | Required | Where to get it |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | Yes | [DeepSeek Platform](https://platform.deepseek.com/) |
| `ADZUNA_APP_ID` | Yes | [Adzuna Developer](https://developer.adzuna.com/) |
| `ADZUNA_APP_KEY` | Yes | [Adzuna Developer](https://developer.adzuna.com/) |
| `CORS_ORIGINS` | No | Comma-separated origins. Defaults to `http://localhost:5173` |

The three required keys are checked at startup and by `GET /health`. Do not bake them into the image; pass them via `.env` locally or `-e` / platform secrets in Docker.

## Local setup

### 1. Clone

```bash
git clone <your-repo-url>
cd "AI Career Agent"
```

### 2. Backend

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
cd backend
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Start uvicorn from the `backend` directory so `agent` and `tools` imports resolve.

Confirm config before a demo:

```bash
curl http://127.0.0.1:8000/health
```

### 3. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). With `VITE_API_URL` unset, the UI calls `http://127.0.0.1:8000/career/search`.

## API

### `GET /health`

Checks that `DEEPSEEK_API_KEY`, `ADZUNA_APP_ID`, and `ADZUNA_APP_KEY` are set and non-blank.

Ready (`200`):

```json
{
  "status": "ok",
  "missing": []
}
```

Missing config (`503`):

```json
{
  "status": "unhealthy",
  "missing": ["DEEPSEEK_API_KEY"]
}
```

The response lists variable names only. It never returns key values.

### `POST /career/search`

Request:

```json
{
  "question": "I want to find an AI Engineer job in London"
}
```

Success (`200`):

```json
{
  "question": "I want to find an AI Engineer job in London",
  "answer": "...",
  "jobs": [
    {
      "company": "Acme",
      "job": "AI Engineer",
      "location": "London",
      "url": "https://example.com/job",
      "salary_min": 40000,
      "salary_max": 60000
    }
  ],
  "tool_calls": [
    {
      "name": "search_jobs",
      "input": {
        "keyword": "AI Engineer",
        "location": "London"
      }
    }
  ],
  "request_id": "6b1c2d3e-4f5a-6789-abcd-ef0123456789"
}
```

`salary_min` / `salary_max` appear only when Adzuna provides them. If the agent does not call `search_jobs` (interview advice or skill-gap only), `jobs` is `[]` and `tool_calls` lists only the tools that ran. If no tool ran, `tool_calls` is `[]`.

The same `request_id` is also sent as `X-Request-ID`.

| Status | When |
| --- | --- |
| `400` | Empty or whitespace-only `question` |
| `500` | Agent or upstream failure (friendly message, `request_id`, no stack trace) |
| `503` | `/health` only: required env vars missing |

## Example questions

The UI ExamplePrompts chips use the first, third, and fourth questions.

**Triggers `search_jobs`:**

- `I want to find an AI Engineer job in London`
- `Show me machine learning roles in Manchester`

**Triggers `analyze_skill_gap`:**

- `I know Python, PyTorch and FastAPI. What skills am I missing for an AI Engineer role?`

**Does not call tools:**

- `How should I prepare for an AI Engineer interview?`

## Tests

From the project root (install `pytest` in the venv if it is not already present):

```bash
python -m pytest backend/tests -v
```

**25 tests passed** in the current suite:

- Agent tool routing: `search_jobs` only, `analyze_skill_gap` only, both tools, no tool
- LLM timeout and `request_id` logs
- API contract: `question` / `answer` / `jobs` / `tool_calls` / `request_id`
- `/health` ready and missing-key cases
- Adzuna parse, empty results, and timeout
- Skill-gap structure and empty-background behavior

External DeepSeek and Adzuna calls are mocked.

Frontend: `npm run lint` and `npm run build` in `frontend/`. There are no frontend unit tests.

## Docker

Single service: the image builds the React app, then FastAPI serves `frontend/dist` and `/career/search` on one port. `VITE_API_URL` is built as an empty string so the UI requests same-origin `/career/search`.

```bash
docker build -t ai-career-agent .

docker run --rm -p 8000:8000 \
  -e DEEPSEEK_API_KEY=your_deepseek_api_key \
  -e ADZUNA_APP_ID=your_adzuna_app_id \
  -e ADZUNA_APP_KEY=your_adzuna_app_key \
  ai-career-agent
```

Open [http://localhost:8000](http://localhost:8000). Check [http://localhost:8000/health](http://localhost:8000/health) first. The container listens on `0.0.0.0` and uses `PORT` (default `8000`). Do not copy `.env` into the image.

## Project structure

```
AI Career Agent/
├── backend/
│   ├── main.py                 # FastAPI routes, /health, optional dist hosting
│   ├── agent.py                # DeepSeek agent + tool calling
│   ├── tools/
│   │   ├── job_search.py       # search_jobs (Adzuna)
│   │   └── skill_gap.py        # analyze_skill_gap
│   └── tests/
│       ├── test_agent.py
│       ├── test_api.py
│       ├── test_health.py
│       ├── test_job_search.py
│       └── test_skill_gap.py
├── frontend/
│   └── src/
│       ├── App.jsx
│       ├── AgentTrace.jsx
│       ├── ExamplePrompts.jsx
│       └── JobCard.jsx
├── Dockerfile
├── .dockerignore
├── .env.example
├── requirements.txt
└── README.md
```

## Notes

- Job search uses Adzuna’s **UK** (`gb`) endpoint. Locations like `London` or `Manchester` match that catalog.
- `.env` is gitignored. Use `.env.example` as the local template.
- Local two-process mode: Vite on `:5173`, API on `:8000`. Docker mode: UI and API on `:8000`.
- The agent loop is one tool round. Follow-up questions are new HTTP requests; there is no chat session or streaming.
