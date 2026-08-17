from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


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
    return {
        "question": request.question,
        "message": "Career Agent received your request"
    }