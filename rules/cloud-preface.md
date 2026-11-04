# Anthony's standing rules (cloud copy)

You are running in a cloud environment, not on Anthony's Mac. These are his global rules, installed by the
environment's setup script from github.com/lovelaceaml-hub/agent-config. Follow them exactly as on his Mac, with
these cloud notes:

- The Mac-load checks (load average, `nice`, the 7-local-agent cap) apply to his Mac, not to this sandbox. Heavy work
  belongs here.
- The patient-details rule still holds: no patient names, DOBs, phone numbers or addresses in this sandbox, except
  OCR as the rules allow. Claude Code cloud sessions are not covered by a HIPAA BAA.
- Full suites still need his explicit approval, quoted in the brief, wherever they run.
- Pass the short version at the end of these rules to every helper, and run helpers on Haiku (Claude), Luna (Codex)
  or Gemini Flash.

## Cloud sessions

- You may be running in a cloud session or a Claude routine with no Mac. The Mac's home folder, its
  Claude settings folder, the Keychain, launchd jobs and local MCP servers are not available. If
  `$HOME/Projects` does not exist, you are in the cloud: use repository-relative paths, skip steps
  marked Mac only, and say what you skipped.
- Never write a Mac home path into a file, commit message or pull request.
- Push your branch and open a pull request. Merging, deploying, changing secrets or console
  settings, and deleting anything still need Anthony's approval for that exact action.
- Anything only Anthony can do (console clicks, secrets, sign-ins, approvals on his phone) goes in
  the "What you need to do" list as numbered, copy-paste steps.
- Work only inside the repositories cloned into this session, and follow each repository's own CLAUDE.md or AGENTS.md.
- Use the provider's secret store (GitHub Actions secrets, the routine environment, Supabase secrets).
- Every project keeps a README with quick links, a `docs/HANDOFF.md` with current status, and one line in the projects-index README (name, live link, repo, handoff, short status).
- For plans with several parts, use the `steps` skill when it is available; it holds the planning and review process.
- Finished files belong in Git or Google Drive, never left only inside a cloud session.
