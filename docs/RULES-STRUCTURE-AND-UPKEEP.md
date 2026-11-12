# How the rules are laid out, and how they stay tidy

## How each tool really loads files

Tested on 2026-11-03 with marker files and `/context`, not taken from docs.

| What was tested | Claude Code | Codex CLI 0.160.1 | Antigravity CLI (`agy`) |
|---|---|---|---|
| Global file | `~/.claude/CLAUDE.md`, a link works | `~/.codex/AGENTS.md`, a link works | `~/.gemini/GEMINI.md`, a link works |
| `AGENTS.md` alone in a repo | **Not read** | Read | Read |
| `GEMINI.md` in a repo | Not read | Not read | Read, as well as `AGENTS.md` |
| `@file` import | Followed, with the limit below | **Not followed** | **Not followed** |
| Parent folder above the repo | Read, walks up to the home folder | Not read, stops at the repo root | Not read |
| Subfolder `AGENTS.md` when started there | Not read | Read | Read |
| `.claude/rules/*.md` | Always loaded, or only with matching `paths:` | Not read | Not read |

The Gemini CLI itself could not be tested: its sign-in returns "You do not have a valid license of this product".

What this means:

- **Claude drops `@AGENTS.md` in two cases.** A parent folder's import is not followed, so `~/Projects/AGENTS.md` loads
  only for a session started in `~/Projects` itself. And a session started in a repo's subfolder loses that repo's
  `AGENTS.md`: `lvzion-official` loaded 2.6k from its root and 0 from a subfolder. All 42 repos use this import. A
  linked `CLAUDE.md` loaded its content from a subfolder in the same test, so it fixes this.
- `~/AGENTS.md` reaches no Claude session and no Codex or `agy` session started inside a repo. Rules there did not
  reach the agents they name.
- Import lines do nothing in Codex or `agy`, so a rule must be in the file itself.

## The layout

| Layer | File | Loads | Holds |
|---|---|---|---|
| Global rules | `~/.claude/INSTRUCTIONS.md`, linked from Claude, Codex and Gemini | Every session | Rules for every agent on every task |
| Task rules | `~/.claude/skills/<task>/SKILL.md`, named by a one-line pointer in the global file | When that task starts | Long rules for one kind of task |
| Project rules | `<repo>/AGENTS.md`, with `CLAUDE.md` linked to it | Sessions in that repo | Only what is true of that repo |
| Memory | `~/.claude/projects/.../memory/` | Index every session, files when relevant | Facts and lessons, not rules |
| Cloud | `cloud/setup.sh`, built from the global file | Cloud sessions | Same rules plus cloud notes |

A pointer names a file path, not a skill name, because the path works in all three tools.

## Short format for a rule

```
## Plain title (Anthony, date)

What to do, in one or two sentences. His words: "exact quote".
- A bullet only for an exception.
- Full detail: `path` (when it runs past 150 tokens and applies to one kind of task)
```

Safety rules stay whole in the global file however long they are: patient details, full suites, AdvanceClaim Boxes 9a
and 9b, and claim notes.

## Example: the Spreadsheets rule

| | Always loaded | Where the rest is |
|---|---:|---|
| Before | 1.3k tokens, in two files, so 2.6k per Claude session | |
| One copy (this PR) | 1.3k | |
| With a pointer (later step) | 123 | `rules/proposed/spreadsheet-rules/SKILL.md`, with every word and quote kept, read when a spreadsheet is involved |

Before, every session carries all of this:

> Every figure, total, status word and label that can be worked out on a report tab is a live formula... (20 lines)

After, every session carries this and reads the rest only for spreadsheet work:

> ## Spreadsheets (Anthony's instruction, 2026-11-02)
>
> Before making or changing any spreadsheet, read `~/.claude/skills/spreadsheet-rules/SKILL.md` and follow all of it.
> His words: "this and all spreadsheets for all projects need to use the formulas and advanced formulas and auto
> update, etc."

## Where tokens go at each step

| Step | Always-loaded rules, session in `~/Projects` |
|---|---:|
| Today | 15.6k |
| One copy (this PR) | 11.1k |
| Spreadsheets to a pointer, measured | about 10.0k |
| Browser work and the browser, download and Codex parts of Cloud first to pointers, estimated | about 8.3k |

## Upkeep

`scripts/rules-tidy.py` reads the rules and changes nothing. It looks for:

- **Repeats:** the same sentence or heading twice, nearly the same sentence, rules creeping into pointer files, global
  rules copied into project files.
- **Contradictions:** sentences on the same subject where one says never and the other says may or must. A script only
  catches the obvious ones, so the routine below also reads the rules when they have changed.
- **Stale facts:** retired model and file names from `config/rules-tidy.json`. Paths and skills the rules name are
  checked against `rules/mac-inventory.json`.
- **Length:** always-loaded tokens against a budget, each rule block, each project file.

It stays quiet when there is nothing new. A finding that was in an earlier proposal, or whose fingerprint is in
`config/rules-tidy-ignore.txt`, is not raised again, so closing a PR ends that suggestion.

It only proposes. The output is one draft PR with a list of suggestions. Live files change only through
`scripts/apply-one-copy.sh` or a later script like it, after Anthony approves.

**Mac part:** only the Mac can see its own paths, so `scripts/sync.sh` refreshes `rules/mac-inventory.json`. It stores
only names already written in the rules. If it is over 45 days old, those checks are skipped.

### Where it runs

The runner is a Claude Code cloud scheduled task, because it can read for contradictions, opens PRs with no repository
setting changed, and runs with the Mac off. `.github/workflows/rules-tidy.yml` is the same check by hand: manual
dispatch only, and it cannot open a PR until "Allow GitHub Actions to create pull requests" is on, which is off today.
It first runs after this PR is merged, because GitHub only offers workflows from the main branch.

### Prompt for the cloud scheduled task

Not created yet. Weekly, Mondays at 6:00 Pacific, repository `lovelaceaml-hub/agent-config`, Sonnet 5.5:

```
Run the rules tidy check. You only propose: never edit live files, never merge, and do not run any full test suite.
Patient details never go in a PR.

1. Run: gh pr list --state all --head claude/rules-tidy-proposal --limit 20 --json body -q '.[].body' > /tmp/seen.txt
2. On the first Monday of the month, clone the private repos of lovelaceaml-hub with --depth 1 into /tmp/p and add
   --projects /tmp/p to the next command. Any other week, skip this.
3. Run: python3 -I scripts/rules-tidy.py --seen /tmp/seen.txt --report /tmp/report.md
4. If rules/INSTRUCTIONS.md changed in the last 7 days, read it and rules/cloud-preface.md and add to the report any
   two rules that cannot both be followed, quoting both, each with a line ending <!-- fp:XXXXXXXX --> where XXXXXXXX
   is the first 8 characters of the sha256 of the two quotes. Skip any fp already in /tmp/seen.txt.
5. If there is nothing to report, stop and say only "Nothing to do." Open no PR and send no message.
6. Otherwise commit the report as docs/rules-tidy/latest.md on branch claude/rules-tidy-proposal and open or update one
   draft PR titled "Rules tidy suggestions", with the report as its body. For each finding, add the smallest fix you
   would make, in plain words. Change no other file.
```

## Rollout

Each step stands alone and nothing happens to open work until the step that applies it. A session already running keeps
what it loaded until it compacts, then reads the current file. No step removes a rule, so that is safe, but run step 3
when the RCM sessions are finished to keep it simple.

| # | Step | Undo |
|---|---|---|
| 1 | Answer the PR's two questions | Nothing to undo |
| 2 | Merge the PR. This changes only the repo, not the Mac or any session | Revert the merge |
| 3 | `bash ~/Projects/agent-config/scripts/apply-one-copy.sh --apply`, straight after step 2. Stops by itself if a live rules file changed since the snapshot | `--undo` on the same script |
| 4 | Paste `cloud/setup.sh` into each Claude cloud environment (done 2026-11-04, refreshed 2026-11-11). Codex cloud can't use it, see the README | Paste the earlier version from git history |
| 5 | Create the cloud scheduled task above | Delete the task |
| 6 | Spreadsheets to a pointer, then the others, one PR each, with the budget lowered each time | Revert, then apply again |
| 7 | Repos: link `CLAUDE.md` to `AGENTS.md` and remove the full-suite copy, one repo PR at a time, only after step 4 is confirmed. Repos used in Codex cloud keep their copy, because their `AGENTS.md` is all Codex cloud tasks get | Revert that repo's PR |
