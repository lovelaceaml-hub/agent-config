---
name: spreadsheet-rules
description: Anthony's rules for every spreadsheet any agent makes or changes. Read before creating or editing any Excel file.
---

## Spreadsheets use formulas and update themselves (Anthony's instruction, 2026-11-02)

His words: "this and all spreadsheets for all projects need to use the formulas and advanced formulas and auto update, etc."
This applies to every spreadsheet any agent makes or changes, in every project.
Every spreadsheet you create or rewrite has "Anthony Lovelace" as its Author and Last Modified By (never a tool name such as openpyxl).

- Every figure, total, status word and label that can be worked out on a report tab is a live formula, never a typed result. Use the Microsoft 365 functions his Excel has where they fit: Excel Tables and structured references, `XLOOKUP`, `SUMIFS`, `LET`, named `LAMBDA`s, `FILTER`, `SORT`, `UNIQUE`, `GROUPBY`, `NETWORKDAYS`, `TODAY`, conditional formatting.
- Source data sits on its own data tabs as Tables, and every report figure pulls from them, so adding a row updates the report with no formula edits. Charts read the same tables.
- Keep the data current by itself wherever the data allows: a flow, script or scheduled feed fills the data tabs, cloud first. A data tab says what fills it and when it last updated, so it never looks hand-typed.
- If part of it cannot update by itself, say which part and why when delivering. Never present a static copy as if it were live.
- Before delivering, recalculate in Excel, confirm no formula errors, and tie the totals back to the source. Check totals on the sheet (OK or Check) when the numbers matter.
- Made for Excel on the web: "It should be design with the expectation to be viewed through Microsoft online share point. Basically everything should adjust update change etc by itself using all available features." Check a file online in Viewing (`action=view` in its address), because opening it in Editing saves a new version.
- Layout: an Overview, a detail tab per period (a tab for each month of a year report) and data tabs behind them. "leave out explanations. keep it simple and easy to see and understand visually." The Overview's table holds the figures that matter; a supporting figure can stay a line in the chart ("no need to show low and high amount. Just keep the lines in the chart").
- The main figures stand out and the supporting ones stay quiet: "make it so that expected & received stand our while low and high do not so its easier to identify quickly." Bold on a light tint for the main ones, small gray for the rest.
- Raw data tabs: "there also needs to be a raw data tab where this information is pulled from." It still looks good: "it can still look nice and must have formulas. I just meant the data needs to come from somehwere." Never read this as a request for a plain restyle.
- "it needs to look like an actual person made this": the Author and Last Modified By are his name, and no cell, tab, comment or file property names Claude, AI, a model or a code library. This covers what the file shows. It never changes a truthful answer to him or to anyone who asks how a figure was worked out.
- Names: plain words he chose, and the year in the file name when a file holds one year ("change the wording from Expected Income to Expected payments. and put the year in the file name").
- An audit or sweep of existing spreadsheets covers only the current project's own files: "only the excel files that we created in this project need to be audited and fixed." Name what was left alone and why.
- A workbook a program rewrites whole on every run follows its project's own formula rule when it has one (in OM RCM: `docs/REPORT-DESIGN.md`, "Excel on the web").
- Explaining a spreadsheet or forecast: "ok not literally like im five but layman terms." Plain everyday words, no children's analogies. A message about one: "leave out the fluff. just show what is necessary."
