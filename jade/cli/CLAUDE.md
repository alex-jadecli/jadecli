# jade/cli — Typer CLI

## Files
- app.py — Main Typer application and entry point
- commands/ — One file per command group (init, run, status, logs, validate, graph)

## Interfaces
- `app` — The Typer app instance, used as entry point
- Each command file exports a function registered with @app.command()

## Boundaries
- MUST NOT contain business logic — delegate to jade.core
- MUST NOT directly access database — use jade.db repository
- CLI is a thin wrapper: parse args, call core, format output
