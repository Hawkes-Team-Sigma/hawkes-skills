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

## 4. `references/ot_snapshot.json` did not match the live pages   *(fixed 2026-10-29)*

The snapshot was built only from the OT builder scripts. Their panels carry the
example's book-rounded answer (0.63, 198.7) for every tool. The per-tool Result lines
and the Hawkes pictures are added when each page is written, so the snapshot missed
them, and Hawkes was recorded as "vendor-doc" while the live page showed its capture.

`ot_snapshot.py` now also reads each published page
(`../chNN/Example_<num>_other_technologies_inline.html`, the same file
Content.Interactives ships). It takes every tool's Result line and pictures from the
page and keeps the builder's line as `builder_result`. Re-run it after any OT rebuild
so the snapshot keeps matching the live pages.
