# Rule tokens, before and after (2026-11-03)

Counted with Claude Code's own `/context` command on Opus 5.5 (`claude -p /context`), which makes no model call. As a
cross-check, a fresh command-line session on the Mac shows 45.6k in `/context` and 48.2k on its real first turn.

## What a session started in ~/Projects loads

| File | Before | After |
|---|---:|---:|
| `~/.claude/CLAUDE.md` | 30 | 0 (now a link, counted once as INSTRUCTIONS.md) |
| `~/.claude/AGENTS.md` | 5.3k | 0 (no longer loaded) |
| `~/.claude/INSTRUCTIONS.md` | 6.7k | 9.2k |
| `~/Projects/CLAUDE.md` | 16 | 16 |
| `~/Projects/AGENTS.md` | 471 | 51 |
| `~/Projects/.claude/rules/anthony-policy.md` | 1.3k | 0 (removed from the Mac folder) |
| `MEMORY.md` (not changed here) | 1.7k | 1.7k |
| **Total** | **15.6k** | **11.0k** |

**Saved: 4.6k tokens on every session in ~/Projects (30%).**

## How the 4.6k adds up

| Change | Tokens |
|---|---:|
| Duplicate blocks removed from `~/.claude/AGENTS.md` | -5.3k |
| Old cloud copy removed from the Mac folder | -1.3k |
| Full-suite block removed from `~/Projects/AGENTS.md` | -420 |
| "Working with Anthony" rules put back (missing from the live file) | +1.4k |
| Three claim-note rules added (written as universal, but Claude and Codex sessions outside the OM folder never loaded them) | +1.2k |
| Merged lines and the one-home sentence | about -180 |

Removing only repeats saves 7.0k. Putting back rules that were not reaching agents costs 2.4k of that.

## Other places the rules go

| Where | Before | After |
|---|---:|---:|
| `~/AGENTS.md` (not loaded by Claude in ~/Projects; read by agents started in the home folder) | 2.7k | 75 |
| Cloud sessions and Codex and Gemini on the Mac (`INSTRUCTIONS.md`) | 6.7k | 9.2k |
| `rules/cloud-preface.md`, cloud only | about 250 | 804 |

Codex and Gemini go up by 2.5k because they had lost the "Working with Anthony" rules and never had the claim-note
rules. That is rules coming back, not repeats.

## Size of each rule block after the change

| Block | Tokens |
|---|---:|
| Title and intro | 147 |
| Who you're working with | 122 |
| How to reply | 223 |
| How much to do on your own | 197 |
| Data and secrets | 249 |
| Projects | 361 |
| Finishing | 47 |
| Manual claim notes | 253 |
| Account work before notes | 317 |
| Mandatory AdvanceClaim note check | 595 |
| AdvanceClaim Boxes 9a and 9b | 286 |
| Full-suite testing | 730 |
| Fast, reliable browser work | 841 |
| Cloud first, my Mac last | 3.4k |
| Audio and media files | 330 |
| Spreadsheets | 1.3k |
