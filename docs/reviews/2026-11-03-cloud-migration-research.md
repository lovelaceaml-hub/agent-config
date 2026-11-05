# Cloud migration research (review of 2026-11-03)

Goal: take as much work as possible off Anthony's 16 GB MacBook (about 41 LaunchAgents, plus Claude, ChatGPT/Codex,
Chrome, OneDrive, Google Drive, Signal and Zoom). Research ran on 2026-11-04 in a Claude Code cloud session with six
Haiku helpers and web search. OM Revenue Cycle Management work is out of scope here; only its team-board roster in
this repo was read.

**How sure each figure is.** This cloud session could not open many vendor pages (GitHub docs, Apple and Google
support, Vercel, OpenAI, Firebase). Every figure carries a mark:

- ✔ read on the vendor's own page or changelog
- ◐ from search results or a second-hand source; check before relying on it
- ○ my estimate; measure on the Mac (commands in section 7)

## 1. Short version

1. **Plain scripts go to GitHub Actions, thinking jobs go to Claude cloud scheduled tasks.** Claude scheduled tasks
   use the same plan usage as his chats and agents (✔), so running scripts that don't need a model in Claude would
   eat into the weekly limit he keeps hitting. GitHub Actions minutes are separate and free up to a monthly allowance.
2. **Keep three kinds of job on the Mac:** signed-in browser work (payer portals), anything that touches patient
   identity details, and files that exist only on the Mac. Everything else in the 41 LaunchAgents is a candidate.
3. **Biggest quick RAM wins (updated 2026-11-04, see 9a):** fewer Claude sessions and fewer duplicate MCP servers per session; fewer open Chrome profiles plus Memory Saver, quitting unused Electron apps (Zoom,
   Signal, ChatGPT when idle), and turning off vendor background helpers. **Biggest disk wins:** OneDrive and Google
   Drive online-only, Claude/Codex transcript cleanup, Messages attachments in iCloud.
4. **Remove from the Mac:** Gemini CLI (stopped serving individual accounts on 2026-06-18), Jules (shuts down
   2026-12-31), GitHub Copilot CLI (nothing his Claude/Codex pair lacks).
5. **Patient details:** send the cloud only allow-listed fields and a random per-patient token; keep the token table
   on the Mac; scan every outbound file against the Mac's own patient list before it leaves.

## 2. Which service fits each job

| Job type | Best fit | Second choice | Keep on the Mac only when | Watch out for |
|---|---|---|---|---|
| Scheduled scraper of public pages | GitHub Actions cron (plain script) | Claude cloud scheduled task (if it needs judgment or summarising) | Never for public pages | Actions cron can run late or be skipped when GitHub is busy ◐; Claude tasks run at most hourly ✔ |
| Report builder (reads data, writes a summary, dashboard or doc) | Claude cloud scheduled task: clones private repos, uses his connectors, publishes artifacts ✔ | GitHub Actions if the report is a fixed script | The input files exist only on the Mac | Counts against Claude plan usage ✔ |
| Sync job (Drive ↔ GitHub, API ↔ sheet) | GitHub Actions with the keys in repo secrets | Claude scheduled task with connectors | One end is a Mac-only folder or app | Secrets in Actions secrets or Claude network secrets, never in the repo ✔ |
| Watcher (site, feed, repo, payer bulletin) | Claude scheduled task (hourly) or GitHub-event trigger ✔ | GitHub Actions on `schedule` / repo events | It needs a sign-in only the Mac has | Hourly is the Claude floor; Actions allows every 5 min ◐ |
| Local web dashboard | A private claude.ai artifact refreshed by a cloud scheduled task (what the RCM Team Board already does) | Cloudflare Pages + Cloudflare Access (free for up to 50 users ◐) | It is a dev server for an app he is building | Vercel Hobby: no password protection (needs Pro, $20/mo ◐) and non-commercial only ◐. GitHub Pages: private-repo Pages needs a paid plan and the site is still public ◐ |
| Speech-to-text (non-patient audio) | GitHub Actions running whisper.cpp / faster-whisper (CPU, free within minutes) | OpenAI `gpt-4o-mini-transcribe` about $0.003/min (◐), so about $0.18 per audio hour | The audio holds patient identity details (rule: process locally) | YouTube often blocks downloads from datacenter IPs ("confirm you're not a bot") ◐; captions via a cloud agent's web fetch are more reliable |
| Media work (ffmpeg, conversions) | GitHub Actions (about 14 GB free disk per run ◐, 6 h max per job ◐) | Claude cloud session (4 vCPU, 16 GB RAM, 30 GB disk ✔) | Source files are Mac-only and too large to upload | File results reach him as files (his rule), so the job must attach or upload them |
| Jobs that need a signed-in browser (payer portals, MFA sites) | **Mac**: Claude in Chrome or Playwright with a saved profile | None recommended | Always, for payer portals | Cloud browsers (Browserbase, Steel, Anchor) would hold his session cookies and see patient data; Browserbase's BAA is only on its top tiers ◐. A saved session cookie works without the password or MFA, so storing one in GitHub secrets is risky |
| One-off heavy coding or analysis | Claude Code cloud session or Codex cloud task | | Local app dev, simulator, dev servers | Codex **app automations** run on the Mac and need the app open ◐; they are not cloud jobs |
| Always-on small service | Avoid; see GCP note | GCP e2-micro (always free, 1 GB RAM, us-west1 / us-central1 / us-east1, 30 GB standard disk ◐) | | The README says "no always-on VM (too expensive)"; the rules still list "my GCP VM" (section 8) |
| Scheduled function inside an existing Firebase project | Firebase `onSchedule` (needs Blaze plan; 3 Cloud Scheduler jobs free per billing account, then $0.10/job/month ◐) | | | Only worth it if the code already lives in Firebase |

**Rule of thumb for each LaunchAgent:** does it need a model? → Claude scheduled task. Does it only run a script? →
GitHub Actions. Does it need his sign-in, patient identity details or Mac-only files? → stays, throttled.

## 3. Ranked actions and expected savings

Ordered by RAM saved per minute of his time. RAM matters more than disk on a 16 GB Mac: when memory pressure is
yellow or red, macOS swaps and everything slows.

| # | Action | RAM saved | Disk saved | His time | Cost |
|---|---|---|---|---|---|
| 0 | **Claude sessions** (section 9a): turn off unused MCP servers, run fewer local sessions at once, send long work to cloud sessions, restart long sessions, close idle Code-tab sessions | MCP copies measured at about 1 GB per session in one report ◐; Claude Code, the Claude app and Chrome each use 1.3–1.7 GB on his Mac (measured by the coordinating review session, not re-measured here) | — | 10 min | $0 |
| 1 | **Chrome:** Settings > Performance > Memory Saver = Maximum; Energy Saver on; keep only the two profiles the rules use (OptimuMedicine, Profile 5) open; remove unused extensions | Memory Saver: Google claimed up to 40% at launch ◐; an extension vendor's test found a discarded tab frees about 90–95% of its memory ◐; each closed profile window 200–500 MB ○ | small | 5 min | $0 |
| 2 | **Quit idle Electron apps and stop launch-at-login:** Zoom, Signal, ChatGPT desktop (keep the Codex app or CLI, not both) | 300–800 MB each while open ○ | — | 5 min | $0 |
| 3 | **Audit the 41 LaunchAgents** (commands in section 7). Turn off vendor helpers he doesn't need in System Settings > General > Login Items & Extensions > Allow in the Background; move his own script jobs per section 2 | Measured on his Mac 2026-11-04 by the coordinating review session: all background jobs together use about 610 MB, so the RAM win is small; the gain is fewer CPU spikes and OneDrive churn (section 9b) | logs and caches | 30–60 min with an agent preparing the list | $0 (Actions free minutes; Claude plan) |
| 4 | **Remove redundant AI tools:** Gemini CLI, Jules, Copilot CLI (section 5) | Only while they run; mainly fewer updaters ○ | 0.2–1 GB each ○ | 10 min | $0 |
| 5 | **OneDrive:** right-click big folders > Free up space; keep Files On-Demand on ◐ | Little | Full size of those folders | 5 min | $0 |
| 6 | **Google Drive for desktop:** Settings > Preferences > Google Drive > Stream files (not Mirror) ◐ | Little | Full size of mirrored files | 5 min | $0 |
| 7 | **Claude Code data:** set `cleanupPeriodDays` to 14 in `~/.claude/settings.json` (default 30) ✔. The safe-to-delete folders are listed on the docs page ✔ (`debug/`, `paste-cache/`, `image-cache/`, `shell-snapshots/`, `logs/` and others). Never delete `~/.claude.json`, `settings.json`, `plugins/`, `.credentials.json`, `agent-memory/`, `jobs/` or `daemon/` ✔. Desktop transcripts age out by `desktopSessionCleanupPeriodDays`, not `cleanupPeriodDays` ✔ | — | 0.5–5 GB ○ | 5 min | $0 |
| 8 | **Codex data:** old months under `~/.codex/sessions/YYYY/MM/` ◐ (move to Drive, don't just delete) | — | 0.2–3 GB ○ | 5 min | $0 |
| 9 | **Messages:** turn on Messages in iCloud and Optimize Mac Storage so old attachments stay in iCloud ◐. "Keep messages: 1 year" deletes older messages everywhere, so that one is his call | — | 1–10 GB for media-heavy chats ○ | 5 min | iCloud storage he already pays for |

Repo note: README step 3 covers Logi Options+, OneDrive (pause syncing, keep Files On-Demand), Spotlight and
transparency. Items 0, 1, 2 and 6 and section 9b belong there too.

## 4. Cost per month and the limits that matter

| Service | What he'd pay | Limits that matter |
|---|---|---|
| Claude Code cloud sessions and scheduled tasks | $0 extra; uses Max plan usage ✔ | Hourly minimum; 100 scheduled runs per account per hour ✔; runs are rejected when the usage window is spent unless usage credits are on ✔; a lost GitHub connection pauses tasks, then turns them off after 72 h ✔. Research preview ✔. Per-run time limit is not published |
| Codex cloud tasks | $0 extra; ChatGPT plan ◐ | Shares a 5-hour usage window with local Codex ◐. Secrets exist only during setup, not while the agent works ◐. Container size and max run time not published ◐ |
| GitHub Actions, private repos | $0 within the allowance: Free 2,000 min/mo, Pro 3,000 min/mo ◐. Default spending limit is $0, so no surprise bill ◐ | 6 h per job ◐; cron no more often than every 5 min, may run late ◐; the 60-day inactivity shut-off applies to public repos ◐. Since 2026-06-01, Copilot code review on private repos uses these minutes ◐. Hosted runner prices were cut up to 39% from 2026-01-01 ◐; a $0.002/min fee for self-hosted runners was announced, then postponed ◐ |
| Firebase scheduled functions | $0 for up to 3 scheduler jobs, then $0.10/job/month ◐; Blaze plan (card on file) ◐ | Pay-as-you-go over the free tier: set a budget alert |
| GCP VM | e2-micro free ◐; e2-small about $12/mo, e2-medium about $24/mo ◐; a stopped VM still bills its disk ◐ | e2-micro has 1 GB RAM: fine for a tiny watcher, too small for a browser or Whisper |
| Vercel | Hobby $0, Pro $20/user/mo ◐ | Hobby cron runs at most once a day ◐; function limit 300 s on Hobby ◐; Hobby is non-commercial ◐ (OM work is commercial) |
| OpenAI transcription (optional) | about $0.003–0.006/min ◐ | Pay-per-use: over $5 per task needs his OK (about 14–28 audio hours) |
| Cloudflare Pages + Access | $0 up to 50 users ◐ | |

Likely total for moving his script jobs: **$0/month**, provided script jobs go to Actions and only jobs that need a
model go to Claude.

## 5. AI tools on the Mac: overlap and what to remove

| Tool | What only it adds | Runs where | Verdict for the Mac |
|---|---|---|---|
| Claude desktop app + Claude Code CLI | His main agent; cloud sessions and cloud scheduled tasks that run with the Mac off ✔; Claude in Chrome for signed-in browser work | Both | **Keep.** Move the app's local scheduled tasks to cloud scheduled tasks: local ones skip runs while the Mac sleeps ✔ |
| ChatGPT desktop + Codex app/CLI | Second opinion; Codex cloud tasks; Luna helpers | Both | **Keep Codex** (app or CLI; they are the same agent ◐). Keep the ChatGPT desktop app closed when idle. Don't use Codex app automations for schedules: they run on the Mac ◐ |
| Gemini CLI | Nothing now: since 2026-06-18 it stops serving free, AI Pro and AI Ultra individual accounts; replaced by Antigravity CLI (`agy`) ◐ ([GitHub discussion](https://github.com/google-gemini/gemini-cli/discussions/28017)) | Local | **Remove.** Any script or LaunchAgent that calls `gemini` has been failing since June 18 |
| Antigravity (IDE / `agy`) | Gemini Flash helpers the rules mention; free individual quota is small ◐ | Local; cloud runs "coming soon" per leaks ◐ | **Keep only if Gemini Flash helpers are really used.** Otherwise remove and update the rules |
| Jules | Was an async cloud coding agent | Cloud | **Drop.** Read-only after 2026-11-11, shut down 2026-12-31 ◐. Export settings and sessions before Nov 11 if anything is there; branches and PRs stay on GitHub ◐ |
| GitHub Copilot CLI | Copilot models in the terminal; the Copilot cloud agent works from GitHub issues | Local / GitHub | **Remove the CLI.** It duplicates Claude Code and Codex. Copilot billing moved to token-based AI Credits on 2026-06-01 ◐ |

## 6. Keeping patient details out of cloud jobs

**What his rule does and doesn't cover.** HIPAA's Safe Harbor list has 18 identifiers. His rule removes names, dates
of birth, phones, addresses, emails and SSNs. It does not remove dates of service, member/policy IDs, account
numbers or claim numbers, which are also on the Safe Harbor list ◐ ([45 CFR 164.514](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-E/section-164.514)).
So data that follows his rule is still PHI under HIPAA, not de-identified. That is his chosen line; I note it so the
difference is known. The same applies to the free-OCR exception: it sends full identity details to clouds with no
BAA.

Patterns that work for a billing setup, strongest first:

1. **Allow-list, not scrubbing.** Each export to the cloud is built from a fixed list of columns (claim number,
   payer, CPT, amounts, dates of service, status, patient token). Anything not on the list never leaves. Free-text
   scrubbers miss things: Presidio's own README says it can't guarantee finding everything ◐ ([presidio](https://github.com/microsoft/presidio)),
   and in one independent test Presidio found 74% and Philter 79% of identifiers ◐.
2. **Random patient token.** Give each patient a random ID (for example `P-7F3K9Q`) and keep the token ↔ patient table
   only on the Mac (in the OM repo's local, git-ignored data folder or an encrypted file). Cloud jobs work on tokens;
   names come back only on the Mac. **Never use a plain hash of name + DOB**: the possible inputs are few enough to
   guess them all ◐ ([arXiv 1712.00871](https://arxiv.org/pdf/1712.00871)). If a repeatable token is needed, use an
   HMAC with a key kept in the login keychain.
3. **Outbound check against his own patient list.** Before any file is pushed, uploaded or pasted into a cloud job, a
   local script compares it with the Mac's patient table (names, DOBs, phones) and blocks on a match. This catches
   names, which regex and secret scanners can't ◐, and the list never leaves the Mac. Run it as a git pre-push hook in
   the OM repo and inside the export script.
4. **Format scanners as a second net.** gitleaks custom rules locally ◐ and GitHub secret-scanning custom patterns ◐
   for DOB and phone formats. Expect false positives; they don't replace item 3.
5. **Logs and telemetry carry counts and IDs, never rows.** The telemetry setup here already keeps prompts out
   (`otel/README.md`).
6. **Signed-in portal work stays on the Mac** (section 2). Portals show patient identity details on screen, so a
   cloud browser would receive them.

If he ever wants cloud processing of identity details under a BAA: Anthropic offers HIPAA readiness for the Claude
API (not Claude Code) ✔ ([Anthropic docs](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention.md)).
OpenAI signs BAAs for API endpoints eligible for zero data retention and for ChatGPT Enterprise, not ChatGPT Business
◐. Google's Workspace BAA covers Drive, Gmail and Gemini in Workspace (not Gemini in Chrome) once signed ◐
([Google HIPAA page](https://docs.cloud.google.com/security/compliance/hipaa)). That would cover Drive OCR in the
OptimuMedicine Workspace. The README records "no Google BAA" as his decision.

## 7. Measure before and after (light, read-only Mac commands)

Run these with `nice -n 19` so they stay light, and change nothing. Each runs on its own.

```bash
nice -n 19 bash -c 'ls ~/Library/LaunchAgents; launchctl list | grep -v com.apple'
```

```bash
nice -n 19 du -sh ~/.claude ~/.codex "$HOME/Library/Application Support/Claude" "$HOME/Library/Messages" 2>/dev/null
```

```bash
memory_pressure | tail -1
```

Activity Monitor > Memory, sorted by Memory, shows which apps hold the most. Note the Memory Pressure graph colour
before and after section 3.

## 8. What this repo says about his setup, and what is out of date

What it says: rules live on the Mac and sync here (`scripts/sync.sh`). `cloud/setup.sh` installs them in Claude Code
and Codex cloud environments with Haiku helpers. A hook asks before heavy local commands. The OM team board has 14
agents: 13 in the cloud and one on the Mac (Figures checker, hourly at :40). A weekly GitHub check runs on the Mac.
A script copies every 1Password login into the login keychain.

Items to fix or decide:

1. **GCP VM contradiction.** README: "no always-on VM (too expensive)". `rules/INSTRUCTIONS.md` tier 2 still lists
   "my GCP VM". One of them should change. If he has no VM, drop it from the rules.
2. **Gemini is out of date.** The rules name "Gemini Flash in Gemini/Antigravity" for helpers and let Gemini Flash
   agents run approved full suites. Gemini CLI no longer serves individual accounts (since 2026-06-18). The rules
   should say Antigravity (`agy`) or drop Gemini, and any job calling `gemini` needs checking.
3. **Codex app automations aren't cloud.** The rules list "a Claude-app scheduled task" as a Mac job, but not Codex
   app automations, which also run on the Mac ◐. Add them to that sentence.
4. **Weekly GitHub check status line is wrong.** `scripts/github-check.sh` writes `"ok":true` to the heartbeat even
   when it finds problems: it computes `ok` but never uses it. Only the pop-up notice is accurate. One-line fix:
   write `$ok`.
5. **Codex telemetry keys are still marked "VERIFY"** in `otel/README.md`.
6. **README step 3 (Mac load) is thin.** Add the Chrome, Electron-app, Drive and transcript items from section 3.
7. **Wording:** the rules say "scheduled routines" in places. Claude's docs now call them scheduled tasks (the docs
   URL is still `/routines`) ✔. Cosmetic.
8. **Figures checker** is the one team-board agent left on the Mac. If it only reads bank totals and report figures
   from files the cloud can also reach, it can move. If it reads Mac-only files, add the one-line reason the rules ask
   for.
9. **Keychain copy of all logins** (his chosen risk, recorded in the script). It matters for migration only because
   it is another reason not to copy those logins into cloud secrets for browser jobs.

## 9. Second round (2026-11-04, Opus helpers)

Four questions from the follow-up. The helpers ran on Opus as Anthony asked for this round. `cloud/setup.sh` does set
`CLAUDE_CODE_SUBAGENT_MODEL=haiku` with FORCE, but it had not been run in this cloud session (there was no
`~/.claude/settings.json`), so nothing forced Haiku and the Opus choice held.

### 9a. What actually lowers memory for Claude Code, the Claude app and Chrome

Measured on his Mac by the coordinating review session (not re-measured here): background jobs total about 610 MB, while Claude Code sessions, the Claude app and Chrome use
about 1.3–1.7 GB each. So these three are where the RAM is, not the LaunchAgents. Section 3's LaunchAgent item
moves down accordingly.

**Claude Code (terminal), ranked by measured effect**

1. **Cut duplicate MCP servers.** This is the biggest measured lever. Every session starts its own copy of every
   local (stdio) MCP server.
   - A Mac user with 4 sessions measured about 1.9 GB in MCP servers against 1.7 GB in the Claude Code processes
     themselves ◐ ([issue 28860](https://github.com/anthropics/claude-code/issues/28860)).
   - In another thread, one user measured their search servers at 120–190 MB each, about 1 GB per session; a
     different user ran their servers as one shared HTTP daemon and measured 42 MB in total ◐ ([issue 99831](https://github.com/anthropics/claude-code/issues/99831), open).
   - Fixes: turn off unused servers in `/mcp`; prefer `"type": "http"` servers that run once for all sessions; check
     `ps` for MCP processes left behind by closed sessions. One report found about 470 of them
     ([issue 79567](https://github.com/anthropics/claude-code/issues/79567), seen in search only).
   - `claude --safe-mode` starts a session without MCP, plugins and hooks, to see what they cost ✔
     ([troubleshooting](https://code.claude.com/docs/en/troubleshooting)).
2. **Fewer sessions at once.** Memory grows with sessions × MCP servers (same issues). Heavy or long work goes to cloud
   sessions (`claude --cloud` or claude.ai/code), which "run on cloud infrastructure instead of on your machine" ✔
   ([on the web](https://code.claude.com/docs/en/claude-code-on-the-web)). Only the browser tab stays on the Mac.
3. **Restart long sessions.** The docs warn when the heap passes 2.5 GB and advise restarting between major tasks
   (`claude --continue` picks up where it left off). `/compact` also frees memory, except in fullscreen rendering ✔ (troubleshooting). No measured
   figure for `/compact` or `/clear`.
4. **Keep it updated.** Releases 2.1.310–2.1.318 include memory fixes: macOS sessions with many running Bash
   commands (2.1.318), and two that apply to headless/SDK sessions only (many plugins; many subagents) ✔ ([changelog](https://code.claude.com/docs/en/changelog)). No figures given.
5. **Not a fix:** `NODE_OPTIONS=--max-old-space-size` doesn't apply to the native (compiled) binary, and a cap means it
   may crash at the limit ◐ ([issue 20777](https://github.com/anthropics/claude-code/issues/20777)).

**Claude desktop app**

1. **Close or archive Code-tab sessions you aren't using.**
   - One user saw each session as its own process at 200–500 MB, plus its own MCP servers ◐ (issue 99831); this is
     not confirmed by Anthropic.
   - A Windows report says closed sessions kept their MCP servers running, about 10 GB across 121 processes ◐
     ([issue 101376](https://github.com/anthropics/claude-code/issues/101376), seen in search only).
2. **Same MCP cuts as above.** The Code tab also loads servers from `claude_desktop_config.json` ✔
   ([desktop](https://code.claude.com/docs/en/desktop)), so check both lists.
3. **Expect a baseline.** One idle measurement was 1.18 GB across 9 processes, on Windows ◐
   ([issue 40633](https://github.com/anthropics/claude-code/issues/40633)). Reports of growth over many hours (from
   mirror sites, unconfirmed) point to **relaunching it once a day**.
4. **Long tasks: pick Cloud in the environment selector** instead of Local ✔.

**Chrome**

1. **Memory Saver on Maximum.**
   - Google's launch claim was "up to 40% and 10GB less" ◐; one news report said up to 30% ◐. Savings depend on how
     many tabs sit idle.
   - "Balanced" discards tabs only under memory pressure, so it saves less ◐.
   - A discarded tab frees about 90–95% of its memory, per an extension vendor's test ◐
     ([Supercharge](https://www.superchargebrowser.com/library/chrome-native-memory-saver-review/)).
2. **Find the heavy tabs.** Hover over a tab to see its memory (Chrome 119+) ◐
   ([9to5Google](https://9to5google.com/2023/11/07/chrome-tab-memory-usage/)). Window > Task Manager lists every tab,
   extension and profile process. chrome://discards discards tabs by hand.
3. **Close the profiles and extensions he doesn't need.** No trustworthy per-profile or per-extension figure exists;
   read the real numbers in Chrome's Task Manager ○.
4. **The claude.ai/code tab** for cloud sessions is one more tab; it replaces a local session that also runs MCP
   servers ○.

### 9b. OneDrive re-reading 33,938 files: keep program output out of the synced library

The library is small by Microsoft's measure: keep it under about 300,000 items, and a rollout to 1,000,000 began
2026-04-22 ◐ ([restrictions page](https://support.microsoft.com/office/restrictions-and-limitations-in-onedrive-and-sharepoint-64883a5d-228e-48f5-b3d2-eb39e07630fa)).
The re-reads come from constant writes, not size. Microsoft documents a full sync only after a reset or unlink ◐;
reports that touching many files sets off a re-scan are community-only ◐.

Ranked fixes:

1. **Move working folders out.** Repos, virtual envs, `node_modules`, caches, logs and script output go in
   `~/Projects` (or `~/Automation`), outside `~/Library/CloudStorage/OneDrive-*`. Only finished reports go into
   OneDrive. This fixes the cause and needs no admin. **A symlink doesn't help:** "OneDrive doesn't support syncing
   using symbolic links or junction points" ◐ (restrictions page).
2. **Write to a staging folder, then one move.** Scripts write to `~/Projects/<job>/out/`. When a report is final, a
   single `mv` puts it in the synced folder, so OneDrive sees one new file instead of many rewrites. ○ No Microsoft
   page describes how the Mac client handles moves; that this calms it is my expectation, not documented.
3. **Publish straight to SharePoint and skip the synced folder:**
   - **rclone, one-shot:** `rclone copy out/ <remote>:Reports` with the `onedrive` backend pointed at the SharePoint
     site's document library. It runs no daemon and keeps no local copy. Set `drive_id` so it can't pick the wrong
     library ◐ ([rclone forum](https://forum.rclone.org/t/rclone-onedrive-forcing-documents-drive-selection/50592),
     [rclone docs](https://rclone.org/onedrive/)).
   - **Microsoft Graph upload** from a script or GitHub Actions: `PUT /drives/{id}/items/{parent}:/{name}:/content`
     for small files, an upload session for large ones ◐. Use an app registration with **`Sites.Selected`**, which can
     reach only the sites an admin grants it ◐ ([Microsoft 365 dev blog](https://devblogs.microsoft.com/microsoft365dev/controlling-app-access-on-specific-sharepoint-site-collections/)).
     In Actions, the tenant ID, client ID and secret go in Actions secrets.
   - **Power Automate** "Create file" works but fails when the name already exists and struggles near 70–100 MB ◐.
4. **Choose Folders (selective sync)** only stops cloud folders coming down. It doesn't stop local writes inside the
   synced folder from uploading ◐ ([Microsoft](https://support.microsoft.com/en-us/office/choose-which-onedrive-folders-to-sync-to-your-computer-62539dc7-bc9e-4091-8863-b6833cc2ee88)).
5. **Admin exclusions** (needs the Microsoft 365 admin): blocking file types in the SharePoint admin center blocks
   upload only and takes about 8 hours ◐ ([Learn](https://learn.microsoft.com/en-us/onedrive/block-file-types)).
   Mac ignore-list keys (`EnableODIgnore` and similar) are documented only by an MDM vendor and the names disagree
   between sources ◐. A folder-name exclusion (for example `node_modules`) was announced for Windows and Mac in 2026
   (MC1430530) ◐; whether it has reached the Mac is unconfirmed.

Temp files (`.tmp`) aren't synced and `.DS_Store` normally isn't ◐, but `.git`, logs, caches and `.json` output all
are. Only moving them out stops the churn.

### 9c. Helper model and session start cost (documented)

From Claude Code's own docs ✔:

- **Which model a helper gets, in order:** 1) the `model` passed when it is launched, 2) the agent file's `model`
  line, 3) `CLAUDE_CODE_SUBAGENT_MODEL`, 4) the main session's model. Before v2.1.251 the environment variable came
  first ([sub-agents](https://code.claude.com/docs/en/sub-agents)).
- **`CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` is documented** and needs **Claude Code v2.1.257 or later**. With it, helpers,
  teammates and workflow agents all run on the forced model. Two exceptions still run on the main model: **forks**,
  and skills that run as a subagent with `model: inherit`. `/tasks` shows the model each helper runs on ✔
  ([sub-agents](https://code.claude.com/docs/en/sub-agents), [env-vars](https://code.claude.com/docs/en/env-vars)).
- **Explore:** uses the main session's model. Setting `CLAUDE_CODE_SUBAGENT_MODEL` alone doesn't change Explore or
  Plan; FORCE does ✔. So an Opus desktop session launching Explore without FORCE in effect runs Explore on Opus.
- **The desktop Code tab reads the same `~/.claude/settings.json`**, env block included ✔
  ([desktop](https://code.claude.com/docs/en/desktop)). The two documented ways it can still miss:
  1. **Version.** "The Code tab runs its own copy of Claude Code, which has its own version number", separate from the
     terminal `claude` ✔. If the Code tab is older than v2.1.257, FORCE does nothing there. Check with `/status`
     inside the Code tab.
  2. **Launch environment.** When the desktop app starts a session, "Claude Code ignores an `env` value from any
     settings file for a variable the launch environment already sets", and the debug log names each ignored
     variable ✔ ([settings reference](https://code.claude.com/docs/en/settings-reference)). A variable set in a
     saved local environment in the desktop app beats `settings.json`.
- **Session start cost.** No doc gives a typical starting size; the 86k figure isn't documented anywhere. What loads
  at start ✔ ([context window](https://code.claude.com/docs/en/context-window),
  [features overview](https://code.claude.com/docs/en/features-overview), [memory](https://code.claude.com/docs/en/memory),
  [skills](https://code.claude.com/docs/en/skills)):
  - the system prompt and built-in tools
  - every `CLAUDE.md` in full, including `@` imports (the docs suggest under 200 lines each) and auto memory (first
    200 lines or 25 KB)
  - skill descriptions, which get about 1% of the context window
  - MCP tool names and server instructions; full schemas load only when used, because tool search is on by default
  The Code tab adds servers from `claude_desktop_config.json` ✔. Its built-in computer-use, browser and preview
  servers may add more when turned on; computer use is off by default ○. So desktop may start heavier than the CLI ○. **`/context`** (also in the Code tab) shows the breakdown.
  The documented cuts:
  - turn off unused MCP servers in `/mcp`
  - hide unused skills with `skillOverrides` or `disable-model-invocation: true`
  - trim `CLAUDE.md` and move detail into path-scoped rules or skills
  - `/clear` between tasks
  ✔ ([costs](https://code.claude.com/docs/en/costs), [features overview](https://code.claude.com/docs/en/features-overview)). His `rules/INSTRUCTIONS.md` is 122 lines, and the cloud copy
  adds a preface. Run `/context` once in the Code tab to see which part of the 86k is his.

### 9d. Replacing the Mac's signed-in browser job with a cloud one

**Short answer: it doesn't fit his rule.** A payer portal shows patient names, DOBs and addresses on screen. Any cloud
browser receives them: in the page it renders, its screenshots and its recordings. HHS says a cloud provider that
handles ePHI is a business associate even if it holds only encrypted data ◐
([HHS cloud guidance](https://www.hhs.gov/hipaa/for-professionals/special-topics/cloud-computing)).

| | Works | Breaks or risks |
|---|---|---|
| Playwright saved sign-in (`storageState`) in GitHub Actions | Reuses cookies and local storage ◐ | Doesn't save sessionStorage, so some portals won't restore ◐ ([Playwright issue](https://github.com/microsoft/playwright/issues/38682)). Sessions expire, so it needs a fresh sign-in. Anyone with write access to the repo can read its secrets ◐ ([GitHub hardening guide](https://docs.github.com/en/enterprise-cloud@latest/actions/security-guides/security-hardening-for-github-actions)), and log masking can be bypassed ◐. **Playwright traces and screenshots capture whole pages, patient details included** ◐ |
| App-based codes (TOTP) generated in the job from a stored seed | Works for portals that offer authenticator-app MFA ◐ | The seed then sits in the cloud. SMS and push MFA can't be automated ○ |
| Cloud browser services (Browserbase, Steel, Anchor, Browserless) | Keep sign-ins in saved profiles ◐ | Rendering patient details there breaks his rule. A BAA is offered only on enterprise tiers (Browserbase, Anchor) ◐; for Steel it's unclear; for Browserless none was found ◐ |
| ChatGPT Work cloud browser | He types the password once; cookies are kept ◐ ([MacStories](https://macstories.net/stories/hands-on-with-chatgpt-works-new-cloud-browser-feature/)) | CAPTCHAs and sign-in checks sometimes block it ◐. HIPAA coverage only on OpenAI's healthcare/regulated plans ◐ |
| Any of the above, from a datacenter IP | | Bot scoring (Cloudflare) and "new device or location" checks trigger extra MFA or lockouts ◐. Logins show up in payer audit logs from unfamiliar IPs ○. Availity's terms define screen scraping and bots as "Scraping Methods" (the restriction itself was cut off in the snippet) and forbid sharing a login ◐ ([Availity OAA](https://essentials.availity.com/availity/documents/Availity_OAA.pdf)) |

What fits the rule, best first:

1. **Keep it on the Mac, scheduled and light.** It keeps his Chrome profile, 1Password autofill and home IP, and
   needs no new vendor. It's a few minutes of browser memory while it runs, not all day.
2. **Trigger it from the cloud, run it on the Mac:** a GitHub self-hosted runner on the Mac connects outbound only ◐.
   Caveats ◐: anyone with write access to that repo can run code on the Mac, and **job logs and artifacts upload to
   GitHub**, so the job must print no patient details and upload no traces or screenshots. Use a dedicated private
   repo, manual dispatch and an environment approval.
3. **No browser at all:** clearinghouse APIs for eligibility (270/271) and claim status (276/277), such as Availity,
   Optum and Stedi ◐. These requests carry the patient's name and DOB to the clearinghouse, which signs a BAA. That
   still counts as "a cloud" under his rule, and the README records "no Stedi". So it's listed for completeness, as
   his call.

## 10. Not verified in this session

Retry once these hosts can be reached: official GitHub Actions billing page (minutes, runner size, cron minimum),
Codex limits and container size, Apple support (Messages, Storage), Google support (Drive for desktop, Chrome Memory
Saver), Vercel pricing, OpenAI audio pricing, and Claude scheduled task per-run time limit. No source gave measured
RAM for OneDrive, Google Drive or the ChatGPT/Codex apps; section 7 measures them directly.

## Sources

Claude
- ✔ Scheduled tasks (routines): https://code.claude.com/docs/en/routines
- ✔ Cloud environments (4 vCPU / 16 GB / 30 GB, network levels, secrets): https://code.claude.com/docs/en/cloud-environments
- ✔ Claude Code on the web: https://code.claude.com/docs/en/claude-code-on-the-web
- ✔ Desktop scheduled tasks (skip while asleep): https://code.claude.com/docs/en/desktop-scheduled-tasks
- ✔ `~/.claude` directory, cleanup and `cleanupPeriodDays`: https://code.claude.com/docs/en/claude-directory
- ✔ HIPAA readiness for the Claude API: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention.md

OpenAI / Codex
- ◐ Codex app automations: https://developers.openai.com/codex/app/automations
- ◐ Automations need the app open: https://community.openai.com/t/codex-scheduled-tasks-only-run-after-i-manually-open-codex-and-keep-my-windows-laptop-awake-and-unlocked-preventing-fully-autonomous-execution/1391015
- ◐ Codex cloud environments and secrets: https://developers.openai.com/codex/cloud/environments, https://developertoolkit.ai/en/codex/automate/cloud-environments/
- ◐ Codex cloud resource limits undocumented: https://community.openai.com/t/codex-cloud-the-job-was-killed-during-the-step-likely-due-to-resource-limits/1367254
- ◐ Transcription price: https://cloudprice.net/models/gpt-4o-mini-transcribe, https://costbench.com/software/ai-transcription-apis/openai-whisper/

GitHub
- ◐ Copilot code review uses Actions minutes from 2026-06-01: https://github.blog/changelog/2026-04-27-github-copilot-code-review-will-start-consuming-github-actions-minutes-on-june-1-2026/
- ◐ 2026 Actions pricing changes: https://github.blog/changelog/2025-12-16-coming-soon-simpler-pricing-and-a-better-experience-for-github-actions/, https://resources.github.com/actions/2026-pricing-changes-for-github-actions/, https://itbrief.news/story/github-cuts-actions-runner-prices-adds-new-usage-fee
- ◐ Included minutes: https://www.thepricer.org/how-much-does-github-actions-cost/ (official: https://docs.github.com/en/billing/managing-billing-for-github-actions/about-billing-for-github-actions)
- ◐ Scheduled workflow delays and 60-day rule: https://cronping.com/solutions/github-actions, https://discourse.julialang.org/t/ann-required-updates-to-tagbot-yml/49249
- ◐ GitHub Pages and private repos: https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages
- ◐ Copilot AI Credits billing: https://roboin.io/article/en/2026/04/28/github-copilot-moves-to-credit-based-billing/

Google
- ◐ Gemini CLI stops serving individual accounts 2026-06-18: https://github.com/google-gemini/gemini-cli/discussions/28017, https://www.theregister.com/ai-ml/2026/05/20/bye-bye-gemini-cli-google-nudges-devs-toward-antigravity/5243605
- ◐ Jules shutdown: https://smartscope.blog/en/blog/google-jules-shutting-down-december-31-read-only-2026/, https://www.pcgameshardware.de/Kuenstliche-Intelligenz-Hardware-279517/News/google-jules-einstellung-november-2026-daten-export-antigravity-1558327/, https://www.testingcatalog.com/cloud-execution-is-coming-to-antigravity-soon/
- ◐ Cloud Scheduler pricing: https://cloud.google.com/scheduler/pricing; scheduled functions: https://firebase.google.com/docs/functions/schedule-functions
- ◐ Free tier e2-micro: https://cloud.google.com/free/docs/free-cloud-features; VM prices: https://cloud.google.com/compute/all-pricing
- ◐ Workspace BAA scope: https://docs.cloud.google.com/security/compliance/hipaa
- ◐ Drive for desktop stream/mirror: https://support.google.com/drive/answer/13470231
- ◐ Chrome Memory Saver: https://support.google.com/chrome/answer/12929150, https://www.engadget.com/google-chrome-memory-saver-battery-saver-170334721.html, https://www.superchargebrowser.com/library/chrome-native-memory-saver-review/

Microsoft / Apple
- ◐ OneDrive Files On-Demand for Mac: https://support.microsoft.com/en-au/onedrive/save-disk-space-with-onedrive-files-on-demand-for-mac
- ◐ Messages "Keep messages": https://support.apple.com/guide/messages/icht1035/mac, https://discussions.apple.com/thread/253244450
- ◐ Login Items "Allow in the Background": https://discussions.apple.com/thread/254341579

Vercel, Cloudflare, browsers
- ◐ Vercel cron limits: https://vercel.com/docs/cron-jobs/usage-and-pricing, https://vercel.com/changelog/cron-jobs-now-support-100-per-project-on-every-plan
- ◐ Vercel function limits: https://vercel.com/docs/functions/limitations; password protection: https://vercel.com/docs/deployment-protection/methods-to-protect-deployments/password-protection
- ◐ Cloudflare Access free plan: https://www.cloudflare.com/plans/sase-zero-trust/
- ◐ Browserbase plans: https://docs.browserbase.com/account/billing/plans; Steel: https://docs.steel.dev/overview/pricing; Anchor: https://docs.anchorbrowser.io/pricing.md
- ◐ yt-dlp blocked from cloud IPs: https://github.com/yt-dlp/yt-dlp/issues/10128

De-identification
- ◐ Safe Harbor identifiers: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-E/section-164.514, https://www.accountablehq.com/post/complete-list-of-the-18-hipaa-identifiers-for-de-identification-safe-harbor
- ◐ Hashing identifiers is reversible: https://arxiv.org/pdf/1712.00871
- ◐ Presidio: https://github.com/microsoft/presidio; Philter: https://pmc.ncbi.nlm.nih.gov/articles/PMC7156708/; comparison: https://surgicalneurologyint.com/surgicalint-articles/evaluating-the-accuracy-of-automated-and-semi-automated-anonymization-tools-for-unstructured-health-records
- ◐ OpenAI BAA: https://www.accountablehq.com/post/is-openai-hipaa-compliant-current-status-baas-and-secure-alternatives
