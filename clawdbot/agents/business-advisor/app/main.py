"""Business Advisor Bot.

Provides strategic analysis, market research, and decision support.
Uses Kimi K2.5 as primary model (with Agent Swarm for complex queries)
and Claude Opus 4.6 as fallback.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from anthropic import AsyncAnthropic
from fastapi import FastAPI
from openai import AsyncOpenAI
from pydantic import BaseModel

app = FastAPI(title="Business Advisor Bot")


def read_secret(name: str) -> str:
    """Read a Docker secret file, falling back to environment variable."""
    path = Path(f"/run/secrets/{name}")
    return path.read_text().strip() if path.exists() else os.environ.get(name.upper(), "")


# Kimi K2.5 via OpenAI-compatible API (primary)
kimi_client = AsyncOpenAI(
    api_key=read_secret("moonshot_key"),
    base_url="https://api.moonshot.ai/v1",
)

# Claude Opus 4.6 (fallback)
claude_client = AsyncAnthropic(api_key=read_secret("anthropic_key"))


# ── Tool definitions (OpenAI format for Kimi) ────────────────

ADVISOR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Search the web for market data, news, "
                "competitor info, or industry analysis"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query",
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_data",
            "description": "Run quantitative analysis on provided data",
            "parameters": {
                "type": "object",
                "properties": {
                    "data": {"type": "string"},
                    "analysis_type": {
                        "type": "string",
                        "enum": [
                            "trend",
                            "comparison",
                            "forecast",
                            "swot",
                            "financial",
                        ],
                    },
                },
                "required": ["data", "analysis_type"],
            },
        },
    },
]

SYSTEM_PROMPT = """You are a 24/7 business advisor providing strategic \
analysis, market research, and decision support. You have access to web \
search for real-time market data and analysis tools. When conducting \
research, be thorough -- search multiple sources, cross-reference data, \
and synthesize findings into actionable insights. Always cite your \
reasoning and flag uncertainty levels. For complex multi-faceted \
questions, break the research into parallel streams."""


class InvokeRequest(BaseModel):
    message: str
    session_id: str | None = None
    context: dict | None = None


@app.post("/invoke")
async def invoke(req: InvokeRequest):
    """Route to Kimi K2.5 (primary) or Claude Opus 4.6 (fallback)."""
    try:
        response = await kimi_client.chat.completions.create(
            model=os.environ.get("PRIMARY_MODEL", "kimi-k2.5"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": req.message},
            ],
            tools=ADVISOR_TOOLS,
            tool_choice="auto",
            temperature=0.7,
            max_tokens=8192,
        )
        text = response.choices[0].message.content or ""
        return {
            "response": text,
            "session_id": req.session_id,
            "summary": text[:100],
            "metadata": {
                "model": "kimi-k2.5",
                "tokens": {
                    "input": response.usage.prompt_tokens,
                    "output": response.usage.completion_tokens,
                },
            },
        }
    except Exception:
        # Fallback to Claude Opus 4.6
        fallback_model = os.environ.get("FALLBACK_MODEL", "claude-opus-4-6")
        response = await claude_client.messages.create(
            model=fallback_model,
            max_tokens=8192,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": req.message}],
        )
        text = "".join(
            b.text for b in response.content if hasattr(b, "text")
        )
        return {
            "response": text,
            "session_id": req.session_id,
            "summary": text[:100],
            "metadata": {"model": fallback_model, "fallback": True},
        }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "agent": "business-advisor"}
