# ---
# entity_id: tests-init
# entity_name: Tests Package Init
# entity_type_id: module
# entity_path: tests/__init__.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: []
# entity_dependencies: []
# entity_callers: []
# entity_callees: []
# entity_semver_impact: patch
# ---

"""
Test suite for jadecli.

Structure:
- tests/parallel_api/models/ - Pydantic model tests
- tests/parallel_api/clients/ - HTTP client tests
- tests/parallel_api/ - FastAPI and MCP server tests
- tests/entity_store/ - Entity store tests

TDD Markers:
- @pytest.mark.tdd_red - Test written, implementation pending
- @pytest.mark.tdd_green - Implementation complete, test passing
- @pytest.mark.tdd_refactor - Refactoring phase
"""
