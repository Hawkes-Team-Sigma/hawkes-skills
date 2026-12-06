---
name: hawkes-tool-spss
description: "The SPSS expert for every Hawkes statistics surface that teaches IBM SPSS Statistics: OT learn-screen panels, QB Solution/SBS tech blocks and the Function Finder (BEG4, DIS4, DBS2). One route list keyed to the Function Finder's operations, where a route is a dialog reached by a menu path (Analyze > Compare Means and Proportions > One-Sample T Test, Analyze > Descriptive Statistics > Frequencies / Explore / Crosstabs, Analyze > Regression > Linear, Analyze > Nonparametric Tests > Legacy Dialogs, Graphs > Bar / Pie / Histogram / Line / Chart Builder, Data > Weight Cases, Transform > Visual Binning), a function typed in Transform > Compute Variable (CDF.NORMAL, IDF.T, PDF.BINOM, SIG.CHISQ, RV.UNIFORM, LNGAMMA ...) or a syntax command (EXAMINE, MATRIX DATA + ONEWAY, INPUT PROGRAM), each with its IBM Docs quote or capture record, where it is used and its status; a where-used index with each OT panel's walk state, known quirks, the SPSS instructor guide audit, and the change-impact report the monthly watch uses. Load it BEFORE writing, checking or answering anything about an SPSS step, menu path, Compute Variable expression, output table or rounding. Triggers: SPSS expert, which SPSS menu, is this SPSS route right, SPSS route list, where is Weight Cases used, what does an SPSS update touch, SPSS 32 changed, SPSS fix pack, add an SPSS route, SPSS for chapter 12, SPSS for DBS or DIS, SPSS source missing, SPSS instructor guide, Compute Variable function, CDF.NORMAL, IDF.T, Compare Means and Proportions, Legacy Dialogs, Summary t test extension. Pairs with hawkes-tech-capture-spss (captures), hawkes-qb-tech-answers (QB answers), hawkes-ot-walk (OT reviewer) and hawkes-other-technologies-widget."
---

# SPSS expert

One place that knows every SPSS route Hawkes teaches, the IBM page (or capture) behind each one, and
where each one is used. The OT walk's SPSS reviewer, the QB tech-answer step and Function Finder edits
all load this skill, so all three surfaces teach the same route. IBM SPSS Statistics is a desktop
program installed on the capture machine; the version in use is in `tool_manifest.json` (current.sp,
32.0.0.0.0 on 2026-12-06).

> **NO CLAIM WITHOUT EVIDENCE (binding).** A statement about what SPSS does, shows or rounds needs
> (1) an IBM SPSS Statistics page (ibm.com/docs/en/spss-statistics, or IBM's own extension README on
> github.com/IBMPredictiveAnalytics), quoted in OT `_build/tool_docs.py`, or (2) a capture or test Hala
> has seen and approved (capture-record keys such as `spss_explore_percentile_rows`,
> `spss_menu_legacy_dialogs`). Output tables show 3 decimal places by default and the Pivot Table
> window shows more: a default-format screenshot is never evidence of a limit (it shipped wrong once).

## Files

| File | What it is | Who writes it |
|---|---|---|
| `references/spss_routes.json` | One row per Function Finder operation (94 on 2026-12-06): FF cards, `routes`, `key_routes` (helpers left out), card sources, OT examples, QB files, `status` (walked / built, not walked / FF only / gap / not in SPSS) + `why`, `ot_walked`, `ot_not_walked` | `scripts/build_spss_routes.py` |
| `references/spss_where_used.json` | Route -> kind (analyze, graph, transform, data, file, output, function, syntax), every OT panel, QB file and FF card that uses it, the OT walk state of each panel, IBM URLs (`ibm_help`), `tool_docs` keys, `wanted_keys` | same script |
| `references/template_drift.json`, `references/TEMPLATE_DRIFT.md` | The SPSS card of every QB tech-block template (QB-source `tools/tech_block_templates/`) checked against this route list and its source (checks A, B, C, D, R, E) | the builder, through hawkes-qb-method-blocks `scripts/template_drift.py` |
| `references/SPSS_ROUTES.md` | Both of the above, readable, plus routes with no source and names not in the catalog | same script |
| `references/spss_quirks.md` | Hand-kept facts with their evidence | by hand, evidence first |
| `scripts/spss_impact.py` | "This change touches these places": by route, by part of a route name or function ("Legacy Dialogs", "CDF.BINOM"), by kind, or from release-note text; OT panels with their walk state, QB, FF and the guide rows | - |
| `scripts/audit_spss_guide.py` | Audit of the SPSS instructor guide against the route list (7 checks); `--accept` saves the route state an approved guide update reflects | - |
| `references/guide_snapshot.json` | Route state at the last approved guide update (first saved 2026-12-06) | `audit_spss_guide.py --accept` |
| `references/guide_changes.md` | Internal production log of every guide edit | by hand, every guide edit |

Never hand-edit the three generated files. Rerun the builder after any OT, QB or FF change that
touches an SPSS step:

```
python scripts/build_spss_routes.py              # BEG4 QB writer files
python scripts/build_spss_routes.py --qb-books BEG4,BEG3
```

It reads `beg-evaluation/stat-tools/BEG_Function_Finder.html` (DATA, STEPS.sp, SOURCES), the OT SPSS
panels (`otpan-sp`), `QB-source/<book>/json writer` (the "SPSS &middot;" card, with each `@Expression[n]`
put back) and OT `_build/tool_docs.py` + `tool_manifest.json`. Folders starting with `_` and
`*superseded*` files are skipped. It writes nothing else.

## How a route is recognised

Three kinds of route, one catalog (`DIALOGS`, `FUNC_KEYS`, `SYNTAX_KEYS` in the builder):

- **Dialogs** by menu path. Steps write "Analyze › then Compare Means and Proportions › then One-Sample
  T Test", "Analyze, then Descriptive Statistics, then Frequencies" (QB), or the old www2 form
  "Descriptive Statistics - ›then Explore"; `plain()` turns every form into one chain before matching.
- **Functions** typed in Transform > Compute Variable, read only from code (`<kbd>`, `<code>`, `<pre>`,
  mono, the QB aria-hidden twin): `Function: CDF.NORMAL`, `Function: PDF.BINOM` ... A family prefix
  (CDF., IDF., SIG., PDF., RV.) carries its IBM page, so a new distribution needs no catalog edit.
- **Syntax** commands typed in a Syntax window: EXAMINE, T-TEST, MATRIX DATA + ONEWAY (an interval from
  summary statistics), INPUT PROGRAM / LOOP / SELECT IF (the variance sample-size search).

Helpers (Compute Variable, File > New > Data, Edit > Paste with Variable Names, Weight Cases, Cell
Format, SQRT/RND/ABS/TRUNC, Extension Hub) are listed but never make an operation a gap. The report
lists code names the catalog does not know, and any OT panel or QB file where no route was recognised:
add the route to the catalog (with its source) before anything else.

## Status of a route row

Only the OT panels and QB files of the operation's own BEG4 chapters (FF `ch`) count for it.

- **walked**: an OT panel of its chapters that uses one of its identifying routes passed an OT walk
  Hala recorded (`tools/widget_walks.json`) and has not changed since.
- **built, not walked**: an OT panel or QB card uses the route, but no OT walk has checked any of those
  panels' current files. Never present it as checked.
- **FF only**: Function Finder steps and an IBM source exist; no OT or QB build in its chapters yet.
- **gap**: no SPSS card in the Function Finder, or a route in it has no source.
- **not in SPSS**: SPSS has no route and a quoted source says so (none yet).

The chapter OT walks are the check for the 164 SPSS panels: no separate SPSS sweep. Each walk's close
reruns the builder (hawkes-ot-walk step 16).

## Rules for any build or check that touches SPSS

1. **Route row first.** Reuse the operation's route from `spss_routes.json`. A new route is added to
   the Function Finder card, sourced in `tool_docs.py` and added to the builder's catalog first; then
   rerun the builder.
2. **Source before claim.** A route with no source gets its IBM page found and quoted into
   `tool_docs.py` word for word. IBM Docs is a script-rendered site: open any topic in the browser
   pane, then read pages with a same-origin `fetch('/docs/api/v1/content/SSLVMB_32.0.0/...')`; the
   full table of contents is `/docs/api/v1/toc/SSLVMB_32.0.0?lang=en` (`label`, `href`, `topicId`).
   Link the page as `https://www.ibm.com/docs/en/spss-statistics/32.0.0?topic=<topicId>`.
3. **Evidence for a value.** A number SPSS shows comes from a capture (`hawkes-tech-capture-spss`),
   never from a formula worked by hand.
4. **A change in one place is a change in all.** Run `spss_impact.py <route>` and list every other
   place that uses it for Hala. In an OT walk this is the step-11b reach: OT panels and FF cards in the
   same batch, QB files in "Logged for QB". Outside a walk, fix none without her OK.
5. **Sources line on the Finder card.** A Function Finder SPSS card names the IBM page behind its
   route in `SOURCES["sp|<card>"]`. Since 2026-12-06 (Hala "Yes, all") every card has one, taken from
   the route list (identifying routes first, one link per IBM topic). A new card gets its line when it
   is added.

## The SPSS instructor guide

`beg-evaluation/stat-tools/instructor-guides/BEG4_SPSS_Instructor_Guide.html` (+ PDF):

```
python scripts/audit_spss_guide.py --out <report.md>
```

checks (1) every Beginning Statistics operation with an SPSS card has a row, (2) routes a card uses
that its row does not name (advisory), (2b) routes the guide names that no surface teaches, (3) cards
the guide names that do not exist, (4) IBM links in Sources with no quoted source (compared by topic,
any version), (5) text naming a version or month (advisory), (6) "Changes and updates": the start row
"July 2026 | All | IBM SPSS Statistics 32.0.0.0: the version the steps and screenshots in this guide
were first made with." and a row for every logged SPSS change that touches our routes, (7) route
changes since the last approved update.

Our own production edits never go in "Changes and updates": they go in `references/guide_changes.md`.
The audit report becomes a fix list Hala approves first; then apply, log, print the PDF (Edge headless
`--print-to-pdf --no-pdf-header-footer`), commit, `--accept`.

## When SPSS changes (monthly watch)

IBM publishes release notes for each SPSS Statistics release and fix pack (hawkes-ot-walk TOOL_WATCH).
Save the text and run

```
python scripts/spss_impact.py --notes <notes.txt> --out <report.md>
```

which names every dialog (by its last menu item), function or syntax command the text mentions and
every OT panel, QB file, FF card and guide row that uses it. It never edits content. A change that
touches a route is logged with `tool_manifest.py release sp <version> <date> "<what>" --affects <route>`
and reruns the SPSS canary rows (`hawkes-ot-walk` canary set) on the capture machine.

## Tech-block templates (Hala 2026-12-06)

The builder ends by reading the SPSS card of every QB tech-block template against this route list and
a rebuild from the template's source (hawkes-qb-method-blocks, "Templates stay in step with the tool
experts"): `references/TEMPLATE_DRIFT.md` lists cards with no route, routes the Finder card does not
teach, cards that differ from a rebuild, and recipes that no longer build. `spss_impact.py <route>` lists
the templates that teach the route. A template is fixed in its source and recipe, then rebuilt; the
drift goes to Hala as one fix list first, and nothing in a template changes without her OK.

## Answering an SPSS question

1. Look the route up in `spss_where_used.json` / `spss_routes.json`.
2. Quote its IBM page or capture record, and any quirk from `spss_quirks.md`.
3. No row, or `gap`: say so, find the IBM page (rule 2), and ask Hala before a new capture.
