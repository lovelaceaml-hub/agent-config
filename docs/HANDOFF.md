# agent-config Handoff

## Current state

- Canonical source [claude-config d71bacf](https://github.com/lovelaceaml-hub/claude-config/blob/main/INSTRUCTIONS.md). See `rules/source.json` for the exact commit and blob. The December 16 snapshot starts interface design at the first feature request and includes the review workflow and the storage boundary for personal files and work data.
- The authorized storage sentence is the only exclusion from the work procedure scan. The generated setup is tested separately from hosted template adoption.
- The generated Claude Cloud installer writes one combined instructions file. Claude Code and a co-located Codex client use short links to it. Separate Codex Cloud jobs use the target repo's instructions; this installer does not change them.
- The snapshot check and repeated installation into a fresh temporary home passed. A repository update does not change any already-saved cloud template or in-flight job; verify template readback and a fresh session separately.

## Verified Claude Cloud rollout, December 4, 2026

- Saved the exact installer from [agent-config 2ed3317](https://github.com/lovelaceaml-hub/agent-config/blob/2ed3317e47dd95b823126dd1d7470c2c25cb079c/cloud/setup.sh) to both Claude Cloud environments, without changing repositories, network settings, or secrets.
- Fresh [Default](https://claude.ai/code/session_01DSHsMcSj8UdyvZPM2K6tJV) and [Test](https://claude.ai/code/session_01DSHsMcqJSNFZ7qKm7iZg2d) Linux sessions verified both link targets, byte parity, and the projects index identifier. Both produced installed-file SHA-256 `fe584103f83d81086b77cda16206077e1fe917a770d3ce9662732eb38c111b91`, matching the locally verified installer output.
- Did not alter existing sessions. Separate Codex Cloud, Dot, and other providers are outside this installer.

## Automatic skill updates

The published design skill sources feed a [Mac watcher and scheduled account sync](https://github.com/lovelaceaml-hub/claude-config/blob/main/docs/DESIGN-SKILL-SYNC.md). Finish the work in the owning repository and confirm its main branch is published. The installer carries the shared preference. It never provisions an account, starts a second watcher in a cloud runner or copies a Mac credential into a cloud job.

## Cross-project design intake

The installer now points to the [first-draft profile](https://github.com/lovelaceaml-hub/app-design-system/blob/main/skill/build-polished-apps/assets/first-draft/FIRST-DRAFT.md). A seeded project carries its own `docs/design/FIRST-DRAFT.md` for workers without access to the original machine. The shared brief provides basic directions even without private repository access. The app's existing direction and actual user request take priority. Publishing the installer does not replace a provider's saved environment settings.

## Refresh

1. Publish the intended change to the canonical `claude-config` main branch and verify its commit.
2. Run `bash scripts/sync.sh <commit>`; review the result and run `python3 -I scripts/check-rules.py`.
3. Publish the generated changes, then roll out `cloud/setup.sh` through each authorized Claude Code cloud template. Verify the saved configuration and a fresh session's instruction paths before marking a template updated.
