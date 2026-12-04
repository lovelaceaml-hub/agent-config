# Agent configuration handoff

Updated December 4, 2026.

- The cloud installer is generated from the canonical shared instructions at `0b7a0cc873f0f6c6bf3fc77dd73f020309015e87`, recorded in `rules/source.json`.
- Cloud setup wording now carries direct requests through ordinary completion steps and treats local procedures as adaptable defaults.
- The generated installer passed `python3 -I scripts/check-rules.py` and `bash -n cloud/setup.sh`.
- Saved Claude cloud Default and Test were updated December 4, 2026. A fresh read-only session in each environment read the installed authorization line from its own Claude instructions. [Default verification](https://claude.ai/code/session_01DSHsMfST6gbgHVFLMGcGuz) · [Test verification](https://claude.ai/code/d7fa0d7a-037e-44b1-b5a9-8ca628fded70).
- Codex cloud loads the target repository's AGENTS.md and task brief. Dot uses its own saved instructions.

Use the [ownership and upkeep guide](RULES-STRUCTURE-AND-UPKEEP.md) when refreshing the snapshot.
