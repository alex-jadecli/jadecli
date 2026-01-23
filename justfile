# ---
# entity_id: jadecli-justfile
# entity_name: JadeCLI Justfile
# entity_type_id: config
# entity_path: justfile
# entity_language: just
# entity_state: active
# entity_created: 2026-01-22T22:00:00Z
# entity_actors: [dev, claude]
# ---

# JadeCLI Justfile - Modern task runner
# Usage: just <recipe>

# Default recipe
default:
    @just --list

# ==========================================================================
# Setup
# ==========================================================================

# Install production dependencies
install:
    uv sync --no-dev

# Install development dependencies
install-dev:
    uv sync
    uv pip install -e ".[dev]"

# Full development setup
setup: install-dev
    uv run pre-commit install

# ==========================================================================
# Build
# ==========================================================================

# Build the package
build:
    uv build

# Build wheel only
build-wheel:
    uv build --wheel

# ==========================================================================
# Quality
# ==========================================================================

# Run linter
lint:
    uv run ruff check .

# Run linter with auto-fix
lint-fix:
    uv run ruff check --fix .

# Format code
format:
    uv run ruff format .

# Check formatting
format-check:
    uv run ruff format --check .

# Run type checker
typecheck:
    uv run mypy jadecli/

# Run all checks
check: lint format-check typecheck

# Fix all auto-fixable issues
fix: lint-fix format

# ==========================================================================
# Testing
# ==========================================================================

# Run tests
test:
    uv run pytest

# Run tests with coverage
test-cov:
    uv run pytest --cov=jadecli --cov-report=term-missing

# Run tests fast (no coverage, stop on first failure)
test-fast:
    uv run pytest -x -q

# ==========================================================================
# Diagnostics & Review
# ==========================================================================

# Run diagnostics
diagnostics:
    uv run python -m jadecli.build.diagnostics

# Run local PR review
review-local:
    uv run python -m jadecli.workflows.coderabbit_chain review-local

# ==========================================================================
# Cleanup
# ==========================================================================

# Clean build artifacts
clean:
    rm -rf build/ dist/ *.egg-info/
    rm -rf .pytest_cache/ .mypy_cache/ .ruff_cache/
    rm -rf htmlcov/ .coverage
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# Clean everything including venv
clean-all: clean
    rm -rf .venv/

# ==========================================================================
# CI
# ==========================================================================

# Run CI pipeline
ci: install-dev check test

# ==========================================================================
# Version
# ==========================================================================

# Show current version
version:
    @uv run python -c "import jadecli; print(jadecli.__version__)" 2>/dev/null || echo "0.1.0"
