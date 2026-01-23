#!/usr/bin/env zsh
# ---
# origin: codespaces
# origin_repo: alex-jadecli/jadecli-codespaces
# disconnected_at: 2026-01-22
# purpose: Generate directory trees for agent context
# ---
set -euo pipefail

# === Configuration ===
OUTPUT_DIR="$HOME/jadecli/claude-context-codespaces/trees"
CACHE_DIR="$HOME/.cache/jadecli"
CACHE_FILE="$CACHE_DIR/trees_cache.json"
CACHE_TTL_HOURS=24

mkdir -p "$OUTPUT_DIR" "$CACHE_DIR"

# Exclusion patterns for tree
EXCLUDE='__pycache__|node_modules|.git|.venv|venv|*.pyc|.mypy_cache|.pytest_cache|.ruff_cache|dist|build|*.egg-info|.tox|.nox|.coverage|htmlcov|.eggs|*.so|.DS_Store|Thumbs.db|.idea|.ipynb_checkpoints|.uv'

# === Functions ===
get_dir_hash() {
    local dir="$1"
    # Hash based on directory structure (fast, doesn't read file contents)
    find "$dir" -maxdepth 2 -type d 2>/dev/null | sort | md5sum | cut -d' ' -f1
}

is_cache_valid() {
    local dirname="$1"
    local cache_entry

    [[ -f "$CACHE_FILE" ]] || return 1

    cache_entry=$(jq -r --arg d "$dirname" '.[$d] // empty' "$CACHE_FILE" 2>/dev/null)
    [[ -n "$cache_entry" ]] || return 1

    local cached_time=$(echo "$cache_entry" | jq -r '.timestamp')
    local cached_hash=$(echo "$cache_entry" | jq -r '.hash')
    local current_time=$(date +%s)
    local age=$(( (current_time - cached_time) / 3600 ))

    # Check TTL
    (( age < CACHE_TTL_HOURS )) || return 1

    # Check if directory changed
    local current_hash=$(get_dir_hash "$HOME/$dirname")
    [[ "$cached_hash" == "$current_hash" ]] || return 1

    return 0
}

update_cache() {
    local dirname="$1"
    local hash="$2"
    local timestamp=$(date +%s)

    if [[ -f "$CACHE_FILE" ]]; then
        jq --arg d "$dirname" --arg h "$hash" --arg t "$timestamp" \
           '.[$d] = {hash: $h, timestamp: ($t | tonumber)}' "$CACHE_FILE" > "$CACHE_FILE.tmp" \
           && mv "$CACHE_FILE.tmp" "$CACHE_FILE"
    else
        echo "{\"$dirname\": {\"hash\": \"$hash\", \"timestamp\": $timestamp}}" > "$CACHE_FILE"
    fi
}

process_directory() {
    local dir="$1"
    local depth="${2:-4}"
    local dirname=$(basename "$dir")
    local output_file="$OUTPUT_DIR/${dirname}.md"

    # Check cache
    if is_cache_valid "$dirname"; then
        echo "  [CACHED] $dirname"
        return 0
    fi

    echo "  [GENERATING] $dirname"

    {
        echo "# Directory Tree: $dirname"
        echo ""
        echo "Generated: $(date '+%Y-%m-%d %H:%M:%S')"
        echo "Path: $dir"
        echo ""
        echo '```'
        tree -L "$depth" --dirsfirst -a -I "$EXCLUDE" "$dir" 2>/dev/null || echo "(tree failed for $dir)"
        echo '```'
    } > "$output_file"

    # Update cache
    local hash=$(get_dir_hash "$dir")
    update_cache "$dirname" "$hash"
}

# === Main ===
include_hidden=false
force_refresh=false
while [[ $# -gt 0 ]]; do
    case "$1" in
        -a|--all) include_hidden=true ;;
        -f|--force) force_refresh=true; rm -f "$CACHE_FILE" ;;
        -h|--help)
            echo "Usage: $0 [-a|--all] [-f|--force]"
            echo "  -a, --all    Include hidden directories"
            echo "  -f, --force  Force refresh (ignore cache)"
            exit 0
            ;;
    esac
    shift
done

echo "=== Tree Generator with Cache ==="
echo "Output: $OUTPUT_DIR"
echo "Cache:  $CACHE_FILE"
echo "TTL:    ${CACHE_TTL_HOURS}h"
echo ""

# Process regular directories
echo "Processing regular directories..."
for dir in "$HOME"/*/; do
    [[ -d "$dir" ]] || continue
    dirname=$(basename "$dir")
    [[ "$dirname" == "jadecli" ]] && continue
    process_directory "$dir" 4
done

# Process hidden directories
if $include_hidden; then
    echo ""
    echo "Processing hidden directories..."
    for dir in "$HOME"/.[^.]*/; do
        [[ -d "$dir" ]] || continue
        dirname=$(basename "$dir")
        case "$dirname" in
            .cache|.local|.npm|.rustup|.cargo|.mise) continue ;;
        esac
        process_directory "$dir" 3
    done
fi

# Generate index
echo ""
echo "Generating index..."
{
    echo "# Home Directory Trees Index"
    echo ""
    echo "Generated: $(date '+%Y-%m-%d %H:%M:%S')"
    echo ""
    echo "## Regular Directories"
    echo ""
    for f in "$OUTPUT_DIR"/[^.]*.md; do
        [[ -f "$f" ]] || continue
        name=$(basename "$f" .md)
        echo "- [$name](./$name.md)"
    done
    echo ""
    echo "## Hidden Directories"
    echo ""
    for f in "$OUTPUT_DIR"/.*.md; do
        [[ -f "$f" ]] || continue
        name=$(basename "$f" .md)
        echo "- [$name](./$name.md)"
    done
} > "$OUTPUT_DIR/INDEX.md"

regular_count=$(ls -1 "$OUTPUT_DIR"/[^.]*.md 2>/dev/null | grep -v INDEX | wc -l)
hidden_count=$(ls -1 "$OUTPUT_DIR"/.*.md 2>/dev/null | wc -l)

echo ""
echo "=== Done ==="
echo "Regular: $regular_count | Hidden: $hidden_count | Total: $((regular_count + hidden_count))"
echo "Index:   $OUTPUT_DIR/INDEX.md"
echo "Cache:   $CACHE_FILE"
