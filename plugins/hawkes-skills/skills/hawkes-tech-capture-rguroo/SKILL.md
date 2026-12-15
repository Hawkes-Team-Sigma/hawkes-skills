---
name: hawkes-tech-capture-rguroo
description: "Produce NEW Rguroo screenshots (filled Probability Calculator + shaded output) for Hawkes stats lessons. Takes a chapter's question list (PDF, Word, Excel, or an existing spec_chNN.csv) and emits a ready-to-run rguroo_capture_chNN.csv plus the double-click .bat, choosing the Continuous or Discrete calculator shape for you. Use for \"make the Rguroo screenshots for chapter 6\", \"which Rguroo region for a right tail\", \"build rguroo_capture_ch05.csv\", \"Rguroo shots for DBS\". Tool #4 of the nine-tool capture family; the widget it feeds is built by hawkes-other-technologies-widget."
---

# Rguroo screenshot production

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

Learn something new about the tool? **Write it back** into the playbook or the
map. The next chapter must read it, not rediscover it.

**Question list in → capture CSV + runner out.** The driver already exists
(`rguroo_capture.py`, Playwright driving the app through its own SmartClient `isc` objects
rather than clicking pixels). This skill produces its input.

Rguroo ships **two** images per example behind a Dialog/Output toggle, like Minitab.

## Two shapes — the generator picks

Rguroo has two Probability Calculators and the driver reads a different CSV for each. The
generator looks at the functions in your spec and writes the right one. A spec holding both
kinds writes both files, and you run them separately — one calculator open per run.

**Continuous** (`normal`, `norminv`) — `slug, mode, region, mean, sd, value, value2`

| Field | Values |
|---|---|
| `mode` | `vp` values→probability · `pv` probability→values (inverse) |
| `region` | `Below` `Above` `Between` `Outside` for `vp`; `LowerTail` for `pv` |
| `mean`, `sd` | standard normal is `0`, `1` |
| `value2` | only for Between / Outside |

**Discrete** (`binomial`, `poisson`, `hypergeometric`) —
`slug, dist, param1, param2, param3, region, value, include1`

| dist | param1 | param2 | param3 |
|---|---|---|---|
| `binom` | trials n | probability p | — |
| `pois` | mean | — | — |
| `hyper` | successes k | **failures N − k** | draws n |

## Non-normal continuous distributions (chapter 8 onward)

The Continuous calculator carries thirteen distributions, not one. Selecting a
distribution **re-labels the parameter fields**, so they are positional:

| `dist` | param1 | param2 | param3 |
|---|---|---|---|
| `norm` | Mean (μ) | SD (σ) | — |
| `t` | **DF (ν)** | NCP → `0` | Center → `0` |
| `chisq` | **DF (ν)** | NCP → `0` | — |
| `f` | Num. DF | Denom. DF | NCP |

Full list of keys: `beta cauchy chisq exp f gamma logis lnorm norm t tri unif weibull`.
Re-read them at any time with `python rguroo_capture.py --probe-dists`, which asks the
live app rather than trusting this table — Rguroo is login-gated, so nothing about it is
discoverable from the build machine.

A chapter that needs one of these gets the wide continuous header —
`slug, mode, region, dist, param1, param2, param3, value, value2` — and the generator only
widens when something actually needs it, so the older chapters' files stay as they are.

**Which calculator a row belongs to is decided by the distribution, by name.** The driver
used to test `dist && dist !== 'normal'`, which would have sent *every* continuous
distribution except the normal down the discrete branch and set binomial parameters on it.
It only ever worked because nothing but the normal had been used.

**The discrete set is NOT just `binom`, `pois`, `hyper`.** The User's Guide §25 lists seven
discrete distributions: Bernoulli, Binomial, Discrete Uniform, Geometric, Hypergeometric,
Negative Binomial, Poisson. Only three have ever been driven, and `rguroo_distributions.json`
was probed from the *Continuous* calculator, so the app never contradicted the short list.

That makes `DISCRETE_DISTS` in `rguroo_capture.py` a latent bug in the other direction: it
gates on those three, so a `geom` or `nbinom` row falls through to the **continuous** branch
and has normal parameters set on it — silently, exactly like the `dist !== 'normal'` bug
above. Probe the Discrete calculator and widen the set before driving a fourth distribution.

## Beyond the Probability Calculator: the inference procedures

The calculator has no expression field, but Rguroo's **inference procedures** do the
arithmetic themselves. Three of them, each a separate dialog and so a separate file and
a separate run:

| Procedure | Menu | Fields |
|---|---|---|
| Mean CI | Analytics › Analysis › **Mean Inference › One Population** | `R82` label · `R83` Sample Mean · `R84` Sample S.d. · `R85` Pop. S.d. · `R86` Sample Size · `R510` Level · `BA4` t / `BA5` z |
| Proportion CI | Analytics › Analysis › **Proportion Inference › One Population** | `R92` label · `R64` Factor label · `R72` Success label · `R76` Failure label · `R88` Sample Size · `R89` # of Success · `R90` Prop. of Success · `R77` Level · `B11` Large Sample z |
| Variance CI | Analytics › Analysis › **Variance Inference › One Population** | `RM4` label · `RM1` Sample S.d. · `RM2` Sample Size · `RM3` Population Parameter {sigma, sigma2} · `RM5` Level · `BM8` Chi-Square |

**Variance Inference is missing from the Rguroo User's Guide contents.** It was written
off as impossible on that basis; Hawkes documents it and the dialog is there. Check
Hawkes' Rguroo page as well as the User's Guide before declaring a procedure absent.

Four things these dialogs will punish you for:

1. **They refuse to run without a label**, one missing field at a time — the parameter
   label, then the Factor label, then the category labels. Fill them all from the spec's
   `unit=`, `factor=`, `success=`, `failure=`, and name the lesson's real categories:
   "not enough / enough" reads far better in the finished panel than "Yes / No".
2. **Always write BOTH standard-deviation fields**, blanking the unused one. Setting only
   the one you need leaves the *previous* example's value in the other and Rguroo prints
   it: 8.3.2 and 8.3.3 reported "Pop Std Dev 1.4", left behind by 8.1.5. The interval was
   still right, because only the t method was ticked — which is exactly why it would have
   shipped.
3. **An interval reports BOTH endpoints, so an a/b pair of spec rows is ONE run.** Sending
   identical inputs twice makes Rguroo say "nothing changed" and re-capture the previous
   report. The generator folds identical rows and records the dropped slug as an alias
   for the driver to copy to.
4. **Variance Inference takes the standard DEVIATION** even where the lesson states a
   variance, so 8.5.2 goes in as √3.4. It prints Sample Variance beside Sample S.d., so
   nothing is hidden from the reader.

**Crop the report, not the window.** Taking the biggest element on the page captures the
whole of Rguroo — including the account name and the user's own private report list. Find
the report heading and walk up to the content pane. Match the heading loosely: the
variance report titles its summary "Data Summary: tomato weight", not "Data Summary".

## What Rguroo cannot do at all

The Probability Calculator takes a distribution and returns a probability or a quantile.
There is **no expression field**, so nothing arithmetic can be typed into it — that is
what the inference procedures above are for.

Chapter 8 ends at **22 of 27**: 6 critical-t in the calculator, 4 mean CI, 4 proportion
CI, 8 variance CI. The remaining five are genuinely out of reach, not merely unbuilt.

The generator lists those rows with a reason and skips them instead of failing the
chapter, and the widget leaves their Rguroo panel instructions-only.

**Rguroo's "Scientific Calculator" is the Desmos scientific calculator, embedded.** Driving
it would duplicate the Desmos work and show the reader the same calculator in two of the
nine panels. Use the Desmos tool for those examples instead.

### Counting: factorial, combination, permutation (chapters 3-4)

Do not report these as "Rguroo cannot do it" — that claim is false and the vendor's own
guide contradicts it. The precise, defensible statement:

> Rguroo has no native combinatorics function. Its Probability Calculator computes
> probabilities and quantiles for named distributions only and has no expression field.
> For factorial, combination and permutation, Rguroo's User's Guide §28.1-28.3 directs the
> user to the **Desmos Scientific Calculator embedded in the Applets-Calculators toolbox** —
> the same calculator already shown in the Desmos panel.

§28.1-28.3 (<http://files.rguroo.com/guides/applets.html>) each open with "Expand
`Calculators (Desmos)`, and choose the *Scientific Calculator*", with worked screenshots of
10!, 15C5 and 15P5. So the operations ARE supported and documented; what is absent is a
*native* Rguroo procedure.

`make_rguroo_csv.py` refuses `permutation`, `combination` and `special_permutation` with
"unknown function": the Probability Calculator has no expression field. BEG ch4's Rguroo
panels (all 20, 4.5 and 4.6) are captured instead in the Applets-Calculators Scientific
Calculator by `rguroo_applet_shots.py` (`Capture Rguroo Ch04 Applet (double-click me).bat`):
one picture per example, the toolbox tree with Calculators (Desmos) expanded. A single click
on Scientific Calculator only selects it; a **double-click** opens it (live, Rguroo 3.6,
OT walk 4.5, 2026-12-12).

§28.4-28.5 confirm the sample-size finding below: those are ArtofStat applets, not Rguroo
procedures.

Confirmed dead ends, from Hawkes' Rguroo documentation rather than assumption:

- **A margin of error alone.** Every documented mean-CI path requires a Sample Mean and no
  step yields E on its own, so an example that stops at E and never states a mean — BEG
  8.1.3, 8.3.1 — cannot be done without inventing a number that then appears on screen.
- **Minimum sample size** is not a Rguroo procedure. It is the ArtofStat applet, a
  third-party page embedded in Rguroo with no SmartClient fields, so it needs a driver of
  its own.

## Probing a dialog you have not driven before

```
python rguroo_capture.py --probe-dialog     # describe whatever dialog is open
python rguroo_capture.py --probe-dists      # the Continuous calculator's distributions
```

Rguroo is login-gated, so none of this is discoverable from a build machine. Open the
dialog, run the probe, write the generator against the names it reports. `--probe-dialog`
also lists the iframes and says so explicitly when it finds no SmartClient forms, which is
how you learn a panel is a third-party applet rather than a broken probe.

## The rule that matters most

**Read the region off the lesson.** Unlike Minitab, Rguroo *does* have a native `Above`, so a
right tail maps directly — no complement arithmetic in the widget text. But the discrete
boundary still needs care:

`region` and `include1` carry the boundary **together**:

| Lesson asks | region | value | include1 |
|---|---|---|---|
| `P(X = 6)` | `Equal` | 6 | true |
| `P(X <= 2)` | `Below` | 2 | true |
| `P(X < 10)` | `Below` | **9** | true |
| `P(X > 2)` | `Above` | 2 | false |
| `P(X >= 4)` | `Above` | **3** | false |

The value drops by one for `lt` and `ge`; the meaning does not. Continuous bounds are never
shifted.

**Hypergeometric takes failures, not population.** `param2` is `N - k`. Passing `N` is silent
and wrong.

## Generate

```
cd BEG/<TITLE>/learn-screen/Other_Technologies/_build
python make_rguroo_csv.py spec_ch06.csv --bat 06 --build build_ch6_otech.py
```

**It refuses to write unless every row verifies** — the probability implied by the generated
row must equal the probability the lesson's region asks for.

## Capture

Double-click the `.bat` on **Windows** with an Rguroo login. Two manual things once per run:
sign in, and **open ONE Probability Calculator** — Continuous for normal work, Discrete for
ch5-style work. The driver reuses that one calculator for every example.

This skill cannot run the capture.

## After the run

- Output: `<slug>_dialog.png`, `<slug>_output.png`, plus `<slug>.png`.
- **Look at the contact sheets.**
- The dialog shot is taken **after** Preview, so the result box shows this example's answer
  rather than a stale `0`. The driver retries if the first dialog frame comes back blank.
  The stale `0` comes from the driver setting the app's form objects directly (no keyboard
  event reaches the calculator), not from Enter vs Preview: whether a student's Enter alone
  refreshes the box was not measured (OT walk 5.2), so the steps say Preview.
  **Measured in OT walk 5.3 (Rguroo 3.6, D2 = A, Hala 2026-12-14):** pressing Enter in a parameter
  box of the Discrete calculator (typed in **Mean**) runs the calculation; a Preview afterwards warns
  "Nothing has been changed. Do you want to continue?" with **Preview anyway** / **Cancel**
  (`phaseB/rguroo/enter_test_crops.png`). Enter in the **Value** box, and which warning button keeps
  the result, were not measured. The steps keep Preview and never name Enter or the warning
  (`hawkes-tool-rguroo/references/rguroo_quirks.md`).
  **Measured in the OT walk 6.2 retake (Rguroo 3.6, 2026-12-15):** on the **Continuous** calculator
  the Preview button's tooltip reads "Preview [Alt+P]" and Alt+P ran a new report
  (`OT_walk_6.2_2026-12-15/batch/retake/rguroo_altp.json`), so continuous-calculator steps say
  "Click Preview (the eye, Alt+P)", the Discrete form (OT walk 6.3 F10). The ch10/ch11 test dialogs
  were not tested and keep "(the eye)".
- The driver sets values through the app's own form objects by stable internal field name
  (`IValProp`, `IDist`, `IParam1`–`3`, `IType`, `IValue1`/`2`, `Include1`/`2`, `BGraph`).
  Rguroo's element ids are regenerated per load, so clicking fields or coordinates is hopeless
  — don't "simplify" it back to clicking.

## Chapter 3 uses Numerical Summaries, and its datasets must be SEEDED first

Ch3 summary statistics come from **Analytics › Analysis › Numerical Summaries › Univariate**
(`rguroo_auto/examples_ch03.py`, `rguroo_capture.py`), not the Probability Calculator.

**A capture is only as right as its dataset.** Rguroo datasets live in the ACCOUNT, not in
the repo, so the rig can only select columns that already exist there. Seeding used to be a
sentence in the README, and it cost a wrong screenshot: `ex_3_1_6` had been seeded as ONE
column of 33 values — all four districts stacked — so Example 3.1.6 reported a single mode
for the pooled data, which is not any district's answer.

    python rguroo_seed.py --list      # what is in datasets/, columns and row counts
    python rguroo_seed.py --check     # what the ACCOUNT holds: names AND columns, compared
    python rguroo_seed.py <name>      # import one; verifies once at the end

Everything goes to `rguroo_seed.log`; failures screenshot and list the on-screen buttons.

Four traps this path already paid for, all fixed by making the script report rather than
assume:

- **Data Import is a MENU BUTTON in the Data toolbox**, beside `f(x) Functions` — not an
  f(x) function. `openFunction()` searches the f(x) menu and will never find it.
- **Pick the menu item by EXACT title.** Matching on the word "file" chose
  `Import RGR file (.rgr)`, Rguroo's own binary format, which is why every CSV raised
  *"does not have the Rguroo extension 'rgr'"*. The menu offers: Import Dataset |
  Import Tabulated Data | Dataset Repository | Create New Dataset | Create New Table (New) |
  Import RGR file (.rgr) | Add Folder to Root | Collapse All | Expand All.
- **The confirm button is `Upload`**, not OK.
- **`listDatasets()` reads the Dataset DROPDOWN**, which only exists inside an analysis
  dialog. On the bare workspace it returns nothing — that produced two false readings
  ("0 datasets", and "no new dataset appeared" from a before/after diff taken during
  import, when both lists were empty by construction). Verify with Numerical Summaries
  open, once, at the end.

**Importing over an existing name does NOT replace the dataset.** Re-importing `ex_3_1_6`
left the old single-column version in place, confirmed by reading its columns back. Seed a
changed dataset under a NEW name (`ex_3_1_6_districts`) and point `examples_ch03.py` at it;
the `slug` still controls the output filename, so the widget is unaffected.

### Multiple variables in one report

`numerical` may be a LIST. Numerical Summaries prints one row per selected variable — that
is what its "Variable" column is for — so an example about four districts selects all four
(`["D1","D2","D3","D4"]`) rather than being captured four times.

### Rguroo's Mode column cannot say "no mode"

Measured on 3.1.6: it prints ONE value per variable, and prints one even when every value
ties.

| | Rguroo prints | The answer |
|---|---|---|
| D1 | 7 | 7 |
| D2 | NaN | no mode — nothing repeats |
| D3 | 2 | **2 and 7** (bimodal); only the smaller is shown |
| D4 | 2 | **no mode**; every value occurs twice |

SPSS has the same one-value limit but footnotes it ("Multiple modes exist"); Rguroo does
not. A panel that shows this column must say so, or a student answers two of four
districts wrong.

**But do not publish that as a characterisation of Rguroo without a source.** The vendor
guide (§7.3, `rguroo_numerical_summaries`) documents the ROUTE — Analytics ▸ Analysis ▸
Numerical Summaries ▸ Univariate — and every ch3 Rguroo panel now links it. It does NOT
enumerate the Univariate statistics; that list is only legible in its Figure 7.4, which is
exactly how an earlier note came to claim Rguroo had no mode at all. Describe what the
captured output shows, cite the guide for the route, and do not turn an absence in the
prose into an absence in the product.

## Adding a function the generator doesn't know

Add its `dist` code and parameter order, its region mapping including `include1`, and its
direct-probability calculation for the verification. All three or none.

## Family

Tool #4 of nine. Shares `spec_ch<NN>.csv` with the Excel, R and Minitab skills — do a chapter
once and every tool builds from it. Shared contract:
`Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`.

## Random samples, and a list of IDs as a dataset (BEG4 1.3.3, 2026-10-29)

`scripts/rguroo_auto/rguroo_random_ch01.py` (run copy: `_build/rguroo_auto/`) captures four
pictures. Everything below was learned by driving the live app; do not re-derive it.

- **Random Generator gives decimals only.** Its Distribution list is Beta through Weibull
  (continuous); there is no integer option, so it cannot make store IDs.
- **Random Selection** (Probability-Simulation > Probability) does both methods with its
  **Replace** choice. Fields: `I1` Dataset, `R170` Sample Size, `R178` Replications, `R171`
  Seed, `R172` Replace (`NULL` = With, `FALSE` = Without). Output grid field is `V1`
  (headed Var1). Guide section 27: "with or without replacement".
- It samples a DATASET, so the IDs must be one first. **Data Import > Create New Dataset**
  (`RC` rows, `CC` columns, button "Create Dataset") opens an empty grid, but **Save As keeps
  only rows that hold values**: an empty grid does not save; one value in row 1 saves ONE row.
  **Transform cannot add rows** (`1:325` on a 7-row dataset gives 1..7).
- **A pasted column works:** click Var1 row 1, Ctrl+V a newline list, Save As (`Z169`). The
  card gives the IDs on a Copy button, and the panel tells students to paste.
- With **With**, the Seed must change for a new draw: the same Seed gives the same sample.
- The dialog has no element of its own to crop: measure it as its header ToolStrip
  (`RG.titledRect`) unioned with the forms holding I1 / R170 / R173 / BG4.
- **Sign-in is a session cookie.** A new browser asks again. `rguroo_keepalive.py` holds ONE
  window open on port 9333; step scripts attach with `connect_over_cdp`. The capture tries
  that first, else opens a window and waits up to 5 minutes for sign-in.
- `try_ids_ch01.py` holds the shared helpers (SET_JS, click_title, open_create, make_325);
  `probe_random_ch01.py` dumps the Transform and Random Selection fields.

## Hypothesis tests (BEG4 ch10, 2026-11-03)

Runner `Capture Rguroo Ch10 (double-click me).bat`; first time on an account, `Seed
Rguroo Ch10 datasets`. The author only signs in. Scripts: `make_ch10_rguroo.py` (specs),
`rguroo_ch10_capture.py` (10.2-10.5), `rguroo_ch10_tables.py` (10.6-10.7),
`rguroo_cut_graph.py`. Every field name and behaviour is written at the top of
`rguroo_ch10_tables.py`.

- **10.2-10.5**: the chapter 8 dialogs, Test of Hypothesis section (fields recorded in
  `rguroo_fields_ci_*.json`): mean R511 alpha / R01 alternative / RA7 mu0 / BA10 z / BA9 t;
  proportion R87 / R79 / R80 / B18 Large sample z (p = p0); variance RM8 / RM6 / RM7 /
  BN0 Chi-Square. Untick every Confidence Interval method. One report table holds the
  statistic, the critical value(s) at alpha and the P-Value, so one output picture
  serves both methods (cut above the P-value graph).
- **Critical values show without Details (Rguroo 3.6, OT walk 11.2.1 F39, 2026-12-03).**
  The vendor guide (files.rguroo.com/guides) says the critical values need a Details click;
  in Rguroo 3.6 the report shows them by default (live: Obs t Stat 1.26561, DF 28.9173 and the
  5% critical value with no Details click, `QB-source/Claude outputs/OT_walk_11.2.1_2026-12-03/
  walk/11.2.1/rg/live/`). Steps never add a Details click; recheck this when Rguroo updates.
- **10.6-10.7**: Goodness of Fit (I1, I30 Factor, I31 Frequency, B75, RC9; level table
  grid `isc_ChiSquareTab_<n>_<m>`, column `ExpProbability`; blank = 1/k) and
  Contingency Table (I1, RD9, RE0, RE1, B84, RE4) on datasets. No critical value in a
  table: the **Critical Region graph** states it (5 significant figures) and is the
  Rejection Region picture.
- **Dialogs open themselves**: Analysis submenu items by `parameter`
  (`MeanInferenceOnePopTab`, `ProportionOnePopTab`, `VarianceInferenceOnePopTab`),
  Goodness of Fit / Contingency Table by title.

**INSPECT A NEW DIALOG LIVE FIRST.** Open Rguroo in the browser pane, have the author
sign in once, and read the SmartClient widgets before writing fill code. Three full
runs written from assumptions failed on 10.6/10.7, each costing a sign-in. The causes,
all found in one live session:
- every analysis opens a new report tab; old tabs stay in the page OFF SCREEN at about
  x = -9700, FULL SIZE -- test parent visibility / on-screen position, never size
  (formOf, preview and showBasics now do);
- Basics is a toggle: press it once (`_shoot_dialog` already presses it);
- changing the Dataset empties the factor fields ~0.5 s later, even with the same
  column names -- wait for the reset, fill, read back;
- a hidden 574x716 login iframe wins "largest iframe" -- crop to the report frame.

## Sign-in, tall windows, the inverse tail (2026-11-04)

* Open at the NORMAL viewport and go tall (`page.set_viewport_size`) only after the
  workspace is up: at 2300 px the "already logged in -- close the existing session?" box sat
  below the screen and LOGIN did nothing.
* A hidden `login.html` iframe stays after sign-in, so `rguroo_capture._logged_in` never
  passes. `rguroo_capture_wait.py` waits for the open dialog -- no Enter key (an Enter typed
  in a terminal tab never reached `input()`).
* Probability => Values: the tail menu is `IType` (Lower Tail = Below, Upper Tail = Above);
  set it with a `tail` spec column. Map: `_build/rguroo_auto/rguroo_probcalc_map.py`. Two rows
  with identical inputs draw no new graph and time out.
