# agent-config

Anthony's standing rules, hooks and setup for every AI agent he uses, on the Mac and in the cloud.

Cloud sessions (Claude Code on the web, scheduled cloud tasks, Codex cloud) never read `~/.claude` or `~/.codex` on
the Mac, so without this repo they run with none of his rules. `cloud/setup.sh` fixes that for Claude Code: pasted into
a Claude cloud environment's setup script, it installs the rules and sets helpers to Haiku. Claude's Default and Test
environments have it, last refreshed 2026-11-11 and read back to match `cloud/setup.sh`.

It does not work for Codex cloud. Tested 2026-11-04: a Codex task starts with an empty home folder, so nothing the
install script writes to `~/.codex` is there when the task runs. Codex cloud tasks only get the `AGENTS.md` in their
own repos, so repos used in Codex cloud keep their own copies of the rules for now.

| Path | What it is |
|---|---|
| `rules/INSTRUCTIONS.md` | Copy of `~/.claude/INSTRUCTIONS.md` (the Mac file is the source of truth) |
| `rules/thin/` | Short pointer files that replace the old duplicate rule files on the Mac |
| `rules/not-carried.md` | Every old sentence left out on purpose, with the reason |
| `rules/snapshots/2026-11-04/` | The live rule files as they were before the one-copy change |
| `scripts/check-rules.py` | Proves no rule or quoted word was lost against the snapshots; fails on repeats |
| `scripts/apply-one-copy.sh` | Puts the one-copy rules live on the Mac (shows the plan by default; `--apply`, `--undo`) |
| `docs/TOKEN-COUNT-2026-11-03.md` | Before and after token counts |
| `docs/RULES-STRUCTURE-AND-UPKEEP.md` | How each tool loads files, the layout, the upkeep routine and the rollout |
| `scripts/rules-tidy.py` | Read-only check for repeats, contradictions, stale facts and length (`config/rules-tidy.json`) |
| `scripts/mac-inventory.py` | Mac only: records whether paths and skills named in the rules still exist |
| `rules/proposed/` | A later step, not live: the Spreadsheets rule as a pointer plus an on-demand file |
| `rules/cloud-preface.md` | Cloud-only notes put in front of the rules |
| `docs/HANDOFF.md` | Current status and what to do after a rule change |
| `cloud/setup.sh` | Generated setup script for cloud environments; do not edit by hand |
| `hooks/cloud-first-check.sh` | Copy of the Mac's cloud-first hook (reminds only, never asks; load limit 50 since 2026-11-11) |
| `otel/` | Usage telemetry setup (free Grafana Cloud tier), prompts never exported |
| `scripts/sync.sh` | Copy the Mac's rules and hook here, rebuild, push |

After changing rules on the Mac: `bash ~/Projects/agent-config/scripts/sync.sh`, then paste `cloud/setup.sh` into each
cloud environment again.

## Anthony's one-time steps

These need his own sign-in, a signature or a system setting, so agents prepare them but he does them.

1. **Claude Code cloud environment.** claude.ai/code > Environments > new environment "anthony-default": network
   Trusted, paste `cloud/setup.sh` as the setup script. Then in a terminal run `claude` and `/remote-env` to make it
   the default.
2. **Codex hook.** In the Codex CLI, run `/hooks` and trust "Cloud-first check". Do not paste `cloud/setup.sh` into
   Codex cloud environments: see the note at the top.
3. **Mac load (15 minutes).** Logi Options+ > Settings: turn off or restart the Plugin Service. OneDrive menu-bar icon
   > Pause syncing while working; keep Files On-Demand on. System Settings > Spotlight > Search Privacy: add
   `~/Projects`, `~/OM - Revenue Cycle Management` and the OneDrive folder. Accessibility > Display: Reduce
   Transparency.
4. **Telemetry** (optional, free tier): create a free Grafana Cloud stack and follow `otel/README.md`.

Not used (Anthony, 2026-10-30): no always-on VM (too expensive), no paid OCR, no Google BAA, Document AI, Sensitive
Data Protection or Stedi. OCR goes to the cloud only through free options (Google Drive OCR, or Claude or Codex reading
the file in a plan-covered session).
