# Upstream gaps: Other Technologies panels and the Function Finder

These are faults in the **sources** that cards are built from: the Other Technologies
(OT) panels and the Function Finder (FF). They cannot be fixed from this repo. The
panels are built in the company Content.Interactives repo, and the Function Finder is
the live technology-table page. Until the source is fixed, a card that follows the
source carries the fault. So check this list before copying a panel or FF route into a
card, and say in the card's question which way you went.

Close an item by recording where and when the source was fixed.

---

## 1. 6.5.3–6.5.5: σ for the normal approximation   *(BEG4 Ch6 review, 2026-10-28)*

The OT panels type `sqrt(n*p*(1-p))` into the technology. The book (BEG3 6.5.3,
pp. 331–337) rounds σ to 2 dp (3.17) and types the **rounded** σ:
`normalcdf(100.5, 1E99, 100.8, 3.17)` gives 0.5377, against the table's 0.5359, and
the book reports both values.

QB 6.5.CQ2 follows the book: the corrected bound, μ and the 2-dp σ.

**Fix in the source:** use the 2-dp σ in the 6.5 panels, or say why the panel
differs from the book.

## 2. Function Finder, 6.5 coverage   *(2026-10-28)*

- The FF has no σ step (`sqrt(np(1-p))` or the rounded σ) for the normal approximation.
- It has no JMP and no SPSS steps for 6.5.
- It has no right-tail Desmos or R forms. A right tail is `1 - pnorm(...)` in R, and the **Right** region in Desmos.

## 3. Function Finder, Inverse Normal: the Rguroo shortcut   *(2026-10-28)*

The FF's Rguroo shortcut for Inverse Normal does not match the OT route. The OT route
is Probability-Simulation › Probability › Probability Calculator › Continuous, then
Probability ⇒ Values and Lower Tail.

QB 6.4 cards follow the OT route.

## 4. OT 6.3.1 / 6.3.2: the SPSS column name   *(2026-10-28)*

The SPSS panel types the raw x value into a column named `z`. The value is not a
z-score, so the column should be named `x`, as the QB 6.3 cards name it.

## 5. Hawkes inverse-normal precision (not live-captured)   *(2026-10-29)*

`ff_cards.PRECISION_BY_OP` gives Hawkes' Normal (inverse) 6 dp. That comes from the
FF's own example (198.676520), not from a live capture. Confirm it the next time
Hawkes is captured.
