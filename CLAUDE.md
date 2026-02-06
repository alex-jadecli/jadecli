# JadeFlow — AI-Native Workflow Orchestration

## Tech Stack
- Python 3.12+, Typer (CLI), SQLAlchemy + SQLite, FastAPI
- Package manager: uv
- Test runner: pytest

## Commands
- Build: `uv build`
- Test: `pytest tests/ -v`
- Lint: `ruff check . && mypy jade/`
- Format: `ruff format .`

## Project Structure
```
jade/          — Main package (workflow orchestration engine)
  cli/         — Typer CLI (jade init, run, status, logs, validate, graph)
  core/        — DAG engine, executor, scheduler, state machine
  db/          — SQLAlchemy models, migrations
  config/      — Settings + feature flags
  ai/          — Feature-flagged AI capabilities
  plugins/     — Plugin base class, registry, builtins
  api/         — FastAPI REST API (future)
jadecli/       — Legacy CLI toolkit (Click-based)
autopilot/     — Autonomous TDD module
tests/         — Test suite (mirrors jade/ structure)
examples/      — Example workflows
```

## Rules
- MUST follow TDD: write failing test -> implement -> verify pass
- MUST ask clarifying questions before implementing complex features
- MUST NOT modify test files during implementation phase
- MUST NOT touch files outside the current task's module
- MUST use Conventional Commits (feat:, fix:, docs:, chore:)
- SHOULD keep functions under 50 lines
- SHOULD keep files under 300 lines
- For module-specific patterns, see jade/<module>/CLAUDE.md

## Verification (run after every change)
- `pytest tests/ -v` must pass
- `ruff check .` must pass
- `mypy jade/` must pass

## What Claude Gets Wrong (update this regularly)
- Tends to add error handling before asked — keep it simple first
- Over-engineers plugin systems — start with the simplest approach
- Forgets to update __init__.py exports when adding new modules
