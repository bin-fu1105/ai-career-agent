import json
import logging
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest
from openai import APITimeoutError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from agent import LLM_TIMEOUT_SECONDS, client, run_career_agent

SAMPLE_JOB = {
    "company": "Acme",
    "job": "AI Engineer",
    "location": "London",
    "url": "https://example.com/job",
}

SAMPLE_SKILL_GAP = {
    "target_role": "AI Engineer",
    "have": ["Python", "PyTorch"],
    "missing": ["RAG"],
    "priority": ["RAG"],
}


def _tool_call(name, arguments, call_id):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=name,
            arguments=json.dumps(arguments),
        ),
    )


def _llm_response(content=None, tool_calls=None, finish_reason="stop"):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason=finish_reason,
                message=SimpleNamespace(
                    content=content,
                    tool_calls=tool_calls,
                ),
            )
        ]
    )


@patch("agent.analyze_skill_gap")
@patch("agent.search_jobs")
@patch("agent.client.chat.completions.create")
def test_run_career_agent_search_jobs_only(mock_create, mock_search, mock_gap):
    mock_create.side_effect = [
        _llm_response(
            tool_calls=[
                _tool_call(
                    "search_jobs",
                    {"keyword": "AI Engineer", "location": "London"},
                    "call_jobs",
                )
            ],
            finish_reason="tool_calls",
        ),
        _llm_response(content="Here are matching AI Engineer roles in London."),
    ]
    mock_search.return_value = [SAMPLE_JOB]

    result = run_career_agent("I want to find an AI Engineer job in London")

    assert result["answer"] == "Here are matching AI Engineer roles in London."
    assert result["jobs"] == [SAMPLE_JOB]
    assert result["tool_calls"] == [
        {
            "name": "search_jobs",
            "input": {"keyword": "AI Engineer", "location": "London"},
        }
    ]
    mock_search.assert_called_once_with(
        keyword="AI Engineer",
        location="London",
        country=None,
        salary_min=None,
    )
    mock_gap.assert_not_called()
    assert mock_create.call_count == 2


@patch("agent.analyze_skill_gap")
@patch("agent.search_jobs")
@patch("agent.client.chat.completions.create")
def test_run_career_agent_analyze_skill_gap_only(mock_create, mock_search, mock_gap):
    mock_create.side_effect = [
        _llm_response(
            tool_calls=[
                _tool_call(
                    "analyze_skill_gap",
                    {
                        "background": "Python and PyTorch",
                        "target_role": "AI Engineer",
                    },
                    "call_gap",
                )
            ],
            finish_reason="tool_calls",
        ),
        _llm_response(content="You already have Python and PyTorch. Learn RAG next."),
    ]
    mock_gap.return_value = SAMPLE_SKILL_GAP

    result = run_career_agent(
        "I know Python and PyTorch. What skills am I missing for an AI Engineer role?"
    )

    assert result["answer"] == (
        "You already have Python and PyTorch. Learn RAG next."
    )
    assert result["jobs"] == []
    assert result["tool_calls"] == [
        {
            "name": "analyze_skill_gap",
            "input": {
                "background": "Python and PyTorch",
                "target_role": "AI Engineer",
            },
        }
    ]
    mock_gap.assert_called_once_with(
        background="Python and PyTorch",
        target_role="AI Engineer",
    )
    mock_search.assert_not_called()
    assert mock_create.call_count == 2


@patch("agent.analyze_skill_gap")
@patch("agent.search_jobs")
@patch("agent.client.chat.completions.create")
def test_run_career_agent_both_tools(mock_create, mock_search, mock_gap):
    mock_create.side_effect = [
        _llm_response(
            tool_calls=[
                _tool_call(
                    "search_jobs",
                    {"keyword": "AI Engineer", "location": "London"},
                    "call_jobs",
                ),
                _tool_call(
                    "analyze_skill_gap",
                    {
                        "background": "Python and PyTorch",
                        "target_role": "AI Engineer",
                    },
                    "call_gap",
                ),
            ],
            finish_reason="tool_calls",
        ),
        _llm_response(
            content="Here are London roles, plus the skills you should learn next."
        ),
    ]
    mock_search.return_value = [SAMPLE_JOB]
    mock_gap.return_value = SAMPLE_SKILL_GAP

    result = run_career_agent(
        "Find AI Engineer jobs in London and tell me what skills I am missing. "
        "I know Python and PyTorch."
    )

    assert result["answer"] == (
        "Here are London roles, plus the skills you should learn next."
    )
    assert result["jobs"] == [SAMPLE_JOB]
    assert result["tool_calls"] == [
        {
            "name": "search_jobs",
            "input": {"keyword": "AI Engineer", "location": "London"},
        },
        {
            "name": "analyze_skill_gap",
            "input": {
                "background": "Python and PyTorch",
                "target_role": "AI Engineer",
            },
        },
    ]
    mock_search.assert_called_once_with(
        keyword="AI Engineer",
        location="London",
        country=None,
        salary_min=None,
    )
    mock_gap.assert_called_once_with(
        background="Python and PyTorch",
        target_role="AI Engineer",
    )
    assert mock_create.call_count == 2


@patch("agent.analyze_skill_gap")
@patch("agent.search_jobs")
@patch("agent.client.chat.completions.create")
def test_run_career_agent_no_tool(mock_create, mock_search, mock_gap):
    mock_create.return_value = _llm_response(
        content="Use STAR stories and prepare two system-design examples."
    )

    result = run_career_agent("How should I prepare for an AI Engineer interview?")

    assert result["answer"] == (
        "Use STAR stories and prepare two system-design examples."
    )
    assert result["jobs"] == []
    assert result["tool_calls"] == []
    mock_search.assert_not_called()
    mock_gap.assert_not_called()
    assert mock_create.call_count == 1


def test_llm_client_uses_timeout():
    assert LLM_TIMEOUT_SECONDS == 30
    timeout = client.timeout
    timeout_seconds = getattr(timeout, "read", timeout)
    assert timeout_seconds == LLM_TIMEOUT_SECONDS


@patch("agent.analyze_skill_gap")
@patch("agent.search_jobs")
@patch("agent.client.chat.completions.create")
def test_run_career_agent_logs_request_id(mock_create, mock_search, mock_gap, caplog):
    mock_create.return_value = _llm_response(content="Prepare with STAR stories.")
    caplog.set_level(logging.INFO, logger="career_agent")

    result = run_career_agent(
        "How should I prepare for an AI Engineer interview?",
        request_id="req-log-1",
    )

    assert result["answer"]
    events = []
    for record in caplog.records:
        try:
            events.append(json.loads(record.getMessage()))
        except json.JSONDecodeError:
            continue
    event_names = [event["event"] for event in events]
    assert "agent_start" in event_names
    assert "completion" in event_names
    assert all(event["request_id"] == "req-log-1" for event in events)


@patch("agent.client.chat.completions.create")
def test_run_career_agent_llm_timeout_logs_error(mock_create, caplog):
    mock_create.side_effect = APITimeoutError(
        httpx.Request("POST", "https://api.deepseek.com/chat/completions")
    )
    caplog.set_level(logging.ERROR, logger="career_agent")

    with pytest.raises(APITimeoutError):
        run_career_agent(
            "I want to find an AI Engineer job in London",
            request_id="req-timeout-1",
        )

    error_events = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.levelno >= logging.ERROR
    ]
    assert error_events
    assert error_events[0]["event"] == "error"
    assert error_events[0]["request_id"] == "req-timeout-1"
    assert error_events[0]["error_type"] == "APITimeoutError"
