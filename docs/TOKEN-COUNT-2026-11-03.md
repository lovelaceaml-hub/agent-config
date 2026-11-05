# Rule tokens, before and after (2026-11-03)

Counted with Claude Code's own `/context` command on Opus 5.5 (`claude -p /context`), which makes no model call. As a
cross-check, a fresh command-line session on the Mac shows 45.6k in `/context` and 48.2k on its real first turn.

## What a session started in ~/Projects loads

| File | Before | After |
|---|---:|---:|
| `~/.claude/CLAUDE.md` | 30 | 0 (now a link, counted once as INSTRUCTIONS.md) |
| `~/.claude/AGENTS.md` | 5.3k | 0 (no longer loaded) |
| `~/.claude/INSTRUCTIONS.md` | 6.7k | 9.3k |
| `~/Projects/CLAUDE.md` | 16 | 16 |
| `~/Projects/AGENTS.md` | 471 | 51 |
| `~/Projects/.claude/rules/anthony-policy.md` | 1.3k | 0 (removed from the Mac folder) |
| `MEMORY.md` (not changed here) | 1.7k | 1.7k |
| **Total** | **15.6k** | **11.1k** |

**Saved: 4.5k tokens on every session started in ~/Projects (29%).**

## How the 4.5k adds up

| Change | Tokens |
|---|---:|
| Duplicate blocks removed from `~/.claude/AGENTS.md` | -5.3k |
| Old cloud copy removed from the Mac folder | -1.3k |
| Full-suite block removed from `~/Projects/AGENTS.md` | -420 |
| "Working with Anthony" rules put back (missing from the live file) | +1.4k |
| Three claim-note rules added (written as universal, but Claude and Codex sessions outside the OM folder never loaded them) | +1.2k |
| Merged lines, less the rule on where new rules go | about -80 |

Removing only repeats saves 7.0k. Putting back rules that were not reaching agents costs 2.4k of that, and the rule on where new rules go adds about 100.

A session started inside a repo also loads that repo's `AGENTS.md`, not `~/Projects/AGENTS.md`, because Claude does not
follow a parent folder's import. So for those sessions the saving is 4.0k here, plus 471 more if the repo's full-suite
copy is later removed.

## Other places the rules go

| Where | Before | After |
|---|---:|---:|
| `~/AGENTS.md` (not loaded by Claude in ~/Projects; read by agents started in the home folder) | 2.7k | 75 |
| Cloud sessions and Codex and Gemini on the Mac (`INSTRUCTIONS.md`) | 6.7k | 9.3k |
| `rules/cloud-preface.md`, cloud only | about 250 | 804 |

Codex and Gemini go up by 2.6k because they had lost the "Working with Anthony" rules and never had the claim-note
rules. That is rules coming back, not repeats.

## Size of each rule block after the change

| Block | Tokens |
|---|---:|
| Title, intro and where new rules go | about 250 |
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
