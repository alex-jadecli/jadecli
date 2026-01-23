# TDD Cycle - Autopilot RED-GREEN-COMMIT

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           AUTOPILOT TDD CYCLE                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌──────────────┐                                                          │
│   │              │                                                          │
│   │   FEATURE    │  "Users can login with email and password"               │
│   │    SPEC      │                                                          │
│   │              │                                                          │
│   └──────┬───────┘                                                          │
│          │                                                                  │
│          ▼                                                                  │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │                                                                     │  │
│   │  ╔═══════════╗      ╔═══════════╗      ╔═══════════╗              │  │
│   │  ║           ║      ║           ║      ║           ║              │  │
│   │  ║    RED    ║─────►║   GREEN   ║─────►║  COMMIT   ║              │  │
│   │  ║           ║      ║           ║      ║           ║              │  │
│   │  ╚═══════════╝      ╚═══════════╝      ╚═══════════╝              │  │
│   │       │                   │                   │                    │  │
│   │       │                   │                   │                    │  │
│   │       ▼                   ▼                   ▼                    │  │
│   │  ┌─────────┐        ┌─────────┐        ┌─────────────┐            │  │
│   │  │ Write   │        │ Write   │        │ Conventional│            │  │
│   │  │ Failing │        │ Minimum │        │   Commit    │            │  │
│   │  │  Test   │        │  Code   │        │  Message    │            │  │
│   │  └─────────┘        └─────────┘        └─────────────┘            │  │
│   │       │                   │                   │                    │  │
│   │       ▼                   ▼                   ▼                    │  │
│   │  ┌─────────┐        ┌─────────┐        ┌─────────────┐            │  │
│   │  │test_*.py│        │ *.py    │        │test(scope): │            │  │
│   │  │@tdd_red │        │ pass    │        │feat(scope): │            │  │
│   │  └─────────┘        └─────────┘        └─────────────┘            │  │
│   │                                               │                    │  │
│   └───────────────────────────────────────────────┼────────────────────┘  │
│                                                   │                       │
│                                                   ▼                       │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │                       OPTIONAL REVIEW                               │  │
│   │  ┌─────────────────────────────────────────────────────────────┐   │  │
│   │  │                    CodeRabbit CLI                            │   │  │
│   │  │                                                              │   │  │
│   │  │  $ coderabbit review uncommitted                             │   │  │
│   │  │                                                              │   │  │
│   │  │  ┌────────────┐  ┌────────────┐  ┌────────────┐             │   │  │
│   │  │  │ CRITICAL   │  │   HIGH     │  │   MEDIUM   │             │   │  │
│   │  │  │  Issues    │  │  Issues    │  │  Issues    │             │   │  │
│   │  │  └────────────┘  └────────────┘  └────────────┘             │   │  │
│   │  │                                                              │   │  │
│   │  └──────────────────────────────────────────────────────────────┘   │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │                       ITERATION CHECK                               │  │
│   │                                                                     │  │
│   │    Tests Pass?  ────────► YES ────────► ✓ CYCLE COMPLETE            │  │
│   │         │                                                           │  │
│   │         │ NO                                                        │  │
│   │         ▼                                                           │  │
│   │    iterations < max_iterations?                                     │  │
│   │         │                                                           │  │
│   │         │ YES                                                       │  │
│   │         ▼                                                           │  │
│   │    ╔═══════════════════════════════════════╗                        │  │
│   │    ║   Return to RED phase (next test)    ║                        │  │
│   │    ╚═══════════════════════════════════════╝                        │  │
│   │                                                                     │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

                           PHASE DETAILS

┌──────────────────────────────────────────────────────────────────────────────┐
│  RED PHASE (RedPhase)                                                        │
├──────────────────────────────────────────────────────────────────────────────┤
│  Input:  feature_name, test_description                                      │
│  Output: TestResult(test_file_path, test_content, expected_error)            │
│                                                                              │
│  Creates:                                                                    │
│  - tests/test_{feature_name}.py                                              │
│  - Includes entity frontmatter                                               │
│  - Imports non-existent module (should fail)                                 │
│  - @pytest.mark.tdd_red marker                                               │
└──────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│  GREEN PHASE (GreenPhase)                                                    │
├──────────────────────────────────────────────────────────────────────────────┤
│  Input:  feature_name, test_file_path, failing_test_output                   │
│  Output: ImplResult(impl_file_path, impl_content)                            │
│                                                                              │
│  Creates:                                                                    │
│  - {feature_name}.py                                                         │
│  - MINIMUM implementation to pass tests                                      │
│  - Includes entity frontmatter with callers                                  │
└──────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│  COMMIT PHASE (CommitPhase)                                                  │
├──────────────────────────────────────────────────────────────────────────────┤
│  Input:  feature_name, phase_completed, files_changed                        │
│  Output: CommitResult(commit_message, commit_hash, files_committed)          │
│                                                                              │
│  Generates:                                                                  │
│  - RED phase  → test(scope): add failing tests for {feature}                 │
│  - GREEN phase → feat(scope): implement {feature} to pass tests              │
│  - Includes Co-Authored-By: Claude Opus 4.5                                  │
└──────────────────────────────────────────────────────────────────────────────┘

                           MCP LEAN MODE

┌──────────────────────────────────────────────────────────────────────────────┐
│  MODE COMPARISON                                                             │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  FULL MODE                     LEAN MODE                    MINIMAL MODE     │
│  ─────────                     ─────────                    ────────────     │
│  All 20 tools                  9 essential tools            3 core tools     │
│  ~9,950 tokens                 ~5,300 tokens                ~2,050 tokens    │
│  0% reduction                  ~50% reduction               ~80% reduction   │
│                                                                              │
│  Tools loaded:                 Tools loaded:                Tools loaded:    │
│  • Read                        • Read                       • Read           │
│  • Write                       • Write                      • Write          │
│  • Edit                        • Edit                       • Bash           │
│  • Bash                        • Bash                                        │
│  • Glob                        • Glob                                        │
│  • Grep                        • Grep                                        │
│  • Task                        • Task                                        │
│  • TaskList                    • TaskList                                    │
│  • TaskUpdate                  • TaskUpdate                                  │
│  • TaskCreate                                                                │
│  • TaskGet                                                                   │
│  • TaskOutput                                                                │
│  • WebSearch                                                                 │
│  • WebFetch                                                                  │
│  • NotebookEdit                                                              │
│  • EnterPlanMode                                                             │
│  • ExitPlanMode                                                              │
│  • AskUserQuestion                                                           │
│  • Skill                                                                     │
│  • KillShell                                                                 │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘

                           CODERABBIT INTEGRATION

┌──────────────────────────────────────────────────────────────────────────────┐
│  INTEGRATION FLOW                                                            │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  AutopilotCycle(enable_review=True)                                          │
│         │                                                                    │
│         ▼                                                                    │
│  ┌────────────────────────────┐                                              │
│  │ CodeRabbitReview()         │                                              │
│  │ • _verify_installation()   │  Check: coderabbit --version                 │
│  │ • run_review(scope)        │  Run: coderabbit review uncommitted          │
│  │ • get_review_summary()     │  Parse: findings, severity counts            │
│  └────────────────────────────┘                                              │
│         │                                                                    │
│         ▼                                                                    │
│  ┌────────────────────────────┐                                              │
│  │ ReviewResult               │                                              │
│  │ • success: bool            │                                              │
│  │ • findings: list           │                                              │
│  │ • severity_counts: dict    │                                              │
│  │ • has_critical: bool       │                                              │
│  │ • has_blocking: bool       │                                              │
│  └────────────────────────────┘                                              │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```
