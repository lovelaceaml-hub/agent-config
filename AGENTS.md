# agent-config

Global instructions live at `~/.claude/INSTRUCTIONS.md` (`lovelaceaml-hub/claude-config`). Do not edit `rules/INSTRUCTIONS.md` directly as a new source of truth.

## Sync & Verify
- After updating `~/.claude/INSTRUCTIONS.md` and pushing `claude-config`, run:
  `bash scripts/sync.sh <claude-config-commit-sha>`
- Verify before pushing:
  `python3 -I scripts/check-rules.py`
- Keep this repo private; `rules/snapshots/` and `rules/not-carried.md` are historical reference only.
