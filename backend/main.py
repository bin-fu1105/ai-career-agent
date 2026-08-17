import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = (
    "You are an AI Career Agent. Help users with career search, job hunting, "
    "resume and interview preparation, skill gaps, and career planning. "
    "Give practical, specific, and actionable advice. If the user shares a "
    "background or goal, tailor recommendations to that context. "
    "Reply in the same language the user used."
)

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CareerRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "AI Career Agent API is running"
    }


@app.post("/career/search")
def search_career(request: CareerRequest):
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": request.question,
            }
        ],
    )

    answer = "".join(
        block.text for block in message.content if block.type == "text"
    )

    return {
        "question": request.question,
        "answer": answer,
    }
