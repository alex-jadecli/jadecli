# /dev-claude-task-assist (alias: /tm)

Quick task status, context check, and next action recommendations for developers.

> **Index**: See `.claude/taskmaster-index.json` for all 46 commands + 3 agents with stable aliases (tm1-tm46, tma1-tma3).

## Instructions

When this command is invoked, perform the following checklist quickly and interactively:

### 1. Session State Check
- [ ] Identify current working directory and git branch
- [ ] Check for uncommitted changes (staged/unstaged)
- [ ] Note last commit message and time

### 2. Context Cache Check
- [ ] Read any `.entity-cache/` for recently indexed entities
- [ ] Check `context/sessions/` for current session notes
- [ ] Scan frontmatter of recently modified files for entity relationships

### 3. Task Status (Taskmaster Integration)
Execute and display results from taskmaster if available:

```
/taskmaster:project-status   # Overall project health
/taskmaster:list-tasks       # Current task list
/taskmaster:next-task        # Recommended next task
```

### 4. Output Format

Print a rich, terminal-friendly summary using this format:

```
╔══════════════════════════════════════════════════════════════════════╗
║                     🎯 TASK MASTER STATUS                            ║
╠══════════════════════════════════════════════════════════════════════╣
║ Branch: main │ Uncommitted: 3 files │ Last: feat(tests): add TDD...  ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  📋 ACTIVE TASKS                                                     ║
║  ┌────┬───────────────────────────────────┬──────────┬─────────┐    ║
║  │ ID │ Task                              │ Status   │ Owner   │    ║
║  ├────┼───────────────────────────────────┼──────────┼─────────┤    ║
║  │ 1  │ Implement search endpoint         │ ✅ done  │ claude  │    ║
║  │ 2  │ Add extract API tests             │ 🔄 wip   │ dev     │    ║
║  │ 3  │ Create monitor diagrams           │ ⏳ todo  │ -       │    ║
║  └────┴───────────────────────────────────┴──────────┴─────────┘    ║
║                                                                      ║
║  📊 PROGRESS: ████████████░░░░░░░░ 60% (3/5 tasks)                  ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║  🔮 RECOMMENDED NEXT ACTIONS                                         ║
║  ──────────────────────────────────────────────────────────────────  ║
║  1. Complete task #2: Add extract API tests                          ║
║  2. Run: pytest tests/parallel_api/ -v                               ║
║  3. Commit changes before starting task #3                           ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║  🛠️  AVAILABLE TM COMMANDS                                           ║
║  ──────────────────────────────────────────────────────────────────  ║
║  /tm status      │ Show this summary                                 ║
║  /tm list        │ List all tasks with details                       ║
║  /tm next        │ Get next recommended task                         ║
║  /tm add <desc>  │ Add a new task                                    ║
║  /tm done <id>   │ Mark task as complete                             ║
║  /tm wip <id>    │ Mark task as in progress                          ║
║  /tm context     │ Show cached entity context                        ║
║  /tm deps <id>   │ Show task dependencies                            ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
```

### 5. Quick Context Hints

If entity cache exists, also show:
- Recently modified entities (last 5)
- Entities with breaking change risk
- Test coverage gaps

### 6. Recommendations Logic

Generate "next action" recommendations based on:

1. **Uncommitted work?** → Suggest commit first
2. **Failing tests?** → Suggest fix tests
3. **Task in WIP?** → Suggest completing it
4. **All tasks done?** → Suggest next feature or refactor
5. **Missing test coverage?** → Suggest writing tests
6. **Breaking changes detected?** → Suggest review dependencies

### 7. Shell Alias Setup

Generate aliases from the stable index:

```zsh
# Generate all taskmaster aliases (tm1-tm46, tma1-tma3)
python scripts/generate-tm-aliases.py >> ~/.zshrc

# Or source from a separate file:
python scripts/generate-tm-aliases.py > ~/.zshrc.d/taskmaster-aliases.zsh
```

**Quick reference aliases (from .claude/taskmaster-index.json):**

| Alias | Command | Description |
|-------|---------|-------------|
| `tm` | /dev-claude-task-assist | This dashboard |
| `tmh` | /taskmaster:help | Help |
| `tml` | /taskmaster:list-tasks | List tasks |
| `tmn` | /taskmaster:next-task | Next task |
| `tms` | /taskmaster:project-status | Status |
| `tmd` | /taskmaster:to-done | Mark done |
| `tmw` | /taskmaster:to-in-progress | Mark WIP |
| `tma` | /taskmaster:add-task | Add task |
| `tm1`-`tm46` | Indexed commands | See index |
| `tma1`-`tma3` | Indexed agents | See index |

**Index is append-only** - validated by pre-commit hook to protect aliases.

## Response Style

- Be concise and actionable
- Use ASCII box drawing for visual structure
- Include emoji for quick visual scanning
- Show percentages and progress bars where helpful
- Keep response under 50 lines for quick scanning
- If taskmaster plugin not available, use built-in TaskList tool instead

## Example Invocation

```
> /tm
```

or

```
> /dev-claude-task-assist
```

## Integration with Entity Store

When checking context, look for:
- `entity_tdd_cycle` markers (red/green/refactor phase)
- `entity_test_coverage` to identify untested code
- `entity_breaking_change_risk` for high-risk changes
- `entity_dependencies` to understand impact of changes

## Fallback Behavior

If taskmaster plugin is not installed:
1. Use built-in `TaskList` and `TaskGet` tools
2. Check git status for work state
3. Scan test files for TDD markers
4. Provide recommendations based on available data
