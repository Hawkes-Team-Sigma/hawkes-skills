---
name: hawkes-tool-ti84
description: "The TI-84 Plus CE expert for every Hawkes statistics surface that teaches the calculator: the TI screens on the GT example pages (TI-SmartView CE captures), QB Solution/SBS tech blocks and the Function Finder (BEG4, DIS4, DBS2). One route list keyed to the Function Finder's operations, where a route is a calculator command reached from a menu (DISTR 2:normalcdf(, DISTR 4:invT(, STAT TESTS 4:2-SampTTest, STAT TESTS C:χ²-Test, STAT CALC 1:1-Var Stats, STAT CALC 8:LinReg(a+bx), MATH PRB 3:nCr, LIST OPS 1:SortA(, STAT PLOT, CATALOG DiagnosticOn ...), each with its TI-84 Plus CE Reference Guide quote or capture record, where it is used and its status; a where-used index, known quirks (no inverse chi-square or F, last-digit differences, Welch df decimals, no bar-chart plot type), the TI-84 instructor guide audit, and the change-impact report the monthly watch uses. Load it BEFORE writing, checking or answering anything about a TI-84 step, key sequence, menu item, screen or rounding. Triggers: TI-84 expert, TI expert, which TI menu, is this TI route right, TI route list, where is invNorm used, what does a TI OS or SmartView update touch, add a TI route, TI for chapter 12, TI for DBS or DIS, TI source missing, TI-84 instructor guide, DISTR, STAT TESTS, STAT CALC, LinRegTTest, 2-SampTTest Pooled, DiagnosticOn, no inverse chi-square. Pairs with hawkes-tech-capture-ti (captures), hawkes-qb-tech-answers (QB answers), hawkes-qb-method-blocks and hawkes-other-technologies-widget."
---

# TI-84 expert

One place that knows every TI-84 Plus CE route Hawkes teaches, the TI page (or capture) behind each
one, and where each one is used. The QB tech-answer step, Function Finder edits and the TI capture
runs all load this skill, so all three surfaces teach the same keys. The TI screens come from
TI-SmartView CE for the TI-84 Plus Family on the capture machine; the version in use is in
`tool_manifest.json` (current.ti, 6.0.4.688 on 2026-12-06).

> **NO CLAIM WITHOUT EVIDENCE (binding).** A statement about what the TI-84 does, shows or rounds needs
> (1) a Texas Instruments page (the TI-84 Plus CE Reference Guide on education.ti.com/html/eguides, or a
> TI knowledge-base solution), quoted in OT `_build/tool_docs.py`, or (2) a capture or test Hala has seen
> and approved (capture-record keys such as `ti_capture_last_digits`, `ti_capture_welch_df`). The
> calculator shows up to 10 digits: a screen is evidence of what it shows, and of nothing it does not.

## Files

| File | What it is | Who writes it |
|---|---|---|
| `references/ti84_routes.json` | One row per Function Finder operation (94 on 2026-12-06): FF cards, `routes`, `key_routes` (helpers left out), card sources, book screens, QB files, `status` (built / FF only / gap / not in TI-84) + `why` | `scripts/build_ti84_routes.py` |
| `references/ti84_where_used.json` | Route -> kind (distr, test, calc, prob, list, plot, mode, helper), every book screen, QB file and FF card that uses it, TI URLs (`ti_help`), `tool_docs` keys, `wanted_keys`; meta lists Finder cards that only point to another card | same script |
| `references/template_drift.json`, `references/TEMPLATE_DRIFT.md` | The TI-84 card of every QB tech-block template (QB-source `tools/tech_block_templates/`) checked against this route list and its source (checks A, B, C, D, R, E) | the builder, through hawkes-qb-method-blocks `scripts/template_drift.py` |
| `references/TI84_ROUTES.md` | Both of the above, readable, plus routes with no source and commands not in the catalog | same script |
| `references/ti84_quirks.md` | Hand-kept facts with their evidence | by hand, evidence first |
| `scripts/ti84_impact.py` | "This change touches these places": by route, by part of a command name ("invNorm", "2-SampTTest"), by kind, or from release-note text; book screens, QB, FF and guide rows | - |
| `scripts/audit_ti84_guide.py` | Audit of the TI-84 instructor guide against the route list (7 checks); `--accept` saves the route state an approved guide update reflects | - |
| `references/guide_snapshot.json` | Route state at the last approved guide update | `audit_ti84_guide.py --accept` |
| `references/guide_changes.md` | Internal production log of every guide edit | by hand, every guide edit |

Never hand-edit the three generated files. Rerun the builder after any QB, FF or book-screen change that
touches a TI step:

```
python scripts/build_ti84_routes.py              # BEG4 QB writer files
python scripts/build_ti84_routes.py --qb-books BEG4,BEG3
```

It reads `beg-evaluation/stat-tools/BEG_Function_Finder.html` (DATA, STEPS.ti, SOURCES), the TI capture
specs `Other_Technologies/_build/ti_chNN_examples*.csv` (the book screens on the GT example pages; the
`command` column in the driver's tokens), `QB-source/<book>/json writer` (the "TI-84 Plus &middot;" card,
with each `@Expression[n]` put back) and OT `_build/tool_docs.py` + `tool_manifest.json`. Folders starting
with `_` and `*superseded*` files are skipped. It writes nothing else.

There is no TI panel in the Other Technologies widget, so there is no OT walk state for the TI-84: a
route used by a book screen or a QB card in its chapters is **built**.

## How a route is recognised

A route is the command as the calculator shows it, matched in the plain text of a step (screen-reader
twins removed; QB MathML such as `inv</mi><mtext>Norm(` joined first): `normalcdf(`, `invT(`,
`2-SampTTest`, `1-Var Stats`, `χ²GOF-Test`, `LinReg(a+bx)`, `nCr`, `SortA(`, `ZoomStat`, `DiagnosticOn`.
Hyphen and chi-square spellings are normalised (`‑`, `χ²`, `chi2`, the driver's `Chi2-Test`). Book
screens use the capture driver's tokens (`[1-VarStats]`, `[LinReg]` = LinReg(ax+b), `[matA]`), mapped in
`TOKENS`. A Finder card whose only text is "See <card>." takes that card's routes; one that points to no
card is listed in meta `ff_see_missing`.

Helpers (STAT EDIT list editor, ClrAllLists, STO→, the matrix editor, VARS Statistics / Y-Vars) are listed
but never make an operation a gap. The report lists command names the catalog does not know and any QB
file where no route was recognised: add the route to `ROUTES` (with its source) before anything else.

## Status of a route row

Only the book screens and QB files of the operation's own BEG4 chapters (FF `ch`) count for it.

- **built**: a book screen or a QB card of its chapters uses one of its identifying routes.
- **FF only**: Function Finder steps and a TI source exist; no book screen or QB build in its chapters.
- **gap**: no TI card in the Function Finder, a route in it has no source, or the card only points to a
  card that does not exist.
- **not in TI-84**: the TI-84 has no command for it and a quoted source says so (`ABSENT` in the builder:
  the inverse functions are invBinom(, invNorm( and invT( only; the STAT TESTS and CALC menus; the six plot
  types; LinRegTInt is for the slope only). A card may still teach a table or formula route.

## Rules for any build or check that touches the TI-84

1. **Route row first.** Reuse the operation's route from `ti84_routes.json`. A new route is added to the
   Function Finder card, sourced in `tool_docs.py` and added to the builder's `ROUTES` first; then rerun.
2. **Source before claim.** A route with no source gets its Reference Guide entry quoted into
   `tool_docs.py` word for word. The guide is the eGuide at
   `https://education.ti.com/html/eguides/graphing/84PlusCE/EN/content/eg_84ref/m_appxa/aa_appxa_<letter>.HTML`
   (Appendix A, one page per first letter; `../m_symbols/sy_symbols.HTML` for ! and the other symbols).
   Open one page in the browser pane and read the others with a same-origin `fetch`; each entry is a
   `table.TableStyle-RGFunction` with the name in `thead .CmdName`, the syntax in `.SyntaxLine`, the
   description in `.CmdDesc` and the keys in the last cell. TI's own font sets some characters as other
   letters: read `c` as χ, `Ü`/`Û` as F, `L` as the negative sign, `v` as x̄, `y` as 2nd and `=` as VARS
   in the keys column; write them in the quote as the calculator shows them.
3. **Evidence for a value.** A number the TI-84 shows comes from a capture (`hawkes-tech-capture-ti`),
   never from a formula worked by hand. Tell Hala before a capture run.
4. **A change in one place is a change in all.** Run `ti84_impact.py <route>` and list every other place
   that uses it for Hala. Outside a walk, fix none without her OK.
5. **Sources line on the Finder card.** A Function Finder TI card names the TI page behind its route in
   `SOURCES["ti|<card>"]`, taken from the route list (identifying routes first, one link per page).

## The TI-84 instructor guide

`beg-evaluation/stat-tools/instructor-guides/BEG4_TI-84_Instructor_Guide.html` (+ PDF).

**The table "Functions and differences by section" is BUILT, never hand-edited** (Hala 2026-12-07). The guide
shows only section, card, route and difference, as before; the evidence is internal and stays in the skill.

```
python scripts/build_ti84_guide_rows.py --check   # does the guide match what the skill builds?
python scripts/build_ti84_guide_rows.py --write   # rebuild the table, run the gate, restore if it fails
python scripts/gate_ti84_guide.py                 # BLOCKING evidence gate, exit 1 on any failure
```

- `references/guide_rows.json`: chapters, rows, cards and the TI-84 cell (HTML as printed).
- `references/guide_evidence.json`: every difference cell and every TI-84 cell naming no route, each with
  evidence that resolves (tool_docs quote and link, capture record, capture file, or book page with the
  quoted sentence) and Hala's approval. Only approved entries print. To change a row: edit these two
  files, show Hala, then `--write`.
- Gate checks G1 card routes named, G2 named routes have a source, G3 untraceable TI-84 cells need an
  approved entry, G4 every difference approved with evidence, G5 cards exist, G6 coverage, G7 the guide
  table is byte-identical to the build. Nothing is advisory.

Older audit (still useful for the Sources and Changes sections):

```
python scripts/audit_ti84_guide.py --out <report.md>
```

checks (1) every Beginning Statistics operation with a TI card has a row, (2) routes a card uses that its
row does not name (advisory), (2b) commands the guide names that no surface teaches, (3) cards the guide
names that do not exist, (4) TI links in Sources with no quoted source, (5) text naming a version or month
(advisory), (6) "Changes and updates": the start row "August 2026 | All | TI-SmartView CE for the TI-84
Plus Family 6.0.4: the version the steps and screenshots in this guide were first made with." and a row
for every logged TI change that touches our routes, (7) route changes since the last approved update.

Our own production edits never go in "Changes and updates": they go in `references/guide_changes.md`.
The audit report becomes a fix list Hala approves first; then apply, log, print the PDF (Edge headless
`--print-to-pdf --no-pdf-header-footer`), commit, `--accept`.

## When the TI-84 changes (monthly watch)

TI publishes TI-84 Plus CE OS and TI-SmartView CE releases (hawkes-ot-walk TOOL_WATCH). Save the
release-note text and run

```
python scripts/ti84_impact.py --notes <notes.txt> --out <report.md>
```

which names every command the text mentions and every book screen, QB file, FF card and guide row that
uses it. It never edits content. A change that touches a route is logged with
`tool_manifest.py release ti <version> <date> "<what>" --affects <route>` and reruns the TI canary rows
(`hawkes-ot-walk` canary set) on the capture machine.

## Tech-block templates (Hala 2026-12-06)

The builder ends by reading the TI-84 card of every QB tech-block template against this route list and
a rebuild from the template's source (hawkes-qb-method-blocks, "Templates stay in step with the tool
experts"): `references/TEMPLATE_DRIFT.md` lists cards with no route, routes the Finder card does not
teach, cards that differ from a rebuild, and recipes that no longer build. `ti84_impact.py <route>` lists
the templates that teach the route. A template is fixed in its source and recipe, then rebuilt; the
drift goes to Hala as one fix list first, and nothing in a template changes without her OK.

## Answering a TI-84 question

1. Look the route up in `ti84_where_used.json` / `ti84_routes.json`.
2. Quote its Reference Guide entry or capture record, and any quirk from `ti84_quirks.md`.
3. No row, or `gap`: say so, find the Reference Guide entry (rule 2), and ask Hala before a new capture.
