# Instruction ownership and upkeep

| Scope | Editable home | Verification |
|---|---|---|
| General rules shared by local AI clients | [claude-config INSTRUCTIONS.md](https://github.com/lovelaceaml-hub/claude-config/blob/main/INSTRUCTIONS.md) | Compare the Mac's shared source with the published copy and check the clients' instruction links. |
| General rules in tested cloud pilot repos | A generated excerpt from claude-config, not a new source | Follow [Shared instructions rollout](https://github.com/lovelaceaml-hub/claude-config/blob/main/docs/SHARED-INSTRUCTIONS-ROLLOUT.md). Check exact revisions in the canonical repo and the pilot. |
| Project and company workflows | The owning project's current instructions and task docs | Confirm scope and read the current project instructions before acting. Do not copy company procedures into general instructions. |
| Claude cloud environment bootstrap | `cloud/setup.sh` in this repository, generated | Check the saved setting and a fresh session. Updating GitHub alone does not update a configured environment. |
| Dot | Dot's private instruction settings; facts and task history stay in its private notes | Verify the saved instruction revision independently. A GitHub merge never edits Dot settings. |

The load tests and snapshots from the November 2026 migration are historical, not instructions for another rollout. A session that resumed with older context needs an explicit check of its current project rules.

## Refresh the compatibility installer

1. Verify the intended canonical commit on private claude-config main. Fetch current origin/main into the canonical local checkout if needed; do not use an uncommitted local source.
2. In this repo, run `bash scripts/sync.sh <published-canonical-commit>`. It pins the source snapshot, records its provenance, regenerates the artifact and validates it. It does not commit, push or change settings.
3. Review the changed files. Run `python3 -I scripts/check-rules.py` and confirm a repeat generation is byte-for-byte identical. Smoke-test in a disposable home, not the real home. The check verifies the pinned blob, exact generated content, general scope, full-suite safeguards and shell syntax. Compare the recorded source commit and blob to GitHub separately to confirm freshness.
4. Publish only scoped changes. Merge when authorized. Do not treat a merge as authorization to deploy or run a full suite.
5. For a separately authorized rollout, replace the setup in Claude cloud Default and Test with the generated script. Read each saved setting back and verify in a fresh session; record any environment or resumed session not checked. Use only settings access approved for the task.

The optional Rules tidy workflow is manual and advisory. It does not update the source. If it finds a real contradiction or stale rule, fix the owning source and use this process to refresh the snapshot. Do not use a forecast or heuristic warning as authority to change a standing rule.

For rollback, revert the specific change in the authoring repo, regenerate against the intended published source and recheck the target. Do not run the legacy Mac migration or restore dated snapshots over live instructions.
