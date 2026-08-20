---
name: hawkes-tech-capture-minitab
description: >
  Produce NEW Minitab screenshots (filled dialog + output pane) for Hawkes stats lessons.
  Takes a chapter's question list (PDF, Word, Excel, or an existing spec_ch<NN>.csv) and
  emits a ready-to-run minitab_capture_ch<NN>.csv plus the double-click .bat. Use for "make
  the Minitab screenshots for chapter 6", "which Minitab dialog for a right-tail normal",
  "build minitab_capture_ch07.csv", "Minitab shots for DBS", "the Minitab dialog shows the
  wrong value". Tool #3 of the nine-tool capture family; the widget it feeds is built by
  hawkes-other-technologies-widget.
---

# Minitab screenshot production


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
  for C1*, which is easy to confuse), then Format > Exponential.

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
