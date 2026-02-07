"""Code Generator Bot.

Generates, reviews, and executes code in an isolated sandbox.
Uses Claude Opus 4.6 with an agentic tool-use loop.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import httpx
from anthropic import AsyncAnthropic
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Code Generator Bot")


def read_secret(name: str) -> str:
    """Read a Docker secret file, falling back to environment variable."""
    path = Path(f"/run/secrets/{name}")
    return path.read_text().strip() if path.exists() else os.environ.get(name.upper(), "")


client = AsyncAnthropic(api_key=read_secret("anthropic_key"))


# ── Tool definitions ─────────────────────────────────────────

CODE_TOOLS = [
    {
        "name": "execute_code",
        "description": (
            "Execute code in an isolated sandbox. "
            "Supports Python, JavaScript/Node.js, Go, Rust, Bash."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "language": {
                    "type": "string",
                    "enum": ["python", "javascript", "go", "rust", "bash"],
                },
                "code": {
                    "type": "string",
                    "description": "Code to execute",
                },
                "timeout_seconds": {"type": "integer", "default": 30},
            },
            "required": ["language", "code"],
        },
    },
    {
        "name": "review_code",
        "description": (
            "Analyze code for bugs, security issues, "
            "performance, and best practices"
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {"type": "string"},
                "language": {"type": "string"},
                "focus": {
                    "type": "string",
                    "enum": ["bugs", "security", "performance", "style", "all"],
                    "default": "all",
                },
            },
            "required": ["code", "language"],
        },
    },
]

SYSTEM_PROMPT = """You are a state-of-the-art code generation and review \
agent. You write clean, well-documented, production-quality code. You \
can execute code in a sandboxed environment to verify correctness. When \
generating code: (1) Plan the approach, (2) Write the implementation, \
(3) Execute tests to verify, (4) Iterate if tests fail. Always include \
error handling and type hints. For code review, analyze security, \
performance, correctness, and maintainability."""


async def run_in_sandbox(
    language: str, code: str, timeout: int = 30
) -> dict:
    """Execute code in the isolated sandbox container."""
    async with httpx.AsyncClient() as http:
        try:
            resp = await http.post(
                "http://sandbox-runner:8080/execute",
                json={
                    "language": language,
                    "code": code,
                    "timeout": timeout,
                },
                timeout=timeout + 5,
            )
            return resp.json()
        except Exception as e:
            return {
                "error": str(e),
                "stdout": "",
                "stderr": str(e),
                "exit_code": 1,
            }


async def execute_tool(name: str, args: dict) -> str:
    """Dispatch tool calls to the appropriate handler."""
    if name == "execute_code":
        result = await run_in_sandbox(
            args["language"],
            args["code"],
            args.get("timeout_seconds", 30),
        )
        return json.dumps(result)

    elif name == "review_code":
        # Code review is handled by the LLM itself — return the code
        # for the model to analyze in its next turn.
        return json.dumps(
            {
                "status": "review_requested",
                "code": args["code"][:2000],
                "language": args["language"],
                "focus": args.get("focus", "all"),
            }
        )

    return json.dumps({"error": f"Unknown tool: {name}"})


class InvokeRequest(BaseModel):
    message: str
    session_id: str | None = None
    context: dict | None = None


@app.post("/invoke")
async def invoke(req: InvokeRequest):
    """Handle code generation/review with an agentic tool-use loop."""
    messages = [{"role": "user", "content": req.message}]

    for _ in range(10):  # Max 10 tool-use iterations
        response = await client.messages.create(
            model=os.environ.get("BOT_MODEL", "claude-opus-4-6"),
            max_tokens=16384,
            system=SYSTEM_PROMPT,
            tools=CODE_TOOLS,
            messages=messages,
        )

        if response.stop_reason == "tool_use":
            tool_blocks = [b for b in response.content if b.type == "tool_use"]
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for tool in tool_blocks:
                result = await execute_tool(tool.name, tool.input)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": tool.id,
                        "content": result,
                    }
                )
            messages.append({"role": "user", "content": tool_results})
        else:
            text = "".join(
                b.text for b in response.content if hasattr(b, "text")
            )
            return {
                "response": text,
                "session_id": req.session_id,
                "summary": text[:100],
            }

    return {
        "response": "Max iterations reached. The code may need manual review.",
        "session_id": req.session_id,
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "agent": "code-generator"}
