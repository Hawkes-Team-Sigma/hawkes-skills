---
name: hawkes-tech-capture-desmos
description: >
  Produce NEW Desmos live-session recordings for Hawkes stats lessons - the MP4 of the real
  calculator being typed into that ships in the Desmos panel. Takes a chapter's question list
  (PDF, Word, Excel, or an existing spec_ch<NN>.csv) and emits the actions CSV that
  desmos_live_shots.py records, with the expression, shading and viewport worked out. Use for
  "make the Desmos recordings for chapter 6", "which Desmos syntax for a right-tail normal",
  "build desmos_live_ch07.csv", "the shaded region is missing", "the typing got trapped in a
  subscript". Tool #6 of the nine-tool capture family; the widget it feeds is built by
  hawkes-other-technologies-widget.
---

# Desmos recording production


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

**Question list in → actions CSV out.** The recorder already exists (`desmos_live_shots.py`,
Playwright driving the real Desmos UI with a synthetic cursor). This skill produces its input.

Desmos is the one tool whose output is a **video, not a screenshot** — since 2026-07-23 the
panel carries an autoplaying `data:video/mp4` of the calculator being used.

## Video or screenshot? Ask what is hidden

**A video exists to show a MENU CLICK.** Desmos hides things — the Inference menu, the
Cumulative Probability dropdown, the region selector — and a still frame cannot show a
reader where those live or that they were used at all. That is what the recording is for.

**If the example is only typing, take a screenshot.** Nothing is concealed in
`tdist(19).inversecdf(0.99)*15.86/sqrt(20)`; the expression is the whole method and it is
visible in one frame. A recording of it costs minutes a run and shows the reader nothing
extra.

```
python desmos_live_shots.py desmos_live_ch08.csv --headed --stills
```

`--stills` types the expression and takes one screenshot: no frame capture, no GIF, no
conversion step. Chapter 8 is entirely typed expressions and uses it. Chapters 6 and 7
stay video, and so should anything that reaches for a menu.

Decide this per chapter, before recording — re-recording is the expensive mistake.

## Scope: normal curves

`make_desmos_csv.py` covers `normal` and `norminv` — the shaded bell curves of ch6/ch7,
and (from ch8) `invt` plus the arithmetic families.

**Discrete distributions and the ch3/ch5.1 data examples are still hand-authored.** Those are
typed as list expressions (`X=[5,6,8,10]`, `total(X*P)`, `binomialdist(...)`) rather than a
shaded curve, and the generator refuses them rather than guessing. Use `--skip-unsupported` to
leave them out of a mixed chapter.

## The pipeline

```
  question list   OR   an existing spec_ch<NN>.csv
        |   python make_desmos_csv.py spec_ch06.csv
        v
  desmos_live_ch06.csv          the actions the recorder types
        |   python desmos_live_shots.py desmos_live_ch06.csv --headed
        v
  desmos_live_shots/<slug>.gif  full-res masters
        |   python convert_live_videos.py      gif -> mp4 + .b64.txt (~50x smaller)
        |   python embed_live_videos.py        swap the widget's Desmos media
        v
  the widget's Desmos panel plays the recording
```

Run `--show` first to read the actions before spending a recording run.

## What the generator works out

**The expression, from the region:**

| Region | Typed |
|---|---|
| left | `normaldist(m,s).cdf(-infinity,x)` |
| right | `normaldist(m,s).cdf(x,infinity)` |
| between | `normaldist(m,s).cdf(lo,hi)` |
| outside | `1-normaldist(m,s).cdf(lo,hi)` — complement, **and two shaded strips** |
| inverse | `normaldist(m,s).inversecdf(area)` |

**The shading.** One-sided regions get a one-sided restriction — `{x<a}` or `{x>a}` — never a
viewport-edge lower bound. An inverted range like `{-4<x<-4.01}` shades **nothing**, which is
how a sliver once went missing entirely.

**The viewport.** `x = mu ± 4σ`, widened to `bound ∓ 0.6σ` when a boundary sits at or past the
edge, so the sliver stays on screen. `y = [-0.15·peak, 1.28·peak]` where `peak = 1/(σ√(2π))`.
All numbers to six significant figures, which is what the recorder expects.

**The inverse value.** An inverse example shades up to the computed z or x, so the restriction
carries the answer rather than the area.

Verified against the 29 recorded ch6/ch7 examples in `finder_desmos_live_curves2.csv`: every
actions string, viewport bound and graph setting reproduces, with two viewport values differing
only in the sixth significant figure.

## Hard-won typing rules — these apply to the GENERATOR too

**These rules were written for hand-authored rows and the generator then broke every one
of them.** Chapter 8 was the first chapter whose generated expressions contained `/` and
`^`, and it cost three re-runs: `^{2}` rendered as a literal restriction, then `^2`
trapped the rest of the formula in the exponent, then `)` failed to leave a fraction and
squared the denominator instead of the bracket. That last one produced **no warning
triangle at all** — just a plausible wrong number.

So `make_desmos_csv.py` marks every escape point with `@` and `type_actions()` turns each
into a `key:ArrowRight`:

```
ceil(0.54(1-0.54)(normaldist(0,1).inversecdf(0.995)/0.02@)^2@)
                                                       ^      ^
                                          leave the denominator, then the exponent
```

If you add a function whose expression contains `/` or `^`, put the `@` in. The
verifier strips them, so it cannot tell you that one is missing — only the picture can.

1. After a typed `_N` subscript or `^N` exponent **not** followed by `=`, emit `{right}` or
   MathQuill traps the rest of the formula inside it. `^{2}` is not a workaround: `{`
   opens a **restriction** (the `{x<3}` used for shading) and renders literally.
2. A typed `/` builds a fraction whose denominator **grabs everything after it** — emit
   `{right}` to exit before continuing, or restructure into helper lines. **Typing `)`
   does not leave a fraction**; it wraps the denominator, so `(a/b)^2` becomes `a/((b)^2)`.
   Bracket a numerator that is more than one term, or the fraction takes only the last.
3. `r` and `t` are reserved (polar, parametric). Use `k`, `t_1`. Typing `sigma` does **not**
   become a greek sigma — it becomes an undefined multi-letter variable. Use `s_1`, `s_2` and
   say so in the step text.
4. Shade one-sided regions with one-sided restrictions (see above).
5. Tables: type row-wise (`x Tab y Enter Shift+Tab`). Extra literal columns and post-table
   model lines go in via `Calc.setExpression` — raw `setState` kills the plot. Force focus
   after clicking a blank line; a synthetic click alone doesn't give Desmos keyboard focus.
6. `ttest(m)` renders the Inference sections — open only the section the op teaches, and
   re-pin `setMathBounds` **after** any section click, since clicks can re-zoom.
7. Long ops need taller frames (per-row `vh`) so every step stays readable in the final hold.

## The `graph` column is the graph-paper switch

`graph=0` sets `graphpaper:false` in the harness — the grid disappears and you are left
with the expression panel. It is **still Desmos's GraphingCalculator**, so every
distribution keeps working; only the grid goes.

Use `0` for a row that computes a number and draws nothing, `1` for a row with a curve.
Widening the expression panel with `pw` is *not* the same thing: the empty grid carries on
being drawn behind it.

## After the run

- **Verify every recording against the hand-computed value** in the note column. The rig prints
  a `state:` line of what actually landed in the calculator.
- Recordings play at 120 ms/frame with a 2.5 s hold on the final answer.
- MP4 (h264 crf 26, yuv420p, faststart) is ~50× smaller than the equivalent GIF. That matters:
  the Azure Static Web App has a **500 MB total** limit.
- **Never commit the capture folders.** `desmos_live_shots/`, `desmos_graph_shots/` and
  `_widget_baks/` are gitignored — the raw masters are ~600 MB and once pushed the deploy was
  rejected. Never re-run a failed Azure deploy; push a fresh commit instead.
- The Desmos video is click-to-enlarge via an **in-frame overlay only**, never a new tab — a
  multi-MB `data:video/mp4` inside `window.open` is unreliable and pop-ups get blocked in the
  CMS iframe.

## Environment

`pip install playwright pillow`, `python -m playwright install chromium`, plus `imageio-ffmpeg`
for the conversion step. No login — desmos.com is public. Run `--headed` and watch the first
recording before walking away.

This skill cannot run the recording — say so plainly.

## Family

Tool #6 of nine. Shares `spec_ch<NN>.csv` with the Excel, R, Minitab, Rguroo and SPSS skills.
Shared contract: `Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`. Desmos panel step
text should be pulled from the verified Function Finder content (`syn.ds`, `STEPS.ds`, `DS_LINK`)
rather than written from scratch.
