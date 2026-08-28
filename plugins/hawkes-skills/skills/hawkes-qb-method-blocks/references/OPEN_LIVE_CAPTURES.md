# Open items that need a live tool, not a judgement call

Everything here is a question the repo cannot answer about itself: it needs someone
to open the tool, run the case, and read the screen. Until then the value in the
question stands as built and is flagged, **not** silently "corrected" — guessing a
tool's output is how a card ends up confidently wrong.

Close an item by recording the observed value and the date, then updating the card
(and `METHOD_NOTES.md` if the item changes a method cluster).

---

## BEFORE opening a tool — check whether it has already been captured

Live tool behaviour is recorded in the **`hawkes-other-technologies-widget`** skill,
not here: `references/QUARTILE_METHOD_NOTE.md` carries dated live captures per tool
(Rguroo, JMP, R's `boxplot()`, SPSS EXAMINE, Excel's Box and Whisker chart), and the
per-tool capture skills (`hawkes-tech-capture-excel`, `-r`, `-minitab`, `-rguroo`,
`-spss`, `-desmos`, `-jmp` — all seven) hold
the CSVs and screenshots behind them. Item 1 below was closed from that file without
opening Rguroo at all. **Read it first.**

The transferable rule it states: *a tool's method bullet is a claim about ONE
function.* Moving a chapter to a different dialog of the same tool re-opens the
question and needs a fresh capture.

---

## 2. Per-tool display precision on multi-iteration questions   *(raised 30 Jul 2026)*

`ff_cards.precision()` reproduces the live 3.2.TH6 capture exactly for
s = 406.90794160, and is now used to generate the per-tool columns in
**3.2.RD1** (V–AE) and **3.2.CQ1** (AE–AS). It has *not* been confirmed against a
live capture at other magnitudes. Two things could break it:

- a tool switching to scientific notation for very large or very small values
  (3.2.CQ1 iteration 1 has σ ≈ 9611.9 and CV ≈ 9.2 in the same card);
- a tool printing a fixed number of decimals regardless of magnitude, rather than
  fixed significant digits.

**What to do:** pick two 3.2.CQ1 iterations at opposite ends of the magnitude range
and capture all nine tools. If the rule holds, note it here and the columns are
confirmed. If not, record the real rule in `ff_cards.PRECISION_RULE`.

Two questions still show **one shared value across all nine cards** rather than
per-tool renderings, and should be regenerated once the rule is confirmed:

- **3.1.RD1** — columns M/N were added on 30 Jul so at least no card shows the
  thousands separators that no tool prints, but all nine still share them.
- **3.1.TB26** — every card points at `var[AA]`.

---

## 3. Hawkes display precision   *(raised 30 Jul 2026)*

3.1.CQ6 and 3.1.CQ7 were showing the **rounded 2-dp answer** on the Hawkes card
(89.30, 78.17) instead of the tool's own display. They now point at the 4-dp
columns (`var[S]`, `var[T]`), which is what Hawkes prints in the live 3.2.TH6
capture (406.9079, 771.4333). Confirm that One Variable Stats really is 4 dp for
these magnitudes rather than significant-digit based.

---

## 4. Drift backlog outside Chapter 3   *(raised 30 Jul 2026)*

Chapter 3 is clean as of 30 Jul (`ff_drift.py` reports only the 4 known
pre-CSS-policy class-name items, which belong to `QB_CSS_Remediation_Worklist.xlsx`,
not to Function Finder drift). The rest of the bank is **not** audited yet:

```
python scripts/ff_drift.py "<QB-source>/BEG4/json writer" --csv drift.csv
```

returned 155 findings over 430 questions — concentrated in the distribution
lessons (Rguroo's Probability Calculator, Minitab's Calc, SPSS's Compute Variable)
and in the older `<div>`-layout cards. Those have not been triaged; treat the count
as a backlog size, not a defect list. Work it chapter by chapter, the way Chapter 3
was done, and extend `DEPRECATED_ROUTES` as each wrong route is confirmed.

---

## Closed

**1. Rguroo quartiles in 3.3.TH6** — closed 30 Jul 2026, **no new capture needed**.
`hawkes-other-technologies-widget/references/QUARTILE_METHOD_NOTE.md` already held a
live Rguroo capture dated 28 Jul 2026, taken in the same `Analytics > Analysis >
Numerical Summaries > Univariate` dialog and explicitly re-verified when ch03 moved
there from the Data toolbox:

| Example | n | Q1 | Median | Q3 |
|---|---|---|---|---|
| 3.3.4a `wind_speed` | 14 | 65 | 70.5 | 78 |
| 3.3.4b `wind_speed` | 15 | 69.5 | 75 | 78.5 |

The same file records JMP's interpolated values on that data as 64.5/78.25 and
67/79, so Rguroo is plainly not interpolating. Rguroo stays in **include the median
(Tukey hinges)**, `METHOD_NOTES.md` was right, and the **card was wrong**: TH6 has
n = 18 (even), where include and exclude agree.

Fixed in `BEG_4e_3_3_TH6.json` — Rguroo Q1 559.475 → **558.3**, Q3 766.25 →
**776.2**, IQR 206.775 → **217.9**. Answer boxes unaffected: the three distinct
value clusters still exist, Rguroo just belongs to a different one.

*Lesson for next time: this cost a round trip because the method-blocks skill did
not point at where live captures live. It does now — see the top of this file.*

**3.2.TH4 Rguroo / Hawkes route names** — 30 Jul 2026. Cards said "Numerical
Summary" (singular) and "One Variable Statistics"; the Function Finder teaches
"Analytics > Analysis > Numerical Summaries" and "One Variable Stats". Fixed to
match; no live capture needed, this was a wording mismatch.
