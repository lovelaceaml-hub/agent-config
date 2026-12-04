# Agent configuration handoff

Updated December 4, 2026.

- The cloud installer is generated from the canonical shared instructions at `0b7a0cc873f0f6c6bf3fc77dd73f020309015e87`, recorded in `rules/source.json`.
- Cloud setup wording now carries direct requests through ordinary completion steps and treats local procedures as adaptable defaults.
- The generated installer passed `python3 -I scripts/check-rules.py` and `bash -n cloud/setup.sh`.
- Saved Claude cloud Default and Test were last independently confirmed on November 11, 2026. The refreshed installer still needs fresh-session verification in each saved environment.
- Codex cloud loads the target repository's AGENTS.md and task brief. Dot uses its own saved instructions.

Use the [ownership and upkeep guide](RULES-STRUCTURE-AND-UPKEEP.md) when refreshing the snapshot.
