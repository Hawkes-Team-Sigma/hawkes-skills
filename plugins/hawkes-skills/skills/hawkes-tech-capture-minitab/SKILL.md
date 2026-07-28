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

## Family

Tool #3 of nine. Shares `spec_ch<NN>.csv` with the Excel, R and Rguroo skills. Shared contract:
`Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`.
