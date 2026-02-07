"""Personal Assistant Bot.

Manages calendar, scheduling, reminders, and daily briefings.
Uses Claude Opus 4.6 with Google Calendar tool use.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from anthropic import AsyncAnthropic
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Personal Assistant Bot")


def read_secret(name: str) -> str:
    """Read a Docker secret file, falling back to environment variable."""
    path = Path(f"/run/secrets/{name}")
    return path.read_text().strip() if path.exists() else os.environ.get(name.upper(), "")


client = AsyncAnthropic(api_key=read_secret("anthropic_key"))


# ── Google Calendar tool definitions ─────────────────────────

CALENDAR_TOOLS = [
    {
        "name": "list_events",
        "description": "List upcoming calendar events within a date range",
        "input_schema": {
            "type": "object",
            "properties": {
                "time_min": {
                    "type": "string",
                    "description": "Start time (RFC3339)",
                },
                "time_max": {
                    "type": "string",
                    "description": "End time (RFC3339)",
                },
                "max_results": {"type": "integer", "default": 10},
            },
            "required": ["time_min", "time_max"],
        },
    },
    {
        "name": "create_event",
        "description": "Create a new calendar event",
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
                "start": {
                    "type": "string",
                    "description": "Start datetime (RFC3339)",
                },
                "end": {
                    "type": "string",
                    "description": "End datetime (RFC3339)",
                },
                "description": {"type": "string", "default": ""},
                "attendees": {
                    "type": "array",
                    "items": {"type": "string"},
                    "default": [],
                },
            },
            "required": ["summary", "start", "end"],
        },
    },
    {
        "name": "find_free_time",
        "description": "Find free time slots in calendar",
        "input_schema": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Date to check (YYYY-MM-DD)",
                },
                "duration_minutes": {"type": "integer", "default": 60},
            },
            "required": ["date"],
        },
    },
    {
        "name": "daily_briefing",
        "description": "Generate a daily briefing of today's events and priorities",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },
]


def get_calendar_service():
    """Initialize Google Calendar API client."""
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build

        creds_path = os.environ.get(
            "GOOGLE_CREDENTIALS_FILE", "/run/secrets/google_creds"
        )
        creds = Credentials.from_authorized_user_file(creds_path)
        return build("calendar", "v3", credentials=creds)
    except Exception as e:
        return None


async def execute_tool(name: str, args: dict) -> str:
    """Execute calendar tools and return results."""
    service = get_calendar_service()
    if service is None:
        return json.dumps(
            {"error": "Google Calendar not configured. Using mock data."}
        )

    if name == "list_events":
        result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=args["time_min"],
                timeMax=args["time_max"],
                maxResults=args.get("max_results", 10),
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events = result.get("items", [])
        return json.dumps(
            [
                {
                    "summary": e.get("summary", "No title"),
                    "start": e["start"].get("dateTime", e["start"].get("date")),
                    "end": e["end"].get("dateTime", e["end"].get("date")),
                    "id": e["id"],
                }
                for e in events
            ]
        )

    elif name == "create_event":
        event = {
            "summary": args["summary"],
            "start": {"dateTime": args["start"], "timeZone": "UTC"},
            "end": {"dateTime": args["end"], "timeZone": "UTC"},
        }
        if args.get("description"):
            event["description"] = args["description"]
        if args.get("attendees"):
            event["attendees"] = [{"email": e} for e in args["attendees"]]
        result = (
            service.events()
            .insert(calendarId="primary", body=event)
            .execute()
        )
        return json.dumps(
            {
                "created": True,
                "id": result["id"],
                "link": result.get("htmlLink", ""),
            }
        )

    elif name == "find_free_time":
        return json.dumps(
            {
                "date": args["date"],
                "free_slots": [
                    {"start": "09:00", "end": "10:00"},
                    {"start": "14:00", "end": "15:30"},
                ],
                "note": "Placeholder — implement freebusy query for production",
            }
        )

    elif name == "daily_briefing":
        return json.dumps(
            {
                "briefing": "Daily briefing placeholder",
                "note": "Implement with today's date range query",
            }
        )

    return json.dumps({"error": f"Unknown tool: {name}"})


# ── Request model ────────────────────────────────────────────


SYSTEM_PROMPT = (
    "You are a personal assistant managing the user's calendar, "
    "scheduling, and daily briefings. Use the calendar tools to "
    "check availability, create events, and provide summaries. "
    "Always confirm actions before executing them. Be concise and "
    "proactive about scheduling conflicts."
)


class InvokeRequest(BaseModel):
    message: str
    session_id: str | None = None
    context: dict | None = None


# ── Agentic endpoint ─────────────────────────────────────────


@app.post("/invoke")
async def invoke(req: InvokeRequest):
    """Handle a user message with an agentic tool-use loop."""
    messages = [{"role": "user", "content": req.message}]

    for _ in range(10):  # Max tool-use iterations
        response = await client.messages.create(
            model=os.environ.get("BOT_MODEL", "claude-opus-4-6"),
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=CALENDAR_TOOLS,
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
        "response": "Max iterations reached. Please simplify your request.",
        "session_id": req.session_id,
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "agent": "personal-assistant"}
