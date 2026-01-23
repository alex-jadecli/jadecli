---
origin: codespaces
origin_repo: alex-jadecli/jadecli-codespaces
disconnected_at: 2026-01-22
type: context
---

# Dotfiles Configuration Summary

> Generated: 2026-01-22

---

## Overview

Two configuration sources:
1. **Live** (`~/.zshrc`, `~/.gitconfig`) - Production configs
2. **Chezmoi** (`~/dotfiles/`) - Reproducible source at github.com/agent2task/dotfiles

---

## 1. Shell Configuration

### ~/.zshrc (480 lines)

**Plugins (Optimized - 4 only):**
```zsh
plugins=(git zsh-autosuggestions zsh-syntax-highlighting fzf)
# Removed: docker, kubectl, npm, python, rust, golang (mise handles)
```

**Key Aliases:**
```zsh
# AI Tools
alias cc='claude'
alias assist='claude-assist'
alias gemini='gem'

# Modern Replacements
alias cat='batcat'
alias fd='fdfind'
alias lg='lazygit'
alias top='btop'

# Git Shortcuts
alias g='git'
alias gs='git status'
alias ga='git add'
alias gc='git commit'
alias gp='git push'
alias gl='git log --oneline'

# Agents (jarvis-tmux-mcp)
alias jarvis='...'
alias banner='...'
alias ultron='...'
alias rufus='...'
alias piper='...'
alias rocket='...'
```

**WSL Fixes:**
```zsh
# Cross-filesystem TMPDIR fix
export TMPDIR="$HOME/.cache/tmp"

# Windows Path additions
export PATH="$PATH:/mnt/c/Users/.../Code/bin"
export PATH="$PATH:/mnt/c/Windows/System32"

# Clipboard keybindings
bindkey -s '^C' 'clip.exe'
bindkey -s '^V' 'powershell.exe Get-Clipboard'
```

**Functions:**
- `mkcd()` - Make and cd into directory
- `extract()` - Universal archive extraction
- `serve()` - Quick HTTP server
- `startws()` / `openws()` - Claude Code workspace

---

## 2. Git Configuration

### ~/.gitconfig (74 lines)

**Multi-Profile Setup:**
```gitconfig
[user]
    name = alexzh-august
    email = ...

[includeIf "gitdir:~/projects/alex-jobfinder/"]
    path = ~/.gitconfig-alex-jobfinder

[includeIf "gitdir:~/defi-data-collection/"]
    path = ~/.gitconfig-alexzh-august
```

**Core Settings:**
```gitconfig
[core]
    editor = code --wait
    autocrlf = false

[push]
    default = simple
    autoSetupRemote = true

[pull]
    rebase = false

[init]
    defaultBranch = main

[http]
    postBuffer = 536870912  # 512MB
```

### Global .gitignore (54 patterns)

```
# OS
.DS_Store
Thumbs.db

# Editors
.idea/
.vscode/
*.swp

# Environment
.env
.env.local
.env.*.local

# Languages
__pycache__/
.venv/
node_modules/
```

---

## 3. Claude Code (~/.claude/)

### Rules (7 files, 856 lines)

| Rule | Purpose |
|------|---------|
| `architecture-sync.md` | Schema/Model/CLI coherence |
| `ralph-wigum-feature-dev.md` | RALPH WIGUM methodology |
| `ralph-wigum-phases-reference.md` | Phase specs + token budgets |
| `claude-assist-usage.md` | PostgreSQL memory system |
| `security.md` | OWASP Top 10, secrets |
| `performance.md` | Data structures, N+1 |
| `shell-preferences.md` | Always use zsh |

### Commands (6 skills)

| Command | Purpose |
|---------|---------|
| `/commit` | Conventional commit |
| `/test` | Test generation |
| `/sec` | Security review |
| `/perf` | Performance analysis |
| `/db` | Database queries |
| `/docs` | Documentation lookup |

### Settings (~/.claude/settings.json)

```json
{
  "permissions": {
    "allow": ["Read", "Write", "Edit", "Glob", "Grep", "Bash", "Task"],
    "deny": ["rm -rf", "sudo", ".env", ".ssh/id_*"]
  },
  "maxTurns": 50,
  "maxBudgetUsd": 5,
  "confirmBeforeEachTool": false
}
```

### Plugins

- **ralph-loop** - Autonomous TDD loops
- **taskmaster** - 46 commands, 3 agents

---

## 4. Chezmoi (~/dotfiles/)

### Repository

```
github.com/agent2task/dotfiles
```

### Managed Files

```
dot_zshrc           → ~/.zshrc
dot_gitconfig.tmpl  → ~/.gitconfig (templated)
dot_gitignore_global → ~/.gitignore_global
dot_config/
  starship/starship.toml
  tmux/tmux.conf
  gemini/settings.json
  ollama/modelfiles/
  crewai/templates/
```

### Template Variables

```toml
# .chezmoi.toml
[data]
    name = "{{ promptString "Git name" }}"
    email = "{{ promptString "Git email" }}"
```

### Run-Once Scripts

- `run_once_install-packages.sh.tmpl` - System packages
- `run_once_after_setup-dragonfly.sh.tmpl` - Cache setup

---

## 5. Tool Configs

### Tmux (~/.config/tmux/tmux.conf)

```tmux
# Prefix
set -g prefix C-a

# Mouse + History
set -g mouse on
set -g history-limit 50000

# Splits (vim-style)
bind | split-window -h
bind - split-window -v
bind h select-pane -L
bind j select-pane -D
bind k select-pane -U
bind l select-pane -R

# Theme (TokyoNight)
set -g status-bg "#1a1b26"
set -g status-fg "#c0caf5"
```

### Gemini CLI (~/.config/gemini/settings.json)

```json
{
  "model": "gemini-2.5-pro",
  "codeExecution": { "enabled": true, "sandbox": "docker" },
  "tools": {
    "shell": { "enabled": true, "requireConfirmation": true },
    "fileEdit": { "enabled": true },
    "webFetch": { "enabled": true },
    "googleSearch": { "enabled": true }
  },
  "maxTokens": 1000000
}
```

---

## 6. Key Differences: Live vs Chezmoi

| Aspect | Live (~/) | Chezmoi (~/dotfiles/) |
|--------|-----------|----------------------|
| **zsh plugins** | 4 (optimized) | 13 (traditional) |
| **git editor** | VS Code | neovim |
| **git pull** | merge | rebase |
| **git diff** | default | delta (side-by-side) |
| **prompt** | monochrome | colorful |
| **agent aliases** | Yes | No |
| **WSL fixes** | Yes | Partial |

---

## 7. Summary

| Category | Status |
|----------|--------|
| **Shell** | Heavily customized zsh + oh-my-zsh |
| **Git** | Multi-account with includeIf |
| **Claude** | Full rule + command + plugin setup |
| **Terminal** | Ghostty (Dracula, transparent) |
| **Prompt** | Starship (minimalist) |
| **Multiplexer** | tmux (vim-style, C-a prefix) |
| **Dotfiles** | Chezmoi-managed (github sync) |
