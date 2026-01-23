---
title: "jade-ide GitHub Organization Architecture"
project: jadecli
date: 2026-01-23
status: draft
---

# jade-ide GitHub Organization Architecture

## 1. Organization Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        GitHub Organization: jade-ide                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         CORE PRODUCTS                                │   │
│  │                                                                      │   │
│  │   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐         │   │
│  │   │   jade-ide   │    │   jade-cli   │    │  jade-agent  │         │   │
│  │   │  (VSCode     │    │  (Standalone │    │  (AI Agent   │         │   │
│  │   │   Fork)      │◄──►│   CLI)       │◄──►│   Runtime)   │         │   │
│  │   └──────────────┘    └──────────────┘    └──────────────┘         │   │
│  │          │                   │                   │                  │   │
│  └──────────┼───────────────────┼───────────────────┼──────────────────┘   │
│             │                   │                   │                      │
│  ┌──────────┼───────────────────┼───────────────────┼──────────────────┐   │
│  │          ▼                   ▼                   ▼                  │   │
│  │                      SHARED LIBRARIES                               │   │
│  │                                                                     │   │
│  │   ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  │   │
│  │   │jade-core   │  │jade-lsp    │  │jade-mcp    │  │jade-acp    │  │   │
│  │   │(Common     │  │(Language   │  │(MCP        │  │(Agent      │  │   │
│  │   │ Utils)     │  │ Server)    │  │ Client)    │  │ Client)    │  │   │
│  │   └────────────┘  └────────────┘  └────────────┘  └────────────┘  │   │
│  │                                                                     │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         INFRASTRUCTURE                               │   │
│  │                                                                      │   │
│  │   ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐   │   │
│  │   │jade-       │  │jade-       │  │jade-       │  │jade-       │   │   │
│  │   │dotfiles    │  │actions     │  │infra       │  │docs        │   │   │
│  │   │(Chezmoi    │  │(CI/CD      │  │(Terraform  │  │(Docusaurus │   │   │
│  │   │ Templates) │  │ Workflows) │  │ IaC)       │  │ Site)      │   │   │
│  │   └────────────┘  └────────────┘  └────────────┘  └────────────┘   │   │
│  │                                                                      │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 2. Repository Structure

```
jade-ide (GitHub Organization)
│
├── 🏗️ CORE PRODUCTS
│   │
│   ├── jade-ide/                      # VSCode Fork (FORK)
│   │   ├── src/vs/                    # Core editor modifications
│   │   ├── extensions/jade-ai/        # Built-in AI extension
│   │   ├── build/                     # Custom build scripts
│   │   └── resources/                 # Branding assets
│   │
│   ├── jade-cli/                      # Standalone CLI (BUILD)
│   │   ├── src/
│   │   │   ├── commands/              # CLI commands
│   │   │   ├── agents/                # Agent orchestration
│   │   │   ├── mcp/                   # MCP client
│   │   │   └── acp/                   # ACP client
│   │   ├── tools/                     # Built-in tools
│   │   └── templates/                 # Project templates
│   │
│   └── jade-agent/                    # AI Agent Runtime (BUILD)
│       ├── src/
│       │   ├── runtime/               # Agent execution
│       │   ├── memory/                # Context management
│       │   ├── tools/                 # Tool definitions
│       │   └── protocols/             # MCP/ACP adapters
│       └── agents/                    # Pre-built agents
│
├── 📚 SHARED LIBRARIES
│   │
│   ├── jade-core/                     # Common Utilities (BUILD)
│   │   ├── src/
│   │   │   ├── config/                # Configuration loaders
│   │   │   ├── logging/               # Structured logging
│   │   │   ├── auth/                  # Authentication
│   │   │   └── utils/                 # Shared utilities
│   │   └── types/                     # TypeScript types
│   │
│   ├── jade-lsp/                      # Language Server (BUILD)
│   │   ├── src/
│   │   │   ├── server/                # LSP server
│   │   │   ├── providers/             # Completion, diagnostics
│   │   │   └── ai/                    # AI-enhanced features
│   │   └── clients/                   # IDE clients
│   │
│   ├── jade-mcp/                      # MCP Implementation (BUILD)
│   │   ├── src/
│   │   │   ├── client/                # MCP client
│   │   │   ├── server/                # MCP server SDK
│   │   │   └── transports/            # stdio, http, websocket
│   │   └── servers/                   # Built-in MCP servers
│   │
│   └── jade-acp/                      # ACP Implementation (BUILD)
│       ├── src/
│       │   ├── client/                # ACP client
│       │   ├── adapters/              # IDE adapters
│       │   └── protocol/              # ACP spec implementation
│       └── agents/                    # ACP-compatible agents
│
├── 🔧 INFRASTRUCTURE
│   │
│   ├── jade-dotfiles/                 # Chezmoi Templates (BUILD)
│   │   ├── dot_claude/                # .claude/ templates
│   │   ├── dot_config/                # .config/ templates
│   │   ├── scripts/                   # Setup scripts
│   │   └── templates/                 # Chezmoi templates
│   │
│   ├── jade-actions/                  # GitHub Actions (BUILD)
│   │   ├── actions/
│   │   │   ├── ai-review/             # AI code review
│   │   │   ├── jade-test/             # Test runner
│   │   │   └── jade-release/          # Release automation
│   │   └── workflows/                 # Reusable workflows
│   │
│   ├── jade-infra/                    # Terraform IaC (BUILD)
│   │   ├── modules/
│   │   │   ├── api-gateway/           # API infrastructure
│   │   │   ├── auth/                  # SSO/SAML
│   │   │   └── monitoring/            # Observability
│   │   └── environments/              # dev, staging, prod
│   │
│   └── jade-docs/                     # Documentation (BUILD)
│       ├── docs/
│       │   ├── getting-started/
│       │   ├── guides/
│       │   ├── api/
│       │   └── enterprise/
│       └── blog/                      # Release notes, tutorials
│
├── 🔌 EXTENSIONS & PLUGINS
│   │
│   ├── jade-marketplace/              # Plugin Registry (BUILD)
│   │   ├── api/                       # Registry API
│   │   ├── web/                       # Marketplace frontend
│   │   └── cli/                       # Plugin CLI
│   │
│   └── jade-plugins/                  # Official Plugins (BUILD)
│       ├── plugin-git/                # Git integration
│       ├── plugin-docker/             # Docker/containers
│       ├── plugin-k8s/                # Kubernetes
│       └── plugin-cloud/              # Cloud providers
│
└── 🔒 PRIVATE REPOS (Internal)
    │
    ├── jade-enterprise/               # Enterprise Features
    │   ├── sso/                       # SSO/SAML impl
    │   ├── audit/                     # Audit logging
    │   └── compliance/                # Compliance tooling
    │
    └── jade-models/                   # AI Model Configs
        ├── prompts/                   # System prompts
        ├── fine-tuning/               # Training data
        └── eval/                      # Evaluation suites
```

## 3. Package Strategy: Fork vs Build

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         PACKAGE STRATEGY MATRIX                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │                        🍴 FORK (Private)                               │ │
│  ├───────────────────────────────────────────────────────────────────────┤ │
│  │                                                                       │ │
│  │  ┌─────────────────┐                                                  │ │
│  │  │ microsoft/      │     Fork as: jade-ide/jade-ide                   │ │
│  │  │ vscode          │───► License: MIT (Code OSS base)                 │ │
│  │  │                 │     Modifications: AI integration, branding      │ │
│  │  └─────────────────┘                                                  │ │
│  │                                                                       │ │
│  │  ┌─────────────────┐                                                  │ │
│  │  │ anthropics/     │     Fork as: jade-ide/jade-claude-tools          │ │
│  │  │ claude-code     │───► License: Apache 2.0                          │ │
│  │  │ (if open)       │     Use: Reference implementation patterns       │ │
│  │  └─────────────────┘                                                  │ │
│  │                                                                       │ │
│  │  ┌─────────────────┐                                                  │ │
│  │  │ modelcontextpro │     Fork as: jade-ide/jade-mcp-spec              │ │
│  │  │ tocol/spec      │───► License: MIT                                 │ │
│  │  │                 │     Use: MCP specification reference             │ │
│  │  └─────────────────┘                                                  │ │
│  │                                                                       │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │                        🏗️ BUILD FROM SCRATCH                          │ │
│  ├───────────────────────────────────────────────────────────────────────┤ │
│  │                                                                       │ │
│  │  Core Products:                                                       │ │
│  │  ├── jade-cli          TypeScript/Rust    Claude Code compatible CLI  │ │
│  │  ├── jade-agent        TypeScript         AI agent runtime/framework  │ │
│  │  └── jade-marketplace  TypeScript/Go      Plugin registry & store     │ │
│  │                                                                       │ │
│  │  Shared Libraries:                                                    │ │
│  │  ├── jade-core         TypeScript         Common utilities, auth      │ │
│  │  ├── jade-lsp          TypeScript         Language server protocol    │ │
│  │  ├── jade-mcp          TypeScript/Rust    MCP client/server SDK       │ │
│  │  └── jade-acp          TypeScript/Rust    ACP client for portability  │ │
│  │                                                                       │ │
│  │  Infrastructure:                                                      │ │
│  │  ├── jade-dotfiles     Shell/Chezmoi      Organization dotfiles       │ │
│  │  ├── jade-actions      YAML               CI/CD workflows             │ │
│  │  ├── jade-infra        Terraform/Pulumi   Cloud infrastructure        │ │
│  │  └── jade-docs         MDX/Docusaurus     Documentation site          │ │
│  │                                                                       │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │                        📦 VENDOR (Dependencies)                        │ │
│  ├───────────────────────────────────────────────────────────────────────┤ │
│  │                                                                       │ │
│  │  Runtime:                                                             │ │
│  │  ├── electron          MIT          Desktop application framework     │ │
│  │  ├── monaco-editor     MIT          Code editor component             │ │
│  │  └── xterm.js          MIT          Terminal emulator                 │ │
│  │                                                                       │ │
│  │  AI/ML:                                                               │ │
│  │  ├── @anthropic-ai/sdk MIT          Claude API client                 │ │
│  │  ├── openai            MIT          OpenAI API client                 │ │
│  │  └── ollama-js         MIT          Ollama local models               │ │
│  │                                                                       │ │
│  │  Tooling:                                                             │ │
│  │  ├── tree-sitter       MIT          Code parsing                      │ │
│  │  ├── ripgrep           MIT          Fast code search                  │ │
│  │  └── tiktoken          MIT          Token counting                    │ │
│  │                                                                       │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 4. Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           jade-ide Data Flow                                 │
└─────────────────────────────────────────────────────────────────────────────┘

                                    User Input
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
│  ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐      │
│  │    jade-ide      │    │    jade-cli      │    │   Third-party    │      │
│  │   (Desktop)      │    │   (Terminal)     │    │   IDE (via ACP)  │      │
│  └────────┬─────────┘    └────────┬─────────┘    └────────┬─────────┘      │
│           │                       │                       │                 │
│           └───────────────────────┴───────────────────────┘                 │
│                                   │                                         │
└───────────────────────────────────┼─────────────────────────────────────────┘
                                    │
                         ┌──────────┴──────────┐
                         │   Protocol Router   │
                         │  (ACP / MCP / LSP)  │
                         └──────────┬──────────┘
                                    │
┌───────────────────────────────────┼─────────────────────────────────────────┐
│                           AGENT LAYER                                        │
│                                   │                                          │
│  ┌────────────────────────────────┴────────────────────────────────────┐    │
│  │                         jade-agent Runtime                           │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │    │
│  │  │    Memory    │  │    Tools     │  │   Planner    │              │    │
│  │  │   Manager    │  │   Registry   │  │   Engine     │              │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘              │    │
│  └─────────────────────────────┬────────────────────────────────────────┘    │
│                                │                                             │
└────────────────────────────────┼─────────────────────────────────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
                    ▼                         ▼
┌─────────────────────────────┐  ┌─────────────────────────────┐
│        MCP Servers          │  │        AI Providers          │
│  ┌───────┐  ┌───────┐      │  │  ┌───────┐  ┌───────┐       │
│  │ File  │  │ Git   │      │  │  │Claude │  │Ollama │       │
│  │System │  │       │      │  │  │  API  │  │Local  │       │
│  └───────┘  └───────┘      │  │  └───────┘  └───────┘       │
│  ┌───────┐  ┌───────┐      │  │  ┌───────┐  ┌───────┐       │
│  │ Web   │  │Docker │      │  │  │OpenAI │  │Gemini │       │
│  │Search │  │       │      │  │  │  API  │  │  API  │       │
│  └───────┘  └───────┘      │  │  └───────┘  └───────┘       │
└─────────────────────────────┘  └─────────────────────────────┘
```

## 5. Dotfiles Configuration Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    4-Layer Dotfiles Configuration Flow                       │
└─────────────────────────────────────────────────────────────────────────────┘

  Layer 4: Organization Templates (jade-dotfiles repo)
  ┌─────────────────────────────────────────────────────────────────────────┐
  │  github.com/jade-ide/jade-dotfiles/                                      │
  │  ├── templates/                 # Shared templates                       │
  │  │   ├── claude-rules/          # Security, performance rules           │
  │  │   ├── claude-commands/       # Standard commands (/commit, /test)    │
  │  │   └── mcp-servers/           # Approved MCP server configs           │
  │  └── .chezmoiexternal.toml      # Pull into user dotfiles               │
  └────────────────────────────────────────┬────────────────────────────────┘
                                           │ chezmoi external
                                           ▼
  Layer 3: Enterprise IT Policies (Managed by IT/Security)
  ┌─────────────────────────────────────────────────────────────────────────┐
  │  Deployed via MDM / Intune / Chef / Ansible                              │
  │  ├── /etc/jade/                 # System-wide policies                  │
  │  │   ├── allowed-mcp-servers    # Allowlist of MCP servers              │
  │  │   ├── blocked-tools          # Restricted tools/commands             │
  │  │   └── audit-config           # Compliance logging                    │
  │  └── Environment variables      # JADE_ENTERPRISE_CONFIG, etc.          │
  └────────────────────────────────────────┬────────────────────────────────┘
                                           │ policy merge
                                           ▼
  Layer 2: Project-Specific (~/<org>/<repo>/.claude/)
  ┌─────────────────────────────────────────────────────────────────────────┐
  │  jade-ide/jade-cli/.claude/                                              │
  │  ├── CLAUDE.md                  # Project context (git-tracked)         │
  │  ├── settings.project.json      # Project hooks, MCP servers            │
  │  ├── commands/                  # Project-specific commands             │
  │  └── hooks/                     # Pre-commit, diagnostics               │
  └────────────────────────────────────────┬────────────────────────────────┘
                                           │ project merge
                                           ▼
  Layer 1: Engineer Personal (~/.claude/)
  ┌─────────────────────────────────────────────────────────────────────────┐
  │  ~/.claude/                                                              │
  │  ├── settings.json              # Personal preferences                  │
  │  ├── commands/                  # Personal commands                     │
  │  ├── skills/                    # Personal skills                       │
  │  └── plugins/                   # Installed plugins                     │
  │                                                                         │
  │  ~/.claude.local.md             # Local overrides (gitignored)          │
  └─────────────────────────────────────────────────────────────────────────┘

                                           │
                                           ▼
                              ┌────────────────────────┐
                              │   Merged Configuration │
                              │   (Runtime Resolution) │
                              └────────────────────────┘
```

## 6. Technology Stack by Repository

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Technology Stack Matrix                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Repository        Language        Runtime       Build        Package       │
│  ───────────────────────────────────────────────────────────────────────   │
│                                                                             │
│  jade-ide          TypeScript      Electron     esbuild      pnpm          │
│                    + HTML/CSS      Node 22+     webpack                     │
│                                                                             │
│  jade-cli          TypeScript      Node 22+     tsup         pnpm          │
│                    + Rust (perf)   Bun (opt)    cargo                      │
│                                                                             │
│  jade-agent        TypeScript      Node 22+     tsup         pnpm          │
│                                    Bun (opt)                               │
│                                                                             │
│  jade-core         TypeScript      Node 22+     tsup         pnpm          │
│                                                                             │
│  jade-lsp          TypeScript      Node 22+     tsup         pnpm          │
│                                                                             │
│  jade-mcp          TypeScript      Node 22+     tsup         pnpm          │
│                    + Rust (opt)                 cargo                      │
│                                                                             │
│  jade-acp          TypeScript      Node 22+     tsup         pnpm          │
│                    + Rust                       cargo                      │
│                                                                             │
│  jade-dotfiles     Shell/TOML      chezmoi      -            chezmoi       │
│                    + Templates                                             │
│                                                                             │
│  jade-actions      YAML            GitHub       -            -             │
│                    + TypeScript    Actions                                 │
│                                                                             │
│  jade-infra        HCL/TypeScript  Terraform    -            terraform     │
│                                    Pulumi                    pulumi        │
│                                                                             │
│  jade-docs         MDX             Docusaurus   -            pnpm          │
│                    + React         Node 22+                                │
│                                                                             │
│  jade-marketplace  TypeScript      Node 22+     tsup         pnpm          │
│                    + Go (API)                   go build                   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

Development Environment:
┌─────────────────────────────────────────────────────────────────────────────┐
│  Tool                Purpose                     Version                    │
│  ───────────────────────────────────────────────────────────────────────   │
│  mise                Runtime version manager     Latest                     │
│  pnpm                Node package manager        9.x                        │
│  uv                  Python package manager      Latest                     │
│  rustup              Rust toolchain              1.92+                      │
│  docker              Containerization            Latest                     │
│  chezmoi             Dotfiles manager            Latest                     │
│  pre-commit          Git hooks                   Latest                     │
│  just                Task runner                 Latest                     │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 7. Monorepo vs Polyrepo Decision

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     RECOMMENDED: HYBRID APPROACH                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Monorepo (jade-ide/jade-platform)          Polyrepo (Individual repos)    │
│  ──────────────────────────────────         ──────────────────────────     │
│                                                                             │
│  ┌─────────────────────────────┐            ┌───────────────────────────┐  │
│  │  jade-platform/             │            │  jade-ide/jade-ide        │  │
│  │  ├── packages/              │            │  (VSCode fork - too large │  │
│  │  │   ├── jade-cli/          │            │   for monorepo)           │  │
│  │  │   ├── jade-agent/        │            └───────────────────────────┘  │
│  │  │   ├── jade-core/         │                                           │
│  │  │   ├── jade-lsp/          │            ┌───────────────────────────┐  │
│  │  │   ├── jade-mcp/          │            │  jade-ide/jade-infra      │  │
│  │  │   └── jade-acp/          │            │  (Separate deploy cycle)  │  │
│  │  ├── apps/                  │            └───────────────────────────┘  │
│  │  │   └── jade-marketplace/  │                                           │
│  │  ├── tools/                 │            ┌───────────────────────────┐  │
│  │  │   └── jade-actions/      │            │  jade-ide/jade-docs       │  │
│  │  └── pnpm-workspace.yaml    │            │  (Content contributors)   │  │
│  └─────────────────────────────┘            └───────────────────────────┘  │
│                                                                             │
│  Benefits:                                  Benefits:                       │
│  ✓ Single version of shared libs           ✓ Independent release cycles   │
│  ✓ Atomic cross-package changes            ✓ Focused CI/CD pipelines      │
│  ✓ Better AI context visibility            ✓ Clear ownership boundaries   │
│  ✓ Simplified dependency management        ✓ Smaller clone sizes          │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 8. Development Phase Roadmap

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          DEVELOPMENT PHASES                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Phase 0: Foundation (Current)                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │  [■■■■■■░░░░] 60%                                                      │ │
│  │                                                                        │ │
│  │  ✓ Research complete (VSCode forks, ACP, MCP, dotfiles)               │ │
│  │  ✓ Architecture documentation                                          │ │
│  │  → jade-dotfiles: Chezmoi templates for team                          │ │
│  │  → Development environment setup (Ubuntu 26.04 WSL2)                   │ │
│  │  → jade-platform monorepo initialization                               │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  Phase 1: Core Libraries (Q1)                                               │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │  [░░░░░░░░░░] 0%                                                       │ │
│  │                                                                        │ │
│  │  □ jade-core: Config loading, auth, logging                           │ │
│  │  □ jade-mcp: MCP client/server SDK                                    │ │
│  │  □ jade-acp: ACP client for IDE portability                           │ │
│  │  □ jade-actions: CI/CD workflows                                       │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  Phase 2: jade-cli MVP (Q2)                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │  [░░░░░░░░░░] 0%                                                       │ │
│  │                                                                        │ │
│  │  □ CLI framework with Claude Code compatibility                        │ │
│  │  □ MCP server integration                                              │ │
│  │  □ Local Ollama support                                                │ │
│  │  □ Basic agent runtime                                                 │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  Phase 3: jade-ide Alpha (Q3)                                               │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │  [░░░░░░░░░░] 0%                                                       │ │
│  │                                                                        │ │
│  │  □ Fork Code OSS (microsoft/vscode)                                    │ │
│  │  □ Integrate jade-cli as built-in extension                            │ │
│  │  □ Custom branding and UX                                              │ │
│  │  □ AI-first features (inline chat, codebase context)                   │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│  Phase 4: Enterprise & Marketplace (Q4)                                     │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │  [░░░░░░░░░░] 0%                                                       │ │
│  │                                                                        │ │
│  │  □ SSO/SAML integration                                                │ │
│  │  □ Audit logging and compliance                                        │ │
│  │  □ Plugin marketplace                                                  │ │
│  │  □ Enterprise pricing and support                                      │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 9. Key Dependencies to Audit

| Dependency | License | Risk | Notes |
|------------|---------|------|-------|
| microsoft/vscode | MIT | Medium | Fork Code OSS, not VS Code marketplace |
| electron | MIT | Low | Stable, well-maintained |
| monaco-editor | MIT | Low | Core editor, can customize |
| @anthropic-ai/sdk | MIT | Low | Official Claude SDK |
| tree-sitter | MIT | Low | Code parsing |
| ripgrep | MIT | Low | Fast search |
| chezmoi | MIT | Low | Dotfiles management |
| ollama | MIT | Low | Local models |

## 10. Next Steps

1. **Initialize jade-platform monorepo** with pnpm workspaces
2. **Create jade-dotfiles** repository with Chezmoi templates
3. **Set up Ubuntu 26.04 WSL2** development environment
4. **Fork Code OSS** into private jade-ide repository
5. **Begin jade-core** library development
