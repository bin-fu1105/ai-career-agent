import json
import logging
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agent import run_career_agent

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("career_agent")

REQUIRED_ENV_VARS = (
    "DEEPSEEK_API_KEY",
    "ADZUNA_APP_ID",
    "ADZUNA_APP_KEY",
)


def missing_config():
    return [
        name
        for name in REQUIRED_ENV_VARS
        if not (os.getenv(name) or "").strip()
    ]


def config_status():
    missing = missing_config()
    return {
        "status": "unhealthy" if missing else "ok",
        "missing": missing,
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    status = config_status()
    print("STARTUP CONFIG:", status["status"], status["missing"], flush=True)
    yield


app = FastAPI(lifespan=lifespan)

_cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
] or ["http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CareerRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    payload = config_status()
    if payload["missing"]:
        return JSONResponse(status_code=503, content=payload)
    return payload


@app.post("/career/search")
def search_career(request: CareerRequest, response: Response):
    request_id = str(uuid.uuid4())
    response.headers["X-Request-ID"] = request_id

    if not request.question or not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a career question before searching.",
            headers={"X-Request-ID": request_id},
        )

    try:
        result = run_career_agent(request.question, request_id=request_id)
        answer = result["answer"]
        jobs = result["jobs"]
        tool_calls = result.get("tool_calls", [])
    except Exception as exc:
        logger.error(
            json.dumps(
                {
                    "event": "error",
                    "request_id": request_id,
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                }
            )
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": (
                    "The Career Agent could not complete this request. "
                    "Please try again."
                ),
                "request_id": request_id,
            },
            headers={"X-Request-ID": request_id},
        )

    return {
        "question": request.question,
        "answer": answer,
        "jobs": jobs,
        "tool_calls": tool_calls,
        "request_id": request_id,
    }


DIST_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"
ASSETS_DIR = DIST_DIR / "assets"
INDEX_FILE = DIST_DIR / "index.html"

if INDEX_FILE.is_file():

    @app.get("/")
    def frontend_index():
        return FileResponse(INDEX_FILE)

if ASSETS_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
