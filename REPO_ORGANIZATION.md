# Repository Organization Recommendation

> Generated with Graphite workflow analysis

## Current State

| Location | Owner | Status | Description |
|----------|-------|--------|-------------|
| `alex-jadecli/jadecli-codespaces` | User | 1 repo | "Shared Codespace for Claude agent collaboration" |
| `jadecli` org | Org | 0 repos | Empty organization |
| `/home/zhouk-ai/jadecli/` | Local | 5 commits | Main package (no remote) |

## Recommended Split

### 1. `jadecli/jadecli` (Organization - Main Package)

**Purpose:** Core CLI library and development toolkit

**Contents:**
```
jadecli/jadecli/
├── jadecli/              # Main package
│   ├── __init__.py
│   ├── cli.py            # Click CLI entry point
│   ├── settings.py       # Pydantic-settings config
│   ├── cache/            # Topic-based LRU cache
│   ├── build/            # Diagnostics & build process
│   ├── workflows/        # CodeRabbit, taskmaster, release
│   └── plugins/          # Context7, code-refactoring
├── autopilot/            # Autonomous TDD module
├── tests/                # Test suites
├── .claude/              # Claude Code config
│   ├── hooks/            # ensure-tools, pre-commit-diagnostics
│   ├── commands/         # pr-chain
│   └── skills/           # pr-workflow-chain
├── pyproject.toml        # UV package config
├── Makefile              # Build targets
├── justfile              # Just runner
├── .env.template         # Environment template
└── README.md
```

**Rationale:**
- Reusable library for any jade-* project
- Published to PyPI as `jadecli`
- Org ownership for team collaboration

---

### 2. `alex-jadecli/jadecli-codespaces` (User - Codespace Environment)

**Purpose:** Shared development environment for Claude agent collaboration

**Contents:**
```
jadecli-codespaces/
├── .devcontainer/        # Codespace configuration
│   ├── devcontainer.json
│   ├── Dockerfile
│   └── postCreate.sh
├── .github/
│   └── codespaces/       # Codespace prebuilds
├── context/              # Agent context files
│   ├── system-info.md
│   ├── config-summary.md
│   └── dotfiles-summary.md
├── trees/                # Directory tree cache
│   ├── INDEX.md
│   └── *.md
├── scaffolds/            # Project templates
│   └── mono_indexed_appends/
├── entity-store/         # MCP entity server
│   └── mcp_server.py
├── agents/               # Multi-agent configs
│   ├── jarvis.yml
│   └── collaboration.yml
├── generate_trees.zsh    # Tree generation script
└── README.md
```

**Rationale:**
- Codespace-specific (not a library)
- Agent collaboration setup
- Context/knowledge persistence
- User-owned for personal customization

---

## Migration Plan

### Phase 1: Create jadecli org repo
```bash
# Create repo in org
gh repo create jadecli/jadecli --public --description "Modern development toolkit with AI-first workflows"

# Add remote to local
git remote add origin https://github.com/jadecli/jadecli.git

# Push existing commits
git push -u origin main
```

### Phase 2: Move codespace content
```bash
# Files to move to jadecli-codespaces:
mv context/ ../jadecli-codespaces/
mv trees/ ../jadecli-codespaces/
mv scaffolds/ ../jadecli-codespaces/
mv generate_trees.zsh ../jadecli-codespaces/

# Commit in jadecli-codespaces
cd ../jadecli-codespaces
git add -A
git commit -m "feat: add codespace context and scaffolds"
git push
```

### Phase 3: Update dependencies
```bash
# jadecli-codespaces should depend on jadecli
# In jadecli-codespaces/pyproject.toml or requirements.txt:
jadecli>=0.1.0
```

---

## Graphite Stack View

```
main
 └── feat/repo-organization (this branch)
      ├── jadecli/jadecli (org repo)
      └── alex-jadecli/jadecli-codespaces (user repo)
```

## Decision Summary

| Content | Goes To | Reason |
|---------|---------|--------|
| `jadecli/` package | jadecli/jadecli | Reusable library |
| `autopilot/` | jadecli/jadecli | Core TDD module |
| `tests/` | jadecli/jadecli | Package tests |
| `.claude/` hooks | jadecli/jadecli | Package tooling |
| `context/` | jadecli-codespaces | Agent knowledge |
| `trees/` | jadecli-codespaces | Codespace cache |
| `scaffolds/` | jadecli-codespaces | Templates |
| `generate_trees.zsh` | jadecli-codespaces | Codespace script |
| `diagrams/` | jadecli/jadecli | Architecture docs |
| `premigration/` | Archive/delete | One-time migration |
