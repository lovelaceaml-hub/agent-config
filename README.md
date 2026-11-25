# agent-config

Compatibility setup for Anthony's Claude cloud environments. The editable shared instructions live in the private [claude-config repository](https://github.com/lovelaceaml-hub/claude-config/blob/main/INSTRUCTIONS.md). Do not edit this repo's copy as a new source of truth.

| Path | Purpose |
|---|---|
| `rules/INSTRUCTIONS.md`, `rules/source.json` | Exact shared snapshot and its canonical commit and file identifiers |
| `rules/cloud-preface.md` | Cloud-specific loading and capability notes, with no company procedures |
| `cloud/setup.sh` | Generated Claude cloud setup |
| `docs/HANDOFF.md` | Current verification and rollout status |
| `docs/RULES-STRUCTURE-AND-UPKEEP.md` | Ownership, refresh, and verification |
| `rules/snapshots/`, `rules/not-carried.md` | Private historical reference only. Never install or propagate from these files. |
| `hooks/`, `otel/` | Supporting tooling, not an instruction source |

To refresh, use a verified published claude-config commit with `bash scripts/sync.sh <commit>`. It only updates this checkout. Review the diff and run `python3 -I scripts/check-rules.py` before publishing. Neither publishing nor merging changes an already-saved cloud environment. See the handoff for what was checked.

Codex cloud uses the target repository's instructions. This installer does not configure separate Codex cloud sessions or Dot. Keep this repo private; it has historical material.
