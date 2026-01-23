---
entity_id: diagram-findall-sequence
entity_name: FindAll API Sequence Diagram
entity_type_id: document
entity_path: diagrams/parallel_api/findall_sequence.md
entity_language: markdown
entity_state: active
entity_created: 2026-01-22T19:00:00Z
entity_exports: []
entity_dependencies: [parallel_api.models.findall, parallel_api.clients]
entity_actors: [dev, claude, user]
entity_test_coverage: tests/parallel_api/models/test_findall.py
---

# FindAll API Sequence Diagram

## FindAll Run Creation Flow

```
  User/Claude     parallel_api       ParallelClient      Parallel.ai
      │               │                    │                   │
      │  findall(     │                    │                   │
      │   objective,  │                    │                   │
      │   entity_type,│                    │                   │
      │   match_limit)│                    │                   │
      │──────────────>│                    │                   │
      │               │                    │                   │
      │               │  create_findall    │                   │
      │               │  FindAllCreate(    │                   │
      │               │   objective,       │                   │
      │               │   entity_type,     │                   │
      │               │   generator,       │                   │
      │               │   conditions)      │                   │
      │               │───────────────────>│                   │
      │               │                    │                   │
      │               │                    │  POST /v1beta/    │
      │               │                    │  findall          │
      │               │                    │  Headers:         │
      │               │                    │   x-api-key       │
      │               │                    │   parallel-beta   │
      │               │                    │──────────────────>│
      │               │                    │                   │
      │               │                    │                   │ Queue search
      │               │                    │                   │ Initialize
      │               │                    │                   │ generator
      │               │                    │                   │
      │               │                    │  FindAllRun       │
      │               │                    │  {findall_id,     │
      │               │                    │   status: queued} │
      │               │                    │<──────────────────│
      │               │                    │                   │
      │               │  FindAllRun        │                   │
      │               │<───────────────────│                   │
      │               │                    │                   │
      │  {findall_id, │                    │                   │
      │   status,     │                    │                   │
      │   generator}  │                    │                   │
      │<──────────────│                    │                   │
      │               │                    │                   │
```

## FindAll Result Retrieval Flow

```
  Claude           MCP Server       ParallelClient     Parallel.ai
      │                 │                  │                 │
      │  parallel_      │                  │                 │
      │  findall_result │                  │                 │
      │  (findall_id)   │                  │                 │
      │────────────────>│                  │                 │
      │                 │                  │                 │
      │                 │  get_findall     │                 │
      │                 │  _result         │                 │
      │                 │─────────────────>│                 │
      │                 │                  │                 │
      │                 │                  │  GET /v1beta/   │
      │                 │                  │  findall/       │
      │                 │                  │  {id}/result    │
      │                 │                  │────────────────>│
      │                 │                  │                 │
      │                 │                  │  FindAllResult  │
      │                 │                  │<────────────────│
      │                 │                  │                 │
      │                 │  FindAllResult   │                 │
      │                 │<─────────────────│                 │
      │                 │                  │                 │
      │  {findall_id,   │                  │                 │
      │   matches: [    │                  │                 │
      │     {...},      │                  │                 │
      │     {...}       │                  │                 │
      │   ],            │                  │                 │
      │   total}        │                  │                 │
      │<────────────────│                  │                 │
      │                 │                  │                 │
```

## Polling for Completion Flow

```
  Developer      FastAPI App      ParallelClient    Parallel.ai
      │               │                  │                │
      │ POST          │                  │                │
      │ /api/findall  │                  │                │
      │──────────────>│                  │                │
      │               │                  │                │
      │               │ create_findall   │                │
      │               │─────────────────>│ POST /findall  │
      │               │                  │───────────────>│
      │               │                  │ queued         │
      │               │<─────────────────│<───────────────│
      │               │                  │                │
      │ {findall_id}  │                  │                │
      │<──────────────│                  │                │
      │               │                  │                │
      │  ┌────────────────────────────────────────────────┐
      │  │                POLLING LOOP                    │
      │  └────────────────────────────────────────────────┘
      │               │                  │                │
      │ GET /findall/ │                  │                │
      │ {id}/status   │                  │                │
      │──────────────>│                  │                │
      │               │ get_status       │                │
      │               │─────────────────>│ GET /status    │
      │               │                  │───────────────>│
      │               │                  │ running        │
      │               │<─────────────────│<───────────────│
      │ running       │                  │                │
      │<──────────────│                  │                │
      │               │                  │                │
      │ sleep(5s)     │                  │                │
      │               │                  │                │
      │ GET /findall/ │                  │                │
      │ {id}/status   │                  │                │
      │──────────────>│                  │                │
      │               │─────────────────>│ GET /status    │
      │               │                  │───────────────>│
      │               │                  │ completed      │
      │               │<─────────────────│<───────────────│
      │ completed     │                  │                │
      │<──────────────│                  │                │
      │               │                  │                │
      │ GET /findall/ │                  │                │
      │ {id}/result   │                  │                │
      │──────────────>│                  │                │
      │               │ get_result       │                │
      │               │─────────────────>│ GET /result    │
      │               │                  │───────────────>│
      │               │                  │ {matches:[...]}│
      │               │<─────────────────│<───────────────│
      │ {matches}     │                  │                │
      │<──────────────│                  │                │
      │               │                  │                │
```

## Request/Response Models

```
FindAllCreate                        FindAllRun
┌────────────────────────────┐      ┌────────────────────────────┐
│ objective: str (required)  │      │ findall_id: str            │
│ entity_type: str           │      │ status: FindAllStatusInfo  │
│   company|person|product|  │ ───> │   status: str              │
│   organization|location    │      │   is_active: bool          │
│ generator: core|advanced   │      │ generator: Generator       │
│ match_conditions: [Cond]?  │      │ created_at: datetime       │
│ match_limit: int (1-1000)  │      │ completed_at: datetime?    │
└────────────────────────────┘      └────────────────────────────┘

MatchCondition                       EntityMatch
┌────────────────────────────┐      ┌────────────────────────────┐
│ field: str                 │      │ entity_id: str             │
│ operator: str              │      │ entity_type: str           │
│   equals|contains|         │      │ name: str                  │
│   greater_than|less_than|  │      │ confidence: float (0-1)    │
│   in|not_in                │      │ data: dict                 │
│ value: str|int|list        │      │   (entity-specific fields) │
└────────────────────────────┘      └────────────────────────────┘

FindAllResult
┌────────────────────────────┐
│ findall_id: str            │
│ matches: [EntityMatch]     │
│ total_matches: int         │
│ warnings: [obj]?           │
└────────────────────────────┘
```

## Generator Comparison

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      GENERATOR OPTIONS                                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                         CORE GENERATOR                          │   │
│  ├─────────────────────────────────────────────────────────────────┤   │
│  │  Speed:      ████████████████████░░░░░░░░░░  Fast               │   │
│  │  Accuracy:   ████████████████░░░░░░░░░░░░░░  Good               │   │
│  │  Cost:       ████░░░░░░░░░░░░░░░░░░░░░░░░░░  Low                │   │
│  │                                                                  │   │
│  │  Best for:                                                       │   │
│  │  - Simple entity searches                                        │   │
│  │  - Well-defined criteria                                         │   │
│  │  - Large result sets (>100 matches)                             │   │
│  │  - Quick prototyping                                            │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                       ADVANCED GENERATOR                        │   │
│  ├─────────────────────────────────────────────────────────────────┤   │
│  │  Speed:      ████████░░░░░░░░░░░░░░░░░░░░░░  Slower             │   │
│  │  Accuracy:   ████████████████████████████░░  Excellent          │   │
│  │  Cost:       ████████████████░░░░░░░░░░░░░░  Higher             │   │
│  │                                                                  │   │
│  │  Best for:                                                       │   │
│  │  - Complex entity relationships                                  │   │
│  │  - Nuanced matching criteria                                     │   │
│  │  - High-precision requirements                                   │   │
│  │  - Production use cases                                         │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Entity Types

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        SUPPORTED ENTITY TYPES                           │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐    Fields: name, industry, location, size,           │
│  │   COMPANY    │    founded, revenue, employees, website              │
│  └──────────────┘                                                       │
│                                                                         │
│  ┌──────────────┐    Fields: name, title, company, location,           │
│  │   PERSON     │    linkedin, email, expertise                        │
│  └──────────────┘                                                       │
│                                                                         │
│  ┌──────────────┐    Fields: name, category, price, brand,             │
│  │   PRODUCT    │    features, availability                            │
│  └──────────────┘                                                       │
│                                                                         │
│  ┌──────────────┐    Fields: name, type, parent, location,             │
│  │ ORGANIZATION │    mission, size                                     │
│  └──────────────┘                                                       │
│                                                                         │
│  ┌──────────────┐    Fields: name, type, country, region,              │
│  │   LOCATION   │    coordinates, population                           │
│  └──────────────┘                                                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Match Conditions Examples

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     MATCH CONDITION EXAMPLES                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  # Find tech companies in California with >100 employees               │
│  conditions = [                                                         │
│      MatchCondition(field="industry", operator="equals",               │
│                     value="technology"),                               │
│      MatchCondition(field="location", operator="contains",             │
│                     value="California"),                               │
│      MatchCondition(field="employees", operator="greater_than",        │
│                     value=100)                                         │
│  ]                                                                      │
│                                                                         │
│  # Find people at specific companies                                   │
│  conditions = [                                                         │
│      MatchCondition(field="company", operator="in",                    │
│                     value=["Google", "Meta", "Apple"]),                │
│      MatchCondition(field="title", operator="contains",                │
│                     value="Engineer")                                  │
│  ]                                                                      │
│                                                                         │
│  # Find products in price range                                        │
│  conditions = [                                                         │
│      MatchCondition(field="price", operator="greater_than",            │
│                     value=50),                                         │
│      MatchCondition(field="price", operator="less_than",               │
│                     value=200),                                        │
│      MatchCondition(field="category", operator="equals",               │
│                     value="Electronics")                               │
│  ]                                                                      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Status State Machine

```
                        ┌──────────┐
                   ┌───>│  QUEUED  │
                   │    └────┬─────┘
                   │         │
                   │         │ Generator starts
                   │         ▼
                   │    ┌──────────┐
                   │    │ RUNNING  │
                   │    └────┬─────┘
                   │         │
         ┌─────────┼─────────┼─────────┐
         │         │         │         │
         ▼         │         ▼         ▼
   ┌──────────┐    │   ┌──────────┐ ┌──────────┐
   │COMPLETED │    │   │  FAILED  │ │ TIMEOUT  │
   │          │    │   │          │ │          │
   │ Matches  │    │   │ Error    │ │ Partial  │
   │ returned │    │   │ details  │ │ results  │
   └──────────┘    │   └──────────┘ └──────────┘
                   │
                   │ Terminal States
                   │ (is_active = false)
                   │
                   └─────────────────────────────
```
