# agent-config Handoff

## Current state

- Canonical source: [claude-config 4427a41](https://github.com/lovelaceaml-hub/claude-config/blob/4427a41f54d8b7810ef7738d61cddc8950760eb5/INSTRUCTIONS.md). The generated snapshot matches this exact Git blob.
- The generated Claude Cloud installer writes one combined instructions file. Claude Code and a co-located Codex client use short links to it. Separate Codex Cloud jobs use the target repo's instructions; this installer does not change them.
- The snapshot check and repeated installation into a fresh temporary home passed. A repository update does not change any already-saved cloud template or in-flight job; verify template readback and a fresh session separately.

## Refresh

1. Publish the intended change to the canonical `claude-config` main branch and verify its commit.
2. Run `bash scripts/sync.sh <commit>`; review the result and run `python3 -I scripts/check-rules.py`.
3. Publish the generated changes, then roll out `cloud/setup.sh` through each authorized Claude Code cloud template. Verify the saved configuration and a fresh session's instruction paths before marking a template updated.
