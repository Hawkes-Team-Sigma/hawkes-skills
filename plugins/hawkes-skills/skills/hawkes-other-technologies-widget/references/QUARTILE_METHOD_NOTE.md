# The quartile method note (house standard, locked 2026-07-28)

Applies to **every** widget, panel, or QB question whose answer is built from
quartiles: quartiles, five-number summary, box plot (the box **is** Q1/Q3), IQR
and 1.5*IQR outliers, and quartile-based percentiles.

Reference implementation:
`beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build/build_ch03_otech.py`
(`_QSOURCES`, `_QMETHODS`, `NOTE_Q`, `NOTE_IQR`, `NOTES`) plus the
`details.qsrc` rules in `_build/style_block.css`.

---

## 1. The note text is VERBATIM. Do not reword it.

Author copy, exactly:

> Different technologies calculate quartiles differently.
>
> * Exclude the median: splits the data into halves and drops the middle value
>   when n is odd; each quartile is the median of its half.
>   Tools: this textbook, TI-83/84 Plus, Hawkes, Desmos, Rguroo (Art of Stat
>   applet).
> * Include the median (Tukey hinges): splits the data into halves and keeps the
>   middle value when n is odd.
>   Tools: Rguroo (Numerical Summaries), R's fivenum() and box plot.
> * Interpolation: a position formula slides between the two nearest data points,
>   so quartiles need not be actual data values.
>   Tools: Excel (QUARTILE.EXC and QUARTILE.INC), Minitab, SPSS
>   (HAVERAGE, its default), JMP, R's quantile() (type = 7, its default).
>
> Note: Excel's QUARTILE.EXC and QUARTILE.INC are interpolation formulas;
> "EXC/exclusive" does not mean the exclude-the-median method in the first bullet.

Rules:

- The two "its default" brackets are Hala's change of 2026-12-19 (OT walk 3.3, D3): R `type = 2` and SPSS AEMPIRICAL give the textbook's percentile method.
- Do **not** reword, re-order, re-punctuate, or "improve" these sentences. They
  are identical in every chapter so a student who reads it once recognises it.
- Markup is presentation only: bold the bullet label, put `Tools:` on its own
  line via `<br><i>...</i>`, use HTML entities. The words do not change.
- Do **not** append a `(see <vendor doc>)` citation to any of these lines. Every
  citation lives in the collapsible Sources block (below).
- The three method names above are the ONLY names used. The retired
  "Locator Method / Median-split, excluded / Median-split, included /
  Tukey hinge" taxonomy and the "Using Formulas / Using Technology" headings are
  gone -- do not reintroduce them.

## 2. Sources are COLLAPSIBLE and DEFAULT COLLAPSED, with links inside the sentence

The sources paragraph sits under the note in a `<details class="qsrc">` with
`<summary>Sources</summary>` and **no `open` attribute** (default collapsed). It is
short -- one sentence -- and every link is woven into the words that name the
thing, never a trailing parenthetical:

    R's [quantile documentation] defines the nine interpolation types -- type 6
    is the one "used by Minitab and by SPSS", type 7 is R's default -- while
    [fivenum] returns Tukey's hinges. Minitab publishes its own [quartile
    formula], and Microsoft documents [QUARTILE.EXC] as a formula-based
    percentile.

- Build the anchors with `tool_docs.a(key, text)` (our own link text), NOT
  `tool_docs.cite(key)` (which emits `(see <label>)`). `cite()` remains correct
  for a panel's inline capability claim; it is wrong inside a Sources block.
- Wire the `<details>` to `postHeight()` so the GT frame re-measures on open:
  `root.querySelectorAll('details.qsrc').forEach(function(d){d.addEventListener('toggle',...)})`.

## 3. Panel prose must not contradict the note

The classic offender, fixed 2026-07-28 in the ch03 Excel quartile panel: saying
`QUARTILE.EXC` "excludes the median". It does not -- **both** Excel quartile
functions interpolate; they differ only in the position formula. Say:

> Excel has TWO quartile functions, QUARTILE.EXC and QUARTILE.INC. Both
> interpolate, so they can return values that are not in the data set.

Before shipping a quartile widget, read every panel's lead + result line against
the three bullets and make sure the method each panel claims matches the bullet
its tool is listed under.

**The box-plot trap (three panels shipped wrong until 2026-07-28).** A box plot's
box is NOT automatically the textbook's quartiles:

- R's `boxplot()` and `boxplot.stats()` build the box from **`fivenum` hinges** —
  the include-the-median method. They had said "the book's exclusion-method
  quartiles."
- SPSS box plots (EXAMINE) also use **Tukey hinges**, even though Explore's
  numeric IQR row is the interpolated Weighted Average. One panel, two methods —
  say which is which.
- **Excel's Box and Whisker chart** (added 2026-07-28) draws an **interpolated**
  box. Its `Format Data Series` options *look* like the median-split choice —
  Microsoft describes "Exclusive median" as excluding the median when N is odd —
  but they are simply **QUARTILE.EXC and QUARTILE.INC**, proven numerically
  against a live chart by Ken Puls. The two descriptions agree for ODD n and
  diverge for EVEN n (1..10 → 3 by median-split, 2.75 by QUARTILE.EXC). The ch03
  panel used to say "pick Exclusive median so the quartiles match the book's
  method." It does not. **The word "exclusive" is a trap twice in Excel: in the
  function name and in the chart option.**
- Hawkes and Desmos box plots do follow exclude-the-median. Desmos is confirmed
  by its own doc — `boxplot` uses the **Moore and McCabe** method, "which
  discards the median in odd-length data sets." Desmos is the tidy case: its box
  plot and its `quartile` function agree with each other and with the book.
- **`boxplot`/chart functions need RAW data.** Desmos's `boxplot(L)` takes a
  list and Excel's chart takes a selected column, so neither can draw an example
  that supplies only the five-number summary — construct it instead (Desmos:
  `polygon`, four vertices for the box and two points for each line). A panel
  that says "enter the raw values" in a five-number-summary example contradicts
  its own lead.

So a tool can sit in the interpolation bullet for its *numeric* quartile output
and still draw a *hinge* box. Where they differ, name both.

**JMP** was added to the interpolation bullet on 2026-07-28. Its Q1/Q3 match the
type-6 interpolators in every ch03 capture (3.3.3 → 19.8/25.3, 3.3.4a →
64.5/78.25, 3.3.4b → 67/79). That is agreement with the recorded values, not a
fresh live JMP capture — re-verify on new data before relying on it.

**Rguroo — VERIFIED LIVE 2026-07-28, both dialogs agree.** Rguroo's placement in
the include-the-median bullet had only ever been read off the Data toolbox's
*Summary Statistic*. When ch03 moved every summary statistic to **Analytics ›
Analysis › Numerical Summaries › Univariate**, that placement was an open
question. The full ch03 recapture answered it — Q1/Q3 are identical in the two
dialogs:

| Example | n | Q1 | Median | Q3 |
|---|---|---|---|---|
| 3.3.3 `mpg` | 135 | 19.85 | 23.6 | 25.3 |
| 3.3.4a `wind_speed` | 14 | 65 | 70.5 | 78 |
| 3.3.4b `wind_speed` | 15 | 69.5 | 75 | 78.5 |

So Rguroo stays in the include-the-median bullet and the note is unchanged.
**The transferable rule: a tool's bullet is a claim about ONE function.** Moving
a chapter to a different dialog of the same tool re-opens it — verify against a
capture before assuming the placement carries over.

**Wording.** Panels use the note's own labels: "exclude-the-median method",
"include the median / Tukey hinges", "interpolation". The older phrase
"the exclusion method" is retired.

## 4. Where it attaches

`NOTES = {"quartiles": NOTE_Q, "fivenum": NOTE_Q, "boxplot": NOTE_Q,
"iqr": NOTE_IQR, ...}`. `NOTE_IQR` keeps its own one-sentence lead about the
1.5*IQR thresholds moving with the method, then the identical verbatim bullets.
