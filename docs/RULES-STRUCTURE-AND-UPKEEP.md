# Instruction ownership and upkeep

| Scope | Editable home | Verification |
|---|---|---|
| General rules shared by local AI clients | [claude-config INSTRUCTIONS.md](https://github.com/lovelaceaml-hub/claude-config/blob/main/INSTRUCTIONS.md) | Compare the Mac's shared source with the published copy and check the clients' instruction links. |
| General rules in tested cloud pilot repos | A generated excerpt from claude-config, not a new source | Follow [Shared instructions rollout](https://github.com/lovelaceaml-hub/claude-config/blob/main/docs/SHARED-INSTRUCTIONS-ROLLOUT.md). Check exact revisions in the canonical repo and the pilot. |
| Project and company workflows | The owning project's current instructions and task docs | Use the current request and owning project instructions. Keep company procedures with the company project. |
| Claude cloud environment bootstrap | `cloud/setup.sh` in this repository, generated | Check the saved setting and a fresh session. Updating GitHub alone does not update a configured environment. |
| Dot | Dot's private instruction settings; facts and task history stay in its private notes | Verify the saved instruction revision independently. A GitHub merge never edits Dot settings. |

The load tests and snapshots from the November 2026 migration are historical, not instructions for another rollout. A session that resumed with older context needs an explicit check of its current project rules.

## Refresh the compatibility installer

1. Use the current canonical source on private claude-config main. Fetch origin/main if needed.
2. In this repo, run `bash scripts/sync.sh <published-canonical-commit>`. It pins the source snapshot, records its provenance, regenerates the artifact and validates it. It does not commit, push or change settings.
3. Check the generated output with `python3 -I scripts/check-rules.py` and confirm repeat generation is byte-for-byte identical. The check verifies the pinned source, generated content, general scope and shell syntax. Confirm the recorded source commit and blob match GitHub.
4. Publish the requested changes through the repository’s normal route.
5. When the request includes a cloud rollout, replace the setup in Claude cloud Default and Test with the generated script. Read each saved setting back and verify in a fresh session. Record any environment or resumed session not checked.

The optional Rules tidy workflow is manual and advisory. It does not update the source. If it finds a real contradiction or stale rule, fix the owning source and use this process to refresh the snapshot. Use the current request to decide whether a suggested cleanup applies.

For rollback, revert the specific change in the authoring repo, regenerate against the intended published source and recheck the target. Do not run the legacy Mac migration or restore dated snapshots over live instructions.
