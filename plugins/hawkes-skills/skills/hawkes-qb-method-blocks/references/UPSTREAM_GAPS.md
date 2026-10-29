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

## 1. Function Finder, 6.5 coverage   *(BEG4 Ch6 review, 2026-10-28; fixed 2026-10-29)*

The FF lacked the 6.5 normal approximation: the σ step `sqrt(n*p*(1-p))`, JMP and
SPSS steps, and the right-tail forms.

Fixed: Normal Probability now has the sub-card **A binomial count X** (section 6.5).
It carries all nine tools' steps and pictures copied from OT 6.5.3–6.5.5. Sources:
beg-evaluation `ca0664f6` (`stat-tools/automation/sync_ff_normal_ch06_binom.py`) and
Content.Interactives PR 17539, merged.

## 2. Function Finder, Inverse Normal: the Rguroo shortcut   *(2026-10-28; fixed 2026-10-29)*

The shortcut read "Probability Calculator > Continuous > Normal (inverse)". It now
reads "Probability Calculator > Continuous > Normal; Probability ⇒ Values, Lower Tail",
the OT 6.4 route. Sources: beg-evaluation `1135ca98` and Content.Interactives PR 17542.

The Chi-Square (inverse) shortcut has the same pattern. That is chapter 10 and still
open.

## 3. The SPSS column name   *(2026-10-28; settled 2026-10-29)*

The OT panels name the variable that holds the value `z` (`a` for an area), even when
the value is a raw x. The OT wins, so the QB cards (6.3, 6.5.CQ2, and 6.4's `a`) and
the steps_cards templates use the OT names.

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
