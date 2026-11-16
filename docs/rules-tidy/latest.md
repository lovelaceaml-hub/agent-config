# Rules tidy: suggestions

Nothing changes until Anthony approves. Closing this PR keeps these quiet.

- **budget**: Always-loaded rules are about 10403 tokens, over the budget of 9800. <!-- fp:f88af728 -->
- **too long**: "Cloud first, my Mac last (Anthony's instruction, 2026-10-29)" is about 4053 tokens (limit 3600). Move detail to a skill. <!-- fp:de8a3984 -->
- **conflict**: The cloud preface says "run helpers on Haiku (Claude), Luna (Codex) or Gemini Flash", but INSTRUCTIONS says "Harder work: Sol (`gpt-6.1-sol`) through Codex, or through Copilot when Codex has used more than 80% of its week." A helper cannot be both Haiku/Luna/Flash only and Sol. <!-- fp:a7a474c6 -->

## Smallest fixes

- **budget** and **too long**: Move the long examples and the Browsers and Parallel agents detail from "Cloud first, my Mac last" into a skill, and keep a short pointer in the rules.
- **conflict**: In the cloud preface, change "run helpers on Haiku (Claude), Luna (Codex) or Gemini Flash" to "pick helpers as the helper-models rule says (simple work on Haiku, Luna or Gemini Flash)".
