"""Code Sandbox Runner.

Executes user-submitted code in an isolated, read-only container
with strict resource limits and no network access.
"""

from __future__ import annotations

import os
import subprocess
import tempfile

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Code Sandbox Runner")

LANGUAGE_CONFIG: dict[str, dict] = {
    "python": {"ext": ".py", "cmd": ["python3"]},
    "javascript": {"ext": ".js", "cmd": ["node"]},
    "bash": {"ext": ".sh", "cmd": ["bash"]},
    "go": {"ext": ".go", "cmd": ["go", "run"]},
}

# Hard ceiling on execution timeout (seconds)
MAX_TIMEOUT = 60


class ExecRequest(BaseModel):
    language: str
    code: str
    timeout: int = 30


@app.post("/execute")
async def execute(req: ExecRequest):
    """Execute code in a temporary file and return stdout/stderr."""
    if req.language not in LANGUAGE_CONFIG:
        return {
            "error": f"Unsupported language: {req.language}",
            "stdout": "",
            "stderr": "",
            "exit_code": 1,
        }

    cfg = LANGUAGE_CONFIG[req.language]
    timeout = min(req.timeout, MAX_TIMEOUT)

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=cfg["ext"],
        dir="/workspace",
        delete=False,
    ) as f:
        f.write(req.code)
        f.flush()
        filepath = f.name

    try:
        result = subprocess.run(
            cfg["cmd"] + [filepath],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd="/workspace",
            env={**os.environ, "HOME": "/tmp"},
        )
        return {
            "stdout": result.stdout[:10_000],
            "stderr": result.stderr[:5_000],
            "exit_code": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": "Execution timed out",
            "exit_code": 124,
        }
    finally:
        try:
            os.unlink(filepath)
        except OSError:
            pass


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "sandbox_ready"}
