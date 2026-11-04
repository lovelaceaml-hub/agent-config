---
name: downloads-and-codex-rules
description: Anthony's rules for downloads, for handing him files he asked for, and for starting or configuring Codex work. Read before any of those.
---

## Downloads, from Cloud first (Anthony's instruction, 2026-10-29)

- Cloud agents may fetch pages, PDFs, captions and audio/video inside their sandbox without asking; only text results come back to my Mac. Downloads onto my Mac still need my OK.
- Exception: a file Anthony asks for (an MP3, video, image or document) is always given to him as the actual file in the chat (an attachment he can download), never only a cloud link; asking for it is his OK to fetch it. This applies to ChatGPT Work and Codex on the Mac, Claude, and cloud agents. Don't leave a copy on the Mac unless he asks: fetch it to a temporary folder, attach it, then delete the temporary copy.

## Codex, from Cloud first (Anthony's instruction, 2026-10-29)

- Prefer Codex cloud tasks over the local CLI or app for heavy or long work. Turn on internet only for environments that need it. The local CLI stays on full access (`danger-full-access`, approvals `never`). His choice, 2026-11-03: "Keep full access". Treat the computer-use helper as local browser use.
- A hook (`~/.claude/hooks/cloud-first-check.sh`) asks first in Claude Code before heavy local commands. In Codex nothing is blocked (Anthony, 2026-10-30): the hook only adds a reminder, so prefer a Codex cloud task for heavy work and run local heavy work with `nice -n 19`.
