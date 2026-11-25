# Agent configuration handoff

Updated November 25, 2026.

- The local shared file and published claude-config instructions match. The canonical cloud rules and the AI Usage Dashboard pilot carry matching generated revision `3239016bd2aa0773`.
- This compatibility setup now uses the exact shared snapshot recorded in `rules/source.json`. Company workflow rules stay with the owning project. The cloud preface no longer duplicates model choices or host limits.
- Claude cloud Default and Test were last independently confirmed on November 11, 2026. The new script in this repo is not considered installed there until both saved environment settings are read back and checked in a fresh session.
- Codex cloud does not load this installer. Use the owning repository's AGENTS.md and handoff. Dot uses its own saved instructions.

Next refresh: follow [ownership and upkeep](RULES-STRUCTURE-AND-UPKEEP.md). Do not rerun the 2026 Mac migration to deploy updates. No project full suite is needed for a documentation refresh.
