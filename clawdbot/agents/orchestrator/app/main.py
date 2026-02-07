"""ClawdBot Orchestrator Gateway.

Routes incoming requests to the appropriate specialist agent
(Personal Assistant, Business Advisor, Code Generator) and manages
cross-agent communication via Redis Streams.
"""

from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import redis.asyncio as redis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


def read_secret(name: str) -> str:
    """Read a Docker secret file, falling back to environment variable."""
    path = Path(f"/run/secrets/{name}")
    if path.exists():
        return path.read_text().strip()
    return os.environ.get(name.upper(), "")


AGENT_ROUTES: dict[str, str] = {
    "assistant": "http://personal-assistant:8000",
    "advisor": "http://business-advisor:8000",
    "codegen": "http://code-generator:8000",
}


# ── Request / Response models ────────────────────────────────


class ChatRequest(BaseModel):
    message: str
    agent: str  # "assistant" | "advisor" | "codegen" | "auto"
    session_id: str | None = None
    context: dict | None = None


class ChatResponse(BaseModel):
    response: str
    agent: str
    session_id: str
    metadata: dict | None = None


# ── Application lifespan ─────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_url = os.environ.get("REDIS_URL", "redis://redis:6379/0")
    app.state.redis = redis.from_url(redis_url, decode_responses=True)
    app.state.http = httpx.AsyncClient(timeout=120.0)
    yield
    await app.state.http.aclose()
    await app.state.redis.aclose()


app = FastAPI(title="ClawdBot Orchestrator", lifespan=lifespan)


# ── Intent classification ────────────────────────────────────


INTENT_KEYWORDS: dict[str, list[str]] = {
    "assistant": [
        "calendar", "schedule", "remind", "meeting", "appointment",
        "briefing", "todo", "task", "email", "notification",
    ],
    "codegen": [
        "code", "debug", "function", "implement", "refactor",
        "test", "programming", "script", "api", "bug", "class",
        "module", "deploy", "build", "compile",
    ],
    "advisor": [
        "market", "strategy", "business", "revenue", "competitor",
        "analysis", "forecast", "swot", "pricing", "growth",
        "investment", "roi", "kpi",
    ],
}


async def classify_intent(message: str) -> str:
    """Route messages to the right agent using keyword matching.

    For production, replace with an LLM-based classifier that scores
    intent confidence across all agents.
    """
    msg_lower = message.lower()
    scores: dict[str, int] = {agent: 0 for agent in INTENT_KEYWORDS}

    for agent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in msg_lower:
                scores[agent] += 1

    best = max(scores, key=scores.get)  # type: ignore[arg-type]
    if scores[best] > 0:
        return best
    return "advisor"  # Default fallback


# ── Routes ───────────────────────────────────────────────────


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Accept a user message and route it to the appropriate agent."""
    if req.agent == "auto":
        agent = await classify_intent(req.message)
    else:
        agent = req.agent

    if agent not in AGENT_ROUTES:
        raise HTTPException(status_code=400, detail=f"Unknown agent: {agent}")

    # Forward to specialist agent
    try:
        resp = await app.state.http.post(
            f"{AGENT_ROUTES[agent]}/invoke",
            json={
                "message": req.message,
                "session_id": req.session_id,
                "context": req.context,
            },
        )
        resp.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Agent {agent} returned {exc.response.status_code}",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Agent {agent} is unavailable: {exc}",
        ) from exc

    data = resp.json()

    # Publish event for cross-agent awareness
    await app.state.redis.xadd(
        "agent:events",
        {
            "agent": agent,
            "session": req.session_id or "",
            "summary": data.get("summary", "")[:200],
        },
    )

    return ChatResponse(
        response=data["response"],
        agent=agent,
        session_id=data.get("session_id", ""),
        metadata=data.get("metadata"),
    )


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "agents": list(AGENT_ROUTES.keys())}


@app.get("/agents")
async def list_agents():
    """List available agents and their status."""
    statuses = {}
    for name, url in AGENT_ROUTES.items():
        try:
            resp = await app.state.http.get(f"{url}/health", timeout=5.0)
            statuses[name] = "healthy" if resp.status_code == 200 else "unhealthy"
        except Exception:
            statuses[name] = "unavailable"
    return {"agents": statuses}
