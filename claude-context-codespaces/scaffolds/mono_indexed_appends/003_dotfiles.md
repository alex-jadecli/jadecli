# 003: Dotfiles Summary

<!-- @meta id: 003 | slug: dotfiles | refs: [001, 002] -->

---

## Shell (~/.zshrc)

```
Plugins: git, zsh-autosuggestions, zsh-syntax-highlighting, fzf
Aliases: cc=claude, lg=lazygit, cat=batcat, fd=fdfind
WSL fix: TMPDIR=$HOME/.cache/tmp
```

## Git (~/.gitconfig)

```
Profiles:  alexzh-august (default), alex-jobfinder (includeIf)
Editor:    code --wait
Pull:      merge (no rebase)
Push:      autoSetupRemote
```

## Claude (~/.claude/)

```
Rules:    7 files (architecture, ralph-wigum, security, performance)
Commands: /commit /test /sec /perf /db /docs
Plugins:  ralph-loop, taskmaster
```

## Chezmoi (~/dotfiles/)

```
Repo:     github.com/agent2task/dotfiles
Managed:  zshrc, gitconfig, starship, tmux, gemini
Scripts:  run_once_install-packages.sh
```

---

<!-- @source: context/dotfiles-summary.md -->
