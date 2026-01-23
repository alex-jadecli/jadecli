# /pr-chain - Complete PR Review Workflow

Run the complete PR review chain from diagnostics to PR-ready status.

## Usage

```
/pr-chain [--base <branch>] [--fix] [--submit]
```

## Options

- `--base <branch>`: Base branch for comparison (default: main)
- `--fix`: Auto-fix issues where possible
- `--submit`: Create PR after successful review

## Workflow Steps

Execute these steps in order:

### Step 1: Pre-flight Check

```bash
# Check git status
git status --short

# Ensure on feature branch
git branch --show-current
```

### Step 2: Run Local Diagnostics

Run priority-based diagnostics:

```python
from jadecli.build import run_build

result = run_build(include_tests=True, include_coderabbit=False)
print(f"Diagnostics: {result.summary}")
print(f"Blocking issues: {result.blocking_issues}")
```

Report findings by priority:
- 🚨 CRITICAL (blocking): Security, secrets
- ⚠️ HIGH (should fix): Types, architecture
- 📋 MEDIUM (optional): Style issues
- 💡 LOW (info): Suggestions

### Step 3: Run CodeRabbit Review

```bash
coderabbit review uncommitted --plain
```

Or for committed changes:

```bash
coderabbit review committed --base main --plain
```

### Step 4: Apply Fixes

For auto-fixable issues:

```bash
ruff check --fix .
```

For CodeRabbit findings, address each one:
1. Read the finding
2. Apply the fix
3. Re-run review to verify

### Step 5: Create Commit

Use conventional commit format:

```bash
git add -p  # Stage changes interactively
git commit -m "feat(scope): description

Details of changes...

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"
```

### Step 6: Final Verification

```bash
# Run tests
pytest -v

# Final review
coderabbit review uncommitted --plain

# Check commit message
git log --oneline -1
```

### Step 7: Create PR (if --submit)

```bash
git push -u origin HEAD

gh pr create \
  --title "feat(scope): description" \
  --body "## Summary
- Change 1
- Change 2

## Test Plan
- [ ] Tests pass
- [ ] CodeRabbit review passed

🤖 Generated with Claude Code"
```

## Quick Reference

| Phase | Command | Blocking |
|-------|---------|----------|
| Diagnostics | `run_build()` | CRITICAL only |
| CodeRabbit | `coderabbit review` | CRITICAL/HIGH |
| Tests | `pytest` | Failures |
| Commit | `git commit` | Invalid format |
| PR | `gh pr create` | Never |

## Example Session

```
> /pr-chain --base main --fix

🔍 Pre-flight check...
✅ On branch: feature/add-auth
✅ 3 files changed

🔍 Running diagnostics...
📋 2 style issues (auto-fixable)
✅ No blocking issues

🔧 Applying auto-fixes...
✅ Fixed 2 issues

🐰 Running CodeRabbit review...
⚠️ HIGH: Missing input validation
💡 LOW: Consider adding docstring

📝 Addressing HIGH priority issue...
[Fixes applied]

🔍 Re-running review...
✅ All issues resolved

✅ Ready for commit!
Suggested: feat(auth): add user authentication

Create commit? [Y/n]
```

## Error Recovery

| Error | Action |
|-------|--------|
| CRITICAL issues | Must fix before proceeding |
| CodeRabbit timeout | Retry with smaller scope |
| Tests fail | Fix tests, re-run chain |
| Auth expired | Re-run ensure-tools hook |
