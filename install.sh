#!/usr/bin/env bash
set -euo pipefail

# Install Riset Loh Ya skills (including Python scripts, templates, and references)
# for OpenAI Codex CLI (~/.codex/skills or ~/.agents/skills) and Claude Code (~/.claude/skills).
#
# Usage:
#   ./install.sh                  # installs to both ~/.codex/skills and ~/.claude/skills
#   ./install.sh --target codex   # installs to ~/.codex/skills
#   ./install.sh --target agents  # installs to ~/.agents/skills
#   ./install.sh --target claude  # installs to ~/.claude/skills
#   ./install.sh --with-deps      # also runs pip install -r skills/skripsi-docx/requirements.txt

TARGET="all"
WITH_DEPS=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target|-t)
      TARGET="${2:-}"
      shift 2
      ;;
    --with-deps)
      WITH_DEPS=1
      shift
      ;;
    -h|--help)
      sed -n '3,12p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_ROOT/skills"

if [[ ! -d "$SKILLS_SRC" ]]; then
  echo "Error: skills/ directory not found at $REPO_ROOT" >&2
  exit 1
fi

TARGETS=()
case "$TARGET" in
  codex)  TARGETS+=("$HOME/.codex/skills") ;;
  agents) TARGETS+=("$HOME/.agents/skills") ;;
  claude) TARGETS+=("$HOME/.claude/skills") ;;
  all)    TARGETS+=("$HOME/.codex/skills" "$HOME/.claude/skills") ;;
  *)
    echo "Invalid --target '$TARGET'. Use: codex | agents | claude | all" >&2
    exit 1
    ;;
esac

for dest_base in "${TARGETS[@]}"; do
  mkdir -p "$dest_base"
  count=0
  for skill_dir in "$SKILLS_SRC"/*/; do
    skill_name="$(basename "$skill_dir")"
    dest_skill="$dest_base/$skill_name"
    rm -rf "$dest_skill"
    cp -R "${skill_dir%/}" "$dest_skill"
    find "$dest_skill" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find "$dest_skill" -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete 2>/dev/null || true
    count=$((count + 1))
  done
  echo "[OK] Installed $count skills to: $dest_base"
done

REQ_FILE="$SKILLS_SRC/skripsi-docx/requirements.txt"
if [[ "$WITH_DEPS" -eq 1 && -f "$REQ_FILE" ]]; then
  echo "[INFO] Installing Python dependencies from $REQ_FILE ..."
  python3 -m pip install -r "$REQ_FILE" || python -m pip install -r "$REQ_FILE"
else
  echo "[TIP] Run once if Python packages are not yet installed:"
  echo "      pip install -r \"$REQ_FILE\""
fi

echo "[DONE] Restart your Codex CLI or Claude Code session to load the skills."
