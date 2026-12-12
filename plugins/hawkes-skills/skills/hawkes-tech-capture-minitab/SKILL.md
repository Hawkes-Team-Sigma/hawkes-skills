---
name: hawkes-tech-capture-minitab
description: "Produce NEW Minitab screenshots (filled dialog + output pane) for Hawkes stats lessons. Takes a chapter's question list (PDF, Word, Excel, or an existing spec_chNN.csv) and emits a ready-to-run minitab_capture_chNN.csv plus the double-click .bat. Use for \"make the Minitab screenshots for chapter 6\", \"which Minitab dialog for a right-tail normal\", \"build minitab_capture_ch07.csv\", \"Minitab shots for DBS\", \"the Minitab dialog shows the wrong value\". Tool #3 of the nine-tool capture family; the widget it feeds is built by hawkes-other-technologies-widget."
---

# Minitab screenshot production

> **NO CLAIM WITHOUT EVIDENCE (binding, Hala, 2026-11-04).** Every statement about what a
> tool does, cannot do, shows or rounds -- in a step, a "Be aware!" note, a Result line, an
> alt text, a plan or a reply -- must have one of two kinds of evidence BEFORE it is written:
> **(1) a source** (the vendor's own documentation, quoted and listed in `tool_docs.py`), or
> **(2) a test Hala has seen and approved** (a capture or probe of the live tool, shown to
> her). A screenshot of the default view is NOT evidence of a limit: "SPSS reports the p-value
> to three decimal places" shipped on 5 panels and 3 Finder cards from default-format captures,
> and was wrong (the Pivot Table window's Cell Format tab > Decimals shows more). Text already in a panel,
> a plan or an earlier session is not evidence either -- check it before copying it. When
> there is no evidence, do not write the claim: say it is unverified and ask. A source list
> under a note must actually support that note.
> Hawkes's own Stat Tool is ours: when a page lacks something a card needs (a raw-data input),
> add it to the tool and test it -- do not write a workaround note on Hala's behalf.

> **BATCH A TOOL FOR THE WHOLE CHAPTER (binding, Hala, 2026-11-04).** Run each tool ONCE
> per chapter: every card, both methods, both tails, in one spec and one run, then ONE
> combined preview. Never one card for one tool at a time ("running one function one tool at
> a time is stupid ... we used to run a whole tool batch for all the chapter"): on chapter 10
> it meant a fresh sign-in or SmartView setup per card. `_build/make_ch10_ff_bats.py` writes
> "Capture <Tool> Ch10 Finder (double-click me).bat" for all nine tools -- copy it for the
> next chapter. When Hala says to run to the end without asking, do not stop for approvals.



## HOW MINITAB WEB BEHAVES — read this before debugging anything

A day was lost to Minitab behaviours that look like bugs in the rig. They are
not. Everything below is established; none of it needs re-deriving.

1. **Dialogs live in an iframe** (`iframe[src*="mssdialogs"]`). Code that
   searches `page` sees the application BEHIND the dialog and reports it empty.
2. **A sub-dialog's OK also closes the dialog underneath it**, so on those
   routes the main dialog is GONE before you can photograph or accept it.
3. **The worksheet grid is virtualised.** Any check that counts rendered rows
   is counting the viewport, not the column.
4. **Graph Builder's variable boxes are drop targets** — drag only, and its
   Layout / Overlay / Cluster controls do not exist until variables are placed.
5. **The post-draw Options panel** is where the y-scale, the binning, the data
   labels and the titles live — its sections vary by graph type, and clicking
   one that is already open CLOSES it.
6. **`Increment` is the stem width**, in the data's own units.
7. **Fields in Text Annotations have no ids**; their labels carry a COLON.

The long version, with the wrong turns and the paths that do NOT work, is at
the end of this file: "2026-08-22: a full night on chapter 2". Read it before
writing new capture code — most of it is about CHECKS THAT LIE, which cost far
more than the things they were checking.

## STOP — the process is already established; do not re-derive it

Read BEFORE writing or debugging any capture code:

- `_build/CAPTURE_PLAYBOOK.md` — the patterns that transfer across all nine tools
- this tool's own script docstring — its hard-won rules
- the tool's map file where one exists (e.g. `rguroo_univariate_map.py`, `spss_spec.py`)

Most-skipped rules: **click for REAL** (SmartClient/`.click()` is a no-op on
`ImgButton`/`ToolStripButton` — use the `eventproxy` id or the accelerator);
**`insert_text` not `type`** into editor-like targets; **wait on conditions and
verify the VALUE**, never a fixed sleep or "the call returned".

Learn something new about the tool? **Write it back** into the playbook or the
map. The next chapter must read it, not rediscover it.

**Question list in → capture CSV + runner out.** The driver already exists
(`minitab_capture.py`, Playwright against Minitab web). This skill produces its input.

Minitab ships **two** images per example behind a Dialog/Output toggle in the widget.

## The pipeline

```
  question list   OR   an existing spec_ch<NN>.csv
        |   python make_minitab_csv.py spec_ch06.csv --bat 06 --build build_ch6_otech.py
        v
  minitab_capture_ch06.csv  +  Capture Minitab Ch06 (double-click me).bat
        |   run on Windows, sign in to Minitab web
        v
  minitab_shots/<slug>_dialog.png + <slug>_output.png  ->  inlined into the widget
```

## The spec is shared — check before you write one

`spec_ch<NN>.csv` is **tool-neutral**. If another tool already did this chapter, use that file.
Columns: `slug, function, region, profile, params, expected, label`. Region is written **as the
lesson writes it** (`lt le gt ge eq between outside`).

## The one thing to understand about Minitab

**Minitab's dialog has no upper-tail option.** It only ever returns `P(X <= value)`. So the
region does *not* change the dialog — it changes the arithmetic stated beside the picture:

| Lesson asks | Captured | Widget text says |
|---|---|---|
| left tail | `P(value)` | shown directly |
| right tail | `P(value)` | `1 - P(value)` |
| between | `P(lower)`, `P(upper)` | `P(upper) - P(lower)` |
| two tails | `P(lower)`, `P(upper)` | `P(lower) + (1 - P(upper))` |

The region still matters to the generator, because a **discrete** lower bound has to shift:
`P(X >= 4)` is captured as `P(X <= 3)`. Continuous bounds are never shifted.

## Output columns

`slug, function, distribution, params, value, value2`

| Field | Values |
|---|---|
| `function` | `Probability Density Function` (exactly equals) · `Cumulative Distribution Function` · `Inverse Cumulative Distribution Function` |
| `distribution` | `Normal` · `Binomial` · `Poisson` · `Hypergeometric` |
| `params` | dialog fields, `Name=value` joined by `;` |
| `value` | the number for "A single value" |
| `value2` | **only** for between / two-tail |

Dialog field names, which must match Minitab exactly:

- Normal — `Mean=…;Standard deviation=…` (standard normal is `Mean=0;Standard deviation=1`)
- Binomial — `Number of trials=…;Event probability=…`
- Poisson — `Mean=…`
- Hypergeometric — `Population size=…;Event count in population=…;Sample size=…`

**When `value2` is set, the driver switches method.** Minitab's "A single value" box rejects two
numbers, so it types both bounds into worksheet column **C1**, sets *Form of input* to
"A column of values" and *Values in* to `C1`, and Minitab prints one table with a row per bound.
That is Minitab's own documented approach.

## Generate

```
cd BEG/<TITLE>/learn-screen/Other_Technologies/_build
python make_minitab_csv.py spec_ch06.csv --bat 06 --build build_ch6_otech.py
```

**It refuses to write unless every row verifies** — the captured value, combined by the region's
own rule, must equal the probability the lesson asks for.

### ch4 counting: `make_minitab_ch04_csv.py`

Counting is a SEPARATE generator, because it is the Calculator rather than a
distribution dialog. Minitab has all three functions natively —
`COMBINATIONS(n, r)`, `PERMUTATIONS(n, r)`, `FACTORIAL(n)` — so a count is one
expression in `Calc > Calculator`.

**Minitab CAN do counting.** The ch4 builder used to claim otherwise; that was an
absence nobody had checked, and Minitab's own function list contradicts it. Do not
reintroduce a "not available for Minitab" panel here.

Two traps this generator exists to avoid, both of which cost a run:

- **write plain decimals, never scientific notation.** A value like
  `2.755731922e-06` is read as TWO numbers by the verifier's number scanner, so the
  row aborts before a screenshot is taken.
- **the output cell is tiny and the pane is not.** Crop to the used cells rather than
  shooting the grid — 1126x373 becomes 251x150. Widening a column will not do it:
  the menu item is **Format Column…** (the dialog that opens is titled *Column Format
  for C1*, which is easy to confuse). Since OT walk 4.5 (F5, 2026-12-12) a small
  probability uses Format **Decimal**, **Decimal Places** 10 (spec `format=decimal:10`,
  4.5.8 and 4.6.2b), the panel's own step; the driver reads the cell back and stops if
  it does not show the value at 10 places. Exponential is no longer used: no step named it.
- **the Calculator dialog is taller than its viewport** in a short window: the Help / OK /
  Cancel row was cut and a grey scrollbar band sat under it in 25 pictures (OT walk 4.5
  F13). `dialog_shot_fit()` grows the viewport until the dialog's content fits and refuses
  a frame that still has the band.

## Capture

Double-click the `.bat` on **Windows** with a Minitab web login. This skill cannot run it.

## After the run

- Output: `<slug>_dialog.png`, `<slug>_output.png`, and a combined `<slug>.png`.
- **Look at the contact sheets** — both `output` and `dialog`.
- Close a project via the tab X then **"Yes"** (discard) to stay under the 10-open-project cap.
- Values only register on real keystrokes — don't "optimise" the driver to set fields directly.

Verified web selectors, for whoever maintains the driver: dialog is inside
`iframe[src*="mssdialogs"]`; fields are `#formOfInput`, `#form-view`, `#mean`,
`#standardDeviation`, `#valuesMainFormOfInput`, `#valuesInMainFormOfInput`; the worksheet is
`table.mtb-data-pane-table` (row 3 onward is data, first `role=gridcell` per row is C1).

## Watch for stale precision

The hand-written `minitab_capture_ch6.csv` carried `Standard deviation=3.06186` for
`ex_6_5_4`, where Excel, R and the spec all use `3.061862`. It changes the answer by ~5e-10 —
invisible at display precision, but it is exactly the drift a shared spec removes. Generating
from the spec keeps every tool on the same numbers.

## Adding a function the generator doesn't know

Add its dialog field names, its `function`/`distribution` values per region, and its
direct-probability calculation for the verification. All three or none.

## Web dialogs keep their ticks between runs (OT walk 10.2, 2026-12-05)

Minitab web reopens a dialog as it was last left: a box ticked in one example is still ticked
in the next. A step that says "Tick **Perform hypothesis test**" therefore UNticks it on the
second example, and the Hypothesized mean box goes grey (live check L5,
`QB-source/Claude outputs/OT_walk_10.2_2026-12-05/walk/10.2.1/mt/live/L5_after_tick_unticked.png`).
Write every checkbox step as a state, never a toggle: "Make sure **Perform hypothesis test** is
ticked", "make sure **Each cell's contribution to chi-square** is ticked". Captures in one
session inherit the same state, so a spec row must set every box it needs, not assume the default.
The check is `Other_Technologies/_build/ot_old_forms.py` ("mt tick kept box"): it flags
"Tick <b>Perform hypothesis test</b>" and "tick <b>Each cell's contribution to chi-square</b>" in
the OT panels, Finder, instructions pages and QB templates. Add a box to that pattern when a new
step ticks one.

## Output decimal places: Table Options (author, 2026-11-15)

Minitab web prints its output tables at a precision it picks from the data (1 Variance: the
interval to about three significant figures of s; see `minitab_ch8_ci_dump.txt` and
`minitab_85_rebuild_dump.txt`). Any table can show more: click the arrow at the top-right of the
table in the output, choose **Table Options**, and under **Column Options** set **Decimal places**
to **Custom**, type the number and press Enter (the table keeps its old places until Enter; OT walk 11.6 F3, 2026-12-05). Evidence (Hala, live Minitab web, 2026-11-21): 1 Variance,
n 30, s 410, 95%: the Descriptive Statistics table shows (327, 551) by default and (326.5268,
551.1692) at Custom 4, with N, StDev and Variance also at 4 places (screenshots:
`QB-source/Claude outputs/BEG4_Ch8_gate_2026-11-21/tool_evidence/minitab_8_5_CQ5_v4_*_Hala_2026-11-21.png`).
Minitab's own pages: the Web App release of 14 August 2024 ("precision of numeric values in
table columns through the Table Options context menu",
https://www.minitab.com/en-us/support/minitab/minitab-software-updates/) and Reports
(changing an output table's decimal places). No Minitab page names Column Options or Custom;
those come from the capture. When a card that reads a Stat output table needs the step, where
it is today, and the wording: hawkes-qb-tech-answers. A retake of an output
picture after adding the step shows the table at Custom N. Use it on a card whenever the default display could round to a
different answer than the key at the stem's places (rule: hawkes-qb-tech-answers, "A tool's
displayed decimals must not double-round"). A Calculator result in the worksheet: right-click the column header, **Format Column...**, **Format** Decimal,
**Decimal Places** (Hala, live Minitab web, 2026-11-30; the dialog previews 1,123.1415). Do not write that Minitab "shows N decimals" as a
limit: it is a default, and the setting changes it.

## TWO destinations, two rigs — pick the right one FIRST

Minitab captures feed two different products, and the wrong rig produces a
plausible-looking artefact that is quietly wrong for its destination.

| | asks | shape | rig | spec |
|---|---|---|---|---|
| Other Technologies widget | "what did this example produce?" | one dialog + one output, per EXAMPLE | `minitab_capture.py` / `minitab_desc_capture.py` | `minitab_capture_ch<NN>.csv` |
| Function Finder card | "how do I do this in Minitab?" | a picture on EVERY step, per OPERATION | `minitab_ff_dist_steps.py` | `minitab_ff_ch<NN>.csv` |

A Finder card built from OT-shaped captures carries two pictures on a six-step
procedure, sitting beside desktop routes that run six to ten steps with a shot on
nearly every one. It looks finished and is not. See playbook **§12**.

### The Finder rig is CSV-driven — a new function is ROWS, not a script

One row per step. `shape` picks the stage sequence, `stage` is the mutation
performed before the shot, `shot` is what to photograph.

```
dist_single        menu form dist params value ok
dist_column        cols menu form_col dist_params ok
calculator_single  cols menu_calc calc ws
calculator_chain   cols menu_calc calc ws calc ws
descriptives       cols menu_stat vars stats ok
tables             cols menu_stat tab_fields ok
graph              cols menu_graph gbuild gdrawn gmenu gopts gdata glines
```

`graph` covers Dot Plot and Box Plot from one shape -- same Builder, same Options
side panel, only the candidates-strip entry differs (`graph=Individual Value Plot`
vs `graph=Boxplot`).

**Two ids conventions, not one.** `Display Descriptive Statistics` uses KEBAB
(`#standard-deviation`); the `Stat > Tables` Associated Variables sub-dialog uses
camelCase and plurals (`#standardDeviations`). Both are recorded in
`minitab_ch3_map.py` (`STATISTICS`, `TABLES_ASSOCIATED`) -- consult it, do not
guess from the other dialog.

**The pane layout survives closing a project.** After a graph card the app shows
the graph, so the next card's worksheet is not in the DOM. `st_cols` clicks
"Data and Output" first.

Adding a function to an existing shape is pure data. A genuinely new dialog is a
new shape: add its stage list to `SHAPES` and handlers to `STAGES`, then every
later function of that kind is data again.

**`action` is for the driver, `step_text` is for the reader.** The driver needs
"Enter Mean 3.4"; the card must read "Set **Mean** λ". A Finder card is looked up
by someone with no lesson in front of them, so the numbers live in the screenshot,
never in the words. Generating one column from the other ships "Set Distribution
to Poisson and Mean 2.5" to the Finder.

### Desktop and web are different products

`STEPS[tool][operation]` is either a plain array (one procedure) or
`{"desktop": [...], "web": [...]}`. Minitab is the only tool split this way —
SPSS and JMP are desktop-only, Rguroo/Desmos/Hawkes web-only, R is the same
console either way. Do not confuse this with `*_status` in
`function_capture_index.csv`, which is PROVENANCE (who shot it), not platform.

Only the WEB route is captured. Desktop stays as Hawkes wrote it, and each card
links out to their page rather than mirroring text that goes stale.

### Trust the picture over the notes

The Box Plot card's text was written from a 2026-08-08 panel inventory in
`minitab_ff_steps.py` and described controls that no longer exist -- it listed
Interquartile range box / Outlier symbols / Mean symbol as checkboxes, where the
live panel has a **Whiskers and outliers / Custom percentiles** radio pair and a
**Jitter outliers** box. It would have shipped above a screenshot disproving it.

Write `must_show` first, then LOOK at the capture and believe it over any note in
the repo. Playbook s12h.

### The output shot is COPIED, not photographed

Right-click the output pane and Minitab offers `['Send to Report', 'Copy',
'Help']`. `Copy` puts the whole output on the clipboard as `text/plain` **and**
`text/html` — so `copy_output_png()` renders Minitab's own HTML in an opaque
overlay on the same page and shoots that, exactly as `copy_graph_png()` reads
the graph bitmap. **Never go back to clipping the pane.** Six attempts to
photograph it produced six cut-off pictures: a fixed 904x400 clip, the bare
`<table>` (no heading), a pane clip (bottom gone), an ancestor walk (back to the
table), an expanded scroller (the worksheet painted over the rows), and a
widened `#copy-node` (heading still wrapped).

Two traps in the copied HTML:

- **Every element carries an inlined `width` in px**, frozen from a 242px-wide
  column — `#copy-node` 242.5, the `<h2>` 142.5. Widening the container alone
  leaves the heading wrapped. Clear `width`/`inline-size`/`max-width`/
  `max-inline-size` on all descendants, **skipping `<svg>`**, where width is the
  icon's size.
- **Render it in the app's own page.** A blank tab has none of Minitab's
  webfonts and re-renders the output in a fallback face.

When a capture is still wrong, the next run should bring back EVIDENCE rather
than another guess: save the clipboard HTML (`copy_node_<slug>.html`) and read
the constraint offline. Playbook s14.

### Wire, then CHECK

```
python minitab_ff_dist_steps.py minitab_ff_ch05.csv --headed
python make_minitab_contact_sheet.py minitab_ff_ch05.csv output   # LOOK
python wire_minitab_ff.py minitab_ff_ch05.csv --dry-run
python check_ot_ff_sync.py --ch 5
```

`check_ot_ff_sync.py` compares the OT panel's procedure with the Finder card's by
their BOLD RUNS — both sides bold the menu path and control names and never the
numbers, so it ignores the differences that are supposed to exist and catches only
real divergence. Its first run found 46 files calling the web app's output pane the
"Session window", two chapters not bolding the distribution name, and one whole
procedure documented in ten OT examples with no Finder card at all.

## Family

Tool #3 of nine. Shares `spec_ch<NN>.csv` with the Excel, R and Rguroo skills. Shared contract:
`Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`.

## Entering a worksheet: RIGHT-CLICK > PASTE CELLS, one block, headers included

Verified against the live web app 2026-08-22, after a chapter's worth of failed
runs. Every line here replaced something that looked obviously right and was not.

**One block, not one column at a time.** Build the whole table as a clipboard
string -- header row first, columns tab separated, rows newline separated -- and
paste it ONCE:

```
Type of Housing<TAB>Freshmen<TAB>Sophomores
Apartment<TAB>13<TAB>20
Dorm<TAB>24<TAB>15
```

Pasting a header on its own puts the name in the shaded cell and then the values
do not follow it: the column comes back EMPTY while the name looks right.

**Control+V TREATS EVERY ROW AS DATA -- that is the whole reason.** Paste a
headed block with Control+V and the heading lands as a VALUE in row 1; nothing
names the column, and Minitab then titles the output after whatever sits in the
name row. That is how a shipped capture came to read "Stem-and-leaf of 51500":
the first salary, pasted into the name row, used as the column's name.
**Right-click > `Paste cells` is what recognises the heading row.** It is also
what the panel steps must tell the student, for the same reason.
The context menu reads: Clear cells / Delete cells / Cut cells / Copy cells /
`Paste cells` / ... -- **lowercase c**, so an exact match on "Paste Cells" finds
nothing, the menu sits open, and the run reports success having pasted nothing.

**Shift+F10 is NOT a substitute for a right-click.** Holding Shift while opening
a context menu is a Windows convention for the EXTENDED menu, so the two can
produce different menus (devblogs.microsoft.com/oldnewthing, 20110809).
Playwright's documented equivalent of the mouse action is
`click(button="right")` / `page.mouse.click(x, y, button="right")`.

**You cannot address the shaded column-name row through the DOM.** Three
attempts, three "no first cell in row 1". The grid is VIRTUALISED -- its table is
sized for every row it could ever hold (`minitab_ch3_map`: asking for the element
once requested a 1126 x 3,300,060 bitmap and killed the browser). Reach it the
way a person does instead:

```python
_anchor(page, 0)                  # first DATA cell of C1 -- the proved path
page.keyboard.press("ArrowUp")    # into the shaded column-name row
spot = focused element's bounding box centre
page.mouse.click(spot.x, spot.y, button="right")
click "Paste cells"
```

**Minitab may PROMPT after the paste.** Its own docs: *"Click in the cell for the
column name where you want to paste the data ... If prompted, choose Paste as a
single column."* For a multi-column block that answer is WRONG -- do not take it.
A rig that pastes and reads the column immediately leaves the prompt unanswered
and nothing lands.

**Then READ THE COLUMNS BACK** before drawing anything. "C1 holds 0 value(s)
after the table paste" is the difference between a caught failure and a graph of
missing data.

### Why the column name matters, and what it does NOT fix

Minitab titles output and labels axes after the COLUMN, so an unnamed column
gives "Chart of C2", axes reading C1/C2, and a legend of C2/C3. A stray value in
that row is worse: one shipped capture read **"Stem-and-leaf of 51500 N = 30"**
-- the first salary, sitting in the name row, used as the name.

The name does NOT set the chart TITLE. That is a separate, post-draw edit in the
graph's own Options panel (right-click the graph > Graph Options > Text
Annotations). Its Title field has **no id** -- it is the text input immediately
following the `title.visible.undefined` checkbox. A pie chart has no axis-label
fields at all, which is not a failure. And Text Annotations is the FIRST section
and opens EXPANDED, so clicking its header COLLAPSES it -- which is why a title
lands on one run and not the next.

### A cosmetic step must never be able to break a capture

Chasing that title took the chapter from SEVEN good captures to ZERO, twice in
one night: once by typing into the name row (timed out on every row), once by
closing the Options panel via the first button named "Close" on the page -- which
is the GRAPH TAB's x, so the graph was gone before the screenshot, and the run
photographed an empty application. Wrap every post-draw nicety, verify the graph
still exists before shooting, and never address a control by a name that is not
unique on the page: "OK" and "Close" both appear on the dialog AND the window
behind it. The sub-dialog's OK has NO id, while `#ok-button` belongs to the
dialog underneath it -- so click every visible OK in turn and verify the
sub-dialog closed rather than trusting an id.

### Order of operations inside a sub-dialog: PICKS BEFORE FIELDS

A pick is usually what ENABLES the field beside it. `Stamp columns` is greyed out
until the `Stamp` radio is chosen, and Playwright waits on a disabled box until
the 30-second timeout -- which reads as a hang, not as "wrong order".

### Run the capture UNBUFFERED

`python -u`. A redirected python block-buffers stdout, so an interrupted run
leaves a 0-BYTE LOG and reads as "nothing ran" when plenty had. Two runs were
diagnosed as launch failures on that basis alone.

---

## 2026-08-22: a full night on chapter 2, and what it actually cost

Eleven examples, captured and eyeballed. Almost none of the time went on
Minitab. It went on CHECKS THAT LIED. Read this section before touching the
graph rig; nearly every hour lost was a repeat of something below.

### THE LESSON, if you read nothing else: a bad check costs more than the bug

Four separate verifications reported failure on work that had SUCCEEDED, and
each one sent the next session hunting the wrong thing:

| Check | What it did | What it cost |
|---|---|---|
| `read_column()` row count | reads the VISIBLE WINDOW of a virtualised grid | 2.3.4 "failed" 4 times with 29 of 30. All 30 were there, in order. |
| `_create_enabled() or before` | `before` = "Create was already on", so it returned True forever | every drag "succeeded" while placing nothing |
| counting buttons in the box | settled on the wrong container | called a drag failed that the author WATCHED succeed |
| comparing box text LENGTH | too fuzzy | same |

And a false failure is not just a wrong log line: **the code then RETRIES.**
Retrying a drag that worked re-added the same column until Minitab answered
"The column Freshmen already exists" — an error invented entirely by the
checker. Verify by the plainest fact available (does the box CONTAIN the
column's name), and prefer no check to one that cannot fail.

### Graph Builder: the variable boxes are DROP TARGETS

`Graph > Graph Builder...` (with the ellipsis; open it with `open_menu_path`,
never a loose `get_by_text`). Columns go in by DRAG — author's words, "I just
dragged C2 and C3 to the box". Typing, Tab, Enter, double-click and clicking
the label all fail SILENTLY. Playwright's `drag_to()` works; drag the ROW
(`ancestor-or-self::*[@draggable=true]`), not the `C2` text cell, and target it
by the column's NAME where you can — the chip shows the name, and the app acts
on the SELECTED row, so "drag C3" while C2 is highlighted re-adds C2.

Do NOT press Enter in these boxes: Enter fires the dialog's default button,
which is **Create**, so the first column typed submits the whole dialog and
draws `Chart of Mean( Freshmen )`.

### Graph Builder's controls appear only once variables are placed

The order is not optional:

1. drag the categorical column, then each summarized column
2. **Layout** -> `Overlay summarized variables`. Before any summarized column
   is placed this dropdown offers only `Separate graphs for each categorical
   variable | Overlay categorical variables` — neither is what you want, and
   `Overlay categorical variables` is A DIFFERENT CHART, not a near-enough
   fallback. Never list it as one.
3. **Overlay:** three ICON BUTTONS, not a dropdown — simple, clustered,
   stacked, left to right.
4. **Cluster variable / Stack variable** -> `Summarized variables`. ITS LABEL
   CHANGES WITH THE ICON (Cluster when clustered, Stack when stacked), so match
   on the OPTION text, never the label. Its default is the CATEGORICAL COLUMN,
   which transposes the chart — samples on the x-axis, categories as colours.

When scanning dropdowns, loop WANTED LABELS OUTER and selects inner. Selects
outer means the first dropdown offering any acceptable label wins, which is how
Layout got set to the wrong option while another select offered the right one.

### Dialogs live in an IFRAME

`_dlg(page)` = `page.frame_locator('iframe[src*="mssdialogs"]')`. Anything that
searches `page` cannot see dialog contents — that is why Graph Builder read as
"never opened" and its fields as "missing" while both were on screen. The dump
helper must read the frames too, or it prints the application BEHIND the dialog
and looks like proof of an empty screen.

### A sub-dialog's OK also closes the dialog underneath it

Closing a sub-dialog means clicking every visible OK until `#sub-dialog-title`
disappears — and one of those clicks lands on the MAIN dialog's `#ok-button`.
So on `pareto` (Options) and `line` (Time Scale), by the time the rig reaches
the dialog screenshot and the OK click, THE DIALOG IS GONE and the graph is
already drawn.

This masqueraded as two other bugs for a day: `Locator.screenshot: Timeout ...
attempting scroll in` (nothing to photograph, not slow to photograph), then
`Locator.click: Timeout` on OK. If a button dump comes back EMPTY, the dialog
closed — do not theorise about scrolling or iframe ambiguity.

Shoot the sub-dialog WHILE IT IS OPEN (`LAST_SUB_SHOT`). It is also the better
picture: `Order Bars By > Decreasing Y` and `Time Scale > Stamp` are what make
those examples, and the main dialog shows neither.

### Optional fields must be TYPED, not merely permitted

`optional=[...]` was added to `wanted` so a row offering the field would pass
validation — and then the fill loop walked `needs` alone. `Increment=10` passed
every check and was never entered. The comment directly above it already said
"a field the route never reads is a field that silently does nothing".

### Increment IS the stem width — the earlier note saying otherwise was wrong

In the data's own units. 10 on ACT scores gives the book's three rows; 1000 on
raw salaries gives stems 40–51 with 41 empty and `Leaf Unit = 100`; 0.1 on
earthquake magnitudes stops the stems splitting and puts nine leaves on stem 49.
An earlier session tested it, saw nothing, wrote "INCREMENT DOES NOTHING on the
web app ... Do not tell a reader to use it" into the spec, and DELETED the panel
step. Both were wrong, and the note outlived the mistake by days.

### The post-draw Options panel

Opens by RIGHT-CLICK on the graph > Graph Options. Its sections are PER GRAPH
TYPE — a histogram has Text Annotations, Size/Orientation, Scales, Fits, Lines,
Labels; no Data Representations. **Do not click a section that is already
open**: Scales opens expanded on a histogram, and a blind click COLLAPSES it,
after which the control you want "does not exist".

Useful things in it:

* **Scales > Y-scale**: Frequency / Percent / **Density**. This is how a
  relative-frequency histogram is made. NOTE: the Graph Builder dialog has its
  own Y-scale with only TWO choices (no Density) — they are not the same
  control, so a step naming one cannot be reworded into the other.
* **Scales > Interval type** (Midpoint / Cutpoint) and **Interval definition**
  (Automatic / Number of Intervals / Custom midpoint-cutpoint positions).
  Automatic gave the book's six classes on the ch2 data; do not write a step
  telling a reader to change a setting that is already right.
* **Labels > Y-value data labels**: prints each bar's height on the bar.
* **Text Annotations**: the fields have NO ids and NO aria-labels. Find them by
  the label text, WHICH CARRIES A COLON — `Title:`, `Subtitle:`, `Footnote:`,
  `Y-axis label:`. There is NO `X-axis label:` leaf on a bar chart; that one is
  reachable only via its checkbox anchor, so keep both routes. And read the
  field back SLOWLY — an instant re-read returns the old value and reports a
  false failure on a title that was set correctly.

Do all of it in ONE panel visit. Reopening the panel is what makes the title
pass unreliable.

### Printed output (stem-and-leaf) is not a graph

Three framings were tried:

* `minitab_capture.output_shot` — a FIXED CLIP. Photographs a 904x760 slab of
  the app: Navigator, menu bar, tab strip, half the frame blank.
* `minitab_desc_capture.output_shot` — the results TABLE element. Tight, but a
  stem-and-leaf's heading and its `Leaf Unit` footer are SIBLINGS of the table,
  so both are cropped away and the plot loses its key.
* `stem_output_shot` — find the table, walk UP to the ancestor that carries
  BOTH the heading and the leaf unit, clip that. **Use this one.**

Note there are TWO `output_shot`s in the folder and the graph rig imports the
one that guesses.

### Paths tried that did NOT work — do not spend the night on them again

* typing / Tab / Enter / double-click / clicking the label to place a Graph
  Builder variable — all silent no-ops
* `element.click()` from `page.evaluate()` on a radio — not a user gesture; the
  app ignores it. Playwright's own click on a VISIBLE element works.
* synthetic HTML5 drag events with a shared `DataTransfer` — fires, changes
  nothing. Mouse-based `drag_to()` is what works.
* scrolling the worksheet to make a "missing" row appear — it changed WHICH
  rows were rendered, and the count got worse (29 -> 27)
* `Shift+F10` for a context menu — that is the Windows EXTENDED menu; use a
  real right-click
* setting the Y-scale from the Histogram DIALOG — the web app has no such
  control there. Desktop has both; the web app does not.
* `Data Options > Frequency` for a grouped table — NOT on the web app anywhere,
  not in the Histogram dialog and not in Graph Builder. Enter raw values.

### Console encoding will eat your evidence

A dump died on `'charmap' codec can't encode character '●'` — a bullet in
one of Minitab's own labels — and printed nothing, so a run that had the answer
in hand reported a bare failure. Sanitise anything read off the page before
printing it (`_ascii()`).

### Verify the file you are about to blame

`ast.parse` does NOT catch `keyword argument repeated`; `py_compile` does. And
after any block rewrite, grep that the CALLS still exist — `_put` was defined
and never invoked for two whole runs, and every conclusion drawn from those
runs was drawn from an empty dialog.

## Random samples: two methods (BEG4 1.3.3, 2026-10-29)

`scripts/minitab_random_ch01.py` (run copy: `_build/`) captures four pictures (dialog and
worksheet per method). Field ids were PROBED, not guessed: `scripts/probe_minitab_random.py`
writes `minitab_random_map.txt`.

- **Method 1, with replacement:** **Calc > Random Data...** (ONE dialog in the web app, with
  a Distribution list of 26; pick **Integer**): `#number-rows-to-generate`,
  `#store-in-columns`, `#form-view`, `#minimum-value`, `#maximum-value`. It repeats (the
  author's 1-to-5 test gave 4, 5, 1, 5, 4), so the book's keep-going rule applies: one more
  number into the next empty column.
- **Method 2, without replacement:** **Calc > Make Patterned Data > Simple Set of Numbers**
  (`#store-in`, `#from-first`, `#to-last`, `#in-steps`, `#list-each`, `#list-sequence`)
  makes C1 = 1..325, then **Calc > Sample From Columns** (`#number-of-rows-to-sample`,
  `#from-columns`, `#store-samples-in`, `#sample-with-replacement` UNCHECKED). Minitab: "If
  you don't select this option, each row can be in the sample only one time."
- **WEB IS NOT DESKTOP again:** in the web app **Sample From Columns sits on the Calc menu
  itself**; the desktop help files it under Random Data. Write the web path.
- Worksheet pictures use `minitab_desc_capture.worksheet_shot` (used-cells crop).

## Hypothesis tests: the test plus Inverse CDF (BEG4 ch10, 2026-11-03)

`minitab_ch10_capture.py` (run `--probe` first on a new release; `--test` runs
three examples). P-value Method = the test's own dialog (`<slug>_dialog`,
`_options`, `_output`); Rejection Region Method = Calc > Probability Distributions >
Inverse Cumulative Distribution Function (`<slug>_rr_icdf`, `_rr_output`), with
area 1 - alpha for a right tail and 1 - alpha/2 for a two-tailed z or t. Runner:
`Capture Minitab Ch10 (double-click me).bat`.

- 1 Proportion's Method list is **`#method-part`** (`#method` no longer exists);
  choose Normal approximation, which prints the book's Z-Value and P-Value.
- Inverse CDF names: `Normal` (match EXACTLY -- "normal" also hits Lognormal), `t`,
  `Chi-Square`; df box `#degrees-of-freedom`.
- Goodness-of-Fit (One Variable): match the menu by `Goodness`. `#observedCounts`;
  `#equal-proportions`, or `#specific-proportions` + `#proportions-type` +
  `#specificProportionsInputColumn`. Its output adds two charts; cut above them.
- Test for Association: `#data-setup` = Summarized data in a two-way table; the
  table box is a **TEXTAREA** -- an input/select/button dump never lists it.
- 1 Variance's Alternative wording follows the test type (Variance ... / Standard
  deviation ...).
- The widget's picture toggle does not nest, so the panel has ONE tab row:
  Rejection Region: Dialog / Output, P-value: Dialog / Options / Output.

## Cumulative Distribution Function route (2026-11-04)

`minitab_ch10_capture.r_cdf` is `r_crit` on the CDF dialog (title "Cumulative Probability",
same ids). The output heads its column P( X <= x ): cite that heading for "subtract from 1",
never an absence claim. Map: `minitab_ch9_map.CDF_CHI` / `ICDF_CHI`.

## Finish-up probe: Recode, Correlation, Fit Regression Model (2026-12-06)

`_build/probe_minitab_finishup.py` walked seven Finder cards live (evidence `minitab_finishup_probe`).
What it learned, for the next rig:

- **Third-level menus:** Stat > Regression > Regression > Fit Regression Model. The second
  "Regression" is NOT role=menuitem; find it by exact text too and hover the match furthest RIGHT
  of the first (`open_path` in the probe). A role-only search finds one item and stops.
- **Data > Recode > To Text:** `Recode values in the following columns` is a textarea; Method list
  "Recode ranges of values"; the ranges table is a grid of unlabelled inputs, three per row (Lower
  endpoint, Upper endpoint, Recoded value), many rows already drawn, so fill them in reading order;
  `Endpoints to include` = Lower endpoint only; the new column goes to the end of the worksheet and
  is named "Recoded C1". Tally lists its text labels in class order.
- **Correlation:** Variables box `#variables`; Options sub-dialog has Method (Pearson correlation by
  default) and Confidence level.
- **Fit Regression Model:** Responses and Continuous predictors boxes by label; Results sub-dialog
  `#display-of-results` list (Basic tables / Simple tables / Expanded tables); the default Coefficients table has no
  95% CI column.
