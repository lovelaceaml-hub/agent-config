---
name: browser-rules
description: Anthony's rules for any browser work (browser pane, Claude in Chrome, computer use): profiles, tab groups, sign-ins, speed. Read before the first browser step.
---

## Fast, reliable browser work (Anthony's instruction, 2026-10-22)

Anthony wants browser tasks completed as quickly as practical, including repetitive work.

- Establish the relevant records from the owning source before bulk edits. Do not spend time updating unused or irrelevant records unless Anthony asks for them. Preserve later scope corrections in the checkpoint.
- Prefer a capable connected tool; otherwise use the supported browser interface and stable semantic locators. Use local Mac clicking as a fallback when browser controls cannot complete the task. Follow the active tool's restrictions; do not replace UI work with undocumented endpoints, cookies, hidden application state or credential extraction.
- Inspect a representative form once, then batch the known sequence for each record. Avoid a separate model/tool round trip for every click and avoid repeated full-page snapshots. Use narrow DOM reads or visible control values for the next decision.
- Keep browser calls comfortably below the runtime deadline: normally 2 to 4 records or about 30 to 45 seconds per call, reducing the batch when forms are slower. A 60-second call timeout reset the browser runtime during the payer task; do not run an unbounded batch.
- Check the exact record identity, change only authorized fields, verify the intended values and preserve other fields. Save an atomic checkpoint after each completed record. For consequential configuration, verify persistence by reopening the saved record. Speed does not authorize skipping necessary checks.
- For custom dropdowns that ignore pointer selection, use their supported keyboard controls (Home/Arrow keys, then Enter) and read the selected value. Keyboard Enter also recovered an unresponsive Yes confirmation. Do not assume the click saved the record.
- Reuse a healthy browser/tab binding. If a call is interrupted, inspect the current form and checkpoint before saving again. Follow the browser's troubleshooting guidance; a fresh claimed task tab recovered an orphaned debugger after a runtime reset. Avoid extended cycles of blind clicks or repeated reconnects.
- Keep progress updates brief and quantitative. Do not ask again for permissions already granted for the same action and scope. Do not disable extensions or restart a shared browser without applicable authorization.

- After an approved browser restart, restore prior windows through the browser's normal Recently Closed/Restore Window controls and verify the live windows. A copied session backup or successful restart command alone is not proof that tabs were restored.

## Browsers, from Cloud first (Anthony's instruction, 2026-10-29)

Browsers (the browser pane, Chrome control and computer use run on my Mac)
- Use them for anything that needs my sign-in, for testing my own apps and for pages the cloud can't reach. Read public pages in the cloud.
- Group tabs by task: at most 3 tabs per group, and open each group in its own new Chrome window under the right profile. Profiles: OptimuMedicine (anthony.lovelace@optimumedicine.com) for work (claims, payer portals, OM); Profile 5 (lovelace.aml@gmail.com) is the default for everything else. Don't use the other profiles. In Claude in Chrome (checked 2026-10-30) "Browser 1" is OptimuMedicine and "Browser 2" is lovelace.aml: pick with `select_browser` before opening tabs; if the names change, open myaccount.google.com in a new tab to see which account it is, then close it. A session's first tab group opens in its own new window.
- Mute media, close each group's window when its task is done, and prefer text reads over screenshots.
- Sign-ins: credentials never go in files, prompts, logs or chat. Work credentials (OptimuMedicine) live in 1Password; personal ones in Apple Passwords. Use the profile's saved session first. Sign-in automations I approve (the OM RCM extension, My Memo Helper) may fill passwords and sign-in codes straight from 1Password, the Keychain or GitHub secrets. In a chat, use Claude in Chrome's 1Password autofill and its verification-code step. A personal secret a shell needs (such as an API key) keeps a copy in the login keychain, read with `security find-generic-password`.
