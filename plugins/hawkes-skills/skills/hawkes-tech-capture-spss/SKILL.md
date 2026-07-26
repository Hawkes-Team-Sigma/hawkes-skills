---
name: hawkes-tech-capture-spss
description: >
  Produce NEW SPSS screenshots (filled Compute Variable dialog + Data Editor result) for
  Hawkes stats lessons. Takes a chapter's question list (PDF, Word, Excel, or an existing
  spec_ch<NN>.csv), writes the shared spec that spss_spec.py reads, and emits the
  double-click .bat. Use for "make the SPSS screenshots for chapter 6", "which SPSS
  expression for a right-tail normal", "SPSS shots for DBS", "the SPSS output shows the
  wrong value", "the Data Editor is showing a stale frame". Tool #5 of the nine-tool
  capture family; the widget it feeds is built by hawkes-other-technologies-widget.
---

# SPSS screenshot production

**Question list in → shared spec + runner out.** The driver already exists
(`spss_shots_capture.py`, pywinauto against real desktop SPSS). This skill produces its input.

SPSS ships **two** images per example: the filled **Transform › Compute Variable** dialog
(the input) and the **Data Editor** showing the answer (the result).

## SPSS is wired differently from the other tools

For Excel, R, Minitab and Rguroo the CSV *is* the instruction set. For SPSS it is not.

`spss_shots_capture.py` takes a CSV path but **only reads the chapter number out of the
filename** — `chapter_of()` regexes `ch0?(\d+)` and never opens the file. That is why the
existing chapter files each have a different shape: nothing consumes them.

The real instructions come from **`spss_spec.py`**, which now reads the shared
`spec_ch<NN>.csv` — the same file that drives the other four tools — falling back to parsing
the `EX` table out of `build_ch<NN>_otech.py` when no spec exists. Both paths were checked
against each other across ch5/6/7: **all 46 examples produce identical expressions, data
values and expected results.**

```
  question list   OR   an existing spec_ch<NN>.csv
        |   write / reuse spec_ch<NN>.csv        <- the shared, tool-neutral spec
        |   python make_spss_csv.py spec_ch06.csv --bat 06 --build build_ch6_otech.py
        v
  spss_capture_ch06.csv (a human record) + Capture SPSS Ch06 (double-click me).bat
        |   run on Windows with desktop SPSS
        v
  spss_shots/<slug>_dialog.png + <slug>_output.png  ->  inlined into the widget
```

Run `python make_spss_csv.py spec_ch06.csv --show` to print every resolved expression and
expected value without writing anything. **Read that before spending a capture run.**

## The expression is decided by the region

| Lesson asks | SPSS expression | Target |
|---|---|---|
| left tail | `CDF.NORMAL(z,m,s)` | `p` |
| **right tail** | `1 - CDF.NORMAL(z,m,s)` | `p` |
| between / two tails | `CDF.NORMAL(z,m,s)` with **two data rows** | `p` |
| inverse normal | `IDF.NORMAL(a,m,s)` | `x` |
| discrete, exactly | `PDF.BINOM/POISSON/HYPER(...)` | `p` |
| discrete, cumulative | `CDF.…(...)` | `p` |
| discrete, upper tail | `1 - CDF.…(...)` | `p` |

**A right tail must be the complement.** On 2026-07-15 a hand-made CSV carrying only
`mode=cdf` with no region shipped every right tail as the bare CDF — Example 6.2.10b went out
as `0.0853` instead of `0.9147`. Deriving the expression from the region is what prevents it.

**Between and two-tail examples get two data rows.** SPSS shows both raw CDFs and the widget
text does the combining. Discrete lower bounds shift as everywhere else: `P(X >= 4)` becomes
`1 - CDF.BINOM(3,…)`.

**Hypergeometric argument order is SPSS's own:**
`PDF.HYPER(quantity, total N, sample n, successes k)` — not the same order as R's `dhyper`.

## Chapter 3 is a separate path

Chapter 3 answers come from **Analyze** procedures and land in pivot tables, not from Compute
Variable. It has its own `spss_spec_ch03.py` and `spss_ch03_capture.py`, and the shared spec
does not apply. Don't try to route ch3 through this flow.

## After the run — the traps that actually bite

SPSS is the most fragile of the drivers. These rules each came from a shipped-wrong image:

1. **The frozen-frame trap.** The Data Editor does not repaint when only the computed column
   changed and the window isn't focused, so `PrintWindow` returns a stale bitmap — a whole
   chapter once froze on the first example's value. The driver forces `WM_PAINT`, hashes each
   crop against the previous example's, and **fails rather than saving** a duplicate.
2. **A correct CSV value does not mean a correct picture.** The value check is necessary and
   not sufficient — every frozen-frame bug passed it. Always finish with
   `python make_contact_sheet.py <nn> output` **and** `… dialog`, and look at every tile.
3. **Flaky paste.** The clipboard occasionally drops the leading `1 - ` of a right-tail
   expression, so SPSS computes the base CDF. The value-verify catches it and re-runs.
4. **Fresh per example.** Each runs `NEW FILE` and is shot from the newest Data Editor. Do not
   reintroduce dataset reuse — that is what made ch5 stale.
5. **No UIA.** Screenshot by window handle; every click is `click_rel`. SPSS's UIA throws
   `COMError -2147220991`, and the dialog fields are Java-painted, so they are filled by
   clicking measured DPI-correct coordinates.

A missing image is fine — the panel falls back to instructions-only. A wrong image is not.

## Environment

Windows with a licensed desktop IBM SPSS Statistics. `pip install pywinauto pillow`. First run
on a new PC: `Probe SPSS Ch3 Dialogs` to measure control positions into `spss_ch03_coords.json`.

This skill cannot run the capture — say so plainly.

## Family

Tool #5 of nine. Shares `spec_ch<NN>.csv` with the Excel, R, Minitab and Rguroo skills. Shared
contract: `Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`. The `spss_shots/` captures
also feed the Function Finder images at `stat-tools/img/spss/<func>_dlg.png` and `_out.png`.
