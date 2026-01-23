---
entity_id: diagram-monitor-sequence
entity_name: Monitor API Sequence Diagram
entity_type_id: document
entity_path: diagrams/parallel_api/monitor_sequence.md
entity_language: markdown
entity_state: active
entity_created: 2026-01-22T19:00:00Z
entity_exports: []
entity_dependencies: [parallel_api.models.monitor, parallel_api.clients]
entity_actors: [dev, claude, user]
entity_test_coverage: tests/parallel_api/models/test_monitor.py
---

# Monitor API Sequence Diagram

## Monitor Lifecycle Flow

```
  User/Claude     parallel_api       ParallelClient      Parallel.ai
      │               │                    │                   │
      │  monitor_     │                    │                   │
      │  create(      │                    │                   │
      │   query,      │                    │                   │
      │   cadence)    │                    │                   │
      │──────────────>│                    │                   │
      │               │                    │                   │
      │               │  create_monitor    │                   │
      │               │  MonitorCreate(    │                   │
      │               │   query=q,         │                   │
      │               │   cadence=daily)   │                   │
      │               │───────────────────>│                   │
      │               │                    │                   │
      │               │                    │  POST /v1alpha/   │
      │               │                    │  monitors         │
      │               │                    │  Headers:         │
      │               │                    │   x-api-key       │
      │               │                    │──────────────────>│
      │               │                    │                   │
      │               │                    │                   │ Create job
      │               │                    │                   │ Schedule cron
      │               │                    │                   │
      │               │                    │  Monitor          │
      │               │                    │<──────────────────│
      │               │                    │                   │
      │               │  {monitor_id,      │                   │
      │               │   query,           │                   │
      │               │   status: active}  │                   │
      │               │<───────────────────│                   │
      │               │                    │                   │
      │  Monitor      │                    │                   │
      │  created ✓    │                    │                   │
      │<──────────────│                    │                   │
      │               │                    │                   │
```

## List Monitors Flow

```
  Claude           MCP Server       ParallelClient     Parallel.ai
      │                 │                  │                 │
      │  parallel_      │                  │                 │
      │  monitor_list   │                  │                 │
      │────────────────>│                  │                 │
      │                 │                  │                 │
      │                 │  list_monitors() │                 │
      │                 │─────────────────>│                 │
      │                 │                  │                 │
      │                 │                  │  GET /v1alpha/  │
      │                 │                  │  monitors       │
      │                 │                  │────────────────>│
      │                 │                  │                 │
      │                 │                  │  [Monitor, ...] │
      │                 │                  │<────────────────│
      │                 │                  │                 │
      │                 │  list[Monitor]   │                 │
      │                 │<─────────────────│                 │
      │                 │                  │                 │
      │  {monitors: [   │                  │                 │
      │     {...},      │                  │                 │
      │     {...}       │                  │                 │
      │   ],            │                  │                 │
      │   count: 2}     │                  │                 │
      │<────────────────│                  │                 │
      │                 │                  │                 │
```

## Delete Monitor Flow

```
  Developer      FastAPI App      ParallelClient    Parallel.ai
      │               │                  │                │
      │ DELETE        │                  │                │
      │ /api/monitors/│                  │                │
      │ {monitor_id}  │                  │                │
      │──────────────>│                  │                │
      │               │                  │                │
      │               │ delete_monitor   │                │
      │               │ (monitor_id)     │                │
      │               │─────────────────>│                │
      │               │                  │                │
      │               │                  │ DELETE         │
      │               │                  │ /v1alpha/      │
      │               │                  │ monitors/{id}  │
      │               │                  │───────────────>│
      │               │                  │                │
      │               │                  │                │ Cancel cron
      │               │                  │                │ Mark deleted
      │               │                  │                │
      │               │                  │ 204 No Content │
      │               │                  │<───────────────│
      │               │                  │                │
      │               │ Success          │                │
      │               │<─────────────────│                │
      │               │                  │                │
      │ 204           │                  │                │
      │ Deleted ✓     │                  │                │
      │<──────────────│                  │                │
      │               │                  │                │
```

## Monitor Execution (Background)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    MONITOR BACKGROUND EXECUTION                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Parallel.ai Scheduler                                                  │
│         │                                                               │
│         │  Cron trigger (hourly/daily/weekly)                          │
│         ▼                                                               │
│  ┌─────────────────┐                                                   │
│  │  Execute Query  │                                                   │
│  │  (Background)   │                                                   │
│  └────────┬────────┘                                                   │
│           │                                                             │
│           ▼                                                             │
│  ┌─────────────────┐      ┌─────────────────┐                          │
│  │ Search for new  │─────>│ Compare with    │                          │
│  │ results         │      │ previous run    │                          │
│  └─────────────────┘      └────────┬────────┘                          │
│                                    │                                    │
│           ┌────────────────────────┼────────────────────────┐          │
│           │                        │                        │          │
│           ▼                        ▼                        ▼          │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    │
│  │  New Results    │    │  No Changes     │    │  Webhook        │    │
│  │  Found          │    │  (Skip notify)  │    │  Notification   │    │
│  └────────┬────────┘    └─────────────────┘    └─────────────────┘    │
│           │                                              │              │
│           └──────────────────────────────────────────────┘              │
│                                    │                                    │
│                                    ▼                                    │
│                          ┌─────────────────┐                           │
│                          │ Update          │                           │
│                          │ last_run_at     │                           │
│                          └─────────────────┘                           │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Request/Response Models

```
MonitorCreate                      Monitor
┌──────────────────────────┐      ┌──────────────────────────┐
│ query: str (required)    │      │ monitor_id: str          │
│ cadence: Cadence         │ ───> │ query: str               │
│   hourly|daily|weekly    │      │ cadence: Cadence         │
│ metadata: dict?          │      │ status: Status           │
│ webhook_url: str?        │      │   active|paused|deleted  │
└──────────────────────────┘      │ created_at: datetime     │
                                  │ last_run_at: datetime?   │
                                  │ webhook_url: str?        │
                                  └──────────────────────────┘
```

## Cadence Options

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        MONITOR CADENCE OPTIONS                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────┐                                                          │
│  │  HOURLY  │  Runs every hour at :00                                  │
│  │          │  Use for: Breaking news, stock prices                    │
│  └──────────┘                                                          │
│                                                                         │
│  ┌──────────┐                                                          │
│  │  DAILY   │  Runs once per day at configured time                    │
│  │          │  Use for: News digests, daily reports                    │
│  └──────────┘                                                          │
│                                                                         │
│  ┌──────────┐                                                          │
│  │  WEEKLY  │  Runs once per week                                      │
│  │          │  Use for: Weekly summaries, trend analysis               │
│  └──────────┘                                                          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```
