---
name: hawkes-tech-capture-desmos
description: "Produce NEW Desmos live-session recordings for Hawkes stats lessons - the MP4 of the real calculator being typed into that ships in the Desmos panel. Takes a chapter's question list (PDF, Word, Excel, or an existing spec_chNN.csv) and emits the actions CSV that desmos_live_shots.py records, with the expression, shading and viewport worked out. Use for \"make the Desmos recordings for chapter 6\", \"which Desmos syntax for a right-tail normal\", \"build desmos_live_ch07.csv\", \"the shaded region is missing\", \"the typing got trapped in a subscript\". Tool #6 of the nine-tool capture family; the widget it feeds is built by hawkes-other-technologies-widget."
---

# Desmos recording production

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



## STOP — the process is already established; do not re-derive it

Read BEFORE writing or debugging any capture code:

- `_build/CAPTURE_PLAYBOOK.md` — the patterns that transfer across all nine tools
- this tool's own script docstring — its hard-won rules
- the tool's map file where one exists (e.g. `rguroo_univariate_map.py`, `spss_spec.py`)

Most-skipped rules: **click for REAL** (SmartClient/`.click()` is a no-op on
`ImgButton`/`ToolStripButton` — use the `eventproxy` id or the accelerator);
**`insert_text` not `type`** into editor-like targets; **wait on conditions and
verify the VALUE**, never a fixed sleep or "the call returned".

**Recording from a SAVED graph? Read that section FIRST.** A synthetic click
cannot put the cursor in an existing Desmos expression, and `ensure_focus()`
focuses the FIRST item — a folder title in a template — so the typing lands
there silently. One `dispatch({type:'set-focus-location', ...})` is the whole
answer, and finding it the hard way costs a night.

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

## Scope: normal curves, and ch4 counting

`make_desmos_csv.py` covers `normal` and `norminv` — the shaded bell curves of ch6/ch7,
and (from ch8) `invt` plus the arithmetic families.

**It also does ch4 counting** (`_factorial_expr()` and `_counting_expr()`): factorials,
permutations, combinations and the sums/quotients of them that 4.6 asks for. These are
typed straight into Desmos — `7!`, `nCr(7,3)`, `nPr(18,3)` — with no curve and nothing
shaded, so the `graph` column is off and the panel is narrow.

Two things the generator checks that are easy to get wrong by hand:

- **the verifier understands a PARENTHESISED factorial.** `(n-r)!` has to become
  `math.factorial(n-r)` BEFORE the plain-digit rule fires, or `(18-3)!` silently
  evaluates as `18 - factorial(3)`.
- **panel width comes from `PW`, not `VIEW_W`.** Passing the viewport width (1180)
  where the panel width (560) belongs makes every counting shot twice as wide as it
  should be. `--pw` / `--vh` override per row.

**ch2 is covered** by the saved-template flow below (stem-and-leaf, pie,
clustered and stacked bars, and the relative-frequency histogram) — not by
`make_desmos_csv.py`, which knows only curves and counting.

**Discrete distributions and the ch3/ch5.1 data examples are still hand-authored.** Those are
typed as list expressions (`X=[5,6,8,10]`, `total(X*P)`, `binomialdist(...)`) rather than a
shaded curve, and the generator refuses them rather than guessing. Use `--skip-unsupported` to
leave them out of a mixed chapter.

## Recording from a SAVED GRAPH (ch2 templates, added 2026-08-25)

Some ops have no Desmos function at all — stem-and-leaf, pie, clustered bars,
stacked bars. Each can still be BUILT, and ch2 ships four saved templates that a
recording opens instead of starting from a blank calculator:

    stem-and-leaf  mdemasecpk      pie      o04sijoaoi
    clustered bar  9c6d8iz1bt      stacked  c6hamzqv5u

`make_desmos_templates.py` builds them (emits a console snippet — nobody types
thirty expressions by hand) and `dump_desmos_graph.py` prints any saved graph's
expression list, which is how you find the paste target before writing a row.

**Bars are REGIONS, not `polygon()`.** `polygon` renders in a normal browser and
draws NOTHING in the headless Chromium the recorder uses, so a polygon-based
template can never produce a video however good it looks when checked by hand.
Use `C-w<=x<=C\left\{0<=y<=F_1\right\}`.

**Templates ship PLACEHOLDER data.** The ch2 ones first shipped preloaded with
their own examples' numbers, which handed a student the finished answer before
they touched anything. Use a different NUMBER of categories from the example so
the opening picture cannot be mistaken for the answer — and the recording's
typing then visibly changes the chart, which is what makes it worth watching.

### Typing into an EXISTING expression — the focus trap

Every recording before ch2 started from a BLANK calculator, where the blank line
IS the first expression. So `ensure_focus()`, which ends with

    Calc.focusFirstExpression()

happened to be right, and nobody hit the limit. Open a SAVED graph whose first
item is a FOLDER and that same call focuses the folder **title**: the values land
as `D_R=[18,23,...data` with no error anywhere, in the UI or the log.

**A synthetic click cannot fix it** — rule 5 below already says a click alone
does not give Desmos keyboard focus. The clicked row goes `dcg-hovered` with no
focus class; `Control+a` then selects the expression LIST (a paste makes a new
row) and `Shift+Home` selects nothing. Do not spend a night on this: the
controller can focus ANY expression.

    Calc.controller.dispatch({type:'set-focus-location',
                              location:{type:'expression', id: <id>}})

Verified 2026-08-25: `set-focus-location`, `set-selected-id` and `focus-item` all
work; `_focusExpression` does not exist.

So to retype a row IN PLACE: record its index and folderId, remove it, insert an
empty expression AT THAT SLOT with a **unique id**, dispatch focus at it, type.

- **The row must stay where the panel's steps say it is.** Typing it on a new
  line, or at the top, teaches a different procedure from the steps printed
  beside the video. That is a content defect, not a cosmetic one.
- **Unique id per insert.** Reusing one broke the two-series bar rows: after the
  first cycle that id belonged to the row just typed, so the next insert made a
  duplicate and focus kept landing on the first — `F_1` and `F_2` typed into the
  same line.
- **No trailing `enter`.** Desmos commits as you type; `enter` only opens a blank
  row that then sits in the final frame.

Actions in `desmos_live_shots.py`: `loadgraph`, `openfolders`, `delexpr`,
`blankat`, `tidy`, `setexpr`, `setlabel`, `expect`.

**`expect:<text>` after every edit.** A paste into a folder title is SILENT — a
run recorded, converted, rebuilt and printed "Done" with the data untouched. It
checks LATEX only; an early version also searched `e.title`, which made exactly
the failure it exists to catch pass.

**The saved graph is UPSTREAM of the spec.** `loadgraph` lifts whatever state the
graph holds at record time, so editing a template changes every later recording.
Re-recording after a template edit is a review, not a formality.

### Chart display options live in `vizProps`

Count / Relative / Density on a histogram is state, not only UI:

    expression.vizProps = {histogramMode: "count"|"relative"|"density"}

NESTED. A freshly typed `histogram(L,2)` has no `vizProps` key at all, so a
plausible top-level `histogramMode` is silently dropped by `setState`. Setting it
also highlights the Relative button, so the recording shows the reader the same
control the panel names — there is no trade-off between reliable and visible.
Matching gotcha: the latex is `\operatorname{histogram}\left(L,2\right)`, so
`.includes('histogram(')` finds nothing. Match the bare word.

BEG4 2.3.2 sat parked for months as unreachable on the belief that Relative was
click-only. Before parking an option as unreachable, set it BY HAND once and dump
the expression object (`probe_histmode.py` generalises to any viz option).

## The Distribution builder (discrete, `make_desmos_dist_csv.py`)

**ONE Desmos method, not two (SME decision 2026-07-29).** A discrete example ships
the Distribution-builder recording; the typed command is a copyable line at the end
of the steps ("Prefer to type it? …" + a Copy button), never a parallel procedure.
So: no `Command | Distribution builder` tab pair, and `embed_dist_videos.py` is
retired — the widget builder inlines the video itself. In the Function Finder,
`wire_desmos_dist_finder.py` REPLACES `STEPS.ds[op]` and its last step points at the
Copy button the finder already renders from `syn.ds`. Examples with no builder
recording keep the typed panel verbatim (`desmos_typed()`).

| | typed command (a step) | the builder (the video) |
|---|---|---|
| what happens | types `binomialdist(15,0.1).cdf(2)` | `+` ▸ **inference** ▸ *Probability Distribution* ▸ *Binomial distribution* ▸ trials / success probability ▸ **Create Distribution** ▸ **Cumulative Probability** ▸ region ▸ bounds |
| generator | `make_desmos_csv.py` | `make_desmos_dist_csv.py` |
| media | a still is enough | **video, always** — seven hidden controls |

**Recordings are click-to-enlarge via an in-frame overlay with `controls`** — never
`window.open` for a `data:video/mp4`.

The builder is the video rule in its purest form: it is nothing but menu clicks. It also
kills the `1 - cdf` complement (the **Right** region answers "more than" directly) and
hands you the mean / median / SD / variance in the **Summary** panel.

**New recorder verbs** (`desmos_live_shots.py`): `distmenu`, `distpick:<name>`,
`distparam:a,b`, `distcreate`, `distregion:inner|outer|left|right`,
`distbounds:lo[,hi]`, `distsummary`.

**Run `probe_desmos_dist.py --headed` before the first method-2 recording on a machine
or after a Desmos API bump.** It drives all seven verbs and prints PASS/FAIL per control
in ~20 seconds. Every verb looks controls up by class first and visible TEXT second, and
prints what it matched — Desmos churns class names between builds.

**Inner is inclusive at both ends** (n=15, p=0.1, Inner 1–2 → 0.61 = P(1)+P(2)), so
P(X = k) is Inner k..k and **P(X > k) is Right at k+1**. The generator computes the
probability itself and refuses any row whose `expected` column disagrees by >5e-4.

**The builder runs BACKWARDS too.** The Cumulative Probability row carries a second
toggle beside REGION: `COMPUTE  Area | Bounds`. In `Bounds` mode you type the AREA and
Desmos returns the BOUND -- that is ch6.4's inverse with no `inversecdf`. Verbs:
`distcompute:Area|Bounds`, `distarea:<value>`. So chapter 6 is entirely builder-based
(14 region rows + 7 inverse rows from `spec_ch06.csv`).

**Displayed values are ROUNDED -- end every value row with `distreveal`.** The row shows
`0.012` where the lesson says `0.0124`, `0.63` for `0.630145`. The caret beside the value
pops up the full number. Summary rows round too; use `distexport:<rows>` there (the
insert icon adds `var(D_1)`/`stdev(D_1)` at full precision).

**LOOK AT THE SCREENSHOT before declaring a capability missing.** Two wrong "Desmos
cannot do this" calls were made from class-name scrapes while the probe's own screenshot
showed otherwise -- `Discrete distribution` below the fold of a scrolling drop-down, and
the `Area | Bounds` toggle. A DOM dump is evidence about selectors, not about the UI.

**Discrete distributions ARE available** -- `Discrete distribution` (Values / Weights
table -> `discretedist([...],[...])`, with Cumulative Probability AND Summary) sits
BELOW THE FOLD in a scrolling drop-down. The first survey missed it and wrongly
concluded ch5.1 could not use the builder. `probe_desmos_dist.py` now scrolls before
scraping; never scrape a scrollable popup without scrolling it. The `disttable:v=w;v=w`
verb fills that table row-wise (value Tab weight Enter Shift+Tab).

**Function Finder: one screen when one video covers the whole procedure** -- the
stepper shows one step per screen, so a video on step 5 of 6 is invisible until the
reader clicks four times. Collapse those ops to a single step (compact `<ol>` + the
video). Keep the multi-step stepper only where the visuals are per step.

**`pw=native` on any graph=1 row.** Desmos's graph pane is fixed at left=397 px no
matter what the panel CSS says, and its native panel is 396, so a forced width covers
`pw - 396` px of graph -- 620 hid the whole y-axis. `Calc.resize()` does not help.
`probe_desmos_layout.py` measures it. (The ch6/ch7 curve masters at pw=560 carry a
164 px overlap; left alone pending a deliberate re-record.)

**The + menu item is `inference`, and the builder is TWO clicks in** -- past the
wizard start screen. The wizard has no `<select>` and no `<input>`: the picker is
`.dcg-select-dropdown-container` and every field is MathQuill. The whole menu,
including the five test entries for ch8-ch10, is mapped once in
`docs/desmos_inference_map.json`.

**ch6 and ch7 reuse the existing `spec_ch<NN>.csv`** -- same file the typed generator
reads (`function`/`region`/`profile`/`params`), so nothing is re-keyed. ch6 = 14 region
rows + 7 inverse rows; ch7 = 8 sampling rows and needed NO code change. ch7's only
wrinkle is wording: its stdev cell takes the STANDARD ERROR, not the population sigma.

**Method-2 slugs get a `_dist` suffix** (`ex_5_2_2_dist`) or the recording overwrites
method 1's `.gif`. The generator does this for any `ex_*` slug automatically.

Function Finder: **it reuses the example recordings — never record a generic one.**
The steps are generic (n, p, x); the video is one concrete instance, so the four
binomial ops point at `ex_5_2_4_dist` (Inner), `ex_5_2_5_dist` (Left) and
`ex_5_2_6_dist` (Right, showing the k+1 shift). `wire_desmos_dist_finder.py` puts the
method-2 steps into
`STEPS.ds[<op>]` with the `.mp4` in the step's `img` — `buildStepper()` already renders
an `.mp4` `img` as an inline `<video>`, so no renderer change. Runbook:
`_build/docs/DESMOS_METHOD2_DISTRIBUTION_BUILDER.md`.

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

## Menu first: the tool's own procedure, never a typed formula (BINDING, Hala 2026-12-03)

A Desmos panel uses Desmos's own menus: + > inference > the test, the three-dot menu's
Export Diagram, and Cumulative Probability (Left/Right/Outer, Area/Bounds). Do not type a
formula (a pooled standard error as the scale, a t expression on a new line) while the menu
gives the value. Hala: "the tdist is inference menu not types its easier". The pooled
two-sample t (11.2.2) is t-test > Left > Export Diagram, then the exported tdist(T_1.dof)
edited to tdist(18) (driver: ArrowLeft + 6 Backspace + type 18); t_1 is the pooled t only
because n1 = n2. Where no menu exists, a typed key box must be typed live first (next rule).

**T4 (OT walk 11.2.2 DS-1):** never ship a key box with `^` or `/` followed by more text unless
it was typed live, key by key, as the panel shows it: MathQuill traps what follows. The safe
form uses `*` and nested parentheses: `sqrt(((10-1)*2.3*2.3+(10-1)*2.4*2.4)*(0.1+0.1)/(10+10-2))`.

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

## Scripts in this skill

| script | what it does |
|---|---|
| `make_desmos_csv.py` | question list -> actions CSV, for curves and ch4 counting |
| `make_desmos_dist_csv.py` | the same for the discrete Distribution builder (method 2) |
| `make_desmos_templates.py` | builds the saved CONSTRUCTION templates (pie, clustered bar, stacked bar) and emits a console snippet to paste and Save |
| `dump_desmos_graph.py` | prints any saved graph's expression list -- run it BEFORE writing a saved-graph row, so the paste target is known rather than guessed |
| `probe_desmos_dist.py` | dumps the builder's real DOM; pins its selectors |
| `probe_desmos_layout.py` | measures the panel/graph geometry behind `pw` |
| `probe_histmode.py` | one-off: dumps what changes in an expression when a viz option is set BY HAND. Generalises to any option -- use it before ever writing "this option cannot be automated" |
| `spec_example.csv`, `spec_dist_example.csv` | worked specs for the two generators — this skill's own copies; every capture skill ships a `spec_example.csv` in the shared format, differing only in example rows |
| `spec_savedgraph_example.csv` | a worked SAVED-GRAPH spec (ch2 stem-and-leaf): loadgraph, openfolders, delexpr, blankat, type, tidy, expect, bounds |

## Family

Tool #6 of nine. Shares `spec_ch<NN>.csv` with the Excel, R, Minitab, Rguroo and SPSS skills.
Shared contract: `Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`. Desmos panel step
text should be pulled from the verified Function Finder content (`syn.ds`, `STEPS.ds`, `DS_LINK`)
rather than written from scratch.

## Random samples (BEG4 1.3.3, 2026-10-29)

`scripts/desmos_live_ch01.csv` records `P=[1...325]`, `S=shuffle(P)[1...10]`, then Randomize,
with `checkval` on `count(unique(S))=10` before and after. **`L.random(k)` repeats values**
(tested live: `[1...5].random(5)` gave 4, 2, 4, 4, 3; 14 of 20 seeded draws repeated) while
`shuffle` never did. The Desmos Random help page does not say either way, so this is an
observation, not a vendor statement. Use `shuffle` for a without-replacement sample.

Both methods are recorded (author, 2026-10-29): row `ex_1_3_3_m1` is Method 1, WITH
replacement, `S=P.random(10)` then `N=P.random(1)`; row `ex_1_3_3` is Method 2, `shuffle`.
**A new line `P.random(1)` draws one more value and leaves the earlier lines unchanged**
(tested live), so that is the book's "generate another number" step. Two recordings in one
panel sit behind a Method 1 / Method 2 toggle, and **each video needs its own aria-label**,
or a screen reader hears two identical "Desmos live session" names. Convert both with
`convert_live_videos.py "ex_1_3_3*"`. **Read values from a Desmos tab only while it is in
front**: a background tab did not evaluate, and every value read back empty.

## Hypothesis tests: Export Diagram gives the critical value (BEG4 ch10, 2026-11-03)

Every Inference test (z, t, z for proportions, chi-square goodness of fit and
independence) has a three-dot menu beside its p-value with TWO exports:
- the icon beside **p-value** adds `T_1.null(h).pright|pleft|p` at full precision
  (P-value Method), and
- **Export Diagram** adds the test's distribution (`normaldist(0,1)`,
  `tdist(T_1.dof)`, `chisqdist(T_1.dof)`) with Cumulative Probability: region +
  **Bounds** + alpha as the area gives the critical value (Rejection Region Method).

One recording per example, a step per method. Recorder action: `exportdiagram`
(after `pvreveal`). Export Diagram INSERTS its lines under the test, above earlier
exports -- compare expression sets, not the tail of the list. **Outer's area is
both tails together**, so a two-tailed test types alpha, not alpha/2.

No one-variance test exists: 10.5 uses the saved Hawkes template
**efvxm1juc3** ("Chi-square test for a variance", source
`_build/desmos_template_ch10_variance.js`, checked by
`test_desmos_template_ch10.py`). Students type n, s, v (variance) and a. A long
template renders only the lines in view: `focusexpr` the last line, then Escape,
before `seetext`, and size `vh` so the checked values share the final frame.
Generator `make_ch10_desmos.py`; runner `Capture Desmos Ch10 (double-click me).bat`.

## Chi-square left tail in Bounds mode (2026-11-04)

`distregion:left | distcompute:Bounds | distarea:0.025` (`desmos_ff_chicrit_left.csv`, df 10
-> 3.247, caret 3.24697278024). Do not keep an untested "typing ... gives the same value"
line: the old card's `inversecdf` sentence was dropped for that reason.
