#!/usr/bin/env bash
# Build an eval workspace: an isolated copy of the skill plus the fixture repos.
#
# The workspace MUST sit outside the repo that holds the skill. Project skills
# load from .claude/skills/ in every parent directory up to the repo root, so a
# workspace inside the repo gives the without_skill baseline access to the very
# skill it is supposed to be a baseline for. This script refuses that layout.
#
# Usage: ./setup-workspace.sh [target-dir]
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(dirname "$HERE")"
REPO="$(git -C "$SKILL" rev-parse --show-toplevel)"
WS="${1:-$(dirname "$REPO")/git-archaeologist-workspace}"
# Absolutize WITHOUT creating anything, so a refused path leaves no directory behind.
case "$WS" in /*) ;; *) WS="$PWD/$WS" ;; esac
WS="$(python3 -c 'import os,sys; print(os.path.abspath(sys.argv[1]))' "$WS")"

case "$WS/" in
  "$REPO"/*) echo "REFUSED: $WS is inside $REPO." >&2
             echo "The baseline would inherit the skill. Pick a path outside the repo." >&2
             exit 1 ;;
esac
mkdir -p "$WS"

# Fixtures must exist before they can be copied.
[ -d "$HERE/repos" ] || "$HERE/make-fixtures.sh" >/dev/null

rm -rf "$WS/skill-config" "$WS/fixtures"
mkdir -p "$WS/skill-config/.claude/skills"
cp -r "$SKILL" "$WS/skill-config/.claude/skills/"
rm -rf "$WS/skill-config/.claude/skills/$(basename "$SKILL")/evals"
cp -r "$HERE/repos/." "$WS/fixtures/"

echo "workspace: $WS"
echo "  skill-config/  $(find "$WS/skill-config" -name SKILL.md | wc -l | tr -d ' ') skill"
echo "  fixtures/      $(ls "$WS/fixtures" | tr '\n' ' ')"
echo
echo "Verify the baseline is clean before trusting any result:"
echo "  cd $WS && claude -p 'List every skill available to you by name.'"
echo "  → git-archaeologist must NOT appear."
