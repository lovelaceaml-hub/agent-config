## Manual claim notes require specific approval (Anthony, 2026-10-30)

This applies universally to every agent, thread, helper and scheduled task. Stage every proposed manually authored claim note, payment note, memo or edit in a local review file Anthony can open, then wait for his approval of the specific text and target before saving it. Continue independent account work while approval is pending. Work first, note last; approval to work an account is not approval to write its note. Only our notes count toward the one-note-per-claim-per-day limit; other staff and system history do not count. Edit our existing same-day note for later additions. Explicitly requested wording governs that specific approved edit and may override general style. Never treat one approved note as blanket approval for later notes. Reopen and verify each approved save.

# Anthony's local projects

## Account work before notes (Anthony, 2026-10-30)

Every agent, thread, helper and scheduled task must follow **Account work comes before notes** in `docs/ADVANCECLAIM-POSTING.md` (Mac: `/Users/anthony/OM - Revenue Cycle Management/docs/ADVANCECLAIM-POSTING.md`). Investigate the actual cause, take the appropriate action, verify the result, then record the factual conclusion. A note, status check or promised investigation does not complete account work. Resolve supported corrections and submit through the authorized route instead of repeating rejection notes, checking later acceptance to avoid duplicates. Keep Anthony informed of material findings and uncertainty. Ask for necessary direction or confirmation while continuing every independent claim until work is complete or all remaining useful work is concretely blocked. An unanswered question is not approval, and a stop instruction remains in effect.

## Mandatory AdvanceClaim note check (Anthony, 2026-10-30)

This applies to every agent, thread, helper and scheduled task that writes claim notes, payment notes or memos, regardless of project or where the work began. Read the complete **Notes in AdvanceClaim** section of `docs/ADVANCECLAIM-POSTING.md` before a note-writing session. On Anthony's Mac its canonical home is `/Users/anthony/OM - Revenue Cycle Management/docs/ADVANCECLAIM-POSTING.md`. A handoff or memory summary is not a substitute. Pass that source and the current scope to any helper.

- One note per claim per claim-system day applies only to **our notes under Anthony's login**. Other people's notes and system notes do not count and do not block our note. Only our notes can be edited. Add later facts or corrections to our existing same-day note, preserving earlier verified information. Notes cannot be deleted.
- Draft the complete final wording before opening the editor. Check factual evidence, source attribution, the guide's full wording/style rules and the five worklist questions. Run `scripts/check_claim_note.py` on a local draft when shell access is available, then manually check the full rules. The screen is an aid, not proof of compliance.
- Check the live claim, claim-system day and our existing same-day notes before saving. Read back the complete editor text and confirm Notes/Update, never an AR code. Any failed or missing check blocks Save. Never save a placeholder, even temporarily. If the supported UI requires one, stop that write and report the limitation.
- Save only the complete compliant text, then reopen the claim and read it back. Inspect an uncertain save before retrying. Editing the same row for a wording correction does not permit adding a second row.


## AdvanceClaim payer Boxes 9a and 9b (Anthony's instruction, 2026-10-23)

- Keep **CMS1500 9A** (`HCFA9a`) and **CMS1500 9b Other Insured DOB** (`HCFA9bOtherInsuredDOB`) **OFF / unchecked** when creating or editing AdvanceClaim payer settings.
- Do not enable either setting based on historical payer recommendations, old checkpoints or copied payer defaults. This standing instruction supersedes earlier Box9a-on recommendations and the earlier instruction to leave Box9b unchanged. Change it only if Anthony explicitly directs otherwise.
- After saving payer-setting changes, reopen the exact payer and verify both controls remain off, while preserving other settings outside the authorized task.

## Full-suite testing requires Anthony's explicit approval (2026-10-17)

This rule applies to every agent and project, including delegated agents, CI,
release wrappers and scheduled jobs. It supersedes any older instruction below
that says to run a full suite by default.

- Run a full repository or project test suite only when Anthony's current prompt
  explicitly requests full-suite testing, or after recommending the exact suite
  and receiving his explicit approval immediately before executing it.
- Approval covers only the named project, suite and run. A generic request to
  test, verify, finish, release or deploy is not approval for a full suite.
- Keep focused checks tied to the change: selected test files or cases, syntax,
  types, lint, guards and limited smoke checks. Do not recreate a full suite by
  splitting it into several supposedly focused commands.
- Full suites must not start automatically on pushes, pull-request updates,
  merges or schedules. In workflows, use a manual dispatch and an explicit
  `full_suite_approved` input that defaults to false. Agents may set it true only
  for the current user-authorized run; a release request alone does not qualify.
- Pass this rule and the precise approved scope to every helper. Before invoking
  a script, package command, deploy hook or workflow, inspect what it runs. Report
  focused evidence and any full suite left unrun without claiming a full pass.


## Fast, reliable browser work (Anthony's instruction, 2026-10-22)

Anthony wants browser tasks completed as quickly as practical, including repetitive work.

- Establish the relevant records from the owning source before bulk edits. Do not spend time updating unused or irrelevant records unless Anthony asks for them. Preserve later scope corrections in the checkpoint.
- Prefer a capable connected tool; otherwise use the supported browser interface and stable semantic locators. Use local Mac clicking as a fallback when browser controls cannot complete the task. Follow the active tool's restrictions; do not replace UI work with undocumented endpoints, cookies, hidden application state or credential extraction.
- Inspect a representative form once, then batch the known sequence for each record. Avoid a separate model/tool round trip for every click and avoid repeated full-page snapshots. Use narrow DOM reads or visible control values for the next decision.
- Keep browser calls comfortably below the runtime deadline: normally 2–4 records or about 30–45 seconds per call, reducing the batch when forms are slower. A 60-second call timeout reset the browser runtime during the payer task; do not run an unbounded batch.
- Check the exact record identity, change only authorized fields, verify the intended values and preserve other fields. Save an atomic checkpoint after each completed record. For consequential configuration, verify persistence by reopening the saved record. Speed does not authorize skipping necessary checks.
- For custom dropdowns that ignore pointer selection, use their supported keyboard controls (Home/Arrow keys, then Enter) and read the selected value. Keyboard Enter also recovered an unresponsive Yes confirmation. Do not assume the click saved the record.
- Reuse a healthy browser/tab binding. If a call is interrupted, inspect the current form and checkpoint before saving again. Follow the browser's troubleshooting guidance; a fresh claimed task tab recovered an orphaned debugger after a runtime reset. Avoid extended cycles of blind clicks or repeated reconnects.
- Keep progress updates brief and quantitative. Do not ask again for permissions already granted for the same action and scope. Do not disable extensions or restart a shared browser without applicable authorization.

- After an approved browser restart, restore prior windows through the browser's normal Recently Closed/Restore Window controls and verify the live windows. A copied session backup or successful restart command alone is not proof that tabs were restored.
