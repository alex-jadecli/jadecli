# /pr-chain - Complete PR Review Workflow

Skill: pr-chain
Description: Run the complete PR review chain from task completion to PR ready

## Trigger

Run when:
- A taskmaster task is marked complete
- Developer requests PR review
- Before creating a pull request

## Workflow Chain

```
Task Done → Diagnostics → CodeRabbit → Fix → PR Ready
```

## Steps

### 1. Pre-flight Checks

Before running the chain, verify:
- [ ] Git working directory is clean (or has intentional changes)
- [ ] CodeRabbit CLI is installed and authenticated
- [ ] All changes are staged or committed

```bash
# Check git status
git status --short

# Verify CodeRabbit
coderabbit --version
coderabbit auth status
```

### 2. Run Local Diagnostics (/pr-review-local)

Run the build process with priority diagnostics:

```python
from jadecli.build import run_build

result = run_build(
    include_tests=True,
    include_coderabbit=False,  # Separate step
)

if not result.should_proceed:
    # Fix CRITICAL issues first
    print(result.summary)
```

Key checks:
- 🚨 CRITICAL: Security issues, hardcoded secrets → MUST FIX
- ⚠️ HIGH: Type errors, architecture violations → SHOULD FIX
- 📋 MEDIUM: Code style issues → OPTIONAL
- 💡 LOW: Suggestions → INFORMATIONAL

### 3. Run CodeRabbit Review (/pr-coderabbit-claude-local)

After local diagnostics pass:

```bash
# Review uncommitted changes
coderabbit review uncommitted --plain

# Or review committed changes against base branch
coderabbit review committed --base main --plain
```

Parse findings and prioritize:
- CRITICAL/HIGH → Fix before PR
- MEDIUM/LOW → Document or defer

### 4. Auto-Fix Loop

For fixable issues, iterate:

```python
from jadecli.workflows import CodeRabbitChain

chain = CodeRabbitChain(auto_fix=True, max_fix_iterations=3)
result = chain.run_chain(scope="uncommitted")

if result.auto_fixes_applied > 0:
    print(f"Applied {result.auto_fixes_applied} auto-fixes")

if result.manual_fixes_needed > 0:
    print(f"Manual fixes needed: {result.manual_fixes_needed}")
```

### 5. Final Verification

Before creating PR:

```bash
# Run tests
pytest -v --tb=short

# Final CodeRabbit check
coderabbit review uncommitted --plain

# Verify conventional commit
git log --oneline -1
```

### 6. Create PR (if all checks pass)

```bash
# Create commit with conventional message
git commit -m "feat(scope): description

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"

# Push and create PR
git push -u origin HEAD
gh pr create --title "feat(scope): description" --body "..."
```

## Quick Commands

| Command | Description |
|---------|-------------|
| `/pr-chain` | Run complete workflow |
| `/pr-review-local` | Local diagnostics only |
| `/pr-coderabbit` | CodeRabbit review only |
| `/pr-fix` | Run auto-fix iteration |
| `/pr-ready` | Final verification |

## Integration with Taskmaster

When a taskmaster task completes:

```python
from jadecli.workflows import TaskmasterIntegration

integration = TaskmasterIntegration()

# Notify task completion (triggers review chain)
result = integration.notify_task_complete(
    task_id="123",
    task_subject="Add user authentication",
    files_changed=["src/auth.py", "tests/test_auth.py"],
)

# Get next steps
for step in result["next_steps"]:
    print(f"→ {step}")
```

## Configuration

The workflow respects these configurations:

### .coderabbit.yaml
- Review focus areas
- Severity thresholds
- Ignore paths

### jadecli/build/diagnostics.py
- Priority levels
- Blocking rules
- Auto-fix options

### .claude/hooks/
- Pre-commit diagnostics
- Tool setup automation

## Example Session

```
> Task #42 "Add payment webhook" marked complete

🔍 Running pre-commit diagnostics...
✅ 3 Python files checked
📋 2 style issues (auto-fixable)
✅ No critical issues

🔍 Running CodeRabbit review...
⚠️ HIGH: Missing signature verification in webhook handler
💡 LOW: Consider adding retry logic

🔧 Applying auto-fixes...
✅ 2 style issues fixed

📝 Manual fix needed: Add HMAC signature verification
[Claude fixes the issue]

🔍 Re-running review...
✅ All issues resolved

✅ Ready for PR!
→ Run: git commit -m "feat(payments): add webhook handler"
→ Run: gh pr create
```

## Error Handling

| Error | Resolution |
|-------|------------|
| CodeRabbit not installed | Runs `.claude/hooks/ensure-tools.py` |
| Not authenticated | Checks `CODERABBIT_API_KEY` in `.env` |
| Review timeout | Reduce scope or retry |
| CRITICAL issues | Must fix before proceeding |
