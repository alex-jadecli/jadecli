---
entity_id: diagram-parallel-architecture
entity_name: Parallel API Architecture
entity_type_id: document
entity_path: diagrams/parallel_api/architecture.md
entity_language: markdown
entity_state: active
entity_created: 2026-01-22T19:00:00Z
entity_exports: []
entity_dependencies: [parallel_api]
entity_actors: [dev, claude, user]
---

# Parallel.ai API Architecture

## Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              jadecli                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐        │
│  │  Claude Code    │    │   Developer     │    │   CodeRabbit    │        │
│  │    (MCP)        │    │   (REST API)    │    │    (CI/CD)      │        │
│  └────────┬────────┘    └────────┬────────┘    └────────┬────────┘        │
│           │                      │                      │                  │
│           ▼                      ▼                      ▼                  │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │                        parallel_api/                                 │  │
│  │                                                                      │  │
│  │  ┌──────────────────┐         ┌──────────────────┐                  │  │
│  │  │   mcp_server.py  │         │  fastapi_app.py  │                  │  │
│  │  │                  │         │                  │                  │  │
│  │  │  MCP Tools:      │         │  REST Endpoints: │                  │  │
│  │  │  - search        │         │  - /api/search   │                  │  │
│  │  │  - extract       │         │  - /api/extract  │                  │  │
│  │  │  - monitor_*     │         │  - /api/monitors │                  │  │
│  │  │  - task_*        │         │  - /api/tasks    │                  │  │
│  │  │  - findall_*     │         │  - /api/findall  │                  │  │
│  │  └────────┬─────────┘         └────────┬─────────┘                  │  │
│  │           │                            │                             │  │
│  │           └────────────┬───────────────┘                             │  │
│  │                        ▼                                             │  │
│  │           ┌──────────────────────────┐                               │  │
│  │           │  clients/async_client.py │                               │  │
│  │           │                          │                               │  │
│  │           │  ParallelClient:         │                               │  │
│  │           │  - search()              │                               │  │
│  │           │  - extract()             │                               │  │
│  │           │  - create_monitor()      │                               │  │
│  │           │  - create_task_run()     │                               │  │
│  │           │  - create_findall_run()  │                               │  │
│  │           └────────────┬─────────────┘                               │  │
│  │                        │                                             │  │
│  │                        ▼                                             │  │
│  │           ┌──────────────────────────┐                               │  │
│  │           │      models/             │                               │  │
│  │           │  - extract.py            │                               │  │
│  │           │  - search.py             │                               │  │
│  │           │  - monitor.py            │                               │  │
│  │           │  - tasks.py              │                               │  │
│  │           │  - findall.py            │                               │  │
│  │           └──────────────────────────┘                               │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                   │                                        │
│                                   ▼                                        │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                     cli/settings.py                                  │  │
│  │                                                                       │  │
│  │  Settings (pydantic-settings):                                       │  │
│  │  - parallel_apikey: str (from .env or GitHub Secrets)               │  │
│  │  - environment: development | staging | production                   │  │
│  │  - max_parallel_requests: int                                        │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                   │                                        │
└───────────────────────────────────┼────────────────────────────────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │      PARALLEL.AI CLOUD        │
                    │                               │
                    │  https://api.parallel.ai      │
                    │                               │
                    │  Endpoints:                   │
                    │  - /v1beta/search             │
                    │  - /v1beta/extract            │
                    │  - /v1alpha/monitors          │
                    │  - /v1/tasks/runs             │
                    │  - /v1beta/findall            │
                    └───────────────────────────────┘
```

## Component Dependencies

```
parallel_api/
├── __init__.py ────────────────► models/, clients/
│
├── models/
│   ├── __init__.py ────────────► extract, search, monitor, tasks, findall
│   ├── extract.py ─────────────► pydantic
│   ├── search.py ──────────────► pydantic
│   ├── monitor.py ─────────────► pydantic
│   ├── tasks.py ───────────────► pydantic
│   └── findall.py ─────────────► pydantic
│
├── clients/
│   ├── __init__.py ────────────► async_client
│   └── async_client.py ────────► httpx, models/*
│
├── mcp_server.py ──────────────► fastmcp, clients/, cli/settings
│
└── fastapi_app.py ─────────────► fastapi, clients/, cli/settings
```

## Data Flow

```
User Request
     │
     ▼
┌────────────┐     ┌────────────┐     ┌────────────┐
│  FastAPI   │     │   MCP      │     │  Direct    │
│  /api/*    │     │   Tool     │     │  Client    │
└─────┬──────┘     └─────┬──────┘     └─────┬──────┘
      │                  │                  │
      └──────────────────┼──────────────────┘
                         │
                         ▼
              ┌──────────────────┐
              │  ParallelClient  │
              │  (async_client)  │
              └────────┬─────────┘
                       │
                       ▼
              ┌──────────────────┐
              │  Pydantic Model  │
              │  (request/resp)  │
              └────────┬─────────┘
                       │
                       ▼
              ┌──────────────────┐
              │  httpx.AsyncClient│
              │  (HTTP/2)        │
              └────────┬─────────┘
                       │
                       ▼
              ┌──────────────────┐
              │  Parallel.ai API │
              │  (cloud)         │
              └──────────────────┘
```

## API Endpoints Summary

```
┌────────────────────────────────────────────────────────────────────────────┐
│                         PARALLEL.AI ENDPOINTS                               │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  SEARCH (v1beta)                                                           │
│  └─ POST /v1beta/search        Search the web with AI                     │
│                                                                            │
│  EXTRACT (v1beta)                                                          │
│  └─ POST /v1beta/extract       Extract content from URLs                  │
│                                                                            │
│  MONITOR (v1alpha)                                                         │
│  ├─ GET  /v1alpha/monitors     List all monitors                          │
│  ├─ POST /v1alpha/monitors     Create new monitor                         │
│  └─ DELETE /v1alpha/monitors/{id}  Delete monitor                         │
│                                                                            │
│  TASKS (v1)                                                                │
│  ├─ POST /v1/tasks/runs        Create task run                            │
│  ├─ GET  /v1/tasks/runs/{id}   Get task status                           │
│  └─ GET  /v1/tasks/runs/{id}/result  Get task result                     │
│                                                                            │
│  FINDALL (v1beta)                                                          │
│  ├─ POST /v1beta/findall       Create findall run                         │
│  ├─ GET  /v1beta/findall/{id}  Get findall status                        │
│  └─ GET  /v1beta/findall/{id}/result  Get findall results                │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
```

## Test Coverage Map

```
┌────────────────────────────────────────────────────────────────────────────┐
│                         TEST COVERAGE                                       │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  Source File                      Test File                                │
│  ─────────────────────────────────────────────────────────────────────    │
│  parallel_api/models/extract.py   tests/parallel_api/models/test_extract  │
│  parallel_api/models/search.py    tests/parallel_api/models/test_search   │
│  parallel_api/models/monitor.py   tests/parallel_api/models/test_monitor  │
│  parallel_api/models/tasks.py     tests/parallel_api/models/test_tasks    │
│  parallel_api/models/findall.py   tests/parallel_api/models/test_findall  │
│  parallel_api/clients/async_client tests/parallel_api/clients/test_async  │
│  parallel_api/fastapi_app.py      tests/parallel_api/test_fastapi_app     │
│  parallel_api/mcp_server.py       tests/parallel_api/test_mcp_server      │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
```
