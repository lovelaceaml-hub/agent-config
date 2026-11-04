#!/bin/bash
# Copy the live rules and hook from the Mac into this repo, rebuild cloud/setup.sh, and push.
# Run after changing ~/.claude/INSTRUCTIONS.md or the hook. Then paste cloud/setup.sh into each cloud environment
# again (Claude Code: claude.ai/code > environment settings; Codex: its cloud environment's setup script).
set -e
cd "$(dirname "$0")/.."
cp "$HOME/.claude/INSTRUCTIONS.md" rules/INSTRUCTIONS.md
cp "$HOME/.claude/hooks/cloud-first-check.sh" hooks/cloud-first-check.sh
python3 -I scripts/mac-inventory.py >/dev/null
python3 -I scripts/build.py
git add -A
if git diff --cached --quiet; then echo "No changes."; exit 0; fi
git commit -q -m "Sync rules from the Mac"
git push -q
echo "Pushed. Paste cloud/setup.sh into each cloud environment if the rules changed."
