# JadeCLI Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              JADECLI TOOLKIT                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      TOPIC-BASED LRU CACHE                          │   │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────────┐ │   │
│  │  │  web_search  │ │ code_analysis│ │ llm_response │ │ coderabbit │ │   │
│  │  └──────────────┘ └──────────────┘ └──────────────┘ └────────────┘ │   │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────────┐ │   │
│  │  │documentation │ │ context_save │ │ refactor_sug │ │test_results│ │   │
│  │  └──────────────┘ └──────────────┘ └──────────────┘ └────────────┘ │   │
│  │                                                                     │   │
│  │  @parallel_lru_cache(CacheTopic.CODE_ANALYSIS, ttl=3600)           │   │
│  │  def analyze(code: str) -> Result:                                  │   │
│  │      ...                                                            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    BUILD PROCESS & DIAGNOSTICS                      │   │
│  │                                                                     │   │
│  │  Priority Levels (Non-Blocking by Default):                         │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐            │   │
│  │  │ CRITICAL │  │   HIGH   │  │  MEDIUM  │  │   LOW    │            │   │
│  │  │  🚨 BLOCKS│  │ ⚠️ WARNS │  │ 📋 INFORMS│  │ 💡 OPTIONAL │         │   │
│  │  │ Security │  │Arch/Types│  │ Style    │  │ Suggest  │            │   │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘            │   │
│  │                                                                     │   │
│  │  Phases: LINT → TYPE_CHECK → ARCHITECTURE → TEST → CODERABBIT      │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      WORKFLOW CHAINS                                │   │
│  │                                                                     │   │
│  │  Taskmaster Completion Chain:                                       │   │
│  │  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐      │   │
│  │  │ Task Done│───►│Pre-Commit│───►│Diagnostics│──►│CodeRabbit│      │   │
│  │  └──────────┘    └──────────┘    └──────────┘    └──────────┘      │   │
│  │                                                                     │   │
│  │  PR Review Chain:                                                   │   │
│  │  ┌──────────────────┐    ┌─────────────────────────┐               │   │
│  │  │/pr-review-local  │───►│/pr-coderabbit-claude-local│──►PR Ready  │   │
│  │  │ (diagnostics)    │    │ (review + auto-fix)     │               │   │
│  │  └──────────────────┘    └─────────────────────────┘               │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     SEMVER RELEASE WORKFLOW                         │   │
│  │                                                                     │   │
│  │  Conventional Commits → Release Type → Version Bump → Changelog     │   │
│  │                                                                     │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐                    │   │
│  │  │BREAKING!   │  │feat: new   │  │fix: bug    │                    │   │
│  │  │  ↓         │  │  ↓         │  │  ↓         │                    │   │
│  │  │  MAJOR     │  │  MINOR     │  │  PATCH     │                    │   │
│  │  │ v1.0.0→2.0.0│ │ v1.0.0→1.1.0│ │ v1.0.0→1.0.1│                   │   │
│  │  └────────────┘  └────────────┘  └────────────┘                    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     PLUGIN INTEGRATIONS                             │   │
│  │                                                                     │   │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐     │   │
│  │  │    Context7     │  │Context-Management│  │ Code-Refactoring│    │   │
│  │  │  /context7:docs │  │ /context-save   │  │ /refactor-clean │    │   │
│  │  │ Live docs lookup│  │ /context-restore│  │ /tech-debt      │    │   │
│  │  │ MCP server      │  │ Semantic search │  │ SOLID analysis  │    │   │
│  │  └─────────────────┘  └─────────────────┘  └─────────────────┘     │   │
│  │                                                                     │   │
│  │  ┌─────────────────┐                                               │   │
│  │  │   CodeRabbit    │  Claude Code Plugin                           │   │
│  │  │/coderabbit:review│                                              │   │
│  │  │ AI code review  │                                               │   │
│  │  │ Autonomous fixes│                                               │   │
│  │  └─────────────────┘                                               │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

                        CACHE TOPIC ORGANIZATION

┌──────────────────────────────────────────────────────────────────────────────┐
│  Cache topics keep different data types isolated:                            │
│                                                                              │
│  WEB_SEARCH        - Search engine results (never mixes with code)           │
│  DOCUMENTATION     - Library docs from Context7                              │
│  CODE_ANALYSIS     - AST parsing, complexity metrics                         │
│  LLM_RESPONSE      - Parallel AI, Claude responses                           │
│  CODERABBIT        - Review findings                                         │
│  CONTEXT_RESTORE   - Saved context snapshots                                 │
│  REFACTOR_SUGGESTIONS - Tech debt items                                      │
│  BUILD_DIAGNOSTICS - Build phase results                                     │
│  TEST_RESULTS      - Test execution cache                                    │
│                                                                              │
│  Each topic has:                                                             │
│  • Independent LRU eviction                                                  │
│  • Configurable TTL                                                          │
│  • Hit/miss statistics                                                       │
│  • Thread-safe operations                                                    │
└──────────────────────────────────────────────────────────────────────────────┘

                           MCP SERVER INTEGRATION

┌──────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│  .claude/settings.json:                                                      │
│  {                                                                           │
│    "mcpServers": {                                                           │
│      "context7": {                                                           │
│        "command": "npx",                                                     │
│        "args": ["-y", "@upstash/context7-mcp@latest"]                       │
│      },                                                                      │
│      "postgres": {                                                           │
│        "command": "uvx",                                                     │
│        "args": ["mcp-server-postgres"],                                      │
│        "env": {"DATABASE_URL": "..."}                                        │
│      }                                                                       │
│    }                                                                         │
│  }                                                                           │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘

                           FOUNDATION FOR JADE-IDE/CLI

┌──────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│  This toolkit provides the foundation for:                                   │
│                                                                              │
│  jade-ide (VS Code fork):                                                    │
│  • Pre-built diagnostic integration                                          │
│  • Priority-based issue highlighting                                         │
│  • CodeRabbit panel integration                                              │
│  • Context management sidebar                                                │
│                                                                              │
│  jade-cli:                                                                   │
│  • Build process commands                                                    │
│  • Workflow chain execution                                                  │
│  • Release automation                                                        │
│  • Plugin management                                                         │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```
