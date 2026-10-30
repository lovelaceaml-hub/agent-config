# agent-config

Anthony's standing rules, hooks and setup for every AI agent he uses, on the Mac and in the cloud.

Cloud sessions (Claude Code on the web, scheduled cloud tasks, Codex cloud) never read `~/.claude` or `~/.codex` on
the Mac, so without this repo they run with none of his rules. `cloud/setup.sh` fixes that: pasted into a cloud
environment's setup script, it installs the rules for Claude Code and Codex and sets helpers to Haiku.

| Path | What it is |
|---|---|
| `rules/INSTRUCTIONS.md` | Copy of `~/.claude/INSTRUCTIONS.md` (the Mac file is the source of truth) |
| `rules/cloud-preface.md` | Cloud-only notes put in front of the rules |
| `cloud/setup.sh` | Generated setup script for cloud environments; do not edit by hand |
| `hooks/cloud-first-check.sh` | Copy of the Mac's cloud-first hook (Claude Code asks, Codex blocks) |
| `vm/create-vm.sh`, `vm/bootstrap.sh` | Create and set up the always-on agent VM |
| `otel/` | Usage telemetry setup, prompts never exported |
| `scripts/sync.sh` | Copy the Mac's rules and hook here, rebuild, push |

After changing rules on the Mac: `bash ~/Projects/agent-config/scripts/sync.sh`, then paste `cloud/setup.sh` into each
cloud environment again.

## Anthony's one-time steps

These need his own sign-in, a signature or a system setting, so agents prepare them but he does them.

1. **Claude Code cloud environment.** claude.ai/code > Environments > new environment "anthony-default": network
   Trusted, paste `cloud/setup.sh` as the setup script. Then in a terminal run `claude` and `/remote-env` to make it
   the default.
2. **Codex cloud environment.** In Codex's cloud environment settings, paste `cloud/setup.sh` into the setup script
   for each repo environment. In the Codex CLI, run `/hooks` and trust "Cloud-first check".
3. **Mac load (15 minutes).** Logi Options+ > Settings: turn off or restart the Plugin Service. OneDrive menu-bar icon
   > Pause syncing while working; keep Files On-Demand on. System Settings > Spotlight > Search Privacy: add
   `~/Projects`, `~/OM - Revenue Cycle Management` and the OneDrive folder. Accessibility > Display: Reduce
   Transparency.
4. **Google Cloud BAA** (before any patient document goes to Document AI): Google Cloud console > IAM & Admin >
   Settings or the compliance page > accept the HIPAA BAA for the account that owns the OM project. If OM uses Google
   Workspace, also accept the Workspace BAA in the Admin console.
5. **Stedi** (claims API): sign up at stedi.com, sign the included BAA, check that the key payers are supported, and
   store the API key in the Keychain or the cloud environment's network secrets, never in a repo.
6. **Hosted browser** (optional, non-patient sites only until a BAA tier is in place): Kernel or Anchor; connect its
   MCP server.
7. **Telemetry** (optional): create a free Grafana Cloud stack and follow `otel/README.md`.
