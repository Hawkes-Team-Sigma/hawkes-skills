---
name: hawkes-tool-rguroo
description: "The Rguroo expert for every Hawkes statistics surface that teaches Rguroo: OT learn-screen panels, QB Solution/SBS tech blocks and the Function Finder (BEG4, DIS4, DBS2). One route list keyed to the Function Finder's operations, where a route is a Rguroo dialog reached from a toolbox (Analytics > Analysis > Mean Inference > One Population, Proportion / Variance / Median Inference, Numerical Summaries, Tabulation, ANOVA, Linear Regression, Contingency Table, Goodness of Fit, Time Series; Probability-Simulation > Probability Calculator > Continuous or Discrete with the distribution chosen; Plots > Barplot, Histogram, Boxplot ...; Data > Functions > Transform, Subset, Sort; Applets-Calculators > the Desmos Scientific Calculator and Art of Stat applets), each with its Rguroo User's Guide quote or capture record, where it is used and its status; a where-used index with each OT panel's walk state, known quirks, the Rguroo instructor guide audit, and the change-impact report the monthly watch uses. Load it BEFORE writing, checking or answering anything about a Rguroo step, dialog, menu path, output or rounding. Triggers: Rguroo expert, which Rguroo dialog, is this Rguroo route right, Rguroo route list, where is Variance Inference used, what does a Rguroo update touch, Rguroo changed, Rguroo 3.6, add a Rguroo route, Rguroo for chapter 12, Rguroo for DBS or DIS, Rguroo source missing, Rguroo instructor guide, Art of Stat applet, Rguroo Probability Calculator. Pairs with hawkes-tech-capture-rguroo (captures), hawkes-qb-tech-answers (QB answers), hawkes-ot-walk (OT reviewer) and hawkes-other-technologies-widget."
---

# Rguroo expert

One place that knows every Rguroo route Hawkes teaches, the User's Guide page (or capture) behind
each one, and where each one is used. The OT walk's Rguroo reviewer, the QB tech-answer step and
Function Finder edits all load this skill, so all three surfaces teach the same route. Rguroo is a
web app (rguroo.com) that needs an account; the version in use is in `tool_manifest.json`
(current.rg, 3.6 on 2026-12-06).

> **NO CLAIM WITHOUT EVIDENCE (binding).** A statement about what Rguroo does, shows or rounds needs
> (1) a Rguroo User's Guide page (files.rguroo.com/guides), quoted in OT `_build/tool_docs.py`, or
> (2) a capture or test Hala has seen and approved (capture-record keys such as `rguroo_one_var`,
> with the picture in `_build/rguroo_shots/`). The guide is incomplete: it has no variance chapter
> and empty Line Graph and Time Series Plot sections. **A guide's silence is not proof of absence**
> (`rguroo_guide_contents`): check the live app before writing "Rguroo cannot".

> **SIGN-IN (binding, memory rguroo-sign-in-per-run).** Rguroo forgets the sign-in on every fresh
> load. A live check is one window, one sign-in by Hala, never in the background; ask first.

## Files

| File | What it is | Who writes it |
|---|---|---|
| `references/rguroo_routes.json` | One row per Function Finder operation (94 on 2026-12-06): FF cards, `routes`, `key_routes` (data helpers left out), card sources, OT examples, QB files, `status` (walked / built, not walked / FF only / gap / not in Rguroo) + `why`, `ot_walked`, `ot_not_walked` | `scripts/build_rguroo_routes.py` |
| `references/rguroo_where_used.json` | Route -> kind (analytics, probability, distribution, plot, data, applet, typed), every OT panel, QB file and FF card that uses it, the OT walk state of each panel, guide URLs, `tool_docs` keys, `wanted_keys` | same script |
| `references/template_drift.json`, `references/TEMPLATE_DRIFT.md` | The Rguroo card of every QB tech-block template (QB-source `tools/tech_block_templates/`) checked against this route list and its source (checks A, B, C, D, R, E) | the builder, through hawkes-qb-method-blocks `scripts/template_drift.py` |
| `references/RGUROO_ROUTES.md` | Both of the above, readable, plus routes with no source and names not in the catalog | same script |
| `references/rguroo_quirks.md` | Hand-kept facts with their evidence | by hand, evidence first |
| `scripts/rguroo_impact.py` | "This change touches these places": by route, by part of a route name ("Variance Inference", "Binomial"), by kind, or from release or news text; OT panels with their walk state, QB, FF and the guide rows | - |
| `scripts/audit_rguroo_guide.py` | Audit of the Rguroo instructor guide against the route list (7 checks); `--accept` saves the route state an approved guide update reflects | - |
| `references/guide_snapshot.json` | Route state at the last approved guide update (first saved 2026-12-06) | `audit_rguroo_guide.py --accept` |
| `references/guide_changes.md` | Internal production log of every guide edit | by hand, every guide edit |

Never hand-edit the three generated files. Rerun the builder after any OT, QB or FF change that
touches a Rguroo step:

```
python scripts/build_rguroo_routes.py              # BEG4 QB writer files
python scripts/build_rguroo_routes.py --qb-books BEG4,BEG3
```

It reads `beg-evaluation/stat-tools/BEG_Function_Finder.html` (DATA, STEPS.rg, SOURCES), the OT
Rguroo panels (`otpan-rg`), `QB-source/<book>/json writer` (the "Rguroo &middot;" card, with each
`@Expression[n]` put back) and OT `_build/tool_docs.py` + `tool_manifest.json`. Folders starting with
`_` and `*superseded*` files are skipped. It writes nothing else.

## How a route is recognised

Rguroo is menu driven, so a route is a **dialog**. Steps name it two ways, and the builder turns both
into one chain before matching (`plain()`):

- a chain: "Analytics › Analysis › Mean Inference › One Population" (also `>`, `—>`, `then`);
- the guide's sentences: "Use the Analysis dropdown menu, choose the Mean Inference option, and then
  select One Population", or the dialog's own title ("One Population Mean Inference").

`DIALOGS` lists each dialog with its kind, `tool_docs` keys and pattern. Inside a Probability
Calculator the **distribution** chosen is a route of its own (Continuous: Normal, Student t,
Chi-Square, F; Discrete: Binomial, Poisson, Hypergeometric), and Probability ⇒ Values is the inverse.
**Typed** routes are read only from code (`<kbd>`, `<code>`, `<pre>`, mono, the QB aria-hidden twin):
nCr, nPr and ! in the Desmos Scientific Calculator, R code in Transform, a formula typed in a
parameter box. Data helpers (Create New Dataset, Import Dataset, Level Editor) are listed but never
make an operation a gap.

The report lists names in code that the catalog does not know, and any OT panel or QB file where no
route was recognised: add the dialog to `DIALOGS` (with its source) before anything else.

## Status of a route row

Only the OT panels and QB files of the operation's own BEG4 chapters (FF `ch`) count for it.

- **walked**: an OT panel of its chapters that uses one of its identifying routes passed an OT walk
  Hala recorded (`tools/widget_walks.json`) and has not changed since.
- **built, not walked**: an OT panel or QB card uses the route, but no OT walk has checked any of
  those panels' current files. Never present it as checked.
- **FF only**: Function Finder steps and a Rguroo source exist; no OT or QB build in its chapters yet.
- **gap**: no Rguroo card in the Function Finder, or a route in it has no source.
- **not in Rguroo**: Rguroo has no route and a quoted source says so (none yet: the guide's
  silence does not count).

The chapter OT walks are the check for the 164 Rguroo panels: no separate Rguroo sweep. Each walk's
close reruns the builder (hawkes-ot-walk step 16).

## Rules for any build or check that touches Rguroo

1. **Route row first.** Reuse the operation's dialog from `rguroo_routes.json`. A new route is added to
   the Function Finder card, sourced in `tool_docs.py` and added to the builder's `DIALOGS` first;
   then rerun the builder.
2. **Source before claim.** A route with no source gets its User's Guide page found and quoted into
   `tool_docs.py` word for word (the guide loads in the browser pane; scripted downloads are refused),
   or a capture record written from a capture Hala has seen.
3. **Evidence for a value.** A number Rguroo shows comes from a capture (`hawkes-tech-capture-rguroo`,
   `rguroo_toolcheck_run.py` for the Probability Calculator), never from a formula worked by hand.
4. **A change in one place is a change in all.** Run `rguroo_impact.py <route>` and list every other
   place that uses it for Hala. In an OT walk this is the step-11b reach: OT panels and FF cards in
   the same batch, QB files in "Logged for QB". Outside a walk, fix none without her OK.
5. **Sources line on the Finder card.** A Function Finder Rguroo card names the guide page behind its
   route in `SOURCES["rg|<card>"]`. Since 2026-12-06 (Hala "Yes, all") every card has one except the
   two variance interval cards, whose only evidence is a capture (no guide chapter). A new card gets
   its line when it is added.

## The Rguroo instructor guide

`beg-evaluation/stat-tools/instructor-guides/BEG4_Rguroo_Instructor_Guide.html` (+ PDF):

```
python scripts/audit_rguroo_guide.py --out <report.md>
```

checks (1) every Beginning Statistics operation with a Rguroo card has a row, (2) routes a card uses
that its row does not name (advisory), (2b) routes the guide names that no surface teaches, (3) cards
the guide names that do not exist, (4) files.rguroo.com links with no quoted source, (5) text naming
a version or month (advisory), (6) "Changes and updates": the start row "July 2026 | All | Rguroo 3.0:
the version the steps and screenshots in this guide were first made with." and a row for every logged
Rguroo change that touches our routes, (7) route changes since the last approved update.

Our own production edits never go in "Changes and updates": they go in `references/guide_changes.md`.
The audit report becomes a fix list Hala approves first; then apply, log, print the PDF (Edge headless
`--print-to-pdf --no-pdf-header-footer`), commit, `--accept`.

## When Rguroo changes (monthly watch)

Rguroo publishes no reliable release notes (hawkes-ot-walk TOOL_WATCH: layer 3 only). Its version
comes from the capture or canary run that saw it. When a run shows a new version, or Rguroo news or
the guide names a change, save the text and run

```
python scripts/rguroo_impact.py --notes <notes.txt> --out <report.md>
```

which names every dialog, distribution or typed route the text mentions and every OT panel, QB file,
FF card and guide row that uses it. It never edits content. A change that touches a route is logged
with `tool_manifest.py release rg <version> <date> "<what>" --affects <route>` and reruns the Rguroo
canary rows (`hawkes-ot-walk` canary set; one sign-in, one window).

## Tech-block templates (Hala 2026-12-06)

The builder ends by reading the Rguroo card of every QB tech-block template against this route list and
a rebuild from the template's source (hawkes-qb-method-blocks, "Templates stay in step with the tool
experts"): `references/TEMPLATE_DRIFT.md` lists cards with no route, routes the Finder card does not
teach, cards that differ from a rebuild, and recipes that no longer build. `rguroo_impact.py <route>` lists
the templates that teach the route. A template is fixed in its source and recipe, then rebuilt; the
drift goes to Hala as one fix list first, and nothing in a template changes without her OK.

## Answering a Rguroo question

1. Look the route up in `rguroo_where_used.json` / `rguroo_routes.json`.
2. Quote its guide page or capture record, and any quirk from `rguroo_quirks.md`.
3. No row, or `gap`: say so, find the guide page, and ask Hala before a live check (sign-in).
