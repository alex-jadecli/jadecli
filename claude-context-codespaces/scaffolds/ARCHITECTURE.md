# ARCHITECTURE.md

<!-- @meta version: 1.0 | format: claude-code-optimized | diagrams: ascii -->

---

## Entity Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              JADECLI SYSTEM                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐                   │
│  │   Context   │────▶│    Cache    │────▶│    Trees    │                   │
│  │   Files     │     │   (JSON)    │     │    (MD)     │                   │
│  └─────────────┘     └─────────────┘     └─────────────┘                   │
│        │                   │                   │                            │
│        ▼                   ▼                   ▼                            │
│  ┌─────────────────────────────────────────────────────┐                   │
│  │                    INDEX LAYER                       │                   │
│  │  mono_indexed_appends/                               │                   │
│  │  ├── 001_*.md  ├── 002_*.md  ├── NNN_*.md           │                   │
│  └─────────────────────────────────────────────────────┘                   │
│                            │                                                │
│                            ▼                                                │
│  ┌─────────────────────────────────────────────────────┐                   │
│  │                   CLAUDE.md                          │                   │
│  │  @section: system | paths | tools | shell | git     │                   │
│  │            terminal | claude-code | context          │                   │
│  └─────────────────────────────────────────────────────┘                   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Entity Definitions

```
┌──────────────────┐
│ ContextFile      │
├──────────────────┤
│ path: Path       │
│ type: enum       │
│   system-info    │
│   config-summary │
│   dotfiles       │
│ updated: datetime│
│ size: int        │
└──────────────────┘

┌──────────────────┐
│ TreeCache        │
├──────────────────┤
│ path: Path       │
│ hash: str[32]    │
│ timestamp: int   │
│ ttl_hours: int   │
└──────────────────┘

┌──────────────────┐
│ TreeFile         │
├──────────────────┤
│ dirname: str     │
│ path: Path       │
│ depth: int       │
│ generated: dt    │
│ content: str     │
└──────────────────┘

┌──────────────────┐
│ IndexedAppend    │
├──────────────────┤
│ id: int[3]       │
│ slug: str        │
│ created: datetime│
│ content: str     │
│ refs: list[int]  │
└──────────────────┘

┌──────────────────┐
│ Section          │
├──────────────────┤
│ name: str        │
│ marker: str      │
│ content: str     │
│ line_start: int  │
│ line_end: int    │
└──────────────────┘
```

---

## Relationships

```
ContextFile ──1:N──▶ Section
     │
     └──────1:1──▶ TreeCache

TreeCache ──1:N──▶ TreeFile

IndexedAppend ──N:M──▶ IndexedAppend (refs)
     │
     └──────N:1──▶ Section
```

---

## Sequence: Tree Generation

```
┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐
│ User   │     │ Script │     │ Cache  │     │ tree   │     │ Output │
└───┬────┘     └───┬────┘     └───┬────┘     └───┬────┘     └───┬────┘
    │              │              │              │              │
    │ run -a -f    │              │              │              │
    ├─────────────▶│              │              │              │
    │              │              │              │              │
    │              │ check cache  │              │              │
    │              ├─────────────▶│              │              │
    │              │              │              │              │
    │              │◀── miss ─────┤              │              │
    │              │              │              │              │
    │              │ tree -L 4    │              │              │
    │              ├──────────────┼─────────────▶│              │
    │              │              │              │              │
    │              │◀─────────────┼── stdout ────┤              │
    │              │              │              │              │
    │              │ write md     │              │              │
    │              ├──────────────┼──────────────┼─────────────▶│
    │              │              │              │              │
    │              │ update cache │              │              │
    │              ├─────────────▶│              │              │
    │              │              │              │              │
    │◀── done ─────┤              │              │              │
    │              │              │              │              │
```

---

## Sequence: Context Gather (Parallel)

```
┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐
│  Main  │     │ Agent1 │     │ Agent2 │     │ Agent3 │     │ Output │
│        │     │ SysInfo│     │ Config │     │Dotfiles│     │        │
└───┬────┘     └───┬────┘     └───┬────┘     └───┬────┘     └───┬────┘
    │              │              │              │              │
    │ spawn        │              │              │              │
    ├─────────────▶│              │              │              │
    ├──────────────┼─────────────▶│              │              │
    ├──────────────┼──────────────┼─────────────▶│              │
    │              │              │              │              │
    │              │ uname, lscpu │              │              │
    │              ├──────────────┼──────────────┼─────────────▶│
    │              │              │              │              │
    │              │              │ read configs │              │
    │              │              ├──────────────┼─────────────▶│
    │              │              │              │              │
    │              │              │              │ read dotfiles│
    │              │              │              ├─────────────▶│
    │              │              │              │              │
    │◀── results ──┤              │              │              │
    │◀─────────────┼── results ───┤              │              │
    │◀─────────────┼──────────────┼── results ───┤              │
    │              │              │              │              │
```

---

## Sequence: Mono-Indexed Append

```
┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐
│ Claude │     │ Index  │     │ Append │     │ CLAUDE │
│  Code  │     │ Dir    │     │ File   │     │  .md   │
└───┬────┘     └───┬────┘     └───┬────┘     └───┬────┘
    │              │              │              │
    │ new context  │              │              │
    ├─────────────▶│              │              │
    │              │              │              │
    │              │ next_id()    │              │
    │              ├─────────────▶│              │
    │              │              │              │
    │              │◀── 007 ──────┤              │
    │              │              │              │
    │              │ write        │              │
    │              │ 007_slug.md  │              │
    │              ├─────────────▶│              │
    │              │              │              │
    │              │ update refs  │              │
    │              ├──────────────┼─────────────▶│
    │              │              │              │
    │◀── ack ──────┤              │              │
    │              │              │              │
```

---

## File Structure

```
jadecli/
├── CLAUDE.md                    # Terse project context
├── scaffolds/
│   ├── ARCHITECTURE.md          # This file
│   └── mono_indexed_appends/
│       ├── _index.json          # {"next_id": N, "entries": [...]}
│       ├── 001_system.md        # First append
│       ├── 002_config.md        # Second append
│       └── NNN_slug.md          # Pattern: {id:03d}_{slug}.md
├── context/
│   ├── system-info.md
│   ├── config-summary.md
│   └── dotfiles-summary.md
├── trees/
│   ├── INDEX.md
│   └── *.md                     # 60 tree files
└── generate_trees.zsh           # Cached tree generator
```

---

## Section Markers

Claude Code Edit Metadata format:

```markdown
<!-- @meta version: X.Y | updated: YYYY-MM-DD | format: type -->

<!-- @section: name -->
## Heading

Content...

<!-- @endsection -->
```

Pattern for targeting edits:
- `@section: X` marks start boundary
- `---` or `@endsection` marks end boundary
- Grep: `<!-- @section: (\w+) -->` to list sections
