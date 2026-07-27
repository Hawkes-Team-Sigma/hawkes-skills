---
name: hawkes-tech-capture-rguroo
description: >
  Produce NEW Rguroo screenshots (filled Probability Calculator + shaded output) for Hawkes
  stats lessons. Takes a chapter's question list (PDF, Word, Excel, or an existing
  spec_ch<NN>.csv) and emits a ready-to-run rguroo_capture_ch<NN>.csv plus the double-click
  .bat, choosing the Continuous or Discrete calculator shape for you. Use for "make the
  Rguroo screenshots for chapter 6", "which Rguroo region for a right tail", "build
  rguroo_capture_ch05.csv", "Rguroo shots for DBS". Tool #4 of the nine-tool capture family;
  the widget it feeds is built by hawkes-other-technologies-widget.
---

# Rguroo screenshot production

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
It only ever worked because nothing but the normal had been used. The discrete set is
exactly `binom`, `pois`, `hyper`.

## What Rguroo cannot do at all

The Probability Calculator takes a distribution and returns a probability or a quantile.
There is **no expression field**. So an example that is arithmetic on top of a critical
value — a margin of error, a confidence-interval endpoint, a point estimate `x/n`, a
minimum sample size — cannot be entered, and no amount of spec work changes that. In
chapter 8 this is 21 of the 27 examples; only the six critical-t rows (8.2.1–8.2.6) are
Rguroo work.

The generator lists those rows with a reason and skips them instead of failing the
chapter. The widget leaves their Rguroo panel instructions-only. Rguroo's separate
Scientific Calculator applet could do the arithmetic, but nothing drives it yet.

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
- The driver sets values through the app's own form objects by stable internal field name
  (`IValProp`, `IDist`, `IParam1`–`3`, `IType`, `IValue1`/`2`, `Include1`/`2`, `BGraph`).
  Rguroo's element ids are regenerated per load, so clicking fields or coordinates is hopeless
  — don't "simplify" it back to clicking.

## Adding a function the generator doesn't know

Add its `dist` code and parameter order, its region mapping including `include1`, and its
direct-probability calculation for the verification. All three or none.

## Family

Tool #4 of nine. Shares `spec_ch<NN>.csv` with the Excel, R and Minitab skills — do a chapter
once and every tool builds from it. Shared contract:
`Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`.
