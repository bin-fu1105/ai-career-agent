import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from tools.job_search import search_jobs

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = (
    "You are an AI Career Agent. Help users with career search, job hunting, "
    "resume and interview preparation, skill gaps, and career planning. "
    "Give practical, specific, and actionable advice. If the user shares a "
    "background or goal, tailor recommendations to that context. "
    "Reply in the same language the user used. "
    "When the user wants to find jobs, openings, or hiring companies, "
    "you MUST call the search_jobs tool before answering. "
    "Do not invent job listings. Extract keyword and location from the question."
)

TOOLS = [
    {
        "name": "search_jobs",
        "description": "Search for job opportunities.",
        "input_schema": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "The job keyword to search for.",
                },
                "location": {
                    "type": "string",
                    "description": "The job location.",
                },
            },
            "required": ["keyword", "location"],
        },
    }
]


def run_career_agent(question: str) -> str:
    print("AGENT question:", question, flush=True)

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        tools=TOOLS,
        tool_choice={"type": "tool", "name": "search_jobs"},
        messages=[
            {
                "role": "user",
                "content": question,
            }
        ],
    )

    print("AGENT stop_reason:", message.stop_reason, flush=True)
    print(
        "AGENT blocks:",
        [block.type for block in message.content],
        flush=True,
    )

    for block in message.content:
        if block.type == "tool_use":
            print(
                "AGENT tool_use:",
                block.name,
                block.input,
                flush=True,
            )
            if block.name == "search_jobs":
                result = search_jobs(
                    keyword=block.input["keyword"],
                    location=block.input["location"],
                )

                print("Tool result:", result, flush=True)

                tool_result_message = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1024,
                    system=SYSTEM_PROMPT,
                    tools=TOOLS,
                    messages=[
                        {
                            "role": "user",
                            "content": question,
                        },
                        {
                            "role": "assistant",
                            "content": message.content,
                        },
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "tool_result",
                                    "tool_use_id": block.id,
                                    "content": str(result),
                                }
                            ],
                        },
                    ],
                )

                return "".join(
                    text_block.text
                    for text_block in tool_result_message.content
                    if text_block.type == "text"
                )

    print("AGENT search_jobs was NOT called", flush=True)
    return "".join(
        text_block.text for text_block in message.content if text_block.type == "text"
    )
