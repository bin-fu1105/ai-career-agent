from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import run_career_agent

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


@app.post("/career/search")
def search_career(request: CareerRequest):
    print("ROUTE /career/search:", request.question, flush=True)
    answer = run_career_agent(request.question)
    return {
        "question": request.question,
        "answer": answer
    }
