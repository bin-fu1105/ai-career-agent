import json
import logging
import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from tools.job_search import search_jobs
from tools.skill_gap import analyze_skill_gap

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

LLM_TIMEOUT_SECONDS = 30
logger = logging.getLogger("career_agent")

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
    timeout=LLM_TIMEOUT_SECONDS,
)


def log_event(event, request_id, **fields):
    payload = {"event": event, "request_id": request_id}
    payload.update(fields)
    line = json.dumps(payload, default=str)
    if event == "error":
        logger.error(line)
    else:
        logger.info(line)

SYSTEM_PROMPT = (
    "You are an AI Career Agent. Help users with career search, job hunting, "
    "resume and interview preparation, skill gaps, and career planning. "
    "Give practical, specific, and actionable advice. If the user shares a "
    "background or goal, tailor recommendations to that context. "
    "Reply in the same language the user used. "
    "When the user wants to find jobs, openings, or hiring companies, "
    "you MUST call the search_jobs tool before answering. "
    "Do not invent job listings. Extract keyword and location from the question. "
    "When calling search_jobs, always set country from the location: "
    "Chinese cities such as 杭州, 上海, 北京, 深圳, 广州 use country=\"cn\"; "
    "UK cities such as London or Manchester use country=\"gb\"; "
    "US cities such as New York or San Francisco use country=\"us\". "
    "When the user asks about skill gaps, missing skills, or what to learn "
    "for a target role, you MUST call the analyze_skill_gap tool. "
    "Extract background and target_role from the question. "
    "If the background is not provided, pass an empty string. "
    "You may call both tools in the same turn if the user asks for jobs and "
    "skill-gap analysis together. "
    "If the user is asking for resume, interview, or career advice "
    "and is not looking for job listings or skill-gap analysis, do not call tools."
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_jobs",
            "description": (
                "Search for job opportunities. Always infer country from location: "
                "杭州/上海/北京/深圳/广州 -> cn; London/Manchester -> gb; "
                "New York/San Francisco -> us."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "The job keyword to search for.",
                    },
                    "location": {
                        "type": "string",
                        "description": (
                            "The job city or region as the user said it, "
                            "for example 杭州 or London."
                        ),
                    },
                    "country": {
                        "type": "string",
                        "description": (
                            "Required ISO country code inferred from location: "
                            "cn for Chinese cities (杭州, 上海, 北京, 深圳, 广州); "
                            "gb for UK cities (London, Manchester); "
                            "us for US cities (New York, San Francisco)."
                        ),
                    },
                    "salary_min": {
                        "type": "number",
                        "description": (
                            "Minimum salary the user asked for, as a number. "
                            "Omit if the user did not mention pay."
                        ),
                    },
                },
                "required": ["keyword", "location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_skill_gap",
            "description": "Analyze skill gaps between the user's background and a target role.",
            "parameters": {
                "type": "object",
                "properties": {
                    "background": {
                        "type": "string",
                        "description": "The user's skills, experience, or background.",
                    },
                    "target_role": {
                        "type": "string",
                        "description": "The target job role to compare against.",
                    },
                },
                "required": ["background", "target_role"],
            },
        },
    },
]


def _jobs_from_tool_result(result):
    if isinstance(result, list):
        return result
    if isinstance(result, dict) and isinstance(result.get("jobs"), list):
        return result["jobs"]
    return []


def run_career_agent(question: str, request_id: str | None = None) -> dict:
    request_id = request_id or str(uuid.uuid4())
    log_event("agent_start", request_id, question=question)

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            max_tokens=1024,
            tools=TOOLS,
            tool_choice="auto",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question},
            ],
        )

        message = response.choices[0].message

        tool_results = []
        tool_calls = []
        jobs = []

        for tool_call in message.tool_calls or []:
            tool_input = json.loads(tool_call.function.arguments or "{}")
            tool_calls.append(
                {
                    "name": tool_call.function.name,
                    "input": tool_input,
                }
            )
            log_event(
                "tool_call",
                request_id,
                tool=tool_call.function.name,
                input=tool_input,
            )

            if tool_call.function.name == "search_jobs":
                result = search_jobs(
                    keyword=tool_input["keyword"],
                    location=tool_input["location"],
                    country=tool_input.get("country"),
                    salary_min=tool_input.get("salary_min"),
                )
                jobs = _jobs_from_tool_result(result)
            elif tool_call.function.name == "analyze_skill_gap":
                result = analyze_skill_gap(
                    background=tool_input.get("background", ""),
                    target_role=tool_input.get("target_role", ""),
                )
            else:
                result = {"error": f"Unknown tool: {tool_call.function.name}"}

            tool_results.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                }
            )

        if tool_results:
            assistant_message = {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    }
                    for tool_call in message.tool_calls
                ],
            }

            tool_result_response = client.chat.completions.create(
                model="deepseek-chat",
                max_tokens=1024,
                tools=TOOLS,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": question},
                    assistant_message,
                    *tool_results,
                ],
            )

            answer = tool_result_response.choices[0].message.content or ""
            log_event(
                "completion",
                request_id,
                tool_count=len(tool_results),
                job_count=len(jobs),
            )
            return {
                "answer": answer,
                "jobs": jobs,
                "tool_calls": tool_calls,
            }

        log_event("completion", request_id, tool_count=0, job_count=0)
        return {
            "answer": message.content or "",
            "jobs": [],
            "tool_calls": [],
        }
    except Exception as exc:
        log_event(
            "error",
            request_id,
            error_type=type(exc).__name__,
            error=str(exc),
        )
        raise
