---
name: hawkes-tool-excel
description: "The Excel expert for every Hawkes statistics surface that teaches Excel: OT learn-screen panels, QB Solution/SBS tech blocks and the Function Finder (BEG4, DIS4, DBS2). One route list keyed to the Function Finder's operations (each function, ToolPak dialog, chart or menu route with its Microsoft source, evidence, tested version and status), a where-used index with each OT panel's walk state, known quirks, and the change-impact report the monthly release watch uses. Load it BEFORE writing, checking or answering anything about an Excel step, formula, ToolPak output, chart or Excel's rounding. Triggers: Excel expert, which Excel function, is this Excel route right, Excel route list, where is NORM.S.INV used, what does an Excel update touch, Excel release notes, Excel changed, add an Excel route, Excel for chapter 12, Excel for DBS or DIS, Excel source missing. Pairs with hawkes-tech-capture-excel (screenshots), hawkes-qb-tech-answers (QB answers), hawkes-ot-walk (OT reviewer) and hawkes-other-technologies-widget."
---

# Excel expert

One place that knows every Excel route Hawkes teaches, the Microsoft page behind each one, and
where each one is used. The OT walk's Excel reviewer, the QB tech-answer step and Function Finder
edits all load this skill, so all three surfaces teach the same route. Excel means **Microsoft 365
Excel only** (Hala 2026-12-05). Never propose a form, note or test for Excel 2021 or older.

> **NO CLAIM WITHOUT EVIDENCE (binding).** A statement about what Excel does, shows or rounds
> needs (1) a Microsoft page, quoted in OT `_build/tool_docs.py`, or (2) a capture or live test
> Hala has seen and approved. A route in the list with `status: gap` has neither yet: say
> "unverified" and ask, never fill in from memory.

## Files

| File | What it is | Who writes it |
|---|---|---|
| `references/excel_routes.json` | One row per Function Finder operation (94 on 2026-12-06): FF cards, functions, ToolPak dialogs, charts and menus, the routes that identify it (`key_routes`), sources, OT examples, QB files, OT Excel version, `status` (walked / built, not walked / FF only / gap) + `why`, `ot_walked`, `ot_not_walked` | `scripts/build_excel_routes.py` |
| `references/excel_where_used.json` | Route -> every OT panel, QB file and FF card that uses it in a formula or step, `mentioned_only` places that only name it (a note, another tool's panel), Microsoft URL, `tool_docs` key | same script |
| `references/template_drift.json`, `references/TEMPLATE_DRIFT.md` | The Excel card of every QB tech-block template (QB-source `tools/tech_block_templates/`) checked against this route list and its source (checks A, B, C, D, R, E) | the builder, through hawkes-qb-method-blocks `scripts/template_drift.py` |
| `references/EXCEL_ROUTES.md` | Both of the above, readable | same script |
| `references/excel_quirks.md` | Hand-kept facts with their evidence (rounding, spills, ToolPak limits) | by hand, evidence first |
| `scripts/excel_impact.py` | "This change touches these places": by route name or from release-note text; OT panels with their walk state, QB, FF and the instructor guide rows | - |
| `scripts/audit_excel_guide.py` | Audit of the Excel instructor guide against the route list (7 checks); `--accept` saves the route state an approved guide update reflects | - |
| `references/guide_snapshot.json` | Route state at the last approved guide update (the "since" check compares against it) | `audit_excel_guide.py --accept` |

Never hand-edit the three generated files. Rerun the builder after any OT, QB or FF change that
touches an Excel step:

```
python scripts/build_excel_routes.py              # BEG4 QB writer files
python scripts/build_excel_routes.py --qb-books BEG4,BEG3   # add a book's writer folder
```

It reads `beg-evaluation/stat-tools/BEG_Function_Finder.html` (DATA, STEPS.xl, SOURCES),
the OT panels (`otpan-xl` and every panel for mentions), `QB-source/<book>/json writer` (the green
"Excel &middot;" card) and OT `_build/tool_docs.py` + `tool_manifest.json`. It writes nothing
else.

## Status of a route row

Only the OT panels and QB files of the operation's own BEG4 chapters (FF `ch`) count for it:
NORM.S.INV in a ch11 test panel says nothing about the ch8 sample-size panels.

- **walked**: an OT panel of the operation's chapters that uses one of its identifying routes
  passed an OT walk Hala recorded (beg-evaluation `tools/widget_walks.json`), and the file has
  not changed since (sha256 with CRLF->LF equals the recorded hash). `why` says "walked in k of n
  OT panels"; `ot_not_walked` lists the rest.
- **built, not walked**: an OT panel or QB card of its chapters uses the route, but no OT walk
  has checked any of those panels' current files (none walked, or changed since the walk). A QB
  card alone is not a test of the route. OT Excel versions are in `ot_versions` ("unknown
  (before manifest)" for pictures taken before the manifest).
- **FF only**: Function Finder steps and a Microsoft source exist; no OT or QB build in its
  chapters yet. Ch 12 and all DIS/DBS-only operations (no BEG4 chapter) start here. Rows built
  only from shared helpers (ABS, AVERAGE, SUM ...) are also FF only, because a helper cannot show
  which operation a panel teaches.

The chapter OT walks are the check for the 164 Excel panels (Hala 2026-12-06): no separate Excel
sweep. Each walk's close reruns the builder (hawkes-ot-walk step 16), so "walked" fills in chapter
by chapter. Never present "built, not walked" as checked.
- **gap**: no Excel card in the Function Finder, or a route in it has no Microsoft source.

## Rules for any build or check that touches Excel

1. **Route row first.** Before an Excel step goes into an OT panel, a QB tech block or an FF card,
   find its operation in `excel_routes.json`. Reuse that route (same function, same argument
   form, same ToolPak dialog). A new route is added to the Function Finder card and sourced in
   `tool_docs.py` first; then rerun the builder.
2. **Source before claim.** `gap` routes get their Microsoft page found, opened and quoted into
   `tool_docs.py` (label, url, checked date, quote, supports) before anything is written about
   them.
3. **Evidence for a value.** A number Excel shows comes from a capture
   (`hawkes-tech-capture-excel`, student defaults) or an approved live test, never from a
   formula worked by hand.
4. **After the build**, rerun the builder: the row moves to `built, not walked` (to `walked` once
   the panel's OT walk is recorded) and the where-used index picks up the new place.
5. **A change in one place is a change in all.** When an Excel step is corrected anywhere, run
   `excel_impact.py <route>` and list every other place that uses the route for Hala, walked or
   not; the report marks each OT panel "not walked" or "changed since walk". In an OT walk this is
   the step-11b reach: the OT panels and FF cards go in the same fix list and batch, the QB files
   in "Logged for QB". Outside a walk, fix none of them without her OK (CLAUDE.md: show changes to
   student text first).

6. **When Excel has no function for an operation** (Hala 2026-12-06), the card opens with the
   house note in FF `INTRO["xl|<operation>"]`, the form used on 16 FF cards:
   *"Excel provides no X function. [It provides Y, which ...] Follow the steps below to <the Excel
   route: a formula, a built quantity, or the textbook table>, or choose a tool that has one: A, B
   or C."* The absence needs a Microsoft source: the *Statistical functions (reference)* list
   (`excel_stat_functions`) or the feature's own page. The tool list names **only tools with a
   route today**, each backed by its own FF card or vendor page, in house order (TI-84, Excel,
   Desmos, Minitab, R, Rguroo, SPSS, JMP, the Hawkes Tool). Hala's goal is that the Hawkes Tool
   performs every operation. When a Hawkes feature ships, add "the Hawkes Tool" to every such note
   for that operation (find them with `excel_impact.py` or by searching INTRO). Example: FF Excel
   *q Critical Value (Tukey)*, "... or choose a tool that has one: R, SPSS or JMP."

## The Excel instructor guide (Hala 2026-12-06)

`beg-evaluation/stat-tools/instructor-guides/BEG4_Excel_Instructor_Guide.html` (+ PDF; live at
`/stat-tools/instructor-guides/` on the Azure host) must stay current with the route list. The
expert audits it and updates it:

```
python scripts/audit_excel_guide.py --out <report.md>
```

checks (1) every Beginning Statistics operation with an Excel card has a row in "Functions and
differences by section", (2) routes a card uses that its row does not name (advisory), (2b) guide
functions no surface teaches, (3) cards the guide names that do not exist, (4) Microsoft links
with no quoted source in `tool_docs.py`, (5) text naming an Excel version other than Microsoft 365
(advisory), (6) the "Changes and updates" section exists, has the version row, and has a row
for every logged Excel release that touches our routes, (7) route changes since the last approved
update (`guide_snapshot.json`).

**Changes and updates vs the production log (Hala 2026-12-06).** The guide always has a
"Changes and updates" section (before Sources, in Contents), newest first. Its oldest row names
the Excel version the steps and results were first made with, and the month ("December 2026 |
All | Microsoft 365 Excel, Version 2611 (Build 16.0.20625.20174)"). Each later Excel release that
made us change steps, results or grading gets one row: the month of the release, the sections,
what changed for the instructor. The start version is the one current (vendor release history) on the date of the tool's first screenshots (first `<tool>_shots` commit); Excel: "June 2026 | All | Version 2606 (Build 16.0.20131.20090)". The model is the Minitab guide: "July 2026 | All | Minitab 22.5"
then "October 2026 | 9.2, 11.2 | Minitab 22.6 keeps the decimals of Welch's df ...". A release
that changes nothing we teach gets no row. Our own production edits (new rows, wording, sources,
PDF reprints) never go there: they go in `references/guide_changes.md`, the internal log, every
time.

**When to run it:** after any OT walk close or FF change that touches an Excel route
(`excel_impact.py` lists the guide rows that name it), after the monthly release watch flags
Excel, and before any guide edit.

**How the guide is updated:** the audit report becomes a fix list (the exact new rows and cells)
that Hala approves first (CLAUDE.md: show changes before applying). Apply only what she approves
to the HTML, keep the guide house rules (memory instructor-guides: formal lookup tables, no
working-doc wording, full book name, Technology Instructions, outside links in a new tab, name
the textbook's method), log the edit in `references/guide_changes.md`, print the PDF (Edge
headless `--print-to-pdf --no-pdf-header-footer`), commit both, then `audit_excel_guide.py
--accept`. When the monthly watch finds an Excel release that changes a route's result
(`excel_impact.py`), the fix list for Hala includes the guide row fix and, after release, its
"Changes and updates" entry.

## When Excel changes (monthly watch)

The scheduled task `ot-tool-release-watch` reads Excel's release notes (Microsoft 365 Current
Channel). For Excel it saves the new notes to a text file and runs

```
python scripts/excel_impact.py --notes <notes.txt> --out <report.md>
```

which names every route the notes mention and every OT panel, QB file and FF card that uses or
names it. The report goes in the monthly tool-watch file. It never edits content. A flagged
release also reruns the Excel canary rows (`hawkes-ot-walk` canary set).

## Tech-block templates (Hala 2026-12-06)

The builder ends by reading the Excel card of every QB tech-block template against this route list and
a rebuild from the template's source (hawkes-qb-method-blocks, "Templates stay in step with the tool
experts"): `references/TEMPLATE_DRIFT.md` lists cards with no route, routes the Finder card does not
teach, cards that differ from a rebuild, and recipes that no longer build. `excel_impact.py <route>` lists
the templates that teach the route. A template is fixed in its source and recipe, then rebuilt; the
drift goes to Hala as one fix list first, and nothing in a template changes without her OK.

## Answering an Excel question

1. Look the route up in `excel_where_used.json` / `excel_routes.json`.
2. Quote its Microsoft source and any quirk from `excel_quirks.md`.
3. No row, or `gap`: say so, find the Microsoft page, and ask before a live test.
