---
name: hawkes-tool-minitab
description: "The Minitab expert for every Hawkes statistics surface that teaches Minitab: OT learn-screen panels, QB Solution/SBS tech blocks and the Function Finder (BEG4, DIS4, DBS2). One route list keyed to the Function Finder's operations (each dialog reached by a menu path, Calculator function or macro, with its Minitab Support source, evidence, tested version and status), a where-used index with each OT panel's walk state, known quirks, the Minitab instructor guide audit, and the change-impact report the monthly release watch uses. Minitab means the Minitab Web App. Load it BEFORE writing, checking or answering anything about a Minitab step, dialog, menu path, output or Minitab's rounding. Triggers: Minitab expert, which Minitab dialog, is this Minitab route right, Minitab route list, where is 2-Sample t used, what does a Minitab update touch, Minitab release notes, Minitab changed, add a Minitab route, Minitab for chapter 12, Minitab for DBS or DIS, Minitab source missing, Minitab instructor guide, desktop vs web menu. Pairs with hawkes-tech-capture-minitab (screenshots), hawkes-qb-tech-answers (QB answers), hawkes-ot-walk (OT reviewer) and hawkes-other-technologies-widget."
---

# Minitab expert

One place that knows every Minitab route Hawkes teaches, the Minitab Support page behind each one,
and where each one is used. The OT walk's Minitab reviewer, the QB tech-answer step and Function
Finder edits all load this skill, so all three surfaces teach the same route. Minitab means the
**Minitab Web App** (app.minitab.com). Finder cards with a `desktop` version keep legacy steps from
the old www2 pages (memory minitab-desktop-legacy); they are listed apart and never decide a status.

> **NO CLAIM WITHOUT EVIDENCE (binding).** A statement about what Minitab does, shows or rounds
> needs (1) a Minitab Support page, quoted in OT `_build/tool_docs.py`, or (2) a capture or live
> test Hala has seen and approved (`minitab_web_normal_dialog` is the model: the capture driver
> proves the web menu names). Minitab's documentation describes the desktop product; where the web
> app differs, the capture is the evidence. A route with `status: gap` has neither yet: say
> "unverified" and ask, never fill in from memory.

## Files

| File | What it is | Who writes it |
|---|---|---|
| `references/minitab_routes.json` | One row per Function Finder operation (94 on 2026-12-06): FF cards, `routes` (web or single-version steps), `desktop_routes`, the routes that identify it (`key_routes`), sources, OT examples, QB files, OT Minitab version, `status` (walked / built, not walked / FF only / gap / not in Minitab: a sourced absence, `ABSENT` in the builder) + `why`, `ot_walked`, `ot_not_walked` | `scripts/build_minitab_routes.py` |
| `references/minitab_where_used.json` | Route -> every OT panel, QB file and FF card (web and desktop) that uses it, the OT walk state of each panel, Minitab Support URLs, `tool_docs` keys | same script |
| `references/template_drift.json`, `references/TEMPLATE_DRIFT.md` | The Minitab card of every QB tech-block template (QB-source `tools/tech_block_templates/`) checked against this route list and its source (checks A, B, C, D, R, E) | the builder, through hawkes-qb-method-blocks `scripts/template_drift.py` |
| `references/MINITAB_ROUTES.md` | Both of the above, readable, plus "Web steps that use the desktop menu form" | same script |
| `references/minitab_quirks.md` | Hand-kept facts with their evidence (Welch df decimals, web vs desktop menus, quartiles, TwoZTest.mac) | by hand, evidence first |
| `scripts/minitab_impact.py` | "This change touches these places": by route or dialog name, or from release-note text; OT panels with their walk state, QB, FF and the instructor guide rows | - |
| `scripts/audit_minitab_guide.py` | Audit of the Minitab instructor guide against the route list (7 checks); `--accept` saves the route state an approved guide update reflects | - |
| `references/guide_snapshot.json` | Route state at the last approved guide update | `audit_minitab_guide.py --accept` |
| `references/guide_changes.md` | Internal production log of every guide edit | by hand, every guide edit |

Never hand-edit the three generated files. Rerun the builder after any OT, QB or FF change that
touches a Minitab step:

```
python scripts/build_minitab_routes.py              # BEG4 QB writer files
python scripts/build_minitab_routes.py --qb-books BEG4,BEG3   # add a book's writer folder
```

It reads `beg-evaluation/stat-tools/BEG_Function_Finder.html` (DATA, STEPS.mt, SOURCES), the OT
panels (`otpan-mt`), `QB-source/<book>/json writer` (the "Minitab &middot;" card, with each
`@Expression[n]` put back as its value) and OT `_build/tool_docs.py` + `tool_manifest.json`. Folders
starting with `_` (`_build`, `_superseded_*`, `_archive`, `_to_delete`) and `*superseded*` files are
skipped. It writes nothing else.

## How a route is recognised

The `CATALOG` in the builder lists every Minitab dialog we teach: its canonical path, the path
elements matched in order (any of `>`, `›`, commas, "then", "and", "choose" between them; spoken
twins removed first) and the Minitab Support URL slugs that source it. Calculator functions
(`Calc: PERCENTILE`) are found inside Calculator steps; Graph Builder picks get their own route
(`Graph > Graph Builder: Pareto Chart`); the LET session command is `Command line: Let`. The report
lists any OT panel or QB file where no route was recognised: add the dialog to the catalog (with its
source) before anything else, so a new route never goes uncounted.

## Status of a route row

Only the OT panels and QB files of the operation's own BEG4 chapters (FF `ch`) count for it.

- **walked**: an OT panel of the operation's chapters that uses one of its identifying routes
  passed an OT walk Hala recorded (beg-evaluation `tools/widget_walks.json`), and the file has not
  changed since (sha256 with CRLF->LF equals the recorded hash). `why` says "walked in k of n OT
  panels"; `ot_not_walked` lists the rest.
- **built, not walked**: an OT panel or QB card of its chapters uses the route, but no OT walk has
  checked any of those panels' current files. A QB card alone is not a test of the route. Never
  present "built, not walked" as checked.
- **FF only**: Function Finder steps and a Minitab source exist; no OT or QB build in its chapters
  yet (Ch 12 and DIS/DBS-only operations start here). Rows built only from shared helpers
  (Calculator, Make Patterned Data, SUM, SQRT ...) are also FF only.
- **gap**: no Minitab card in the Function Finder, or a route in it has no Minitab source.
- **not in Minitab**: Minitab has no route for the operation and a quoted source says so (Choropleth Map: `minitab_graphs_list`). Listed in `ABSENT` in the builder; no card is the right answer.

The chapter OT walks are the check for the 164 Minitab panels (as for Excel, Hala 2026-12-06): no
separate Minitab sweep. Each walk's close reruns the builder (hawkes-ot-walk step 16).

## Rules for any build or check that touches Minitab

1. **Route row first.** Before a Minitab step goes into an OT panel, a QB tech block or an FF card,
   find its operation in `minitab_routes.json` and reuse that route (same dialog, same form of
   input, same options). A new route is added to the Function Finder card, sourced in
   `tool_docs.py` and added to the builder's `CATALOG` first; then rerun the builder.
2. **Web menu names.** Steps name the Web App menu items (Calc > Probability Distributions >
   Cumulative Distribution Function), never the desktop form (Calc > Probability Distributions >
   Normal). The report's "Web steps that use the desktop menu form" must be empty for live content;
   each item there is checked in the web app before the next walk of its chapter.
3. **Source before claim.** A `gap` route gets its Minitab Support page found, opened and quoted
   into `tool_docs.py` (label, url, checked date, quote checked word for word against the page,
   supports) before anything is written about it.
4. **Evidence for a value.** A number Minitab shows comes from a capture
   (`hawkes-tech-capture-minitab`) or an approved live test, never from a formula worked by hand.
5. **A change in one place is a change in all.** When a Minitab step is corrected anywhere, run
   `minitab_impact.py <route or dialog name>` and list every other place that uses the route for
   Hala, walked or not. In an OT walk this is the step-11b reach: OT panels and FF cards go in the
   same fix list and batch, QB files in "Logged for QB". Outside a walk, fix none of them without
   her OK (CLAUDE.md: show changes to student text first).
6. **When Minitab has no dialog for an operation**, the card opens with the house note in FF
   `INTRO["mt|<operation>"]` (form and tool order as in hawkes-tool-excel rule 6), backed by a
   Minitab source for the absence; the tool list names only tools with a route today.

## The Minitab instructor guide (Hala 2026-12-06)

`beg-evaluation/stat-tools/instructor-guides/BEG4_Minitab_Instructor_Guide.html` (+ PDF) must stay
current with the route list:

```
python scripts/audit_minitab_guide.py --out <report.md>
```

checks (1) every Beginning Statistics operation with a Minitab card has a row in "Functions and
differences by section", (2) dialogs a card uses that its row does not name (advisory), (2b) dialogs
or functions the guide names that no surface teaches, (3) cards the guide names that do not exist,
(4) Minitab Support links with no quoted source in `tool_docs.py`, (5) text naming a Minitab version
or the desktop product (advisory), (6) the "Changes and updates" section, its start row and a row
for every logged Minitab release that touches our routes, (7) route changes since the last
approved update (`guide_snapshot.json`).

**Changes and updates vs the production log.** The guide's section is Minitab's history for
instructors, newest first: the start row "July 2026 | All | Minitab 22.5: the version the steps and
screenshots in this guide were first made with.", then one row per release that made us change
steps, results or grading ("October 2026 | 9.2, 11.2 | Minitab 22.6 keeps the decimals of Welch's
degrees of freedom ..."). A release that changes nothing we teach gets no row. Our own production
edits never go there: they go in `references/guide_changes.md`, every time.

**How the guide is updated:** the audit report becomes a fix list (the exact new rows and cells)
that Hala approves first. Apply only what she approves, keep the guide house rules (memory
instructor-guides), log the edit in `references/guide_changes.md`, print the PDF (Edge headless
`--print-to-pdf --no-pdf-header-footer`), commit both, then `audit_minitab_guide.py --accept`.

## When Minitab changes (monthly watch)

The scheduled task `ot-tool-release-watch` reads Minitab's release notes
(minitab.com/en-us/support/minitab/minitab-software-updates/). It saves the new notes to a text
file and runs

```
python scripts/minitab_impact.py --notes <notes.txt> --out <report.md>
```

which names every dialog or Calculator function the notes mention and every OT panel, QB file, FF
card and guide row that uses it. It never edits content. A release that touches a route is logged
with `tool_manifest.py release mt <version> <date> "<what>" --affects <dialog>` and reruns the Minitab
canary rows (`hawkes-ot-walk` canary set).

## Tech-block templates (Hala 2026-12-06)

The builder ends by reading the Minitab card of every QB tech-block template against this route list and
a rebuild from the template's source (hawkes-qb-method-blocks, "Templates stay in step with the tool
experts"): `references/TEMPLATE_DRIFT.md` lists cards with no route, routes the Finder card does not
teach, cards that differ from a rebuild, and recipes that no longer build. `minitab_impact.py <route>` lists
the templates that teach the route. A template is fixed in its source and recipe, then rebuilt; the
drift goes to Hala as one fix list first, and nothing in a template changes without her OK.

## Answering a Minitab question

1. Look the route up in `minitab_where_used.json` / `minitab_routes.json`.
2. Quote its Minitab Support source (or the capture record) and any quirk from `minitab_quirks.md`.
3. No row, or `gap`: say so, find the Minitab Support page, and ask before a live test.
