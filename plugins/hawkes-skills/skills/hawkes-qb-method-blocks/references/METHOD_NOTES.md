# Method-disagreement notes for descriptive tech blocks (3.1 mode, 3.3 quartiles/IQR)

These are the standard **closing notes** that go under the 9-tool technology widget
when the tools legitimately disagree. Paste the matching block verbatim into the
tech block's closing note (renderer-safe: `<ul>`/`<li>`/`<b>`/`<i>` only — never
`<details>`/`<summary>`). Verified against the live tools in the BEG4 3.1 / 3.3
Other-Technologies capture (2026-07).

The tool groupings here are the **source of truth** for planning method-consistent
100%-credit answer boxes with `hawkes-qb-tech-answers` `percentile`.

---

## Quartiles / IQR (lesson 3.3)

Directions split into two drop-downs: **Using Formulas** (the three by-hand
methods) and **Using Technology**.

**Using Formulas**

| Method | Definition | Notes |
|---|---|---|
| **Locator Method** | l = n(P/100); if l is a whole number average positions l and l+1, else round l up | **the textbook's method** — used for percentiles AND quartiles (Q1 = P25, Q3 = P75). Its value is the one the Solution walks through. |
| **Median-split, excluded** | drop the middle value when n is odd; each quartile is the median of its half | the textbook's "approximation method" (BEG3 wrongly called this the Tukey hinge; BEG4 removes that) |
| **Median-split, included** | the median goes into BOTH halves when n is odd | Tukey hinge |

**Using Technology** — TI-83/84 Plus, Hawkes, and Desmos use median-split
excluded; Rguroo and R's `fivenum()` / `boxplot()` use the Tukey hinge; other
technologies interpolate (Excel `QUARTILE.EXC` uses (n+1)·p, `QUARTILE.INC` uses
(n−1)·p+1, plus Minitab, SPSS, R `quantile()`).

**Which by-hand value the Locator Method equals — it alternates:**

| n | Locator equals |
|---|---|
| even | both median-split methods (all three by-hand agree) |
| odd, n ≡ 1 (mod 4) — 5, 9, 13, 17 | **median-split, included** (Tukey) |
| odd, n ≡ 3 (mod 4) — 7, 11, 15, 19 | **median-split, excluded** |

There is never a three-way by-hand disagreement — at most two distinct values.

**Answer boxes.** For **odd n** the interpolating tools collapse exactly onto the
two by-hand values ((n+1)·p ≡ excluded, (n−1)·p+1 ≡ Tukey), so **two** 100%-credit
boxes cover all nine tools. For **even n** all three by-hand methods agree on one
value but neither interpolation matches it, so you need **three**. Even n looks
safe and is the worse case. Prefer n ≡ 3 (mod 4) — there the Locator answer, the
approximation method, and TI-84/Desmos/Hawkes all print the same number.

**JMP:** grouped with the **interpolators** as of 2026-07-28 — its Q1/Q3 match the
type-6 values in every ch03 capture (3.3.3 → 19.8/25.3, 3.3.4a → 64.5/78.25,
3.3.4b → 67/79). That is agreement with recorded values, not a fresh live capture;
re-verify on new data before planning answer boxes around it.

**Box plots are a separate question from the numeric quartiles.** A tool can
interpolate its Q1/Q3 report and still draw a **hinge** box. Verified 2026-07-28:
R's `boxplot()` / `boxplot.stats()` use `fivenum` hinges, and SPSS box plots
(EXAMINE) use Tukey hinges even though Explore's IQR row is the interpolated
Weighted Average. Hawkes and Desmos box plots follow exclude-the-median. If a step
asks about the box or an outlier flag rather than the printed quartile, cluster the
tool by its BOX method.

### Closing-note HTML — collapsible footer INSIDE the widget box

**Everything above this line is INTERNAL build guidance** (which by-hand value the
Locator Method equals, how many answer boxes to plan). **The student-facing text
below is VERBATIM author copy, locked 2026-07-28** — the identical three bullets
used by the Other-Technologies learn-screen widgets
(`hawkes-other-technologies-widget/references/QUARTILE_METHOD_NOTE.md`). Do not
reword, re-order, or re-punctuate it, and do not append a `(see <vendor doc>)`
citation to any line; a student meets these same words in the lesson and in the
question. The retired "Locator Method / Median-split / Using Formulas / Using
Technology" wording must not appear in the student-facing note.

Insert this as the LAST child inside the `.mp-*` widget box (after the last tool
panel, before the box's closing `</div>`) so it reads as part of the card. It is
a **collapsible** footer, **default collapsed**: a hidden checkbox + `<label>`
header "Important — methods differ!" (warning-amber) that expands the explanation
on click (renderer-safe — uses the same `input:checked ~` CSS trick as the widget
tabs; **never `<details>/<summary>`**, which the QB renderer strips. The
learn-screen widgets are NOT the QB renderer and do use `<details class="qsrc">`
there — do not copy that markup into a QB question).

Replace `{SFX}` with the widget's own suffix (e.g. `q33qrt` for the quartile
widget, `q33iqr` for the IQR widget) so the checkbox id and scoped CSS are unique
per instance. Keep the small 11px font.

```html
<style>.dmw-{SFX} .dmb{display:none;}.dmw-{SFX} .dmt:checked ~ .dmb{display:block;}.dmw-{SFX} .dmh::after{content:"\25B8";margin-left:6px;color:#9a3412;}.dmw-{SFX} .dmt:checked ~ .dmh::after{content:"\25BE";}</style>
<div class="dmw-{SFX}" style="border-top:1px solid #f2c879;background:#fff8ec;">
<input type="checkbox" id="dm-{SFX}" class="dmt" style="display:none">
<label for="dm-{SFX}" class="dmh" style="display:block;padding:8px 16px;font-size:11.5px;font-weight:800;color:#9a3412;letter-spacing:.2px;cursor:pointer;user-select:none;">Important &mdash; methods differ!</label>
<div class="dmb" style="padding:0 16px 11px;font-size:11px;color:#3a444f;line-height:1.4;">
Different technologies calculate quartiles differently.
<ul style="margin:5px 0 3px;padding-left:18px">
<li><b>Exclude the median:</b> splits the data into halves and drops the middle value when n is odd; each quartile is the median of its half.<br><i>Tools: this textbook, TI-83/84 Plus, Hawkes, Desmos.</i></li>
<li><b>Include the median (Tukey hinges):</b> splits the data into halves and keeps the middle value when n is odd.<br><i>Tools: Rguroo, R&rsquo;s fivenum() and box plot.</i></li>
<li><b>Interpolation:</b> a position formula slides between the two nearest data points, so quartiles need not be actual data values.<br><i>Tools: Excel (QUARTILE.EXC and QUARTILE.INC), Minitab, SPSS, JMP, R&rsquo;s quantile().</i></li>
</ul>
<div style="margin:3px 0"><b>Note:</b> Excel&rsquo;s QUARTILE.EXC and QUARTILE.INC are interpolation formulas; &ldquo;EXC/exclusive&rdquo; does not mean the exclude-the-median method in the first bullet.</div>
<div style="margin:3px 0">Each tool&rsquo;s method-consistent value is accepted as correct.</div></div>
</div>
```

---

## Mode (lesson 3.1)

Mode is not a lookup, so build the 9-tool widget with `solm_widget.py` (no Table
tab) and close it with the note below. **Rguroo DOES report the mode** - in
**Analytics > Numerical Summaries > Univariate > Mode**, not in the Data toolbox's
Summary Statistic (which has no Mode checkbox). Corrected 2026-07-28; the card must
send the reader to Numerical Summaries, never claim Rguroo lacks a mode.

### Closing-note HTML — collapsible footer INSIDE the widget box

Same collapsible pattern as the quartile note above; replace `{SFX}` with the
mode widget's suffix. Header reads "Important — methods differ!".

```html
<style>.dmw-{SFX} .dmb{display:none;}.dmw-{SFX} .dmt:checked ~ .dmb{display:block;}.dmw-{SFX} .dmh::after{content:"\25B8";margin-left:6px;color:#9a3412;}.dmw-{SFX} .dmt:checked ~ .dmh::after{content:"\25BE";}</style>
<div class="dmw-{SFX}" style="border-top:1px solid #f2c879;background:#fff8ec;">
<input type="checkbox" id="dm-{SFX}" class="dmt" style="display:none">
<label for="dm-{SFX}" class="dmh" style="display:block;padding:8px 16px;font-size:11.5px;font-weight:800;color:#9a3412;letter-spacing:.2px;cursor:pointer;user-select:none;">Important &mdash; methods differ!</label>
<div class="dmb" style="padding:0 16px 11px;font-size:11px;color:#3a444f;line-height:1.4;">
<ul style="margin:5px 0 3px;padding-left:18px">
<li><b>No mode</b> &mdash; when every value occurs equally often this textbook says there is <i>no mode</i>. Excel&rsquo;s MODE.SNGL returns #N/A; other tools leave the field blank.</li>
<li><b>Multiple modes</b> &mdash; more than one value ties for most frequent. Excel&rsquo;s MODE.MULT lists them all; SPSS prints the smallest with a &ldquo;multiple modes&rdquo; footnote.</li>
<li><b>The mode may sit in a different menu</b> &mdash; Rguroo has no Mode checkbox in the Data toolbox&rsquo;s Summary Statistic, but it does report the mode in <b>Analytics &rsaquo; Numerical Summaries</b> (<b>Univariate &rsaquo; Mode</b>). An absent checkbox is not an absent feature.</li>
</ul>
Always compare a tool&rsquo;s output against the definition in the text.</div>
</div>
```
