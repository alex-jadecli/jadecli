---
entity_id: diagram-tdd-workflow
entity_name: TDD Workflow Sequence
entity_type_id: document
entity_path: diagrams/sequences/tdd_workflow.md
entity_language: markdown
entity_state: active
entity_created: 2026-01-22T19:00:00Z
entity_exports: []
entity_dependencies: [tests, entity_store, parallel_api]
entity_actors: [dev, claude]
---

# TDD Workflow: Red-Green-Refactor

## Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      TDD CYCLE                                          │
│                                                                         │
│         ┌───────────┐                                                  │
│         │    RED    │ ◄───── Write failing test first                  │
│         │  (Fail)   │                                                  │
│         └─────┬─────┘                                                  │
│               │                                                         │
│               ▼                                                         │
│         ┌───────────┐                                                  │
│         │   GREEN   │ ◄───── Write minimum code to pass                │
│         │  (Pass)   │                                                  │
│         └─────┬─────┘                                                  │
│               │                                                         │
│               ▼                                                         │
│         ┌───────────┐                                                  │
│         │ REFACTOR  │ ◄───── Improve code, keep tests green            │
│         │ (Improve) │                                                  │
│         └─────┬─────┘                                                  │
│               │                                                         │
│               └─────────────────────────► Back to RED                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Detailed Sequence

```
  Developer        Claude          Tests           Code           Git
      │               │               │               │             │
      │  "Add X"      │               │               │             │
      │──────────────>│               │               │             │
      │               │               │               │             │
      │               │  ┌─────────────────────────────────────────┐
      │               │  │           RED PHASE                     │
      │               │  └─────────────────────────────────────────┘
      │               │               │               │             │
      │               │  Write test   │               │             │
      │               │  with @tdd_red│               │             │
      │               │──────────────>│               │             │
      │               │               │               │             │
      │               │  pytest       │               │             │
      │               │──────────────>│               │             │
      │               │               │               │             │
      │               │  FAIL ✗       │               │             │
      │               │<──────────────│               │             │
      │               │               │               │             │
      │               │  ┌─────────────────────────────────────────┐
      │               │  │           GREEN PHASE                   │
      │               │  └─────────────────────────────────────────┘
      │               │               │               │             │
      │               │  Write impl   │               │             │
      │               │───────────────────────────────>│             │
      │               │               │               │             │
      │               │  pytest       │               │             │
      │               │──────────────>│               │             │
      │               │               │               │             │
      │               │  PASS ✓       │               │             │
      │               │<──────────────│               │             │
      │               │               │               │             │
      │               │  Update marker│               │             │
      │               │  @tdd_green   │               │             │
      │               │──────────────>│               │             │
      │               │               │               │             │
      │               │  ┌─────────────────────────────────────────┐
      │               │  │           REFACTOR PHASE                │
      │               │  └─────────────────────────────────────────┘
      │               │               │               │             │
      │               │  Improve code │               │             │
      │               │───────────────────────────────>│             │
      │               │               │               │             │
      │               │  pytest       │               │             │
      │               │──────────────>│               │             │
      │               │               │               │             │
      │               │  PASS ✓       │               │             │
      │               │<──────────────│               │             │
      │               │               │               │             │
      │               │  git commit   │               │             │
      │               │────────────────────────────────────────────>│
      │               │               │               │             │
      │  "Done ✓"     │               │               │             │
      │<──────────────│               │               │             │
      │               │               │               │             │
```

## Test Organization

```
tests/
├── conftest.py ─────────────────► Shared fixtures, markers
│
├── parallel_api/
│   ├── __init__.py
│   ├── models/
│   │   ├── test_extract.py ─────► tests parallel_api/models/extract.py
│   │   ├── test_search.py ──────► tests parallel_api/models/search.py
│   │   ├── test_monitor.py ─────► tests parallel_api/models/monitor.py
│   │   ├── test_tasks.py ───────► tests parallel_api/models/tasks.py
│   │   └── test_findall.py ─────► tests parallel_api/models/findall.py
│   ├── clients/
│   │   └── test_async_client.py ► tests parallel_api/clients/async_client.py
│   ├── test_fastapi_app.py ─────► tests parallel_api/fastapi_app.py
│   └── test_mcp_server.py ──────► tests parallel_api/mcp_server.py
│
└── entity_store/
    ├── test_frontmatter.py ─────► tests entity_store/frontmatter.py
    ├── test_visualize.py ───────► tests entity_store/visualize.py
    └── parsers/
        ├── test_python_parser.py
        └── test_typescript_parser.py
```

## Pytest Markers

```python
# TDD Phase Markers
@pytest.mark.tdd_red      # Expected to fail (write test first)
@pytest.mark.tdd_green    # Should pass (implementation done)
@pytest.mark.tdd_refactor # Optimization phase

# Test Type Markers
@pytest.mark.unit         # Fast, no external deps
@pytest.mark.integration  # Requires API keys
@pytest.mark.slow         # > 5 seconds

# Run specific phases:
pytest -m tdd_red         # Only red phase tests
pytest -m tdd_green       # Only green phase tests
pytest -m "not slow"      # Skip slow tests
```

## Frontmatter Caching

```
Test File                          Cache Entry
┌────────────────────────┐         ┌────────────────────────┐
│ # ---                  │         │ {                      │
│ # entity_id: test-x    │         │   "entity_id": "test-x"│
│ # entity_test_coverage:│   ───>  │   "coverage": ["x.py"],│
│ #   - x.py             │         │   "tdd_phase": "green",│
│ # entity_tdd_cycle:    │         │   "last_run": "...",   │
│ #   red-green-refactor │         │   "passed": true       │
│ # ---                  │         │ }                      │
└────────────────────────┘         └────────────────────────┘
                                           │
                                           ▼
                                  .entity-cache/tests/
```

## Integration with Entity Store

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    ENTITY-TEST RELATIONSHIP                             │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   Source Entity                    Test Entity                          │
│   ┌──────────────────┐             ┌──────────────────┐                │
│   │ entity_id:       │             │ entity_id:       │                │
│   │  module-search   │◄───────────►│  test-search     │                │
│   │                  │             │                  │                │
│   │ entity_callers:  │             │ entity_test_     │                │
│   │  [test-search]   │             │ coverage:        │                │
│   │                  │             │  [module-search] │                │
│   └──────────────────┘             └──────────────────┘                │
│                                                                         │
│   When source changes ──► Run associated tests                          │
│   When test fails ──► Source needs fixing                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## CI/CD Integration

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CI/CD PIPELINE                                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                │
│  │   Commit    │───>│   GitHub    │───>│   Actions   │                │
│  │   Push      │    │   PR        │    │   Workflow  │                │
│  └─────────────┘    └─────────────┘    └──────┬──────┘                │
│                                               │                         │
│                     ┌─────────────────────────┴─────────────────────┐  │
│                     │                                               │  │
│                     ▼                                               ▼  │
│            ┌─────────────────┐                      ┌─────────────────┐│
│            │ pytest -m unit  │                      │ pytest          ││
│            │ (fast checks)   │                      │ --cov=parallel  ││
│            └────────┬────────┘                      └────────┬────────┘│
│                     │                                        │         │
│                     ▼                                        ▼         │
│            ┌─────────────────┐                      ┌─────────────────┐│
│            │  All Pass? ✓    │                      │ Coverage > 80%? ││
│            └────────┬────────┘                      └────────┬────────┘│
│                     │                                        │         │
│                     └────────────────────────────────────────┘         │
│                                        │                               │
│                                        ▼                               │
│                               ┌─────────────────┐                      │
│                               │   Merge Ready   │                      │
│                               └─────────────────┘                      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```
