---
entity_id: diagram-search-sequence
entity_name: Search API Sequence Diagram
entity_type_id: document
entity_path: diagrams/parallel_api/search_sequence.md
entity_language: markdown
entity_state: active
entity_created: 2026-01-22T19:00:00Z
entity_exports: []
entity_dependencies: [parallel_api.models.search, parallel_api.clients]
entity_actors: [dev, claude, user]
entity_test_coverage: tests/parallel_api/models/test_search.py
---

# Search API Sequence Diagram

## MCP Tool Flow (Claude)

```
  Claude          MCP Server       ParallelClient     Parallel.ai
    │                 │                  │                 │
    │  parallel_search│                  │                 │
    │  (objective)    │                  │                 │
    │────────────────>│                  │                 │
    │                 │                  │                 │
    │                 │  get_client()    │                 │
    │                 │─────────────────>│                 │
    │                 │                  │                 │
    │                 │  __aenter__()    │                 │
    │                 │─────────────────>│                 │
    │                 │                  │                 │
    │                 │  search(obj)     │                 │
    │                 │─────────────────>│                 │
    │                 │                  │                 │
    │                 │                  │  POST /v1beta/  │
    │                 │                  │  search         │
    │                 │                  │────────────────>│
    │                 │                  │                 │
    │                 │                  │  SearchResponse │
    │                 │                  │<────────────────│
    │                 │                  │                 │
    │                 │  SearchResponse  │                 │
    │                 │<─────────────────│                 │
    │                 │                  │                 │
    │                 │  __aexit__()     │                 │
    │                 │─────────────────>│                 │
    │                 │                  │                 │
    │  {search_id,    │                  │                 │
    │   results,      │                  │                 │
    │   count}        │                  │                 │
    │<────────────────│                  │                 │
    │                 │                  │                 │
```

## FastAPI Endpoint Flow (Developer)

```
  Developer      FastAPI App      Dependency        ParallelClient    Parallel.ai
      │               │               │                  │                │
      │ POST          │               │                  │                │
      │ /api/search   │               │                  │                │
      │──────────────>│               │                  │                │
      │               │               │                  │                │
      │               │  get_parallel │                  │                │
      │               │  _client()    │                  │                │
      │               │──────────────>│                  │                │
      │               │               │                  │                │
      │               │  ParallelClient                  │                │
      │               │<──────────────│                  │                │
      │               │               │                  │                │
      │               │  async with client:              │                │
      │               │───────────────────────────────────>│                │
      │               │               │                  │                │
      │               │               │  search(obj, max)│                │
      │               │───────────────────────────────────>│                │
      │               │               │                  │                │
      │               │               │                  │ POST /v1beta/  │
      │               │               │                  │ search         │
      │               │               │                  │───────────────>│
      │               │               │                  │                │
      │               │               │                  │ SearchResponse │
      │               │               │                  │<───────────────│
      │               │               │                  │                │
      │               │  SearchResponse                  │                │
      │               │<───────────────────────────────────│                │
      │               │               │                  │                │
      │  JSON         │               │                  │                │
      │  {search_id,  │               │                  │                │
      │   results}    │               │                  │                │
      │<──────────────│               │                  │                │
      │               │               │                  │                │
```

## Request/Response Models

```
SearchRequest                      SearchResponse
┌─────────────────────────┐        ┌─────────────────────────┐
│ objective: str?         │        │ search_id: str          │
│ search_queries: [str]?  │  ───>  │ results: [SearchResult] │
│ mode: one-shot|agentic  │        │ warnings: [obj]?        │
│ max_results: int (1-100)│        │ usage: [obj]?           │
│ source_policy: {...}?   │        └─────────────────────────┘
│ fetch_policy: {...}?    │
└─────────────────────────┘

SearchResult
┌─────────────────────────┐
│ url: str                │
│ title: str?             │
│ publish_date: str?      │
│ excerpts: [str]?        │
└─────────────────────────┘
```

## Search Modes

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         SEARCH MODES                                     │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ONE-SHOT MODE                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │  - Single search query execution                                 │   │
│  │  - Fast results (< 5 seconds)                                   │   │
│  │  - Best for simple, direct queries                              │   │
│  │  - Lower token usage                                            │   │
│  │                                                                  │   │
│  │  Example: "latest AI news"                                      │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  AGENTIC MODE                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │  - Multi-step search with reasoning                             │   │
│  │  - Slower results (15-60 seconds)                               │   │
│  │  - Best for complex research tasks                              │   │
│  │  - Higher token usage, better results                           │   │
│  │                                                                  │   │
│  │  Example: "Compare pricing of top 5 AI coding assistants"       │   │
│  └─────────────────────────────────────────────────────────────────┘   │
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
    │  400 Bad Request│        │ 401 Unauthorized│        │ 429 Rate Limit  │
    │                 │        │                 │        │                 │
    │  Invalid params │        │  Invalid API key│        │  Retry after    │
    └─────────────────┘        └─────────────────┘        └─────────────────┘
              │                            │                            │
              ▼                            ▼                            ▼
    ┌─────────────────┐        ┌─────────────────┐        ┌─────────────────┐
    │ ValidationError │        │ HTTPStatusError │        │ HTTPStatusError │
    │ (Pydantic)      │        │ (httpx)         │        │ (httpx)         │
    └─────────────────┘        └─────────────────┘        └─────────────────┘
```
