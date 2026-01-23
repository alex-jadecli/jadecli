---
title: "jade-ide Research Framework"
project: jadecli
session: claude/research-vscode-fork-1hrvL
date: 2026-01-23
status: active
hardware:
  vram: 11GB
  ram: 128GB
  cpu_threads: 24
  host_os: Windows 10
  guest_os: Ubuntu 26.04 (WSL2)
---

# JADE-IDE Research Framework

## Executive Summary

This document tracks research for **jade-ide** (VSCode fork) and **jade-cli** (Claude Code compatible CLI), targeting commercial-grade deployment with enterprise dotfiles management.

## Quick Links

| Document | Purpose |
|----------|---------|
| [unmodified_prompt.md](./unmodified_prompt.md) | Original research prompt |
| [init.sh](./init.sh) | Multi-agent research orchestration |
| [2604-research-append-progress.txt](./2604-research-append-progress.txt) | Live research progress log |

---

## 1. VSCode Fork Landscape (2025-2026)

### 1.1 Major Players

| IDE | Developer | Architecture | Key Innovation |
|-----|-----------|--------------|----------------|
| **Cursor** | Anysphere | VSCode fork | RAG codebase indexing, 272k context |
| **Kiro** | AWS | Code OSS fork | Spec-driven development |
| **Windsurf** | Codeium | VSCode fork | Cascade multi-file edits |
| **Zed** | Zed Industries | Native Rust | GPU-accelerated, ACP pioneer |
| **Gemini Code** | Google | VSCode extension | Deep Google Cloud integration |

### 1.2 Why Fork (Not Extend)

VSCode's extension API is deliberately constrained:
- Cannot modify core editor UI/UX
- Limited access to full codebase context
- No control over distribution/branding
- Extension sandboxing limits AI integration depth

**Cursor's approach:** Fork entire VSCode, modify Electron layer, add proprietary AI backbone.

### 1.3 Implications for jade-ide

1. **Must fork Code OSS** (not VSCode) for licensing compliance
2. **ACP support essential** for agent portability
3. **Consider Kiro's spec-driven model** for enterprise customers
4. **Address Electron overhead** with performance optimizations

---

## 2. Agent Client Protocol (ACP)

### 2.1 Overview

ACP is an open standard (Google + Zed) enabling any AI agent to integrate with any IDE.

```
┌─────────────────────────────────────────────────────────────┐
│                        IDE / Editor                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │   Zed    │  │ JetBrains│  │  Neovim  │  │  Emacs   │    │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘    │
│       │             │             │             │           │
│       └─────────────┴─────────────┴─────────────┘           │
│                          │                                   │
│                    ACP Protocol                              │
│                   (JSON-RPC/stdio)                           │
│                          │                                   │
│       ┌─────────────┬────┴────┬─────────────┐               │
│       │             │         │             │               │
│  ┌────┴────┐  ┌────┴────┐  ┌─┴───────┐  ┌─┴───────┐       │
│  │  Goose  │  │ Claude  │  │ Gemini  │  │  jade   │       │
│  │  Agent  │  │  Agent  │  │  Agent  │  │  Agent  │       │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘       │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Technical Details

- **Transport:** JSON-RPC over stdio
- **Reuses:** MCP (Model Context Protocol) specifications
- **Text Format:** Markdown-based
- **Libraries:** TypeScript and Rust implementations available

### 2.3 Supported Environments

- Zed (native)
- JetBrains IDEs (coming)
- Neovim (via CodeCompanion, avante.nvim)
- Emacs (via agent-shell.el)
- Claude (via Zed SDK adapter)

---

## 3. Dotfiles Hierarchy (4-Layer Model)

### 3.1 Architecture

```
Priority (highest to lowest):
┌───────────────────────────────────────────────────────────┐
│ Layer 4: GitHub Org Shared Templates                       │
│ github.com/<org>/claude-dotfiles/                          │
│ └── templates/ (reusable rules, commands, hooks)          │
├───────────────────────────────────────────────────────────┤
│ Layer 3: Enterprise IT Configs                             │
│ Managed via: MDM, Vault, 1Password Business               │
│ └── Policies: SSO, audit logging, data residency          │
├───────────────────────────────────────────────────────────┤
│ Layer 2: Project-Specific                                  │
│ ~/<org>/<repo>/.claude/                                   │
│ └── CLAUDE.md, rules/, commands/, hooks/                  │
├───────────────────────────────────────────────────────────┤
│ Layer 1: Engineer Personal                                 │
│ ~/.claude/                                                │
│ └── settings.json, personal rules, custom commands        │
└───────────────────────────────────────────────────────────┘
```

### 3.2 Configuration Resolution

1. Load Layer 1 (personal defaults)
2. Overlay Layer 2 (project overrides)
3. Apply Layer 3 (enterprise policies - mandatory)
4. Inject Layer 4 (shared templates as needed)

### 3.3 Chezmoi Integration

```toml
# ~/.config/chezmoi/chezmoi.toml
[data]
    org = "jade-corp"
    team = "platform"
    env = "dev"

[data.claude]
    api_tier = "enterprise"
    mcp_enabled = true
```

```
# ~/.local/share/chezmoi/dot_claude/
├── settings.json.tmpl          # Templated with {{ .org }}
├── rules/
│   ├── security.md             # Static
│   └── team-{{ .team }}.md.tmpl # Per-team rules
└── hooks/
    └── pre-commit.sh.tmpl
```

---

## 4. Ubuntu 26.04 WSL2 Environment

### 4.1 Hardware Utilization

| Resource | Allocation | Configuration |
|----------|------------|---------------|
| VRAM | 11GB | Full GPU passthrough for Ollama |
| RAM | 128GB | WSL memory limit: 64GB recommended |
| CPU | 24 threads | All cores available to WSL |

### 4.2 WSL2 Configuration

```ini
# %USERPROFILE%\.wslconfig
[wsl2]
memory=64GB
processors=24
swap=8GB
localhostForwarding=true

[experimental]
autoMemoryReclaim=gradual
sparseVhd=true
```

### 4.3 GPU Passthrough

```bash
# Verify CUDA in WSL
nvidia-smi
# Install CUDA toolkit (WSL-specific)
sudo apt install nvidia-cuda-toolkit
```

---

## 5. Package Management Strategy

### 5.1 Recommended Stack

| Tool | Purpose | Install |
|------|---------|---------|
| **mise** | Polyglot runtime manager | `curl https://mise.run \| sh` |
| **uv** | Python package manager | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **pnpm** | Node package manager | `mise install pnpm` |
| **chezmoi** | Dotfiles manager | `mise install chezmoi` |

### 5.2 Anti-Patterns to Avoid

- ❌ Using apt for development tools (stale versions)
- ❌ Global pip install (conflicts)
- ❌ nvm for Node (slow, mise is faster)
- ❌ Manual PATH management
- ❌ Storing secrets in dotfiles

### 5.3 Recommended Patterns

- ✅ mise for all runtimes (node, python, go, rust)
- ✅ uv for Python (10-100x faster than pip)
- ✅ chezmoi for dotfiles (templating, encryption)
- ✅ 1Password CLI / Vault for secrets
- ✅ direnv for project-specific env vars

---

## 6. Ollama Local Setup (11GB VRAM)

### 6.1 Recommended Models

| Model | Size | VRAM | Use Case |
|-------|------|------|----------|
| deepseek-coder:6.7b-instruct-q4_K_M | 4GB | ~5GB | Code completion |
| codellama:13b-instruct-q4_K_M | 7GB | ~9GB | Code generation |
| qwen2.5-coder:7b-instruct-q4_K_M | 4GB | ~5GB | Multi-language |
| mistral:7b-instruct-q4_K_M | 4GB | ~5GB | General assistant |

### 6.2 Modelfile Example

```dockerfile
# ~/.ollama/models/jade-coder
FROM deepseek-coder:6.7b-instruct-q4_K_M

PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER num_ctx 8192

SYSTEM """
You are jade-coder, an AI assistant specialized in:
- TypeScript/JavaScript (VSCode extension development)
- Rust (performance-critical components)
- Python (tooling and automation)
Follow jade-ide coding standards and patterns.
"""
```

### 6.3 MCP Bridge for Claude Code

```json
// ~/.claude/settings.json
{
  "mcpServers": {
    "ollama": {
      "command": "npx",
      "args": ["@anthropic/mcp-ollama-bridge"],
      "env": {
        "OLLAMA_HOST": "http://localhost:11434"
      }
    }
  }
}
```

---

## 7. Research Agents (In Progress)

| Agent | Status | Output |
|-------|--------|--------|
| ubuntu-2604 | 🔄 Running | WSL2 optimization, CUDA setup |
| chezmoi-org | 🔄 Running | Organizational dotfiles patterns |
| ollama-local | 🔄 Running | GPU optimization, model selection |
| claude-dotfiles | 🔄 Running | 4-layer hierarchy implementation |
| enterprise-config | 🔄 Running | SSO, audit, compliance |
| git-culture | 🔄 Running | AI team workflows |

Check progress: `tail -f 2604-research-append-progress.txt`

---

## 8. Next Steps

1. [ ] Review parallel agent findings
2. [ ] Synthesize into jade-ide architecture doc
3. [ ] Create jade-cli specification
4. [ ] Design dotfiles hierarchy implementation
5. [ ] Set up Ubuntu 26.04 development environment
6. [ ] Initialize jade-ide repository structure

---

## Sources

### VSCode Fork Architecture
- [Forked by Cursor: Hidden Cost of VS Code Fragmentation](https://dev.to/pullflow/forked-by-cursor-the-hidden-cost-of-vs-code-fragmentation-4p1)
- [Why Cursor, Windsurf fork VS Code](https://blogs.eclipse.org/post/thomas-froment/why-cursor-windsurf-and-co-fork-vs-code-shouldnt)
- [Cursor Alternatives 2026](https://www.builder.io/blog/cursor-alternatives-2026)

### Agent Client Protocol
- [Intro to ACP (Goose)](https://block.github.io/goose/blog/2025/10/24/intro-to-agent-client-protocol-acp/)
- [Zed ACP Documentation](https://zed.dev/acp)
- [JetBrains AI ACP Support](https://www.jetbrains.com/help/ai-assistant/acp.html)
- [Google/Zed ACP Announcement](https://www.theregister.com/2025/08/28/google_zed_acp/)

### Kiro IDE
- [AWS Kiro: Spec-Driven AI IDE](https://thenewstack.io/aws-kiro-testing-an-ai-ide-with-a-spec-driven-approach/)
- [Kiro Official](https://kiro.dev/)
- [Kiro InfoQ Coverage](https://www.infoq.com/news/2025/08/aws-kiro-spec-driven-agent/)

### AI Agent Protocols
- [AI Agent Protocols 2026 Guide](https://www.ruh.ai/blogs/ai-agent-protocols-2026-complete-guide)
- [Top AI Agent Protocols](https://getstream.io/blog/ai-agent-protocols/)
