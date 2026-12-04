# agent-config Handoff

## Current State
- Synced with `lovelaceaml-hub/claude-config` commit `e5fad56e05eba275733b67ec0a8f88afe4a9a0d9` (2026-12-04).
- `cloud/setup.sh`, `rules/INSTRUCTIONS.md`, and `rules/source.json` verified cleanly via `python3 -I scripts/check-rules.py`.
- Removed obsolete `rules/proposed/` (superseded by `~/.claude/INSTRUCTIONS.md`).
- Added standard `AGENTS.md` and `CLAUDE.md` (`@AGENTS.md`).

## Refresh Workflow
1. Edit `/Users/anthony/.claude/INSTRUCTIONS.md`, commit, and push `claude-config`.
2. Run `bash scripts/sync.sh <commit>` in `~/Projects/agent-config`.
3. Run `python3 -I scripts/check-rules.py`, then commit and push.
