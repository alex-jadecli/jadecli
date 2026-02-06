"""Cross-agent communication via Redis Streams.

Provides a unified interface for inter-agent task dispatch,
event broadcasting, and status tracking.  Used by all agents.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

import redis.asyncio as redis


class AgentMessenger:
    """Cross-agent communication via Redis Streams."""

    def __init__(self, redis_url: str, agent_name: str):
        self.redis = redis.from_url(redis_url, decode_responses=True)
        self.agent_name = agent_name
        self.stream = f"agent:tasks:{agent_name}"
        self.events = "agent:events"

    async def publish_task(self, target_agent: str, task: dict) -> str:
        """Send a task to another agent. Returns the message ID."""
        msg_id = await self.redis.xadd(
            f"agent:tasks:{target_agent}",
            {
                "from": self.agent_name,
                "task": json.dumps(task),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )
        return msg_id

    async def consume_tasks(self, last_id: str = "$"):
        """Listen for incoming tasks (async generator).

        Yields (message_id, task_dict) tuples.
        """
        while True:
            results = await self.redis.xread(
                {self.stream: last_id}, block=5000, count=10
            )
            for _stream_name, messages in results:
                for msg_id, data in messages:
                    yield msg_id, json.loads(data["task"])
                    last_id = msg_id

    async def broadcast_event(self, event_type: str, data: dict) -> str:
        """Broadcast an event visible to all agents."""
        msg_id = await self.redis.xadd(
            self.events,
            {
                "type": event_type,
                "agent": self.agent_name,
                "data": json.dumps(data),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )
        return msg_id

    async def get_agent_status(self, agent_name: str) -> dict | None:
        """Check another agent's last known status."""
        status = await self.redis.hgetall(f"agent:status:{agent_name}")
        return status or None

    async def update_status(
        self, status: str, details: dict | None = None
    ) -> None:
        """Update this agent's status hash."""
        await self.redis.hset(
            f"agent:status:{self.agent_name}",
            mapping={
                "status": status,
                "details": json.dumps(details or {}),
                "updated": datetime.now(timezone.utc).isoformat(),
            },
        )

    async def close(self) -> None:
        """Cleanly close the Redis connection."""
        await self.redis.aclose()
