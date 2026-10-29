# Upstream gaps: the Function Finder and the Other Technologies panels

**Team rule (2026-10-29).** When a card's technology route or displayed value differs
between sources, the **Other Technologies (OT) panel wins**: over the Function Finder
(FF), and over the book's technology passage. Technology also carries **full
precision wherever the tool allows**. For example, it types `sqrt(n*p*(1-p))` for σ
in 6.5, not the 2-dp σ the book rounds and types. The authors were asked to do this,
so it is not a fault in the panels.

What follows are the places where the sources fall short of that rule. They cannot be
fixed from this repo. The OT panels are built in the company Content.Interactives
repo, and the FF is the live technology-table page. Close an item by recording where
and when it was fixed.

---

## 1. Function Finder, 6.5 coverage   *(BEG4 Ch6 review, 2026-10-28)*

The OT 6.5.3–6.5.5 panels have all of these; the FF lacks them:

- the σ step, `sqrt(n*p*(1-p))`;
- JMP and SPSS steps for 6.5;
- the right-tail Desmos and R forms (the **Right** region; `1 - pnorm(...)`).

## 2. Function Finder, Inverse Normal: the Rguroo shortcut   *(2026-10-28)*

The FF's Rguroo shortcut does not match the OT route, which cards follow. The OT
route is Probability-Simulation › Probability › Probability Calculator › Continuous,
then Probability ⇒ Values and Lower Tail.

## 3. OT 6.3.1 / 6.3.2: the SPSS column name   *(2026-10-28)*

The panel types the raw x value into a column named `z`. It works, but the value is
not a z-score. The QB 6.3 cards name the column `x`. Raise this with the panel
authors; until it changes, either name is acceptable.

## 4. `references/ot_snapshot.json` is stale   *(2026-10-29)*

The snapshot predates the Hawkes captures and the per-tool Result lines. Its "result"
field holds the example's rounded answer (0.63, 198.7), not each tool's display. Read
the OT HTML in Content.Interactives (`Source/BEG4/Other_Technologies/`), not the
snapshot, for display precision. `ff_cards.PRECISION_BY_OP` was built from the HTML.
Re-run `ot_snapshot.py` to refresh the snapshot.
