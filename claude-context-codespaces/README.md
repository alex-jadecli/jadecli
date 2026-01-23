---
origin: codespaces
origin_repo: alex-jadecli/jadecli-codespaces
origin_description: Shared Codespace for Claude agent collaboration
disconnected_at: 2026-01-22
status: local-only
searchable: true
---

# Claude Context Codespaces

Context files and scaffolds for Claude agent collaboration, originally from `alex-jadecli/jadecli-codespaces`.

## Structure

```
claude-context-codespaces/
├── context/              # Agent context files
│   ├── system-info.md    # Hardware/OS info
│   ├── config-summary.md # ~/.config summary
│   └── dotfiles-summary.md
├── trees/                # Directory tree cache (24h TTL)
│   ├── INDEX.md          # Directory index
│   └── *.md              # 60+ tree files
├── scaffolds/            # Code templates
│   └── mono_indexed_appends/
└── generate_trees.zsh    # Tree generation script
```

## Usage

```bash
# Generate/refresh trees
./generate_trees.zsh -a      # Generate all (cached)
./generate_trees.zsh -a -f   # Force refresh

# Search for codespace files
grep -r "origin: codespaces" --include="*.md"
```

## Finding These Files

All files from the original codespaces repo have frontmatter:

```yaml
---
origin: codespaces
---
```

Search with: `grep -l "origin: codespaces" **/*.md`
