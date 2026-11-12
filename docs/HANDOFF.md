# agent-config handoff

## Current status (2026-11-11)

- Rules copy (`rules/INSTRUCTIONS.md`) and hook copy match the Mac. Heavy load limit is 50 (was 20), Anthony's
  instruction of 2026-11-11.
- `cloud/setup.sh` was pasted into both Claude Code cloud environments (Default and Test) on 2026-11-11 and read back
  after a page reload: both match the file. Before that they held the 2026-11-04 version.
- Codex cloud still can't use `cloud/setup.sh` (see the README).

## Next time the rules change

Run `bash ~/Projects/agent-config/scripts/sync.sh`, then paste `cloud/setup.sh` into Default and Test again
(claude.ai/code, environment menu, gear icon, Setup script) and read it back.
