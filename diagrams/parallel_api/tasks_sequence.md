---
entity_id: diagram-tasks-sequence
entity_name: Tasks API Sequence Diagram
entity_type_id: document
entity_path: diagrams/parallel_api/tasks_sequence.md
entity_language: markdown
entity_state: active
entity_created: 2026-01-22T19:00:00Z
entity_exports: []
entity_dependencies: [parallel_api.models.tasks, parallel_api.clients]
entity_actors: [dev, claude, user]
entity_test_coverage: tests/parallel_api/models/test_tasks.py
---

# Tasks API Sequence Diagram

## Task Run Creation Flow

```
  User/Claude     parallel_api       ParallelClient      Parallel.ai
      │               │                    │                   │
      │  task_run(    │                    │                   │
      │   processor,  │                    │                   │
      │   input)      │                    │                   │
      │──────────────>│                    │                   │
      │               │                    │                   │
      │               │  create_task_run   │                   │
      │               │  TaskRunCreate(    │                   │
      │               │   processor,       │                   │
      │               │   input,           │                   │
      │               │   enable_events)   │                   │
      │               │───────────────────>│                   │
      │               │                    │                   │
      │               │                    │  POST /v1/tasks/  │
      │               │                    │  runs             │
      │               │                    │  Headers:         │
      │               │                    │   x-api-key       │
      │               │                    │──────────────────>│
      │               │                    │                   │
      │               │                    │                   │ Queue task
      │               │                    │                   │ Assign worker
      │               │                    │                   │
      │               │                    │  TaskRun          │
      │               │                    │  {run_id,         │
      │               │                    │   status: queued} │
      │               │                    │<──────────────────│
      │               │                    │                   │
      │               │  TaskRun           │                   │
      │               │<───────────────────│                   │
      │               │                    │                   │
      │  {run_id,     │                    │                   │
      │   status,     │                    │                   │
      │   is_active}  │                    │                   │
      │<──────────────│                    │                   │
      │               │                    │                   │
```

## Task Polling Flow (Wait for Completion)

```
  Claude           MCP Server       ParallelClient     Parallel.ai
      │                 │                  │                 │
      │  parallel_      │                  │                 │
      │  task_run(      │                  │                 │
      │   wait=true)    │                  │                 │
      │────────────────>│                  │                 │
      │                 │                  │                 │
      │                 │  create_task_run │                 │
      │                 │─────────────────>│                 │
      │                 │                  │  POST /runs     │
      │                 │                  │────────────────>│
      │                 │                  │  queued         │
      │                 │                  │<────────────────│
      │                 │                  │                 │
      │                 │  ┌────────────────────────────────┐│
      │                 │  │        POLLING LOOP            ││
      │                 │  └────────────────────────────────┘│
      │                 │                  │                 │
      │                 │  wait_for_task   │                 │
      │                 │  (polling)       │                 │
      │                 │─────────────────>│                 │
      │                 │                  │                 │
      │                 │                  │  GET /runs/{id} │
      │                 │                  │────────────────>│
      │                 │                  │  running        │
      │                 │                  │<────────────────│
      │                 │                  │                 │
      │                 │                  │  sleep(1s)      │
      │                 │                  │                 │
      │                 │                  │  GET /runs/{id} │
      │                 │                  │────────────────>│
      │                 │                  │  completed      │
      │                 │                  │<────────────────│
      │                 │                  │                 │
      │                 │  ┌────────────────────────────────┐│
      │                 │  │      FETCH RESULT              ││
      │                 │  └────────────────────────────────┘│
      │                 │                  │                 │
      │                 │  get_task_result │                 │
      │                 │─────────────────>│                 │
      │                 │                  │  GET /runs/     │
      │                 │                  │  {id}/result    │
      │                 │                  │────────────────>│
      │                 │                  │  {output: ...}  │
      │                 │                  │<────────────────│
      │                 │                  │                 │
      │                 │  TaskRunResult   │                 │
      │                 │<─────────────────│                 │
      │                 │                  │                 │
      │  {run_id,       │                  │                 │
      │   status,       │                  │                 │
      │   output}       │                  │                 │
      │<────────────────│                  │                 │
      │                 │                  │                 │
```

## Task Status Check Flow

```
  Developer      FastAPI App      ParallelClient    Parallel.ai
      │               │                  │                │
      │ GET           │                  │                │
      │ /api/tasks/   │                  │                │
      │ {run_id}      │                  │                │
      │──────────────>│                  │                │
      │               │                  │                │
      │               │ get_task_status  │                │
      │               │ (run_id)         │                │
      │               │─────────────────>│                │
      │               │                  │                │
      │               │                  │ GET /v1/tasks/ │
      │               │                  │ runs/{run_id}  │
      │               │                  │───────────────>│
      │               │                  │                │
      │               │                  │ TaskRun        │
      │               │                  │<───────────────│
      │               │                  │                │
      │               │ TaskRun          │                │
      │               │<─────────────────│                │
      │               │                  │                │
      │ {run_id,      │                  │                │
      │  status,      │                  │                │
      │  is_active}   │                  │                │
      │<──────────────│                  │                │
      │               │                  │                │
```

## Request/Response Models

```
TaskRunCreate                      TaskRun
┌──────────────────────────┐      ┌──────────────────────────┐
│ processor: str           │      │ run_id: str              │
│   (gpt-4, claude-3,      │ ───> │ status: TaskRunStatus    │
│    llama-3, etc.)        │      │   queued|running|        │
│ input: str               │      │   completed|failed|      │
│ metadata: dict?          │      │   cancelled              │
│ enable_events: bool=true │      │ is_active: bool          │
└──────────────────────────┘      │ created_at: datetime     │
                                  │ completed_at: datetime?  │
                                  │ error: str?              │
                                  └──────────────────────────┘

TaskRunResult
┌──────────────────────────┐
│ run_id: str              │
│ output: str              │
│ usage: dict?             │
│   tokens_in: int         │
│   tokens_out: int        │
└──────────────────────────┘
```

## Task Status State Machine

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      TASK STATUS STATE MACHINE                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│                        ┌──────────┐                                    │
│                   ┌───>│  QUEUED  │<────────────────┐                  │
│                   │    └────┬─────┘                  │                  │
│                   │         │                        │                  │
│                   │         │ Worker picks up        │                  │
│                   │         ▼                        │                  │
│                   │    ┌──────────┐                  │                  │
│                   │    │ RUNNING  │                  │                  │
│                   │    └────┬─────┘                  │                  │
│                   │         │                        │                  │
│         ┌─────────┼─────────┼─────────┐             │                  │
│         │         │         │         │             │                  │
│         ▼         │         ▼         ▼             │                  │
│   ┌──────────┐    │   ┌──────────┐ ┌──────────┐    │                  │
│   │COMPLETED │    │   │  FAILED  │ │CANCELLED │    │                  │
│   │          │    │   │          │ │          │    │                  │
│   └──────────┘    │   └──────────┘ └──────────┘    │                  │
│         │         │         │            │          │                  │
│         │         │         │            │          │                  │
│         └─────────┴─────────┴────────────┘          │                  │
│                   │                                  │                  │
│                   │ Terminal States                  │                  │
│                   │ (is_active = false)             │                  │
│                   │                                  │                  │
│                   └──────────────────────────────────┘                  │
│                                                                         │
│  Active States: queued, running (is_active = true)                     │
│  Terminal States: completed, failed, cancelled (is_active = false)     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Processor Options

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        PROCESSOR OPTIONS                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌────────────────────────────────────────────────────────────────┐   │
│  │  Processor         │  Description                              │   │
│  ├────────────────────┼───────────────────────────────────────────┤   │
│  │  gpt-4             │  OpenAI GPT-4 (most capable)              │   │
│  │  gpt-4-turbo       │  OpenAI GPT-4 Turbo (faster)              │   │
│  │  gpt-3.5-turbo     │  OpenAI GPT-3.5 (cost-effective)          │   │
│  │  claude-3-opus     │  Anthropic Claude 3 Opus                  │   │
│  │  claude-3-sonnet   │  Anthropic Claude 3 Sonnet                │   │
│  │  llama-3-70b       │  Meta Llama 3 70B                         │   │
│  │  custom            │  Custom fine-tuned model                  │   │
│  └────────────────────┴───────────────────────────────────────────┘   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Error Handling

```
                                  ┌─────────────────┐
                                  │   API Error     │
                                  │   (4xx/5xx)     │
                                  └────────┬────────┘
                                           │
              ┌────────────────────────────┼────────────────────────────┐
              │                            │                            │
              ▼                            ▼                            ▼
    ┌─────────────────┐        ┌─────────────────┐        ┌─────────────────┐
    │ 400 Bad Request │        │ 404 Not Found   │        │ 503 Unavailable │
    │                 │        │                 │        │                 │
    │ Invalid processor│       │ Run ID not found│        │ Worker busy     │
    │ or input format │        │                 │        │ Retry later     │
    └─────────────────┘        └─────────────────┘        └─────────────────┘
              │                            │                            │
              ▼                            ▼                            ▼
    ┌─────────────────┐        ┌─────────────────┐        ┌─────────────────┐
    │ ValidationError │        │ HTTPStatusError │        │ RetryableError  │
    │ (Check input)   │        │ (Check run_id)  │        │ (Auto-retry)    │
    └─────────────────┘        └─────────────────┘        └─────────────────┘
```
