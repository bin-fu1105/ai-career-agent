import sys
from pathlib import Path
from unittest.mock import patch

import httpx
from openai import APITimeoutError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

CONTRACT_KEYS = {"question", "answer", "jobs", "tool_calls", "request_id"}


@patch("main.run_career_agent")
def test_career_search_returns_question_answer_jobs(mock_agent):
    mock_agent.return_value = {
        "answer": "Here are matching AI Engineer roles in London.",
        "jobs": [
            {
                "company": "Acme",
                "job": "AI Engineer",
                "location": "London",
                "url": "https://example.com/job",
            }
        ],
    }

    response = client.post(
        "/career/search",
        json={"question": "I want to find an AI Engineer job in London"},
    )

    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == CONTRACT_KEYS
    assert body["question"] == "I want to find an AI Engineer job in London"
    assert body["answer"] == "Here are matching AI Engineer roles in London."
    assert body["jobs"][0]["company"] == "Acme"
    assert body["request_id"]
    mock_agent.assert_called_once_with(
        "I want to find an AI Engineer job in London",
        request_id=body["request_id"],
    )


@patch("main.run_career_agent")
def test_career_search_skill_gap_returns_empty_jobs(mock_agent):
    mock_agent.return_value = {
        "answer": "You already have Python and PyTorch.",
        "jobs": [],
    }

    response = client.post(
        "/career/search",
        json={
            "question": "I know Python and PyTorch. What skills am I missing for an AI Engineer role?"
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == CONTRACT_KEYS
    assert body["jobs"] == []
    assert body["answer"]
    assert body["request_id"]


def test_career_search_includes_request_id():
    with patch("main.run_career_agent") as mock_agent:
        mock_agent.return_value = {
            "answer": "Use STAR stories.",
            "jobs": [],
        }

        first = client.post(
            "/career/search",
            json={"question": "How should I prepare for an AI Engineer interview?"},
        )
        second = client.post(
            "/career/search",
            json={"question": "How should I prepare for an AI Engineer interview?"},
        )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["request_id"]
    assert second.json()["request_id"]
    assert first.json()["request_id"] != second.json()["request_id"]
    assert first.headers["X-Request-ID"] == first.json()["request_id"]


@patch("main.run_career_agent")
def test_career_search_timeout_returns_500_with_request_id(mock_agent):
    mock_agent.side_effect = APITimeoutError(
        httpx.Request("POST", "https://api.deepseek.com/chat/completions")
    )

    response = client.post(
        "/career/search",
        json={"question": "I want to find an AI Engineer job in London"},
    )

    assert response.status_code == 500
    body = response.json()
    assert body["request_id"]
    assert response.headers["X-Request-ID"] == body["request_id"]
    assert "could not complete" in body["detail"]


@patch("main.run_career_agent")
def test_career_search_returns_search_jobs_tool_call(mock_agent):
    mock_agent.return_value = {
        "answer": "Here are matching AI Engineer roles in London.",
        "jobs": [
            {
                "company": "Acme",
                "job": "AI Engineer",
                "location": "London",
                "url": "https://example.com/job",
            }
        ],
        "tool_calls": [
            {
                "name": "search_jobs",
                "input": {"keyword": "AI Engineer", "location": "London"},
            }
        ],
    }

    response = client.post(
        "/career/search",
        json={"question": "I want to find an AI Engineer job in London"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["tool_calls"] == [
        {
            "name": "search_jobs",
            "input": {"keyword": "AI Engineer", "location": "London"},
        }
    ]
    assert body["jobs"][0]["company"] == "Acme"


@patch("main.run_career_agent")
def test_career_search_returns_analyze_skill_gap_tool_call(mock_agent):
    mock_agent.return_value = {
        "answer": "You already have Python and PyTorch.",
        "jobs": [],
        "tool_calls": [
            {
                "name": "analyze_skill_gap",
                "input": {
                    "background": "Python and PyTorch",
                    "target_role": "AI Engineer",
                },
            }
        ],
    }

    response = client.post(
        "/career/search",
        json={
            "question": "I know Python and PyTorch. What skills am I missing for an AI Engineer role?"
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["tool_calls"] == [
        {
            "name": "analyze_skill_gap",
            "input": {
                "background": "Python and PyTorch",
                "target_role": "AI Engineer",
            },
        }
    ]
    assert body["jobs"] == []


@patch("main.run_career_agent")
def test_career_search_returns_empty_tool_calls_when_no_tool(mock_agent):
    mock_agent.return_value = {
        "answer": "Use STAR stories and prepare two system-design examples.",
        "jobs": [],
        "tool_calls": [],
    }

    response = client.post(
        "/career/search",
        json={"question": "How should I prepare for an AI Engineer interview?"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["tool_calls"] == []
    assert body["jobs"] == []


def test_career_search_rejects_empty_question():
    response = client.post("/career/search", json={"question": "   "})

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Please enter a career question before searching."
    )
