---
entity_id: diagram-extract-sequence
entity_name: Extract API Sequence Diagram
entity_type_id: document
entity_path: diagrams/parallel_api/extract_sequence.md
entity_language: markdown
entity_state: active
entity_created: 2026-01-22T19:00:00Z
entity_exports: []
entity_dependencies: [parallel_api.models.extract, parallel_api.clients]
entity_actors: [dev, claude, user]
entity_test_coverage: tests/parallel_api/models/test_extract.py
---

# Extract API Sequence Diagram

## Content Extraction Flow

```
  User/Claude     parallel_api        ParallelClient      Parallel.ai
      │               │                    │                   │
      │  extract(     │                    │                   │
      │   urls=[...], │                    │                   │
      │   objective)  │                    │                   │
      │──────────────>│                    │                   │
      │               │                    │                   │
      │               │  Build Request     │                   │
      │               │  ExtractRequest(   │                   │
      │               │   urls=urls,       │                   │
      │               │   objective=obj)   │                   │
      │               │───────────────────>│                   │
      │               │                    │                   │
      │               │                    │  POST /v1beta/    │
      │               │                    │  extract          │
      │               │                    │  Headers:         │
      │               │                    │   x-api-key       │
      │               │                    │   parallel-beta   │
      │               │                    │──────────────────>│
      │               │                    │                   │
      │               │                    │                   │ Fetch URLs
      │               │                    │                   │ Parse HTML
      │               │                    │                   │ Extract text
      │               │                    │                   │
      │               │                    │  ExtractResponse  │
      │               │                    │<──────────────────│
      │               │                    │                   │
      │               │  Validate &        │                   │
      │               │  Parse Response    │                   │
      │               │<───────────────────│                   │
      │               │                    │                   │
      │  {extract_id, │                    │                   │
      │   results: [  │                    │                   │
      │    {url,      │                    │                   │
      │     title,    │                    │                   │
      │     excerpts} │                    │                   │
      │   ],          │                    │                   │
      │   errors: []} │                    │                   │
      │<──────────────│                    │                   │
      │               │                    │                   │
```

## Request/Response Models

```
ExtractRequest                       ExtractResponse
┌──────────────────────────┐         ┌──────────────────────────┐
│ urls: [str] (required)   │         │ extract_id: str          │
│ objective: str?          │   ───>  │ results: [ExtractResult] │
│ search_queries: [str]?   │         │ errors: [ExtractError]   │
│ fetch_policy: FetchPolicy│         │ warnings: [obj]?         │
│ excerpts: bool|Settings  │         │ usage: obj?              │
│ full_content: bool|Set.  │         └──────────────────────────┘
└──────────────────────────┘

ExtractResult                        ExtractError
┌──────────────────────────┐         ┌──────────────────────────┐
│ url: str                 │         │ url: str                 │
│ title: str?              │         │ error_type: str          │
│ excerpts: [str]?         │         │ http_status_code: int?   │
│ full_content: str?       │         │ content: str?            │
└──────────────────────────┘         └──────────────────────────┘

FetchPolicy                          ExcerptSettings
┌──────────────────────────┐         ┌──────────────────────────┐
│ max_age_seconds: int?    │         │ max_chars_per_result: int│
│ timeout_seconds: int?    │         │ max_chars_total: int?    │
│ disable_cache_fallback?  │         └──────────────────────────┘
└──────────────────────────┘
```

## Multi-URL Processing

```
  parallel_api              Parallel.ai
      │                         │
      │   Extract Request       │
      │   urls: [               │
      │     "url1",             │
      │     "url2",             │
      │     "url3"              │
      │   ]                     │
      │────────────────────────>│
      │                         │
      │                         │  ┌─────────────────────┐
      │                         │  │ Parallel Processing │
      │                         │  │                     │
      │                         │  │  url1 ──> fetch ──> │
      │                         │  │  url2 ──> fetch ──> │
      │                         │  │  url3 ──> fetch ──> │
      │                         │  │                     │
      │                         │  └─────────────────────┘
      │                         │
      │   Response:             │
      │   results: [            │
      │     {url1, success},    │
      │     {url2, success}     │
      │   ]                     │
      │   errors: [             │
      │     {url3, timeout}     │
      │   ]                     │
      │<────────────────────────│
      │                         │
```

## Caching Behavior

```
┌─────────────────────────────────────────────────────────────────────┐
│                        FETCH POLICY                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────┐                                              │
│  │ max_age_seconds  │  If cached content < max_age: use cache      │
│  │     (e.g. 600)   │  If cached content > max_age: fetch live     │
│  └──────────────────┘                                              │
│                                                                     │
│  ┌──────────────────┐                                              │
│  │ timeout_seconds  │  Max time to wait for live fetch             │
│  │     (e.g. 30)    │  On timeout: error or cache fallback         │
│  └──────────────────┘                                              │
│                                                                     │
│  ┌──────────────────┐                                              │
│  │ disable_cache_   │  true: Never use cached content              │
│  │ fallback         │  false: Use cache on fetch failure           │
│  └──────────────────┘                                              │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## Excerpt vs Full Content

```
┌─────────────────────────────────────────────────────────────────────┐
│                     CONTENT EXTRACTION MODES                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  EXCERPTS MODE (default)                                            │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  - Returns relevant text snippets                            │   │
│  │  - Optimized for objective-based extraction                  │   │
│  │  - Smaller response size, lower token usage                  │   │
│  │                                                               │   │
│  │  excerpt_settings:                                           │   │
│  │    max_chars_per_result: 1000                               │   │
│  │    max_chars_total: 10000                                   │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  FULL CONTENT MODE                                                  │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  - Returns complete page content                             │   │
│  │  - Best for comprehensive analysis                           │   │
│  │  - Larger response size, higher token usage                  │   │
│  │                                                               │   │
│  │  full_content: true                                          │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## Error Types

```
┌─────────────────────────────────────────────────────────────────────┐
│                        ERROR TYPES                                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────┐  URL fetch took too long                          │
│  │   timeout   │  (exceeded timeout_seconds)                       │
│  └─────────────┘                                                    │
│                                                                     │
│  ┌─────────────┐  Server returned 4xx/5xx                          │
│  │ http_error  │  (check http_status_code)                         │
│  └─────────────┘                                                    │
│                                                                     │
│  ┌─────────────┐  Site blocks automated access                     │
│  │  blocked    │  (robots.txt or WAF)                              │
│  └─────────────┘                                                    │
│                                                                     │
│  ┌─────────────┐  HTML couldn't be parsed                          │
│  │ parse_error │  (malformed content)                              │
│  └─────────────┘                                                    │
│                                                                     │
│  ┌─────────────┐  DNS or connection failure                        │
│  │  dns_error  │  (domain unreachable)                             │
│  └─────────────┘                                                    │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```
