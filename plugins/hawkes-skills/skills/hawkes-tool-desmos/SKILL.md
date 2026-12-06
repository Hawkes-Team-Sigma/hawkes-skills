---
name: hawkes-tool-desmos
description: "The Desmos expert for every Hawkes statistics surface that teaches Desmos: OT learn-screen panels, QB Solution/SBS tech blocks and the Function Finder (BEG4, DIS4, DBS2). One route list keyed to the Function Finder's operations (typed functions such as normaldist, tdist, .cdf, .inversecdf, quartile, nCr; menu routes such as + > inference > Probability Distribution, Cumulative Probability, the inference tests, Export Diagram; Hawkes saved templates), each with its help.desmos.com source or live-check record, where it is used and its status; a where-used index with each OT panel's walk state, known quirks, the Desmos instructor guide audit, and the change-impact report the monthly watch uses. Load it BEFORE writing, checking or answering anything about a Desmos step, menu, function, template, output or Desmos's rounding. Triggers: Desmos expert, which Desmos menu, is this Desmos route right, Desmos route list, where is the t-test menu used, what does a Desmos update touch, Desmos What's New, Desmos changed, add a Desmos route, Desmos for chapter 12, Desmos for DBS or DIS, Desmos source missing, Desmos instructor guide, Desmos template, typed formula vs menu. Pairs with hawkes-tech-capture-desmos (recordings), hawkes-qb-tech-answers (QB answers), hawkes-ot-walk (OT reviewer) and hawkes-other-technologies-widget."
---

# Desmos expert

One place that knows every Desmos route Hawkes teaches, the help.desmos.com article (or live check)
behind each one, and where each one is used. The OT walk's Desmos reviewer, the QB tech-answer step
and Function Finder edits all load this skill, so all three surfaces teach the same route. Desmos
means the Desmos Graphing Calculator on the web (desmos.com/calculator); it needs no sign-in for
anything we teach, and it has no public version number.

> **NO CLAIM WITHOUT EVIDENCE (binding).** A statement about what Desmos does, shows or rounds
> needs (1) a help.desmos.com article, quoted in OT `_build/tool_docs.py`, or (2) a live check or
> recording Hala has seen and approved (`desmos_live_*` keys record what the live calculator
> showed, with the picture in `_build/desmos_live_checks/`). Where the article and the live
> calculator differ, the live calculator wins and the difference goes in `desmos_quirks.md`.

> **MENUS, NOT TYPED FORMULAS (binding, Hala 2026-12-03).** Steps use Desmos's own menus (+ >
> inference > Probability Distribution or a test, Cumulative Probability, three-dot > Export
> Diagram). Never a typed formula the menu can do. A typed test function may follow the menu as a
> shortcut, never replace it.

## Files

| File | What it is | Who writes it |
|---|---|---|
| `references/desmos_routes.json` | One row per Function Finder operation (94 on 2026-12-06): FF cards, `routes`, `key_routes` (helpers and templates left out), card sources, `typed_inference`, OT examples, QB files, `status` (walked / built, not walked / FF only / gap / not in Desmos) + `why`, `ot_walked`, `ot_not_walked` | `scripts/build_desmos_routes.py` |
| `references/desmos_where_used.json` | Route -> kind (function, method, menu, language, template), every OT panel, QB file and FF card that uses it, the OT walk state of each panel, help URLs, `tool_docs` keys, `wanted_keys` | same script |
| `references/template_drift.json`, `references/TEMPLATE_DRIFT.md` | The Desmos card of every QB tech-block template (QB-source `tools/tech_block_templates/`) checked against this route list and its source (checks A, B, C, D, R, E) | the builder, through hawkes-qb-method-blocks `scripts/template_drift.py` |
| `references/DESMOS_ROUTES.md` | Both of the above, readable, plus routes with no source, the Hawkes templates, the typed inference functions and names not in the catalog | same script |
| `references/desmos_quirks.md` | Hand-kept facts with their evidence | by hand, evidence first |
| `scripts/desmos_impact.py` | "This change touches these places": by route, by part of a menu name ("t-test"), by kind, or from What's New text; OT panels with their walk state, QB, FF and the guide rows | - |
| `scripts/audit_desmos_guide.py` | Audit of the Desmos instructor guide against the route list (7 checks); `--accept` saves the route state an approved guide update reflects | - |
| `references/guide_snapshot.json` | Route state at the last approved guide update (not made yet) | `audit_desmos_guide.py --accept` |
| `references/guide_changes.md` | Internal production log of every guide edit | by hand, every guide edit |

Never hand-edit the three generated files. Rerun the builder after any OT, QB or FF change that
touches a Desmos step:

```
python scripts/build_desmos_routes.py              # BEG4 QB writer files
python scripts/build_desmos_routes.py --qb-books BEG4,BEG3
```

It reads `beg-evaluation/stat-tools/BEG_Function_Finder.html` (DATA, STEPS.ds, SOURCES), the OT
Desmos panels (`otpan-ds`), `QB-source/<book>/json writer` (the "Desmos &middot;" card, with each
`@Expression[n]` put back) and OT `_build/tool_docs.py` + `tool_manifest.json`. Folders starting with
`_` and `*superseded*` files are skipped. It writes nothing else.

## How a route is recognised

The builder's `CATALOG` lists every route with its kind and the `tool_docs` keys whose quote supports
it. A route is sourced when one of those keys exists.

- **Typed functions and methods** are read only from code: `<kbd>`, `<code>`, `<pre>`, `<span
  class="mono">`, and for QB the visible aria-hidden twin. `.cdf`, `.inversecdf`, `.pdf`,
  `.random` are methods. Single letters and `np` are variables (implicit multiplication), not
  functions.
- **Language forms:** a list `[..]`, a filter `L[L<=x]`, a list built with `for`, a regression
  with `~`, typed arithmetic.
- **Menu routes** are read from the step text (spoken twins removed): Probability Distribution /
  Create Distribution, Cumulative Probability (and Bounds), inference > z-test, t-test, z-test for
  proportions, chi-square goodness of fit, chi-square test for independence, Hypothesis Test,
  Confidence Interval, Export Diagram, Export to the expression list, Add Item > Table, pasting
  data into an empty line, and the keypad's func menu (func > nCr, nPr, !).
- **Hawkes saved templates:** any desmos.com/calculator/<id> link. They are our own work; their
  evidence is the capture that ran them.

The report lists names in code that the catalog does not know, and any OT panel or QB file where no
route was recognised: add the route to the catalog (with its source) before anything else.

## Status of a route row

Only the OT panels and QB files of the operation's own BEG4 chapters (FF `ch`) count for it.

- **walked**: an OT panel of its chapters that uses one of its identifying routes passed an OT walk
  Hala recorded (`tools/widget_walks.json`) and has not changed since.
- **built, not walked**: an OT panel or QB card uses the route, but no OT walk has checked any of
  those panels' current files. Never present it as checked.
- **FF only**: Function Finder steps and a Desmos source exist; no OT or QB build in its chapters
  yet. Rows built only from helpers or a template are also FF only.
- **gap**: no Desmos card in the Function Finder, or a route in it has no source.
- **not in Desmos**: Desmos has no route and a quoted source says so (`ABSENT`: Choropleth Map).

The chapter OT walks are the check for the 164 Desmos panels (Hala 2026-12-06): no separate Desmos
sweep. Each walk's close reruns the builder (hawkes-ot-walk step 16).

## Rules for any build or check that touches Desmos

1. **Route row first.** Reuse the operation's route from `desmos_routes.json` (same menu, same
   function, same template). A new route is added to the Function Finder card, sourced in
   `tool_docs.py` and added to the builder's `CATALOG` first; then rerun the builder.
2. **Menus first** (box above). The route list's "Typed inference functions" section lists every
   place that types a test function; each must follow the menu steps, not replace them.
3. **Source before claim.** A route with no source gets its help.desmos.com article found
   (scripts read `https://help.desmos.com/api/v2/help_center/en-us/articles/<id>.json`), quoted
   into `tool_docs.py` word for word, or a live check recorded (`desmos_live_*`, picture saved,
   shown to Hala).
4. **Evidence for a value.** A number Desmos shows comes from a recording
   (`hawkes-tech-capture-desmos`) or a live check, never from a formula worked by hand.
5. **A change in one place is a change in all.** Run `desmos_impact.py <route>` and list every
   other place that uses it for Hala. In an OT walk this is the step-11b reach: OT panels and FF
   cards in the same batch, QB files in "Logged for QB". Outside a walk, fix none without her OK.
6. **Sources line on the Finder card.** A Function Finder Desmos card names the help article
   behind its route in `SOURCES["ds|<card>"]` (all 90 cards have one since 2026-12-06).

## The Desmos instructor guide (Hala 2026-12-06)

`beg-evaluation/stat-tools/instructor-guides/BEG4_Desmos_Instructor_Guide.html` (+ PDF):

```
python scripts/audit_desmos_guide.py --out <report.md>
```

checks (1) every Beginning Statistics operation with a Desmos card has a row, (2) routes a card uses
that its row does not name (advisory), (2b) functions the guide names that no surface teaches, (3)
cards the guide names that do not exist, (4) help.desmos.com links with no quoted source, (5) text
naming a version or month (advisory), (6) "Changes and updates": the start row "June 2026 | All |
Desmos Graphing Calculator (web), as of June 2026 ..." and a row for every logged Desmos change that
touches our routes, (7) route changes since the last approved update.

Our own production edits never go in "Changes and updates": they go in
`references/guide_changes.md`. The audit report becomes a fix list Hala approves first; then apply,
log, print the PDF (Edge headless `--print-to-pdf --no-pdf-header-footer`), commit, `--accept`.

## When Desmos changes (monthly watch)

Desmos has no version number: the watch reads What's New at Desmos Studio
(help.desmos.com/hc/en-us/articles/4405017454477) through the help-center API, saves the new entries
to a text file and runs

```
python scripts/desmos_impact.py --notes <notes.txt> --out <report.md>
```

which names every function, method, menu or template the notes mention and every OT panel, QB file,
FF card and guide row that uses it. It never edits content. A change that touches a route is logged
with `tool_manifest.py release ds <YYYY-MM> <date> "<what>" --affects <route>` and reruns the Desmos
canary rows (`hawkes-ot-walk` canary set).

## Tech-block templates (Hala 2026-12-06)

The builder ends by reading the Desmos card of every QB tech-block template against this route list and
a rebuild from the template's source (hawkes-qb-method-blocks, "Templates stay in step with the tool
experts"): `references/TEMPLATE_DRIFT.md` lists cards with no route, routes the Finder card does not
teach, cards that differ from a rebuild, and recipes that no longer build. `desmos_impact.py <route>` lists
the templates that teach the route. A template is fixed in its source and recipe, then rebuilt; the
drift goes to Hala as one fix list first, and nothing in a template changes without her OK.

## Answering a Desmos question

1. Look the route up in `desmos_where_used.json` / `desmos_routes.json`.
2. Quote its help article or live-check record, and any quirk from `desmos_quirks.md`.
3. No row, or `gap`: say so, find the article, and check it live (no sign-in) before answering.
