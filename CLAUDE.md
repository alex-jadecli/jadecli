# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Session Context (Jan 22, 2026)

This session created the `jadecli` project folder after:
1. Fixed Claude Code hook configuration errors
2. Created merged AI-optimized dotfiles repo at https://github.com/agent2task/dotfiles
3. Added configs for Gemini CLI, Codex CLI, Ollama, CrewAI
4. Fixed WSL TMPDIR cross-filesystem issues for plugin installs
5. Installed taskmaster plugin (46 commands, 3 agents)

---

## Home Directory Overview (~/)

### Development Projects

| Directory | Purpose | Tech Stack |
|-----------|---------|------------|
| **jadecli/** | New project (this folder) | TBD |
| **claude-assist/** | Central brain for Claude Code workflows | Python 3.12+, PostgreSQL, Pydantic, FastAPI |
| **jarvis-tmux-mcp/** | FastMCP server with autonomous agents | Python 3.13, FastMCP 2.x, Textual, LanceDB |
| **defi-data-collection/** | DeFi data collection & trading platform | Python 3.11+, FastAPI, Databricks, Kafka |
| **toad-repo/** | TUI framework for AI/agent applications | Python, Textual, LangGraph, PostgreSQL |
| **dotfiles/** | Chezmoi-managed dotfiles | Shell, chezmoi |

### Configuration Directories

| Directory | Purpose |
|-----------|---------|
| **~/.claude/** | Claude Code config (settings, plugins, rules, hooks) |
| **~/.config/** | XDG app configs (ghostty, tmux, starship, nvim) |
| **~/.local/** | User binaries (mise, uv, zoxide) and tool data |
| **~/.cache/** | 7.5GB cache (uv 6.2GB, pip, pre-commit) |

### Empty/Placeholder

| Directory | Notes |
|-----------|-------|
| **~/projects/** | Contains alex-jobfinder, alexzh-august (empty) |
| **~/work/** | Same structure as projects (empty) |

---

## Key Tool Configs (~/.claude/)

### Rules (7 policy documents, 856 lines)
- **architecture-sync.md** - Schema/model/CLI/docs coherence
- **ralph-wigum-*.md** - RALPH WIGUM methodology (R-A-L-P-H W-I-G-U-M phases)
- **claude-assist-usage.md** - PostgreSQL memory system guidelines
- **security.md** - OWASP checks, secrets blocking
- **performance.md** - Data structures, N+1 avoidance
- **shell-preferences.md** - Always use zsh

### Commands (6 skills)
`/commit`, `/test`, `/sec`, `/perf`, `/db`, `/docs`

### Plugins Installed
- **ralph-loop** - Autonomous TDD loops
- **taskmaster** - Task management (46 commands, 3 agents)

### MCP Servers
- PostgreSQL at `localhost:5433/claude_memory`
- Sequential-Thinking server

---

## Development Environment

### Package Managers
- **uv** - Python packages (6.2GB cache)
- **mise** - Polyglot tools (1.3GB: go, node, python, rust, etc.)
- **npm** - Node packages

### Installed Tools (via mise)
bat, bun, delta, direnv, fd, fzf, go, jq, just, lazygit, node, pre-commit, python, ripgrep, rust, starship, uv, yq, zoxide

### Shell Environment
- **Shell**: zsh with oh-my-zsh
- **Prompt**: Starship (minimalist monochrome)
- **Terminal**: Ghostty (Dracula theme, 0.88 opacity, vim splits)
- **Multiplexer**: tmux (C-a prefix)

### Editor
- **VS Code** with Ghostty Dark theme, glass effect (0.90 opacity)
- **Neovim** available

### Rust Setup
- Toolchain: 1.92.0-x86_64-unknown-linux-gnu
- Global tools: delta, tokei
- Not primary language for this workspace

---

## Claude-Assist Integration

The user has a sophisticated PostgreSQL-backed memory system:

```bash
# Database
docker compose -f ~/claude-assist/docker/docker-compose.yml up -d

# CLI
claude-assist              # TUI
da db status              # Check database
da memory search "query"  # BM25 full-text search
da session list           # View sessions
da decision list          # View decisions
```

### Key Tables
sessions, commits, decisions, tasks, ralph_loops, ralph_iterations, knowledge_base

---

## JARVIS-TMUX-MCP

FastMCP server for multi-client AI support:

```bash
cd ~/jarvis-tmux-mcp
just run          # Start server
just test         # Run tests
```

### Agents Available
Banner, Friday, Piper, Rocket, Rufus, Ultron

---

## Dotfiles (chezmoi)

```bash
chezmoi diff      # Preview changes
chezmoi apply     # Apply dotfiles
chezmoi add FILE  # Track new file
```

### Key Mappings
- `dot_` → becomes `.`
- `executable_` → chmod +x
- `.tmpl` → template with {{ .variable }}

---

## WSL Considerations

TMPDIR fix for cross-filesystem issues (already applied):
```bash
export TMPDIR="$HOME/.cache/tmp"
```

This prevents `EXDEV: cross-device link not permitted` errors when installing plugins.

---

## AI Tools Available

| Tool | Command | Notes |
|------|---------|-------|
| Claude Code | `claude` | Primary AI assistant |
| Gemini CLI | `gem` | Free 1M context, 60 req/min |
| Ollama | `ollama run llama3.2` | Local LLMs |
| CrewAI | `crewai` | Multi-agent orchestration |

### Custom Ollama Models
After running `ollama-setup`:
- `coder` - Coding assistant
- `reviewer` - Code review
- `architect` - System design

---

## Taskmaster Plugin Commands

```
/taskmaster:init-project     # Initialize project
/taskmaster:list-tasks       # View tasks
/taskmaster:add-task         # Add task
/taskmaster:next-task        # Get next task
/taskmaster:project-status   # Overall status
```

### Agents
- task-orchestrator
- task-executor
- task-checker
