---
name: hawkes-tool-r
description: "The R expert for every Hawkes statistics surface that teaches R: OT learn-screen panels, QB Solution/SBS tech blocks and the Function Finder (BEG4, DIS4, DBS2). One route list keyed to the Function Finder's operations (each R function with its package, R help page source, where it is used, tested version and status), a where-used index with each OT panel's walk state, known quirks (case sensitivity, quantile types, Welch df, prop.test correction, lower.tail, BSDA installs), the R instructor guide audit, and the change-impact report the monthly release watch uses. Load it BEFORE writing, checking or answering anything about an R command, function, package, output or R's rounding. Triggers: R expert, which R function, is this R command right, R route list, where is t.test used, what does an R update touch, R NEWS, CRAN package update, BSDA changed, add an R route, R for chapter 12, R for DBS or DIS, R source missing, R instructor guide, could not find function. Pairs with hawkes-tech-capture-r (screenshots), hawkes-qb-tech-answers (QB answers), hawkes-ot-walk (OT reviewer) and hawkes-other-technologies-widget."
---

# R expert

One place that knows every R function Hawkes teaches, the R help page behind each one, and where
each one is used. The OT walk's R reviewer, the QB tech-answer step and Function Finder edits all
load this skill, so all three surfaces teach the same route. An R route is a function the student
types (`t.test`, `pnorm`, `BSDA::zsum.test`); R is the same console in RStudio, Posit Cloud and
R itself.

> **NO CLAIM WITHOUT EVIDENCE (binding).** A statement about what R does, prints or rounds needs
> (1) an R help page, R manual or CRAN page, quoted in OT `_build/tool_docs.py`, or (2) a run or
> capture Hala has seen and approved. A function with no source is "unverified": say so and ask,
> never fill in from memory.

## Files

| File | What it is | Who writes it |
|---|---|---|
| `references/r_routes.json` | One row per Function Finder operation (94 on 2026-12-06): FF cards, `routes` (functions), `key_routes` (the functions that identify it, helpers left out), sources, OT examples, QB files, `status` (walked / built, not walked / FF only / gap / not in R) + `why`, `ot_walked`, `ot_not_walked` | `scripts/build_r_routes.py` |
| `references/r_where_used.json` | Function -> package, help topic, `generic` (helper), every OT panel, QB file and FF card that uses it, the OT walk state of each panel, R help URLs, `tool_docs` keys | same script |
| `references/template_drift.json`, `references/TEMPLATE_DRIFT.md` | The R card of every QB tech-block template (QB-source `tools/tech_block_templates/`) checked against this route list and its source (checks A, B, C, D, R, E) | the builder, through hawkes-qb-method-blocks `scripts/template_drift.py` |
| `references/R_ROUTES.md` | Both of the above, readable, plus "Functions not in the catalog" | same script |
| `references/r_quirks.md` | Hand-kept facts with their evidence | by hand, evidence first |
| `scripts/r_impact.py` | "This change touches these places": by function, by package (`BSDA`), or from release-note text; OT panels with their walk state, QB, FF and the instructor guide rows | - |
| `scripts/audit_r_guide.py` | Audit of the R instructor guide against the route list (7 checks); `--accept` saves the route state an approved guide update reflects | - |
| `references/guide_snapshot.json` | Route state at the last approved guide update  | `audit_r_guide.py --accept` |
| `references/guide_changes.md` | Internal production log of every guide edit | by hand, every guide edit |

Never hand-edit the three generated files. Rerun the builder after any OT, QB or FF change that
touches an R step:

```
python scripts/build_r_routes.py              # BEG4 QB writer files
python scripts/build_r_routes.py --qb-books BEG4,BEG3   # add a book's writer folder
```

It reads `beg-evaluation/stat-tools/BEG_Function_Finder.html` (DATA, STEPS.r, SOURCES), the OT
R panels, `QB-source/<book>/json writer` (the "R &middot;" card) and OT `_build/tool_docs.py` +
`tool_manifest.json`. Folders starting with `_` and `*superseded*` files are skipped. It writes
nothing else.

## How a route is recognised

The builder's catalog (`_C`) lists every function we teach under its package and R help topic
(`dbinom` and `pbinom` -> stats/Binomial, `zsum.test` -> BSDA/zsum.test). A function is sourced
when a `tool_docs.py` `r_*` URL or an FF `r|` source URL ends in `/<package>/html/<topic>.html`
(either host: stat.ethz.ch R-manual or search.r-project.org refmans).

Code is read from `<kbd>`, `<code>` and `<pre>`; pieces are joined with ` ; ` so "Enter" before
"(" is never read as a call. QB cards also carry:

- the visible `<span aria-hidden="true">` twin of a spoken command (read for QB only);
- an `@Expression` whose value is LaTeX (`\text{p}\text{norm}\left(...\right)`): turned back into code;
- the function named in the card header without parentheses ("R &middot; pnorm").

Typed arithmetic (`(13.49-14.66)/sqrt(...)`) counts as the `Arithmetic` route. Helpers (`c`,
`sqrt`, `sum`, `length`, `read.table`, ...) are `GENERIC`: listed, never deciding a status. The
report lists any function not in the catalog and any OT panel or QB file where no function was
recognised: add it to the catalog (with its source) before anything else.

## Status of a route row

Only the OT panels and QB files of the operation's own BEG4 chapters (FF `ch`) count for it.

- **walked**: an OT panel of the operation's chapters that uses one of its identifying functions
  passed an OT walk Hala recorded (beg-evaluation `tools/widget_walks.json`), and the file has not
  changed since. `why` says "walked in k of n OT panels"; `ot_not_walked` lists the rest.
- **built, not walked**: an OT panel or QB card of its chapters uses the function, but no OT walk
  has checked any of those panels' current files. Never present it as checked.
- **FF only**: Function Finder steps and an R source exist; no OT or QB build in its chapters yet.
  Rows built only from helpers are also FF only.
- **gap**: no R card in the Function Finder, or a function in it has no R source. When no card is
  named after the operation, cards are matched by the operation's first word (Binomial Distribution
  -> Binomial Probability P(X = x)), never taking a card another operation owns.
- **not in R**: R has no route and a quoted source says so (`ABSENT` in the builder; empty today).

The chapter OT walks are the check for the 164 R panels (as for Excel and Minitab, Hala
2026-12-06): no separate R sweep. Each walk's close reruns the builder (hawkes-ot-walk step 16).

## Rules for any build or check that touches R

1. **Route row first.** Before an R command goes into an OT panel, a QB tech block or an FF card,
   find its operation in `r_routes.json` and reuse that function and those arguments. A new
   function is added to the Function Finder card, sourced in `tool_docs.py` and added to the
   builder's catalog first; then rerun the builder.
2. **Type it exactly.** R is case sensitive (`r_case_sensitive`): every function name, argument
   name and `TRUE`/`FALSE` is checked letter for letter. The report's "Functions not in the
   catalog" catches `SQRT`-style slips; it must be empty for live content.
3. **Source before claim.** A function with no source gets its R help page (or CRAN page for a
   package) found, opened and quoted into `tool_docs.py` (label, url, checked date, quote checked
   word for word against the page, supports) before anything is written about it.
4. **Evidence for a value.** A number R prints comes from a run or capture
   (`hawkes-tech-capture-r`) or an approved live test, never from a formula worked by hand.
5. **Arguments that change the answer** are written out on the card: `correct = FALSE` in
   `prop.test`, `var.equal` in `t.test`, `lower.tail = FALSE` for a right tail, `type` in
   `quantile` (see `r_quirks.md`).
6. **A change in one place is a change in all.** When an R step is corrected anywhere, run
   `r_impact.py <function or package>` and list every other place that uses it for Hala, walked or
   not. In an OT walk this is the step-11b reach: OT panels and FF cards go in the same fix list
   and batch, QB files in "Logged for QB". Outside a walk, fix none of them without her OK
   (CLAUDE.md: show changes to student text first).
7. **Contributed packages** (BSDA, mosaic, randtests, tseries, choroplethr) are named on the card
   with their install and load step; the package version we tested is in the guide's start row.

## The R instructor guide (Hala 2026-12-06)

`beg-evaluation/stat-tools/instructor-guides/BEG4_R_Instructor_Guide.html` (+ PDF) must stay
current with the route list:

```
python scripts/audit_r_guide.py --out <report.md>
```

checks (1) every Beginning Statistics operation with an R card has a row in "Functions and
differences by section", (2) functions a card uses that its row does not name (advisory: the guide
names the main function, not every helper), (2b) functions the guide names that no surface uses,
(3) cards the guide names that do not exist, (4) R help links in Sources with no quoted source in
`tool_docs.py`, (5) text naming an R or package version (advisory), (6) the "Changes and updates"
section, its start row and a row for every logged R release that touches our routes, (7) route
changes since the last approved update (`guide_snapshot.json`).

**Changes and updates vs the production log.** The guide's section is R's history for
instructors, newest first: the start row "July 2026 | All | R 4.6.1 with the BSDA package 1.2.2
...", then one row per R or package release that made us change steps, results or grading. A
release that changes nothing we teach gets no row. Our own production edits never go there: they
go in `references/guide_changes.md`, every time.

**How the guide is updated:** the audit report becomes a fix list (the exact new rows and cells)
that Hala approves first. Apply only what she approves, keep the guide house rules (memory
instructor-guides), log the edit in `references/guide_changes.md`, print the PDF (Edge headless
`--print-to-pdf --no-pdf-header-footer`), commit both, then `audit_r_guide.py --accept`.

## When R or a package changes (monthly watch)

The scheduled task `ot-tool-release-watch` reads R's NEWS (cran.r-project.org/doc/manuals/r-release/NEWS.html)
and the CRAN pages of the packages we use (BSDA, mosaic, randtests, tseries, choroplethr). It saves
the new notes to a text file and runs

```
python scripts/r_impact.py --notes <notes.txt> --out <report.md>
```

which names every function or package the notes mention (helpers only when written with "(") and
every OT panel, QB file, FF card and guide row that uses it. It never edits content. A release that
touches a function is logged with `tool_manifest.py release r <version> <date> "<what>" --affects
<function>` and reruns the R canary rows (`hawkes-ot-walk` canary set).

## Tech-block templates (Hala 2026-12-06)

The builder ends by reading the R card of every QB tech-block template against this route list and
a rebuild from the template's source (hawkes-qb-method-blocks, "Templates stay in step with the tool
experts"): `references/TEMPLATE_DRIFT.md` lists cards with no route, routes the Finder card does not
teach, cards that differ from a rebuild, and recipes that no longer build. `r_impact.py <route>` lists
the templates that teach the route. A template is fixed in its source and recipe, then rebuilt; the
drift goes to Hala as one fix list first, and nothing in a template changes without her OK.

## Answering an R question

1. Look the function up in `r_where_used.json` / `r_routes.json`.
2. Quote its R help source and any quirk from `r_quirks.md`.
3. No row, or `gap`: say so, find the R help page, and ask before a live run.
