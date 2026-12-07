---
name: hawkes-other-technologies-widget
description: "Build the Other Technologies tab widget for a Hawkes GT Learn Screen example: a self-contained, GT-frame-sized HTML picker of the non-TI technologies (Excel, Desmos, Minitab, R, Rguroo, SPSS, JMP, Hawkes), each with step-by-step instructions, screenshots, and a live-session Desmos MP4, base64-inlined for the GT CMS. Use WHENEVER building or refreshing the third tab (next to Tables and TI-83/84 Plus), a technology-instructions tool picker, or the Example_X.Y.Z_other_technologies HTML. It assembles the widget but does NOT own the captures: load the matching capture skill (hawkes-tech-capture-excel, -r, -minitab, -rguroo, -spss, -desmos, -jmp, -ti) before regenerating any shot. Triggers: other technologies tab, tech picker widget, learn screen technology instructions, inline screenshots for GT, Example X.Y.Z other technologies, desmos live recording, widget width, frame size, does this example meet the condition, check the conditions, accessibility, NVDA, aria-label, alt text for the screenshot."
---

# Hawkes "Other Technologies" Learn-Screen widget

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


> **Accessibility gate (binding).** Any change to a widget, by this skill or any other, ends with `python tools/a11y/audit_a11y.py <changed files>`. Any ERR blocks delivery: fix it, or tell the user in plain words which rule it breaks. The rules and codes are in `hawkes-widget-accessibility`, **Verify before delivering**.

## STOP — before ANY capture or automation work, read the established process

Chapters 2, 3, 5, 6, 7 and 8 are built and nine tools are automated. **The workflow
is solved and written down. Do not re-derive it, do not probe what is already
recorded, do not invent a new approach.**

Open these FIRST, every session, before writing or debugging a single line of
capture code:

| File | What it holds |
|---|---|
| `_build/CAPTURE_PLAYBOOK.md` | the patterns that transfer across all nine tools |
| `_build/rguroo_auto/RGUROO_CH3_RUNBOOK.md` | the Rguroo ch3 process, step by step |
| `_build/rguroo_auto/rguroo_univariate_map.py` | the confirmed field/checkbox names |
| the target script's own docstring | the per-tool hard-won rules |

**The three rules that get skipped and cost hours each time:**

1. **Click for REAL.** SmartClient `.click()` does not fire `ImgButton` or
   `ToolStripButton` — it returns success and does nothing. Click by
   `eventproxy` id through Playwright, or press the accelerator (Rguroo Preview
   is `Alt+P`). This was documented at ch6 and skipped at ch3; the result was
   steps reporting OK against an empty dialog.
2. **`insert_text`, not `type`,** into anything editor-like (RStudio auto-closes
   parens and doubles them).
3. **Wait on conditions, retry until the state stuck, verify the VALUE** — not
   that a call returned. Fixed sleeps and single attempts captured zero files.

**When something is not in those files, or contradicts them:** find out once,
then WRITE IT BACK into the playbook or the map. A session that learns something
about a tool and does not record it has failed, however good its output looks.
The next chapter must read, not rediscover.

---

A single, self-contained HTML widget for the **"Other Technologies"** tab of a GT
Learn-Screen example (the third tab beside **Tables** and **TI-83/84 Plus**). It is a
flat technology **picker**: a one-line chip row of the non-TI tools; each chip opens a
panel with step-by-step instructions. **The Excel, Desmos, R, Minitab, Rguroo, and SPSS panels also show a
screenshot** — every other tool is instructions only.

Sibling skill: `hawkes-interactive-html` (general learn-screen interactives + QR). Use
THIS skill specifically for the Other-Technologies tab picker.

## Auditing a finished chapter — read the checklist

A chapter that is BUILT is not a chapter that is CHECKED. Before sign-off, work
through `references/CHAPTER_AUDIT_CHECKLIST.md`. It is the procedure that came out
of the Chapter 6 / Chapter 7 final audit, and every check in it caught something
real in those two chapters — 30 Excel panels describing a route their screenshots
never showed, a Desmos recording carrying a standard deviation the steps never
asked for, a JMP script that had been failing silently since August, and an SPSS
driver reading its expression from a file nobody had edited.

Two things from it are worth repeating here because they decide most arguments:

**The screenshot is the source of truth, digits included.** Steps and answers
describe the picture beside them. When they disagree, which one changes is an
editorial call.

**Check a claim against the artefact that can prove it.** A capture proves what is
on screen; vendor documentation proves what the vendor says. Neither proves the
other. Every wrong conclusion this corpus has recorded came from confusing the two.

Order: verify the examples first, then one tool at a time across the chapter.
Auditing example-by-example finds the same defect thirty times and calls it thirty
findings.

## The example's model conditions are checked BEFORE anything is built (BINDING, 2026-09-18)

An example's arithmetic can be right while its model is not allowed. Check the
conditions the book states for that section against the example's own numbers, before
any spec is generated and before any capture is run.

**What went wrong.** Chapter 7's 7.3.3 and 7.3.4 used p = 0.083 with n = 74 and n = 91,
so np was 6.14 and 7.55 against a stated requirement of 10. Nine tools, twenty-seven
screenshots and a chapter sign-off went past it. Every check in place asked whether the
arithmetic was right -- it was, the whole way through. Nothing asked whether the normal
model applied at all. Fixing it cost a full recapture of the chapter and an edit to the
printed book.

**The conditions are a team rule.** The BEG4 team set these thresholds (2026-10); they
do not come from the questions, and are not quoted from the book. Use the threshold for
THAT section. Do not carry one section's threshold into another, and do not supply one
from memory.

| The example is about | Condition | Source |
|---|---|---|
| the normal approximation to the binomial (6.5) | the binomial conditions, and np >= 10 and n(1 - p) >= 10 | team rule |
| a sample mean (7.2, and later sections that use one) | the population is normal, or n >= 30 (heavily skewed populations may need more) | team rule |
| a sample proportion (7.3) | np >= 10 and n(1 - p) >= 10 | team rule |
| a confidence interval for a proportion (8.4) | n p-hat >= 10 and n(1 - p-hat) >= 10, computed with p-hat | team rule; Part 2 |
| a hypothesis test for a proportion (10.4) | n p0 >= 10 and n(1 - p0) >= 10, computed with the hypothesized p0, NOT p-hat | team rule; Part 2 |
| comparing TWO proportions, interval (9.4) | all four: n1*p1 >= 10, n1(1 - p1) >= 10, n2*p2 >= 10, n2(1 - p2) >= 10 | team rule |
| comparing TWO proportions, test (11.4) | all four with the POOLED p-bar: n1 p-bar, n1(1 - p-bar), n2 p-bar, n2(1 - p-bar), each >= 10 | Part 2 |
| two means, independent samples (9.1, 9.2, 11.1, 11.2) | each population (approximately) normal, or both n1 and n2 >= 30 | Part 2 |
| paired samples (9.3, 11.3) | the differences are approximately normal, or at least 30 pairs | Part 2 |
| a variance or two variances (8.5, 9.5, 10.5, 11.5) | the population(s) normal -- STRICT: a large n does not fix it | Part 2 |
| ANOVA (11.6) | each population approximately normal; largest sample standard deviation at most twice the smallest, in every iteration (our rule, not the book) | House rule A11 |
| chi-square goodness of fit (10.6) | every expected frequency >= 5, plus two more -- see below | team rule |
| chi-square test for association (10.7) | the same three requirements as 10.6 | team rule |

Sampling without replacement: n is at most 5% of N (5.2, 7.2, 7.3, 8.4, 9.4, 10.4, 11.4; Part 2).

**Every other section's assumptions are in Part 2** of
`hawkes-beg-authoring-rules/references/TEAM_CONTENT_RULES_APPROVED_2026-11-10.md`
("Assumptions and Requirements by Section", Casey, approved 2026-11-10). Its 4.4,
12.1 and 12.4 entries are marked Verify and are NOT approved: check them against the
book before relying on them. Part 2 was written from standard practice, not the
book's text, so it is never a source of book wording. A section in neither place:
ask the team before choosing numbers, and add the row.

**9.4 is the one place the book writes the condition with p-hat**, and it names all FOUR
quantities, one pair per sample -- a two-sample example clears the condition only when the
smaller sample's smaller count reaches 10, so check both. Its box also requires simple
random samples, that the samples are INDEPENDENT, and that the binomial conditions are met
for both. 8.4's conceptual item writes the same threshold with a plain p; for an interval
it is the sample proportion you actually have.

**The numeric condition is never the whole Requirements box.** Every section lists more:
the sample data are randomly selected; for chi-square, calculations use frequency counts
and not percentages; for 6.5, a fixed number of identical independent trials with only two
outcomes (6.5). Those live in the example's STEM, not in a technology panel, so a
panel's silence about them is not evidence either way -- read the stem. The numeric one is
simply the only one arithmetic can settle.

**Chi-square is one rule across both tests**, and it is the condition most often supplied
from memory or from the wrong book. It is about EXPECTED frequencies, never the observed
counts collected in the data. Goodness of fit (10.6) and test for association (10.7) state
the same three requirements, in the same Requirements box:

- The sample data are randomly selected.
- Calculations use frequency counts of the data for each category, **not percentages**.
- **The expected frequency for each category is at least 5.** Every one. The book's
  Memory Booster gives the expected frequency as E_i = n * p_i, so "np >= 5" and
  "E_i >= 5" are the same statement in the book's own notation.

There is no proportion-of-categories allowance in either section, no two-category special
case, and no separate contingency-table rule.

**Do not substitute the wider literature's version.** The commonly cited criterion
(Cochran, and the form Sullivan uses) is no expected count below 1 with no more than 20%
below 5, which a general reference will also hand you as "the 80% rule" for association.
Triola uses the flat at-least-5. BEG4 uses the flat at-least-5 in both sections. The book
governs; a reference that is not the book is not evidence about the book. Both halves of
this were got wrong on 2026-09-18 -- the 20% form written into 10.6 and the 80% form into
10.7 -- by accepting pasted references as the book. Corrected against the two Requirements
boxes the same day.

**Both sections tell the student the conditions may be assumed met** for that section's
examples and exercises. That assurance is only true if we made it true, and nothing
downstream catches it if we did not -- a reason to check chi-square harder, not to relax it.

Retracted on 2026-09-18: an earlier version of this section flagged BEG4 10.6.CQ2, CQ3 and
CQ4 for printing a flat `np >= 5` on six- and seven-category items. That is the book's
requirement, in the book's notation. Those three items are correct and need no change.

**A failure is FLAGGED, never quietly fixed.** Changing n, p or a bound changes the
printed example and its printed answer, so it is an author decision and a book edit, not
a build step. Stop, report which example fails and by how much, say the smallest n that
would satisfy it, and wait. Building the panels first means building them twice.

**Say it in numbers.** "7.3.3 fails np >= 10: p = 0.083, n = 74, np = 6.14. np first
clears 10 at n = 121." Not "the sample looks small".

**This is not a panel's business.** A technology panel gives the steps for that tool and
says nothing about conditions. The check happens to the EXAMPLE, before the panels exist.

## A two-tail region: the BOOK names the method, example by example (BINDING, 2026-09-18)

Chapters 6 and 7 both ask for the area in two tails. There is more than one correct way to
get it, the book picks one per example and says which, and **that choice is read off the
example, never derived from the numbers.**

**First: does the tool give both tails by itself?** Three do, and they need no arithmetic --
pick the region and read the area. The method question below does not apply to them at all:

| Tool | The control | Evidence |
|---|---|---|
| Desmos | **Outer** region in the Cumulative Probability builder | captured |
| Rguroo | **Outside** in the Probability Calculator | captured |
| JMP, Distribution Calculator | **X <= q1 OR X > q2** under Probability Options | captured |
| Hawkes tool | "the region in the two tails" | **steps only -- the Hawkes tool has never been captured, so this is a claim, not a verified control** |

Every other tool computes cumulative areas only -- Excel, R, Minitab, SPSS, JMP's formula
column, the TI -- and uses whichever method the example uses:

**Double the tail.** `2 * P(X <= lower)`. Available only when the two bounds are the same
distance from the mean, because only then are the tails equal.

**Subtract the middle from one.** `1 - (P(X <= upper) - P(X <= lower))`. Always available.
`P(X <= lower) + (1 - P(X <= upper))` is the same quantity written as a sum, which is what
Minitab, SPSS and JMP's formula column say today.

**Symmetric bounds do NOT mean "double".** When the bounds are symmetric BOTH methods are
open and the book chooses. 6.2.10d says so outright -- "we actually have two methods to
choose from ... we will use the second method here" -- and then enters
`1-normalcdf(-2.5, 2.5)`. 7.3.4, equally symmetric, doubles instead. A rule inferred from
symmetry gets one of those two wrong, which is how this section was first written on
2026-09-18 and corrected the same day.

**Asymmetric bounds are the one place the numbers decide anything:** doubling is unavailable,
so the method is the subtraction. Check the distances from the numbers, never by eye --
6.3.3b and 6.3.3c are adjacent parts of ONE book example and differ, 97 and 100 about 98.6
being 1.6 and 1.4 apart while 97.6 and 99.6 are 1.0 and 1.0.

The five two-tail examples in these chapters:

| Example | Centre | Bounds | Gaps | Symmetric | Book's method | Panels |
|---|---|---|---|---|---|---|
| 6.2.10d | 0 | -2.5, 2.5 | 2.5, 2.5 | yes | **subtract the middle** (stated in the TI passage) | already match -- leave alone |
| 6.3.3b | 98.6 | 97, 100 | 1.6, 1.4 | no | subtraction is the only option | already match |
| 6.3.3c | 98.6 | 97.6, 99.6 | 1.0, 1.0 | yes | tables double; **the TI passage subtracts** | already match |
| 7.2.4 | 1.625 | 1.621, 1.629 | 0.004, 0.004 | yes | **double the lower tail** (TI: `2*normalcdf(-1E99, 1.621, mu, sigma)`) | CHANGED 2026-09-18 to match |
| 7.3.4 | 0.083 | 0.063, 0.103 | 0.02, 0.02 | yes | **double the lower tail** (the book's solution doubles) | CHANGED 2026-09-18 to match |

**The panel uses the method the book's TECHNOLOGY passage uses for that example** -- its
TI-83/84 Plus paragraph, the analogue of what an Other Technologies panel is. Author's decision,
2026-09-18. The panel exists to carry out the procedure the example just did, so when the
book doubles, the panel doubles; when it subtracts, the panel subtracts. The two examples
reading differently is the BOOK's difference, not an inconsistency the panels should smooth
over -- a student has the text open beside the widget.

**Read the TI paragraph, not the Tables paragraph.** One example can use different routes in
the two, and 6.3.3c does: its Tables method converts to z-scores and says "these z-scores are
equal distances from the mean ... the easiest way to calculate the total area is to find the
area to the left of z1 = -1.37 and simply double it", while its TI paragraph says the area
"can be found in one step on the calculator by SUBTRACTING the area between the two z-values
from one", entering `1-normalcdf(lower bound, upper bound, mu, sigma)`. A panel that followed
the Tables paragraph there would teach a procedure the book's technology section does not.

All five pages have now been read. 6.2.10d's TI subtracts and 6.3.3c's TI subtracts; 6.3.3b
is asymmetric so subtraction is its only option; 7.2.4's and 7.3.4's TI paragraphs both
double, with `2*normalcdf(-1E99, <lower>, mu, sigma)`. Every panel matches its example, and
the two chapters are settled on this question.

6.3.3c is the clearest warning in the set: its TABLES method doubles while its TI method
subtracts, in one example. Nothing but the TI paragraph decides what a panel does.

**The two routes can also print different answers**, and the panel quotes the technology one.
6.3.3c's book text says "0.1706 if using the tables or 0.1707 if using the calculator"; the
panels carry 0.1707. That is the same rule as everywhere else -- the panel says what the tool
on screen says.

This is also why no panel carries an "or you could double it instead" sentence. Matching the
example means there is no second route to explain, which keeps the house rule that panels
never compare methods (see the panel-prose section).

**Mechanically** it is one flag per example -- `dbl=True` on the chapter builder's `EX`
entry, read by `is_double()`. Only the five tools that compute the area arithmetically
branch on it: Excel, R, Minitab, SPSS and JMP's formula column. Desmos, Rguroo, JMP's
calculator and the Hawkes tool pick a two-tails region and never see it. The capture specs
branch on the same flag, or the screenshots would show a procedure the steps do not describe.

**When an example doubles, Minitab and SPSS enter ONE bound, not two**, and their captures
then show a single cumulative area which the step doubles. Their Result values do not move:
the doubled displayed value equals what the subtraction displayed, to the digit.

**The answer is the same under either method**, so this is never an answer change. On 7.3.4
the two routes agree to twelve decimal places and every panel's displayed Result value is
identical under both.

## Tools

Show the non-TI tools only — TI-83/84 and Tables have their own GT tabs:
**Excel, Desmos, Minitab, R, Rguroo, SPSS, JMP, Hawkes**.

- Syntax tools (Excel, Desmos, R) carry authoritative copy-ready syntax.
- Menu-path tools (Minitab, Rguroo, SPSS, JMP, Hawkes) are menu breadcrumbs + a short
  "how" — **verify these against the official Hawkes step pages** before shipping.
- **Excel may carry TWO methods and a Functions / ToolPak toggle.** For a
  single-statistic descriptive example (mean, median, mode, variance, SD) the Excel panel
  shows `—— METHOD 1: worksheet function ——` then `—— METHOD 2: Data Analysis ToolPak ——`.
  When `excel_shots/<slug>_toolpak.png` exists the panel renders a **Functions / ToolPak**
  frame toggle (the same control as Minitab's Dialog/Output); when it does not, it falls
  back to the single Method 1 still, so ToolPak captures can land one at a time.
  **Do NOT offer Method 2 for weighted-mean, quartile, five-number, box-plot, IQR or
  z-score examples** — the ToolPak cannot weight and its summary has no quartile rows.
  Where the ToolPak's limits bite, say so in the panel rather than omitting it: 3.2.3
  flags that its Standard Deviation is the SAMPLE s and cannot answer a population-σ
  question; 3.1.6 flags that it prints only one mode per column.
- **Media rule: Excel, R, Minitab, Rguroo, and SPSS show a screenshot; Desmos shows a
  LIVE-SESSION VIDEO** (an MP4 recording of the calculator being used — see the Desmos
  pipeline under "Screenshots"). Every other tool (JMP, Hawkes) is step-by-step
  instructions only — no screenshot, no mock SVG, no PNG slot.
- **Minitab shows the REAL web dialog + output, behind a Dialog/Output toggle.** The Minitab
  panel carries two live screenshots switched by a small "Dialog / Output" toggle: the filled
  `Calc > Probability Distributions > Cumulative Distribution Function / Inverse Cumulative
  Distribution Function / Probability Density Function` dialog, and the resulting output pane.
  Steps set Form of input, Distribution (Normal), Mean, Standard deviation, and Value. These
  are captured LIVE from Minitab web (app.minitab.com) by `_build/minitab_capture.py`
  (Playwright + a persistent login profile) — NOT drawn (see "Regenerating captures").
- **Between / sum-of-tails use Minitab's "column of values" method.** Minitab's "A single
  value" box rejects two numbers, so for P(lo &lt; X &lt; hi) or a two-tail answer the capture
  types BOTH bounds into worksheet column **C1**, sets **Form of input = "A column of values"**
  and **Values in = C1**, and Minitab prints ONE table with a row per bound (both on one page).
  The panel text then states the combine: between = `P(upper) - P(lower)`; tails =
  `P(lower) + (1 - P(upper))`. This is Minitab's own documented method (the support.minitab.com
  CDF example does exactly this with a two-value column).
- **Rguroo ALSO shows the REAL dialog + output, behind the same Dialog/Output toggle.** The
  Rguroo panel carries two live screenshots switched by the same "Dialog / Output" toggle: the
  filled **Probability Calculator** input panel (distribution + params + region + value) and the
  resulting shaded normal curve or discrete bar chart. Captured LIVE from Rguroo web
  (app.rguroo.com) by `_build/rguroo_capture.py`, which drives the app through its OWN
  SmartClient objects (the `isc` API) rather than clicking pixels (see "Regenerating captures").
  Rguroo covers Normal (ch6/ch7, the **Continuous** calculator) AND the discrete distributions
  binomial / Poisson / hypergeometric (ch5, the **Discrete** calculator). Was instructions-only
  before; now it is a full dialog+output tool like Minitab.
- **R shows a REAL RStudio console screenshot (single image, no toggle).** The R panel's
  screenshot is the ACTUAL RStudio console -- the typed `&gt; cmd` and R's `[1] result` --
  captured LIVE from Posit Cloud's browser RStudio by `_build/r_capture.py` (Playwright + a
  persistent `.posit_profile/` login), NOT drawn. R stays a SINGLE screenshot (one command, one
  value), so it uses the plain `.shot` slot, not the Dialog/Output toggle. The old drawn
  `r_console_shots.py` reconstruction is kept only as an offline fallback (see "Regenerating
  captures").
- **A Desmos op with NO function still gets a route (ch2, 2026-08-25).**
  Stem-and-leaf, pie, clustered bars and stacked bars have no Desmos
  function, and those panels used to send the reader to another tab. Each
  is now a saved CONSTRUCTION template the panel links to, with a live
  recording: jhewb6grwq (stem-and-leaf), dpkkifdtyf (pie), fsdgcqcbux
  (clustered), z1obo72rvx (stacked). Keep saying what the FUNCTION cannot
  do -- a student who tries histogram() twice and gets an overlay needs to
  know that is expected -- then offer the construction. See
  hawkes-tech-capture-desmos, "Recording from a SAVED GRAPH".
- **The Desmos values block is COMMA-separated, not a column.** Every other
  tool pastes down a column, but a Desmos list is typed between brackets and
  a pasted column does not go in at all. `vals_block(..., commas=True)`.
- **Desmos instructions source — don't write from scratch.** Pull the Desmos panel's
  syntax + steps from the verified Function Finder content: `syn.ds` (copy syntax),
  `STEPS.ds` (numbered steps), and `DS_LINK` (official Desmos help link) inside
  `BEG/BEG4/tools/BEG_Function_Finder.html`, mirrored in the reference doc
  `BEG/BEG4/docs/Desmos_Technology_Instructions.docx`. All 46 operations are covered.
- **Desmos media is a LIVE-SESSION MP4 VIDEO, not a static shot (since 2026-07-23).**
  The Desmos `.shot` slot holds a `<video autoplay loop muted playsinline>` with a
  base64 `data:video/mp4` source: a recorded session in the FULL calculator chrome
  (top toolbar, keypad button, wrench/zoom) where a synthetic cursor glides, click-rips,
  and TYPES the expressions character by character, with the result appearing live.
  Recordings play at 120 ms/frame with a 2.5 s hold on the final answer. MP4 (h264
  crf 26, yuv420p, faststart) is ~50x smaller than the equivalent GIF at FULL frame
  rate and resolution — a whole chapter of videos is a few MB, which is what keeps the
  Azure Static Web App under its 500 MB TOTAL app-size limit. Keep the GIF pipeline
  only as a fallback for a host that strips `<video>`.
- **Discrete distributions: ONE Desmos method, the Distribution builder (since
  2026-07-29).** The Desmos panel of a binomial example shows the builder recording
  (`+` ▸ **inference** ▸ *Probability Distribution* ▸ *Binomial distribution* ▸
  trials / success probability ▸ **Create Distribution** ▸ **Cumulative Probability** ▸
  region ▸ bounds ▸ **Summary**) and the typed command is demoted to a single copyable
  step: *"Prefer to type it? Enter `binomialdist(15,0.1).pdf(2)` in an expression
  line instead."* There is NO `Command | Distribution builder` tab pair — one method,
  one video. The builder script inlines the video itself
  (`build_ch5_otech.py` → `ds_video_b64()` reads `desmos_live_video/<slug>_dist.mp4.b64.txt`),
  so a single rebuild produces the panel. An example with no builder recording keeps
  the typed panel verbatim via `desmos_typed()`.
- **Every chapter's builder script carries its OWN widget `<script>` block.** The
  `.copybtn` handler and the video click-to-enlarge overlay must be added per script --
  patching `build_ch5_otech.py` did nothing for ch6/ch7, which each needed the same two
  edits. Present now in ch5, ch6, ch7 and `build_ch03_otech.py` (which renders 5.1). A new
  chapter needs them again; the `.mttab` handler is already everywhere.
- **`embed_dist_videos.py` is retired**: the builders inline the recording, so the embed
  step IS the rebuild (`build_ch<NN>_otech.py`).
- **The panel has a copy button now (`.copybtn`).** Its first copy affordance, added
  for that "prefer to type it?" line: clipboard API with a hidden-textarea fallback,
  because `navigator.clipboard` is missing on `file://` previews and in some CMS
  iframes. Concrete numbers in the widget, generic `n, p, x` in the Function Finder.
- **A `.shot` video is click-to-enlarge, in-frame, with `controls`.** The widget's
  overlay handled `<img>` only; it now carries a `<video>` as well and unloads it on
  close. NEVER `window.open` a `data:video/mp4` — unreliable, and pop-ups are blocked
  in the CMS iframe.
- **Panel leads state what the tool does** — e.g. "The `inference` menu builds the
  binomial distribution and plots it." No commentary on how the reader gets the answer.
- **`pw=native` for any recording with a graph.** Desmos's graph pane is fixed at
  left=397 px whatever the panel CSS says, so a forced width covers `pw - 396` px of
  the plot. See the `hawkes-tech-capture-desmos` skill.

## The Hawkes panel carries an availability note

The Hawkes Tool ships with **BEG4 only** and a BEG4 instructor can hide it, but
this widget runs in BEG4, DBS and CLC alike — so a student can follow the Hawkes
panel's step 1 and find nothing in their course menu. The note that closes that
gap, its slate tint, and the rule that Hawkes stays **last** in the chip row and
never opens by default live in **`hawkes-tool-availability-note`**. Read it before
building or refreshing a Hawkes panel; do not reword the sentence locally.

**One exception, set by the instructor tool filter below:** when a course allows
ONLY the Hawkes Tool, the Hawkes panel opens directly. The filter overrules
"never opens by default" in that one case, because there is nothing else to open.

## Instructor tool filter (BINDING, 2026-09-25)

Every OT widget can show only the tools a course's instructor chose. Unchosen
tools are hidden completely: not greyed out, not locked. Requested by sales; the
platform side (the course setting, and passing it to the widget) is a separate
engineering request. Working example of the whole flow:
https://claude.ai/artifact/4SgHAQ4pTdhPbYqeUCm5j3

**With no setting, nothing changes.** All eight tools, the dimmed start, the same
order. A course that never touches the setting sees today's widget exactly.

**Where it lives: the BUILD PATH, never hand-edited into output.**
`_build/ot_toolfilter.py` holds the script. `ot_a11y.tablist()` calls
`tool_filter()` last, after `dim_start()`, so every chapter builder carries it and
a rebuild cannot drop it. `_build/apply_tool_filter.py` applies the same function
to widgets already built (and replaces an older copy with the current one).
Before delivering any OT widget: `python apply_tool_filter.py --check` must report
**0 would change**. The skill's standalone reference generator
(`scripts/other_technologies_widget_generator.py`) does NOT carry the filter; a
widget built with it must go through `ot_toolfilter.tool_filter()` before it ships.

**The contract** (same names in the Function Finder):

- By address: `?tools=excel,desmos` (or `#tools=...` for hosts that drop the query).
- By message from the parent frame:
  `{type:'hw-otech-tools', tools:['excel','desmos']}`. The widget announces
  itself with `{type:'hw-otech-ready'}` when framed, and only accepts the
  message from its direct parent.
- Names: `excel, desmos, minitab, r, rguroo, spss, jmp, hawkes`. `all` or empty
  = every tool. `none` = no tools. **No recognised name = every tool** (a typo
  must never leave a student with an empty panel).
- After every change the widget posts
  `{type:'hw-otech-tools-shown', tools:[...], count:n}` and re-posts `hw-resize`.

**What hiding does:**

- The chip and its panel leave the view and the keyboard order; arrow keys move
  only between the tools still shown.
- The dimmed-start cue counts only the tools shown ("Three technologies, each
  with its own steps.").
- **Exactly one tool left: it opens directly, and the chip row is hidden.** This
  overrules the dimmed start for that case: a "Select your tool" card, or a lone
  button, with one choice is noise. The panel's own header still names the tool.
- No tools left: the widget hides itself and reports `count:0` so the platform
  can drop the tab.
- If a message hides the tool a student has open, the widget returns to the
  dimmed start.

**TI-83/84 Plus and Tables are never hidden.** Both are printed in the book.
TI-84 is not in this widget anyway (it has its own GT tab); in the Function
Finder, where TI-84 IS a tool, the filter always keeps it.

**Function Finder.** Same contract, address only (it opens in a new tab, so no
message route). Filtered to one tool, its "Show:" row is hidden. `?tool=`
(singular) still only picks which tool opens; `?tools=` decides which exist.

**It is a preset, not a lock.** The printed QR codes and the section pages they
open carry no course, so students arriving that way see every tool. That is
intended: the book's route stays the full reference. Only pages the platform
renders for a course (Learn, QB links it rewrites) can carry the setting.

**QB technology cards are not filtered** (not in scope as of 2026-09-25).

## One method per tool per chapter

A student meets these panels example after example. If Rguroo's steps say
*Summary Statistic* in 3.1.1 and *Numerical Summaries* in 3.1.6, the reader has to
relearn the tool mid-chapter. **Pick the ONE function that covers every op in the
chapter and use it everywhere**, even where a narrower function would also work.

Settled for BEG4 ch03 (2026-07-28): every Rguroo summary statistic comes from
**Analytics › Analysis › Numerical Summaries › Univariate**. Summary Statistic
lost because it has no Mode checkbox and its unlabelled `Std. Deviation` /
`Variance` are the SAMPLE values, forcing a hand conversion on a population
example. Numerical Summaries carries mean, median, **mode**, Q1/Q3, min/max,
range, IQR, and both the population and sample spread statistics, and takes a
`Frequency` weight variable for weighted means.

Consequences to honour when you switch a chapter onto one function:

- **The checkbox vocabulary changes.** Numerical Summaries says `Q1` / `Q3`, not
  `Quartile 1` / `Quartile 3`, and splits `Population`/`Sample` Variance and
  Std. Dev. Panel copy and the capture spec (`ALL_STATS`) must both follow.
- **The capture rig is dialog-specific.** A different dialog shape means new
  driver entries — Numerical Summaries hides its checkboxes behind a `Univariate`
  button and uses a Selected/Available picker instead of a dropdown. Probe the
  live dialog before a capture run; do not assume the old selectors carry over.
- **Recapture every screenshot in the chapter.** Steps that name a function the
  screenshot doesn't show is the exact defect this rule exists to prevent.
- **Re-verify any method claim that was read off the old captures.** Rguroo's
  place in the quartile note (Tukey hinges) came from Summary Statistic output;
  whether Numerical Summaries' Q1/Q3 agree is a question the recapture answers.

Ops that legitimately sit outside the chosen function — a box plot from the Plots
toolbox, a z-score from Transform — stay where they are. The rule is about the
summary-statistic family, not about forcing every op through one menu.

## Capture automation — READ THE PLAYBOOK, do not re-derive

Chapters 2, 3, 5, 6, 7 and 8 are built and nine tools are automated. The recurring
patterns are written down in **`_build/CAPTURE_PLAYBOOK.md`** — classification
(public / login-gated / desktop), persistent profiles, element-vs-viewport
screenshots, the keyboard and typing traps, fresh-per-example, value
verification, wait/retry/fail, probe-then-record, and delivery. **Read it before
writing or debugging any capture script.**

The rule this exists to enforce: **when a chapter teaches something new about a
tool's behaviour, add it to the playbook and apply it to the other functions —
never start over.** Re-exploring a solved problem is the failure mode, and it has
cost real days.

The four that catch people most often:

- **`insert_text`, not `type`, into anything editor-like.** RStudio auto-closes
  `(`, so key-by-key typing doubles parens on nested calls. The same reflex applies
  to any console or formula field with autocomplete or auto-pairing.
- **Screenshot the element or window, never the viewport** — otherwise the shot
  depends on window size and DPI.
- **Fresh per example.** Reusing a dataset or a dialog is how a previous example's
  value ends up in this example's screenshot.
- **Verify the value AND the picture.** A correct computed value does not prove a
  correct screenshot — a stale window repaint passes every programmatic check.

## Rguroo automation — behaviour that holds for EVERY function

Rguroo is one SmartGWT app. What is learned driving one of its dialogs applies to
all of them. **Read this before automating any new Rguroo function; do not
re-derive it per chapter.** The per-chapter specifics live in
`_build/rguroo_auto/RGUROO_CH3_RUNBOOK.md` — this is the part that transfers.

**First: there are two rigs. Check which one already does your job.**

| Rig | Drives | Output mechanism |
|---|---|---|
| `_build/rguroo_capture.py` | Probability Calculator, Inference dialogs (ch5–ch9) | server PNG at `<img class="reportImage">` in the calculator iframe — download it |
| `_build/rguroo_auto/` | dataset analyses: Summary Statistic, Numerical Summaries (ch3, ch5.1) | an HTML report in the tab body — crop it |

Confusing the two costs a day. `reportImage` is the Probability Calculator's
mechanism *only*; a dataset analysis returns `None` for it.

**SmartGWT facts, true of every Rguroo dialog:**

- **Element ids are generated per load.** Never click coordinates, never match on
  id. Drive the widget objects (`window.RG`, the `isc` API).
- **Panels and grids are often unnamed and untitled.** Identify by CONTENT —
  which grid holds the values you asked for — never by left-to-right position.
  Hidden grids overlap visible ones, so "the next one to the right" must mean
  past the source's *right edge*.
- **Records hide their display value in a generated key.** No `.name`, no
  `.title`. Read the first non-internal field.
- **Checkboxes are `cls: "CheckboxItem"`, `type: "boolean"`** — testing for
  `type === 'checkbox'` silently finds zero.
- **Titles are not unique** within a panel. `itemByTitle` returns the first match.
- **Typos are load-bearing**: match the app's own string ("Continous").

**An analysis is an OBJECT you add, then configure.** Rguroo refuses to run while
any added object is unconfigured, and the refusal names the *first* offender, not
the one you just touched — so a leftover from an earlier run blocks a
correctly-configured new one. Consequences: one fresh dialog per example, and add
only when none exists rather than blind-clicking `+`.

**Verify the right thing happened, not that something happened.** "A row
appeared" passed while the wrong record had been moved. Check the value you asked
for is present.

**Keep the robustness patterns that already work:** condition-based
`wait_until(page, "<js predicate>")` rather than fixed sleeps; retry loops that
re-check the state stuck; `RuntimeError` never `SystemExit` (the latter inherits
`BaseException` and escapes the per-example `except Exception`, killing the run);
and a transcript file so a failed run is read off disk.

**Adding a new Rguroo function to any chapter:** probe it once, record the field
names and option list in a map file next to the rig (see
`rguroo_univariate_map.py`), and note anything that contradicts the list above.
That map is the deliverable — the next chapter reads it instead of probing.

## NO CLAIM WITHOUT A VERIFIED SOURCE (BINDING — author's rule, restated 2026-08-23)

**A conclusion requires a source. "I looked and did not find it" is not a
source.** Before writing that a tool cannot do something, or that a control does
not exist, or that a field is inert: search the vendor's documentation. A web
search costs seconds. Guessing costs a wrong claim in shipped material and, on
2026-08-23, cost four of them in one day.

The rule below this line was already written, with three corrections on the
record, and was broken four more times that same afternoon. Writing it down is
evidently not enough, so here is the check in the form it needs to be used:

> Am I about to say a tool *cannot*, or that something *does not exist*?
> Then name the source. Not the menu I opened — the DOCUMENTATION I read.

The four, all Rguroo/JMP chapter 2, all corrected by the author within minutes:

| I wrote | What was true | What found it |
|---|---|---|
| the histogram binning controls "are not there" | `I521`, `RK3`, `RK4`, `R344` — all present, all UNTITLED, so title searches missed them | a screenshot |
| the Scatterplot has no line-graph control | `B141`, a checkbox plainly TITLED "Line Graph", in the dump I had already taken | a screenshot |
| "Rguroo cannot write 12.5% and this is settled" | `Digits` counts SIGNIFICANT FIGURES; 3 prints 12.5% | the vendor's own tutorial video |
| JMP's stem-and-leaf split "has no control, there is nothing here to turn" | JMP documents a **Split** option; whether it is in this version is STILL OPEN | one web search, which I only ran when told to |

The shape is identical every time: a search of ONE place comes back empty and
the emptiness gets written up as a property of the product. Two of the four were
contradicted by evidence already in my own hands — the probe dump, the earlier
screenshot.

**When a search comes back empty, the finding is "not found by this method".**
Say that. It is a true statement, it is useful, and it does not have to be
retracted later.

**AND OBSERVATION IS NOT A SOURCE.** Watching the app do something tells you
what happened once, on this data, in this version, with these settings. It does
not tell you what the control MEANS, whether the behaviour is general, or
whether a different setting would change it — and every one of the four above
was a conclusion drawn from watching rather than from reading.

`Digits` is the clearest case. It was set to 1, the labels did not change, and
that observation was written up as "the field is inert; Rguroo cannot write
12.5%". The observation was accurate. The conclusion was wrong twice over:
`Digits` counts significant figures, so 1 genuinely cannot move 12 — the field
was working exactly as documented, and the experiment could not have shown
anything else.

So: a capture settles **what a tool printed**. Only documentation settles
**what a control does**, **why it did that**, or **whether it can do otherwise**.
Do not promote the first into the second.

## Capability claims — never say a tool "cannot" from prose alone

Every claim that a tool lacks a feature carries a `tool_docs` citation to the
vendor's own documentation. Two corrections are already on the record, and both
were the same mistake:

- **Rguroo permutations (BEG ch4).** Nearly shipped "Rguroo cannot compute a
  permutation." It can — via the Desmos calculator in its own toolbox (§28.1–28.3).
- **Rguroo mode (ch03, fixed 2026-07-28).** Shipped "no mode output at all."
  Rguroo reports the mode in **Analytics › Numerical Summaries › Univariate ›
  Mode**; only the Data toolbox's *Summary Statistic* lacks the checkbox. The same
  dialog also offers **Population Std. Dev.** and **Population Variance**, so the
  panel telling students to hand-convert the sample SD was wrong too.

**A CAPTURE IS EVIDENCE.** Corrected 2026-07-28, after I flagged four ch03
claims as "uncited" and three of them turned out to be visible in our own
screenshots. What a tool PRINTS is observable, and a shot we took is *stronger*
evidence than a vendor page. "SPSS prints two quartile rows" was sitting in
`spss_shots/ex_3_3_5_output.png` the whole time.

The citation rule exists for claims of **ABSENCE** — "tool X cannot do Y" —
which no single screenshot can establish, because not seeing a feature is not
evidence it is missing. Split the two:

| Claim | What settles it |
|---|---|
| "SPSS prints two quartile rows" | the capture |
| "Explore reports the IQR directly" | the capture |
| "Rguroo has no mode" | vendor docs — and it was WRONG |
| "Excel's chart cannot take a summary" | vendor docs |

`tool_docs` entries with an empty `url` are capture evidence; `cite()` renders
them as plain text since there is nothing to link. Do not flag an observable,
captured behaviour as uncited — cite the capture, and name the file.

And note what a capture does NOT cover: the same two SPSS shots show no box
plot, so "its box plot flags outliers from a Tukey-hinge box" stays open.

The trap both times: **the guide's prose describes a function without enumerating
its options.** Rguroo's §7.3 never lists the Univariate checkboxes — they are
legible only in Figure 7.4. "Not mentioned in the text" is not evidence of absence.
Before writing that a tool cannot do something:

1. Open the figure, or the dialog itself, and read the actual option list.
2. Scope the claim to the FUNCTION, not the product — "Summary Statistic has no
   Mode checkbox", never "Rguroo has no mode".
3. Lead the panel with the function that ANSWERS the question. If Numerical
   Summaries gives the population SD directly, do not send the reader to Summary
   Statistic's sample value plus a conversion.

A third correction, same mistake, different shape — **ch03 3.3.6, 2026-07-28.**
The box plot panels assumed every tool needs raw observations. **R does not:**
`bxp()` draws straight from a five-number summary, and its manual page is titled
"Draw Box Plots from Summaries". The example had shipped with no tool answering
the question the book asked, because nobody looked for the summary-input
function. Search for it before writing "this tool cannot".

## When the example gives a SUMMARY and asks for a PLOT

An example that prints a five-number summary and asks for a box plot cannot be
built by most tools, and the panels will quietly imply otherwise unless you make
them say so. It also needs a dataset invented for it, and inventing one has two
traps: quartile methods disagreeing, and the summary implying an outlier the
lesson has not taught yet.

**Read `references/SUMMARY_ONLY_EXAMPLES.md` before building one.** It carries
the verified per-tool table, the plateau technique for a dataset every quartile
method agrees on, the 1.5*IQR fence check, and the capture traps.

The two headlines:

- **Put each quartile on a PLATEAU of identical values** spanning every position
  a method could land on, so exclude-the-median, Tukey hinges and interpolation
  types 6 and 7 all return the same value. Verified across five tools.
- **Check the fences.** If the book's own five numbers put a value outside
  Q3 + 1.5*IQR, every default box plot marks it as an outlier. **Do not switch
  outlier display off to hide it** — that shows students a plot they cannot
  reproduce. Change the data or explain the point.

## Frame + layout (locked, non-negotiable)

- **DO NOT measure a box and design to it. Width is FLUID.** This section has now been
  wrong three times — 712 × 418, then 700 × 414, then "MEASURED: `section.gt-box` =
  534 × 496, design to 518 wide". Every one of those was a single snapshot of a container
  whose width depends on where the widget sits and how wide the reader's screen is. There
  is no correct number to measure, which is why measuring kept producing a new wrong one.
- **Standard width (Aug 2026):** **740px**, the same number CYU and Interactives
  take, so the three families line up when a student meets them in one lesson. It is
  a target, not a ceiling. The widget still shrinks below 740 where the container is
  narrower — **608px** inside a tab block, phone width from a QR code — but 740 is
  what it is built to reach.
- **What the widget actually meets (Aug 2026):** **740px** standalone is the maximum;
  **608px** inside a tab block (the usual case — the OT widget is the third tab beside
  Tables and TI-83/84); phone width when opened from a printed **QR code**. **Learn
  governs the real width, not GT** — GT is the authoring tool, Learn is where students
  read it, and the Learn column itself moves with viewport width.
- Outer `#hw-otech`: `max-width:740px; min-height:480px; display:flex; flex-direction:column;
  overflow:hidden`. **`min-height`, not `height` (corrected 2026-08-27).** The author
  confirms the embed frame is flexible, so a fixed `height` is a defect rather than a
  constraint to design around: it cannot grow, so enlarged type, a long Minitab panel or
  browser zoom clips instead of expanding. This was the rule that pushed the tool-bar
  label and screenshot caption down to 11px, below the 12px floor, in all 60 Ch 3/5/6
  files. **Consequence to know:** with `min-height` the widget grows instead of scrolling
  `.panels` internally. That is the intended behaviour on a flexible frame; if a
  particular embed is ever pinned to a fixed Dimensions height again, that one will need
  the height raised to match. **740 is the standard width and it IS the target** (corrected Aug
  2026; this line used to read "a CEILING, never a target"). The widget is a block
  element, so it fills whatever its container grants and never overflows. Do not set a
  fixed `width`.
- **Width budget:** −8 frame padding. The chip row is the binding constraint, not the
  screenshots: eight chips at `12.5px / 4px 9px` need ~462px, so they fit on one row from
  ~470px up and wrap to two rows below that. Wrapping is normal reflow on a phone, not a
  defect. Screenshots cap at **500px**.
- **Height budget (480):** −16 padding −26 chip row −10 `.panels` margin =
  **~428px of scrollable panel**. The Excel two-method panel fits without scrolling.
- **GT's Embed Media block DOES expose height now.** The old claim here — "renders in a
  fixed box and **ignores height fields** / postMessage resize" — is retired. The block has
  a **Dimensions** control (Width × Height + Apply). Height is settable; 480 is a choice,
  not a constraint. If you raise it, the CSS `height` and the GT Dimensions height must
  agree, or you get white space or a double scrollbar.
- **The collapse breakpoint must stay below the working width.** `@media (max-width:420px)`,
  NOT 520px. At 520px the rule fires at normal size, setting `height:auto; overflow:visible`,
  which makes the whole GT frame scroll instead of the panel area — the exact failure the
  fixed height exists to prevent. It is now only a no-JS fallback; the standalone rule below
  is what actually handles small screens.

## The 480px box in GT is an AUTHORING artifact — confirmed on the deployed host

Checked 2026-08-22 against the live Azure static app, and the author confirmed
the deployed Learn screen is **not clipped**.

What was seen in GT: content cut off at "Sources", an inner scrollbar, and
empty frame below it — all at once. That looks like a bug and is not one.

Why: the widget decides its own mode.

    if (window.self === window.top) { root.classList.add('standalone'); }

Opened at its own URL — which is how the deployed page is reached — it is NOT
framed, so `.standalone` applies, `height:auto; overflow:visible` wins, and the
whole panel renders at full height. That is the deployed behaviour and it is
correct.

Inside GT's Embed Media block it IS framed, so `height:480px; overflow:hidden`
applies and `.panels` scrolls internally. If the GT Dimensions height has been
raised above 480 without raising the CSS, you get the white space AND the inner
scrollbar together. The two numbers must agree — but only for authoring
comfort; it does not affect what ships.

**Do not "fix" this by setting `height:auto` on the embedded path.** The fixed
height is what keeps the tab embed from growing unboundedly.

### A caveat if a host ever DOES size from the posted height

`postHeight()` measures `root.getBoundingClientRect().height + 12`, and when
framed `root` is the element pinned to 480px — so it posts ~492 for every
panel, however long. A host that sizes from `hw-resize` would therefore just
reproduce the 480 box. Nothing depends on this today (the deployed page is
standalone), but if a framed host is ever introduced, measure the CONTENT --
`.panels` scrollHeight plus the chrome -- not the shell.

## Standalone (QR) vs embedded — height must adapt, and width can't tell you which

A widget is reached **three** ways, and a fixed height is right for exactly one:

| Context | Frame | Correct height |
|---|---|---|
| Embedded in the GT / Learn iframe | fixed height | `height:480px`, `.panels` scrolls inside |
| Opened standalone from a printed QR | none | `height:auto`, the page scrolls once |
| Opened from a **section QR**, via `BEG4_Examples_Finder.html` | the Finder's modal iframe | the Finder sizes the frame from the height the widget posts |

The third row is easy to miss, and it is the path the printed **section QR** takes:
`Sections/chNN/Section_x.y.html` → the Finder → the widget in a **modal iframe**.
`window.self===window.top` is false there, so `.standalone` does not apply and the
widget cannot size itself — **the embedder has to listen.** See below.

**Detect the frame, not the screen size.** Ship both:

```css
#hw-otech.standalone{height:auto;overflow:visible}
```
```js
if(window.self===window.top){var _so=document.getElementById('hw-otech');if(_so)_so.classList.add('standalone');}
```

`window.self===window.top` means "not in an iframe", which is exactly the QR case.

**Why not a width breakpoint.** The symptom that exposed this: an iPhone **Pro Max (430px)**
showed white space below the content plus an inner scrollbar, while a standard iPhone
(~390px) rendered correctly — because 390 falls under `@media (max-width:420px)` and 430
misses it by 10px. Raising the breakpoint only moves the guess, and it cannot go high
enough to cover tablets without also firing on the 608px tab embed, where `height:auto`
would push content past the iframe and clip it (iframes do not grow to their content).
Screen width is a proxy for the real question. The iframe check answers it directly and
needs no number.

### GT auto-resize message (Dec 2026) — every widget sends it

GT's note "Auto-resizing widgets in the HTML pattern" (2026-12-03): the GT page
listens for `{type:'widget:resize', height}` and may send `{type:'widget:request-height'}`.
GT built it for the **HTML pattern** only. Our widgets sit in **Embed Media**
blocks (live link to the Azure site), which still use the Dimensions height (tested
live 2026-12-03: widget reported 622, Embed frame stayed 480; the HTML pattern did
resize, 164 -> 365 -> 164). Hala asked GT for the same listener in the Embed block, so
**every widget carries the GT block now**, ready for when GT ships it.

The block is the last `<script>` before `</body>` (`assets/skeleton.html` has it; the
OT generator writes it). It is one shared text, kept by
`hawkes-interactive-html/scripts/add_gt_autoresize.py`
(idempotent; run it on any widget built without the block). Inside a frame only, it:
- sets `html,body{height:auto!important;min-height:0!important}`. Inside a frame that
  is sized to the content, `min-height:100vh` / `height:100%` mean "the frame", so the
  page could grow but never shrink, and GT would read back its own frame height;
- posts `widget:resize` with GT's measure, `Math.ceil(document.documentElement
  .getBoundingClientRect().height)`, with **no padding** (the +12 our Finder message
  adds would make a listening frame creep taller on every round), on load, on every
  size change (ResizeObserver on `<html>`) and when GT sends `widget:request-height`.

Keep the `hw-resize` / `hwExplorer` posts as they are: the Finders read those.
Do not set the GT block's Dimensions height to anything special: it is the start
height and the fallback, not a cap (GT caps at 20,000 px).

### The Finder modal must listen (Aug 2026)

`.standalone` covers the direct-QR case only. Inside `BEG4_Examples_Finder.html` the
widget is framed, so it stays at `height:480px` and the Finder decides what the
student actually sees. The Finder was pinning that frame to **432px** — 48px shorter
than the widget — and to `calc(100dvh - 128px)` under `max-width:820px`.

Every OT widget already posts its height:

```js
window.parent.postMessage({type:'hw-resize', height: v}, '*');
```

so the fix is on the embedder, not the widget:

```js
window.addEventListener('message',function(ev){
  var f=$('eframe');
  if(!f||!ev.source||ev.source!==f.contentWindow) return;
  var d=ev.data; if(!d||typeof d!=='object') return;
  var h=(d.type==='hw-resize'&&d.height)||(d.hwExplorer==='height'&&d.value)||0;
  if(h) f.style.height=Math.max(floor,Math.ceil(h))+'px';
});
```

Floor is the desktop CSS number (432 here) above `820px` and **0** on mobile; clear
`f.style.height` on open so one widget's height does not leak into the next; and give
the modal `.emhead{flex:0 0 auto}` + `.embody{flex:1 1 auto;min-height:0}` so a tall
frame scrolls under a pinned header instead of shoving it off screen.

**The sheet must hug the frame:** on mobile `.embox` is `height:auto;max-height:100dvh`,
**not** `height:100dvh`. Locked to `100dvh` the sheet is full screen whatever is inside
it, so any widget shorter than the phone leaves an empty band — the same band on every
widget, since only the content varies. Do not "fix" that band by flooring the frame to
fill the sheet; that just recolours it from the `.embody` grey to the frame's white.

### The 420px breakpoint does not survive being framed (Sep 2026)

The paragraph above used to end by claiming the widget's own `@media (max-width:420px)`
fallback puts it in `height:auto` inside the modal, so the posted height is always the
true content height. **That is wrong, and it cost three rounds of fixes.**

Inside the modal the frame is not the phone. It measures about `deviceWidth - 18`
(the `.embody` padding and the frame border), so:

| Device | Device width | Frame width | `max-width:420px` |
|---|---|---|---|
| iPhone 15 / 14 Pro Max | 430px | ~412px | fires — widget flows |
| **iPhone 16 Pro Max** | **440px** | **~422px** | **misses — widget stays clamped at 480px and clips** |

On the 16 Pro Max the widget is clipped *and* reports 480px, so no amount of sizing the
frame from the outside can help. `.standalone` cannot rescue it either, because
`window.self===window.top` is false inside the modal.

This is the same 10px trap recorded above for the standalone case, recurring one level
in — and the lesson generalises: **a width media query inside a frame is measuring the
frame, not the device.** Raising the number just relocates the guess.

The Finder and its widgets are same-origin, so stop guessing and unclamp the widget
directly, then measure it:

```js
function flowFrame(){
  var f=$('eframe'); if(!f) return 0;
  var d; try{ d=f.contentDocument; }catch(e){ return 0; }   // cross-origin: give up
  if(!d||!d.documentElement) return 0;
  if(!d.getElementById('hw-finder-flow')){
    var st=d.createElement('style'); st.id='hw-finder-flow';
    st.textContent='#hw-otech{height:auto!important;overflow:visible!important}';
    (d.head||d.documentElement).appendChild(st);
  }
  return Math.ceil(d.documentElement.scrollHeight)+4;
}
$('eframe').addEventListener('load',function(){
  var h=flowFrame();                      // unclamp FIRST, then measure
  if(h) setFrameHeight(h); else applyFrameHeight();
});
```

Scope the injected rule to `#hw-otech`. It is the only widget root carrying a fixed
`height`; Interactives and CYU use `min-height` and already flow, so the selector
simply does not match them. Do not broaden it to `[id^="hw-"]` — that would also
unclamp inner elements whose fixed height and `overflow` are deliberate.

Measuring on `load` also covers a widget that posts late or never. Keep the
`message` listener for changes *after* load — a CYU Technology Instructions popup
posts a taller height on open and shrinks back on close.

On desktop the widget stays at its intended 480px — the Finder just stops cropping it.

**Testing this needs a specific width, so it will not show up by accident.** Reproduce
in DevTools at **440 × 956** (16 Pro Max) *and* **430 × 932** (15 Pro Max). If only one
of the two looks right, the breakpoint is still deciding the outcome and it is not
fixed.

**Do not "fix" this by editing the 130 built widgets.** `build_finders.py` only
rewrites each Finder's `EXAMPLES` manifest and `WIDGETS` map and preserves the
shell/UI, so the listener lives safely in the Finder HTML and survives a rebuild.

### A frame 5px short is a MOBILE bug, not a rounding error (Aug 2026)

The clamping fix above lands the widget at very nearly the right height, and
"very nearly" is not good enough. **The frame must be at least as tall as the
widget's DOCUMENT, or touch scrolling dies on iOS.**

The mechanism, because the symptom does not look like a sizing problem at all:
if the frame is even a few px short, the iframe's own document has a small
scroll range. A touch that lands on the widget goes to THAT document first. It
consumes the swipe, scrolls its ~5px, hits its end — and the momentum does
**not** chain out to `.embody`. The student swipes again, gets another 5px of
nothing, and reports the widget as "stuck" or "fixed in place". Reported by the
author as *"I have to keep trying to scroll down."*

Measured on the deployed 2.3 widgets, all eight tool panels, both test widths:

| | frame set to | document needs | short by |
|---|---|---|---|
| Excel | 818 | 823 | 5px |
| Minitab | 1053 | 1058 | 5px |
| Desmos | 603 | 609 | 6px |

Two causes stacking, and BOTH must be fixed:

1. **The posted height measures the wrong thing.** The widget posts
   `root.getBoundingClientRect().height + 12` — the ROOT element, while the
   DOCUMENT runs 4-6px taller. The `message` listener then overwrites
   `flowFrame()`'s correct document measurement with the smaller posted value,
   so the load-time fix is undone a moment later by the resize handler.
2. **`#eframe` is `box-sizing:border-box` with a 1px border.** Setting
   `height:820px` yields an 818px content box, eating 2px of any cushion.

**The fix is a convergence loop, not a bigger constant.** A fixed `+N` is
another guess of the kind this section keeps retiring:

```js
var FRAME_CUSHION=24;
function fitFrame(){
  var f=$('eframe'); if(!f) return;
  var d; try{ d=f.contentDocument; }catch(e){ return; }
  if(!d||!d.documentElement) return;
  for(var i=0;i<4;i++){
    var over=d.documentElement.scrollHeight-f.clientHeight;
    if(over<=0) break;
    f.style.height=(f.offsetHeight+over+FRAME_CUSHION)+'px';
  }
}
```

Call it at the end of `applyFrameHeight()`, so EVERY path (load, posted height,
resize, orientation) converges. It only grows, and only while overflow exists,
so a widget whose `html/body` is `height:100%` measures zero overflow and
nothing happens — no runaway. The loop guard caps a pathological case at 4.

**Also observe the frame, not just `load`.** Images and web fonts land after
`load`, and a CYU Technology Instructions popup grows its panel later still;
measuring once leaves those short again, which is the same bug back. A
`ResizeObserver` on the iframe's `documentElement` calling `fitFrame()` covers
it. Re-observe on every `load` and disconnect the previous one.

**Applies to all THREE finders** — Other Technologies, Check Your Understanding,
and Interactives carry identical height code, so patch all three. The patch sits
after the `WIDGETS` map, so `build_finders.py` preserves it.

**Verifying: `residualScroll` must be 0, and re-running must not grow.** The
check that matters is `documentElement.scrollHeight - iframeWindow.innerHeight`
per panel — 0 on every one — plus calling `fitFrame()` three more times and
confirming the height does not change. A frame that keeps growing on repeat is
the `height:100%` feedback loop, and the "only while overflow exists" guard is
what prevents it.

**A desktop browser CANNOT reproduce this**, at any emulated width. A mouse
wheel over an iframe DOES chain to the parent scroller; touch does not. Device
emulation gets the layout right and the input model wrong, so the frame maths is
the thing to verify programmatically — the final confirmation has to be a real
phone.

### The full-screen sheet on a short panel is CORRECT — do not "fix" it

Checked and retracted, Aug 2026. `.embox` was reported as locked to the viewport
because `getComputedStyle` returned `height: 932px` on a 932px screen. It is not
locked: `height:auto; max-height:100dvh` is working, and `getComputedStyle`
returns the USED height, so a panel whose content genuinely exceeds the screen
reports exactly the viewport height and looks identical to a lock.

Measured across all eight panels at 430x932: grey below the frame was **0px on
every panel that fits**, and the sheet reached full height only on the three
that genuinely overflow (Minitab, Rguroo, Hawkes). The sheet hugs the frame
exactly — `sheet = emhead + frame + 16` to the pixel.

The lesson is the one already written above under NO CLAIM WITHOUT A VERIFIED
SOURCE, in a new costume: **a computed value read in one state was promoted into
a property of the CSS.** Before reporting that a rule is being overridden, read
it in the state where the rule would actually be visible — here, a SHORT panel.

**The script line lives in every chapter's builder.** `build_ch03/5/6/7_otech.py` carry
their own inline `script='''...'''` block and each needs the line. `build_ch5_1` delegates
to ch03, and `build_ch04/08/09` lift the script out of `build_ch7_otech.py` at build time
(they reference an `otech_widget.js` that does not exist in the repo and fall back). So
patching ch03/5/6/7 covers all eight chapters — but verify by replaying the lift, and note
that renaming ch7's `script='''` marker silently breaks three chapters.
- **Prompt + chip row are pinned** (`flex:0 0 auto`). The **panel area scrolls**
  (`.panels{flex:1; min-height:0; overflow-y:auto}`) so the tabs stay visible and the GT
  frame itself never scrolls.
- **No visible top line at all.** The prompt/answer/question line is removed entirely -- the
  question is already shown above the widget in the GT lesson, and the answer sits on each panel's
  `Result:` line, so a top line just wastes the short frame. The widget starts directly at the
  chip row. (The full description still lives in the sr-only `<h4>` for screen readers; drop the
  `.prompt` `<p>` from the template AND `prompt` from the format tuple.)
- **Chip row: no "Show:" label, all tools on one line, no box.** Just the tool chips (Excel,
  Desmos, Minitab, R, Rguroo, SPSS, JMP, Hawkes) with compact `.chip` padding so all eight fit one
  row. The `.bar` is transparent (no grey fill or border) and `#hw-otech` has `background:#fff`, so
  the widget blends seamlessly into the white GT box (only the white chip pills show).
- **Prose font is Times New Roman.** `.prompt/.lead/.steps/.result` use
  `"Times New Roman",Times,Georgia,serif` to match the GT lesson body text; the chips and the
  green tool-header badges stay system-ui (they are widget UI, not prose).
- **Screenshots are click-to-enlarge.** Clicking any `.shot img` opens it FULL-SIZE in a new
  browser tab (dark backdrop + an "x Close" button that calls `window.close()`). A new tab is the
  ONLY way to beat the embed's fixed frame -- an in-iframe overlay (`position:fixed`) is clipped to
  the frame and just fills it. If a browser blocks the pop-up, it falls back to an in-frame
  overlay (closable via x / Esc / clicking the backdrop). The handler lives in the widget's inline
  script inside `build_ch<NN>_otech.py` (attached to `.shot img` after the Dialog/Output toggle).
  A click handler alone fails a keyboard student: `ot_zoom.py` (in the build path) wraps each
  picture in `<button class="zoom">` so Tab reaches it and Enter/Space opens it, and moves focus
  to the overlay's Close and back -- see the 6.2.10a review section.
- **The Desmos VIDEO is ALSO click-to-enlarge, but via the in-frame overlay ONLY (never a new
  tab).** A multi-MB `data:video/mp4` URI inside `window.open`+`document.write` is unreliable
  and pop-ups are often blocked inside the CMS iframe, so `.shot video` gets its own overlay:
  a fixed dark backdrop with a `<video autoplay loop muted controls playsinline>` clone,
  closable via x / Esc / backdrop click; `closeV()` must `pause()` + `removeAttribute('src')`
  + `load()` or the hidden video keeps playing. Set `cursor:zoom-in` + a "Click to enlarge"
  title on the inline video. The handler is a self-contained IIFE inserted just before
  `function postHeight(){` in the widget script (see `_build/` patcher usage in the repo).
- Each panel is **stacked**: instructions on top (`.steps-col`); the Excel panel adds a
  screenshot centered below (`.shot`). The Excel, Desmos, R, Minitab, Rguroo, and SPSS panels carry
  the `.shot` block; the remaining panels (JMP, Hawkes) omit it and are
  instructions only. (Side-by-side squished the text; a height-capped stack shrank
  the image — stacked + scroll is the answer.)
- **Minitab's, Rguroo's, AND SPSS's screenshots are a Dialog/Output toggle.** Each tool's two captures
  sit in a `.mtwrap` with a `.mttoggle` pill row (`.mttab` buttons `data-mt="dlg"|"out"`) that
  shows/hides the two `.shot.mtview` images (`data-mtview`). JS toggles display + `aria-selected`
  and calls `postHeight()`. The toggle CSS lives in the shared `style_block.css`
  (`.mttoggle/.mttab/.mtview`), so ch5/ch6/ch7 all pick it up — and Rguroo reuses the exact same
  classes/markup as Minitab, so the one toggle script drives both panels independently
  (each `.mttab` scopes to its own `.mtwrap` via `closest`). Two tall images in one frame got
  cut — the toggle is why (one image visible at a time). The toggle must ALSO be a real tab set
  (`role="tab"` + `aria-controls`, each view `role="tabpanel"`); `ot_zoom.py` adds this at build
  time. `aria-selected` on a plain button announces nothing -- see the 6.2.10a review section.
- Screenshot display: `img{max-width:500px; width:100%; margin:0 auto}` — "big but not
  extreme."
- Keep the `postMessage` `hw-resize` (helps a Custom-HTML/iframe embed that listens) but
  never rely on it for the GT Embed block. The GT block (`widget:resize`) is also
  required; see "GT auto-resize message (Dec 2026)".

## Screenshots (the part that bites)

- **All eight carry a capture now; Desmos's is a LIVE MP4.** The widget ships
  `Example_X.Y.Z_xl.png` (Excel), an inline live-session MP4 for Desmos (see the Desmos
  pipeline bullet), `Example_X.Y.Z_r.png` (R), and — for Minitab, Rguroo, SPSS and JMP — a
  `_dialog.png` + `_output.png` pair (plus a combined `<slug>.png`). Hawkes ships a single
  `<slug>.png` of the calculator panel, and `<slug>_f<N>.png` + `<slug>_frames.json` where one
  example needs several frames (3.1.6's four districts).
  **This bullet used to end "JMP/Hawkes get no capture", which stopped being true when
  `jmp_shots_capture.py` and `hawkes_shots.py` / `hawkes_shots_ch03.py` were written — ch3 and
  ch4 have shipped real captures for both since.** Reach for the drawn mock
  (`scripts/other_technologies_mock_screenshots.py`) only where no driver covers the example
  yet; do not assume a tool is uncaptured because this list once said so.
- **The ToolPak capture is its own path**: spec `toolpak_ch<NN>.csv`, driver
  `excel_toolpak_shots.py`, runner `Capture Excel ToolPak Ch3 (double-click me).bat`. Its
  `highlight` column names the output rows to fill and bold, so a mean question highlights
  only the Mean row. See `hawkes-tech-capture-excel` for the spec and the two traps
  (add-ins do not load in a COM automation instance; `Descr` takes five arguments).
- **Regenerating captures (content repo).** Excel has an OFFLINE generator + per-chapter CSV
  under `_build/`: `excel_func_shots.py` (`functions_ch<NN>.csv`). Rerun it to rebuild
  `excel_shots/`, then `build_ch<NN>_otech.py` inlines them. **Desmos is the live-session
  video pipeline (next bullet); R, Minitab, and Rguroo are LIVE browser captures — see their
  bullets below.**
- **Desmos: the LIVE-SESSION VIDEO pipeline (the 2026-07-23 standard).** Per chapter, author
  a spec CSV `desmos_ch<NN>.csv`: EXPRESSION rows are `slug, lines, note` (plain Desmos
  syntax, ` | `-separated lines); CURVE rows are `slug, mu, sigma, mode, lo, hi, area, note`
  with mode `left|right|between|outside|invleft`. A generator converts the spec into an
  ACTIONS CSV (`newline | type:... | enter | additem:table | cell:.. | key:.. | expand:.. |
  bounds | wait:..`) consumed by `_build/desmos_live_shots.py` (Playwright + the Desmos API
  in full chrome; synthetic cursor with click-ripple; frames ~14 fps). Then
  `_build/convert_live_videos.py` (pip `imageio-ffmpeg`; run with `python -m pip`) turns the
  full-res `.gif.orig` masters into `<slug>.mp4` + `.mp4.b64.txt` (~50x smaller), and
  `_build/embed_live_videos.py` swaps each widget's Desmos media for the `<video>` embed.
  All three are resume-safe. HARD-WON TYPING RULES (each cost a re-record — do not relearn):
  1. After every typed `_N` subscript or `^N` exponent that is NOT followed by `=`, emit
     `{right}` (ArrowRight) or MathQuill traps the rest of the formula inside it.
  2. A typed `/` builds a fraction whose denominator GRABS everything after it — emit
     `{right}` to exit before typing `+ ...`, or restructure into helper lines.
  3. `r` (polar) and `t` (parametric) are RESERVED — use `k`, `t_1`. Typing `sigma` does
     NOT convert to a greek sigma in the embed (it becomes an undefined multi-letter
     variable) — use `s_1`, `s_2` and say so in the step text.
  4. Shade one-sided regions with ONE-SIDED restrictions — `{x<a}` / `{x>a}` — never a
     viewport-edge lower bound (a `{-4<x<-4.01}` inversion once shaded nothing); widen the
     viewport when a boundary sits at/past mu +/- 4 sigma so the sliver is visible.
  5. Tables: type ROW-WISE (`x Tab y Enter Shift+Tab`); extra literal columns and
     post-table model lines go in via `Calc.setExpression` (raw setState kills the plot);
     force focus after clicking a blank line (a synthetic click alone does not give Desmos
     keyboard focus).
  6. `ttest(m)` renders the Inference sections — click open ONLY the section the op
     teaches, and re-pin `setMathBounds` AFTER any section click (clicks can re-zoom).
  7. Long ops need taller frames (per-row `vh`) so every step stays on screen — students
     must be able to read the whole panel in the final hold.
  Verify every recording against a hand-computed value (keep it in the CSV `note`); the
  rig prints a `state:` line of what actually landed in the calculator per recording.
- **R is a LIVE RStudio capture via Posit Cloud -- real console, not drawn.** `_build/r_capture.py`
  (Playwright, persistent `.posit_profile/` login) reads `r_ch<NN>.csv` (columns `slug, cmd, note`;
  `cmd` = plain R, e.g. `pnorm(1.45)`, `qnorm(0.7357)`, `dbinom(6,10,0.5)`). RStudio is a server
  IDE, not a plain web page, so the script drives **posit.cloud's browser RStudio**; the console
  lives in a CROSS-ORIGIN iframe (`<id>.app.posit.cloud`). Per example it focuses the console,
  `Ctrl+L` clears it, then **`page.keyboard.insert_text(cmd)` -- NOT `type()`** -- pastes the
  command, presses Enter, waits, and screenshots. The `insert_text` rule is critical: typing
  key-by-key triggers RStudio's auto-close of `(`, doubling the parens on nested commands like
  `1 - (pnorm(2.5) - pnorm(-2.5))` and yielding `Error: unexpected ')'`; `insert_text` pastes as
  one event so no auto-close fires. The shot is a `page.screenshot` clip derived from the iframe's
  bounding box (menu bar + Console tab header `R x.y.z . /cloud/project/` + the `> cmd` /
  `[1] result`), so it reads clearly as RStudio, displays big, and is window-size independent (no
  tight trim -- the menu/header context is wanted). Writes `<slug>.png` (+ `<slug>.b64.txt`) into
  `r_shots/`. R is a SINGLE screenshot (one command, one value) -- no Dialog/Output toggle. Runs
  on Windows via `Capture R (double-click me).bat`: sign in to posit.cloud, OPEN your RStudio
  project so the console shows, press Enter, and it captures every example then rebuilds. The old
  drawn `r_console_shots.py` is kept only as an offline fallback.
- **R that PRINTS A PLOT needs the `extra_h` column, and a graph needs the plot rig instead
  (settled ch2, 2026-08-21 - do not rediscover either).** Two traps, both already paid for:
  1. **`stem()` output is cut off at the default height.** The console clip is `178 + extra_h` px
     and the estimator counts what the COMMAND looks like, never what R PRINTS (playbook 16c), so a
     one-line `stem()` that prints fifteen rows comes back showing three. Set `extra_h` from the
     STEM COUNT: roughly `20 * (stems + 4)`. Confirmed working values - a 4-stem plot `180`, a
     12-stem plot `380`. Any `table()`, `summary()` or `stem()` row wants the same treatment.
  2. **`scale` is PER EXAMPLE, and R's default is right about a third of the time.** `scale`
     multiplies the plot length: `2` roughly doubles the rows (splitting each stem), `0.5` halves
     them (merging). R picks the default from the data's range and n, so THREE examples in one
     section came out three different ways (all captured 2026-08-21, chapter 2):
     - **2.3.5** magnitudes, n=18 - default is exactly the book's plot
       (`47 | 13`, `48 | 2456`, `49 | 333444446`, `50 | 345`). Adding `scale = 2` split stem 49
       across two rows and broke it.
     - **2.3.3** ACT scores, n=20 - default SPLITS (`2 | 012344` then `2 | 566779`) where the
       book's primary plot is one row per stem. Needs `scale = 0.5`.
     - **2.3.4** salaries / 1000, n=30 - default gives TWO-thousand stems
       (`40 | 79`, `42 | 57902`, ...), merging 40 and 41 into one row. The example's whole
       interpretation question rests on stem 41 being EMPTY AND VISIBLE, and the default erases
       it. Needs `scale = 2`.
     So do not carry a `scale` value across examples, and do not assume the bare default either.
     Write down the row layout the book prints, capture, compare, adjust. **The Function Finder's
     generic `stem(x)` is the syntax, not the setting** - it cannot know any example's data.
- **MINITAB WEB IS NOT MINITAB DESKTOP - and the difference is a whole chapter of failed
  captures (ch2, 2026-08-22).** Eleven examples sat at 2 captures for four runs and not one
  failure was a Minitab limitation: every one was a DESKTOP name in a spec driving the WEB
  app. `Bar Chart` is a SUBMENU there (Counts of Unique Values / Function of a Variable /
  **Summarized Data in a Table**, which is the desktop's "Values from a table"); Cluster and
  Stack are ONE tile, "Clustered or Stacked", with the choice a radio pair INSIDE the dialog;
  the histogram's sub-dialog button is "Options...", not "Data Options"; the line dialog's is
  "Time Scale...", not "Time/Scale"; the fields are "Y-variable", not "Graph variables" or
  "Series". **Do not reason a web name from the desktop help.** Open the dialog in a browser
  and dump the `mssdialogs` iframe - ten minutes of that answered what four capture runs could
  not. Full table + the two silent wrong-chart defaults (the nesting dropdown, Order Bars By)
  in `_build/CAPTURE_PLAYBOOK.md` §17.
- **A COSMETIC STEP MUST NEVER BE ABLE TO BREAK A CAPTURE.** Chasing a chart title took that
  same chapter from SEVEN good captures to ZERO, twice in one night: once by typing into the
  worksheet's column-name row (timed out on every row), once by closing the Options panel via
  the first button named "Close" on the page - which is the GRAPH TAB's x, so the graph was
  gone before the screenshot. Wrap every post-draw nicety in try/except, VERIFY THE GRAPH
  STILL EXISTS before shooting, never address a control by a name that is not unique on the
  page ("OK" and "Close" appear on the dialog AND the window behind it), and never toggle a
  panel section that is already open - Text Annotations opens expanded, so clicking it
  COLLAPSES it. Playbook §17b.
- **SPSS: an auto-scaled axis is fixed by a CHART TEMPLATE, and both halves fail silently
  (ch2 2.2.4, 2026-08-21).** Legacy `GRAPH` has no axis-range option, so SPSS started a Pareto's
  count axis at 140 and the tallest bar read as five times the shortest. The fix is
  `/TEMPLATE="<file>.sgt"` built in the Chart Editor (set the scale minimum, then File > Save
  Chart Template). Two traps, each of which returns the OLD chart with no error at all:
  1. **Tick the template tree's CHILDREN, not the parent.** "Axes > Scale axes" at the parent
     level saves only `<setAxisScale method="linear" role="y"/>` - the axis type. Press
     **Expand All** and tick beneath it. A template that works carries
     `<setAxisInterval ... min="0.0" role="y"/>`. The `.sgt` is plain XML: grep it for that
     line before spending another capture run.
  2. **`/TEMPLATE` must be an ABSOLUTE path.** The rig writes one `.sps` per example into
     `.spss_sps/` and launches SPSS with it, so a bare filename resolves against SPSS's working
     directory and is ignored without complaint.
  Save the template with scale-axes only, so it forces the baseline and overrides nothing else.
- **PARETO: KEEP EACH TOOL'S OWN CHART, NEVER ADD A CUMULATIVE LINE (decided 2026-12-07, OT walk
  2.2 D1 = A, vertical; replaces the 2026-08-21 "no cumulative line in any tool" rule).**
  BEG defines a Pareto chart as "a type of bar graph with the bars in descending order" and prints
  no cumulative line. The panels follow what each tool does by default: Excel's Pareto, SPSS
  (Display cumulative line is ticked by default), JMP's Pareto Plot and the Hawkes Tool draw a
  cumulative-percentage line, and the panel does not tell a student to untick it. What a panel
  must never do is ADD the line where a tool does not draw it: R's `barplot`, Rguroo's Barplot and
  Minitab's bar chart with Decreasing Y have none, and none is added (the R
  `lines(bp, cumsum(counts), type="b")` syntax is removed, F62). All nine tools draw the Pareto
  VERTICAL. Decide a named chart type once for all nine tools, from the book's definition and its
  printed figure; deciding per tool is how a chapter ends up with nine pictures of eight charts.
  The R capture showed the cost of a wrong spec: `cumsum` ran to 857 while `barplot` pinned the
  y-axis at the tallest bar, 200, so the added line was clipped off-plot and only a speck showed.
  A stem-and-leaf is a CONSOLE row (`r_ch<NN>.csv`, `r_capture.py`); every other chapter-2 graph -
  pie, bar, Pareto, histogram, line - is a PLOT row (`r_graph.csv`, `r_graph_capture.py`), because
  the console is empty for a plot call. Putting a plot example in the console spec captures a blank
  pane and silently skips it.
- **Minitab is a LIVE capture, not offline.** `_build/minitab_capture.py` drives Minitab web
  with Playwright, reading `minitab_capture_ch<NN>.csv` (columns: `slug, function, distribution,
  params, value, value2`; set `value2=hi` only for a between / sum-of-tails example so it uses
  the column-of-values method). It writes `<slug>_dialog.png`, `<slug>_output.png`, and a
  combined `<slug>.png` into `minitab_shots/`. Because it needs a real browser + your Minitab
  login, it runs **only on a Windows machine**, via the double-click `.bat` files in `_build/`
  (`Capture Minitab Ch<NN>`, and `Fix Between-Tails Ch<NN>` for just the between/two-tail rows):
  each installs Playwright, does a one-time login into a gitignored `.minitab_profile/`,
  captures, then **rebuilds the widgets ON THAT MACHINE** — the Linux sandbox truncates large
  PNGs on read, so the base64 must be baked on Windows. The old `minitab_shots.py`
  reconstruction renderer is kept only as an offline fallback.
- **Rguroo is a LIVE capture driven through the SmartClient `isc` API — NOT pixel-clicking.**
  `_build/rguroo_capture.py` (Playwright, persistent `.rguroo_profile/` login) reads
  `rguroo_capture_ch<NN>.csv`. Rguroo's app has auto-generated, per-load element ids, so
  clicking fields (or coordinates) is hopeless; instead the script finds each `DynamicForm`
  by its **stable internal field name** and sets values through the app's own objects, firing
  each item's `changed` handler: `IValProp` (mode cdf/inversecdf), `IDist`
  (`norm`/`binom`/`pois`/`hyper`), `IParam1`/`IParam2`/`IParam3` (Mean/SD; or n/p; or mean
  lambda; or Success/Failures/Draws), `IType` (`Below`/`Above`/`Between`/`Outside`; `Equal`
  for a discrete pmf), `IValue1`/`IValue2`, `Include1`/`Include2` (discrete inclusive toggle:
  `Below`+Include = `<=`, `Above` without Include = `>`), `BGraph`. It captures the **DIALOG**
  by showing the input panel (native-click the toolbar's `basics2` ImgButton) and
  `page.screenshot`-cropping a clip measured live from the fields' bounding boxes, and the
  **OUTPUT** by clicking the Preview `ToolStripButton` and downloading the server PNG at
  `<img class="reportImage">` inside the calculator iframe. Writes `<slug>_dialog.png`,
  `<slug>_output.png`, `<slug>.png` into `rguroo_shots/`. Two robustness rules are baked in:
  (1) the dialog shot is taken **after** Preview so the result box shows THIS example's answer
  (not `0`/stale); (2) it retries if the first dialog frame comes back blank. Runs on Windows
  via `Capture Rguroo Ch<NN> (double-click me).bat` — sign in, open ONE Probability Calculator
  (**Continuous** for normal ch6/ch7; **Discrete** for ch5), and it captures every example then
  rebuilds. CSV columns: continuous = `slug,mode,region,mean,sd,value,value2`; discrete =
  `slug,dist,param1,param2,param3,region,value,include1`.
- **SPSS is a LIVE capture of the DESKTOP app (not web), driven by the LESSON's own answer data.**
  `_build/spss_shots_capture.py` drives real IBM SPSS Statistics with **pywinauto**, launching it
  ONCE. It writes `<slug>_dialog.png` (the filled **Transform &rsaquo; Compute Variable** dialog —
  the INPUT), `<slug>_output.png` (the Data Editor showing the answer — the RESULT), and a stacked
  `<slug>.png` into `spss_shots/`. The `.bat`s pass a `spss_capture_ch<NN>.csv`, but that file is
  used ONLY to pick the chapter number — the examples come from `spss_spec.py`. Every hard rule
  below came from a real shipped-wrong-image failure on 2026-07-15; read them before touching this.
  1. **The expression + answer are the LESSON's, via `spss_spec.py` (single source of truth).**
     `spss_spec.spec_for_chapter(nn)` parses the `EX` list out of `build_ch<NN>_otech.py` (by regex,
     so importing it — which would rebuild all widgets — is avoided) and, per example, emits the
     exact `expr` to type and the exact `expected` value(s). This is non-negotiable because the op
     determines the expression: a **right tail** (`op` `sR`/`nR`) MUST type `1 - CDF.NORMAL(z,m,s)`,
     NOT the bare CDF; `sL`/`nL` = `CDF.NORMAL`, `sB/sT/nB/nT` = `CDF.NORMAL` with TWO data rows
     (output shows both CDFs; the widget text combines them), `sinv`/`ninv` = `IDF.NORMAL(a,m,s)`
     (Target `x`). A hand-made CSV that only carried `mode=cdf` (no region) is exactly why every
     right tail shipped the base CDF (6.2.10b as 0.0853 instead of 0.9147). Never reintroduce it.
  2. **VERIFY THE PICTURE, not just the computed value.** The per-example syntax also does
     `SAVE TRANSLATE … /TYPE=CSV`; the script reads that back and compares to `spss_spec`'s expected
     value before it even screenshots. BUT a correct CSV value does NOT mean a correct screenshot —
     SPSS can compute right yet the Data Editor shows a STALE frame. So after building, ALWAYS run
     `make_contact_sheet.py <nn> output` and `… dialog`, open the sheets, and check EVERY tile's
     picture against the printed expected value. The CSV-only `spss_audit_outputs.py` is necessary
     but NOT sufficient; the frozen-frame bugs all passed the CSV audit.
  3. **The frozen-frame trap (the big one).** SPSS's Data Editor does NOT repaint the grid when only
     the computed column changed and the window isn't focused, so `PrintWindow` returns a STALE
     cached bitmap — every ch5 shot once froze on the first example's `.20508`. Before each capture,
     force a real `WM_PAINT`: `RedrawWindow(INVALIDATE|ERASE|ALLCHILDREN|UPDATENOW)` and, on retry,
     a `ShowWindow` minimize→maximize toggle. Then a hard guard: hash each output crop and if it is
     pixel-identical to the PREVIOUS example's (all lesson values are distinct, so a legit shot
     always differs) treat it as stale, repaint, and retry — and if still stale, **FAIL (drop the
     image), never force-save it.** A missing image is fine (re-run just that one, isolated, with
     `--only <slug> --force`); a wrong image is not.
  4. **FRESH per example — no dataset reuse.** Each example runs `NEW FILE` and is screenshotted
     from the NEWEST Data Editor (`find_data_hwnd` = highest `*UntitledN`, skipping 0×0 windows).
     The earlier "reuse ONE dataset when data is constant" optimization is what made ch5 stale — do
     not bring it back.
  5. **Capture + click without UIA.** Screenshot BY WINDOW HANDLE (`PrintWindow`), never
     `capture_as_image()`; every menu/field click is `click_rel` (Win32 `SetForegroundWindow` +
     absolute mouse click). SPSS's UIA `CurrentBoundingRectangle`/`CurrentWindowVisualState` throw
     `COMError -2147220991`. The dialog fields are Java-painted (a UIA probe finds 0 Edit controls),
     so they're filled by clicking measured DPI-correct coords and typing; the dialog is opened once
     via a candidate-coord sweep that stops when it appears.
  6. **Flaky paste.** The clipboard paste of the syntax occasionally drops the leading `1 - ` of a
     right-tail expression, so SPSS computes the base CDF; rule 2's value-verify catches it and
     re-runs (up to 10x). `OUTPUT_BOX` (physical px, top-left) crops the input + target columns with
     a few grid rows of context; re-measure from `probe_windows.py`'s captures if the DPI changes.
  Runs on Windows via the `.bat` files (`Capture SPSS Ch<NN>`): capture all, then `build_ch<NN>_otech.py`
  rebuilds the widgets ON THAT MACHINE (base64-inlining the corrected images). Diagnostics:
  `probe_edit_fields.py`, `probe_windows.py`, and `make_contact_sheet.py` (the verification sheet).
  The `spss_shots/` captures also feed the **Function Finder** images
  (`BEG/BEG4/tools/img/spss/<func>_dlg.png` + `_out.png`) — copy a representative example per
  function. The old `spss_capture.py` / `spss_capture_clean.py` / `spss_batch.py` are retired.
- **Minitab web selectors (verified live), for whoever maintains the capture:** the dialog
  lives inside `iframe[src*="mssdialogs"]`; fields are `#formOfInput` ("A single value" /
  "A column of values"), `#form-view` (distribution), `#mean`, `#standardDeviation`,
  `#valuesMainFormOfInput` (single value), `#valuesInMainFormOfInput` (the "Values in" column
  box); the worksheet is a real table `table.mtb-data-pane-table` (row 3 onward = data, first
  `role=gridcell` per row = C1); values only register on real keystrokes; close a project via
  the tab X then the **"Yes"** (discard unsaved) prompt to stay under the 10-open-project cap.
- **Inline the images as base64 into ONE HTML for GT.** GT (and its CDN/browser) caches
  image URLs by filename, so re-uploading a changed PNG under the same name serves the
  stale one. Baking images into the HTML removes the separate cached URL — one upload,
  never stale. Deliver `..._other_technologies_inline.html` for GT; keep a `..._v2.html`
  (external images) for local editing.
- **Crop tight + recapture small to stay sharp.** A full app window (~1300px wide) scaled
  into the panel looks blurry. Crop to the function + result (trim toolbars, on-screen
  keyboard, zoom buttons). Best: recapture with the app window narrow/zoomed so the source
  is ~640px wide and barely scales — roughly 1.28x the 500px display cap, which keeps it
  crisp on high-DPI without paying for a full-size image.
  **The display cap is limited by the CAPTURES, not by the frame.** The frame now offers far
  more width than 500px, but the existing corpus was shot at ~640px source, so raising the cap
  toward the full inner width would scale those past 1:1 and go soft. Full-bleed screenshots
  require a recapture pass at ~900–1000px source FIRST; raise the cap only after.
- **OneDrive "Files On-Demand" gotcha:** placeholder files report the right size but the
  shell reads back empty bytes (PIL "image file is truncated"), so crops/inlines silently
  fail. Fixes: the file tool's Read materializes the file; or right-click the PNGs →
  "Always keep on this device." Fallback when cropping a partly-materialized file:
  `from PIL import ImageFile; ImageFile.LOAD_TRUNCATED_IMAGES = True`.

## Method notes — the quartile note (verbatim, non-negotiable)

Any widget whose answer is built from quartiles — **quartiles, five-number
summary, box plot, IQR/outliers** — carries the house quartile note, and it is
the SAME words every time. Read
`references/QUARTILE_METHOD_NOTE.md` before touching one. In brief:

- The three bullets (**Exclude the median** / **Include the median (Tukey
  hinges)** / **Interpolation**, each with its `Tools:` line) plus the closing
  `Note:` about Excel's QUARTILE.EXC/INC are **verbatim author copy**. Do not
  reword, re-order, or re-punctuate. Bold/`<br>`/entities are fine; the words are
  fixed. The old "Locator Method / Median-split / Using Formulas / Using
  Technology" taxonomy is retired — do not reintroduce it.
- **Never** append a `(see <vendor doc>)` citation to a note line.
- Sources go in ONE short sentence inside a `<details class="qsrc">` —
  **default collapsed**, no `open` attribute — with the links woven into the
  prose via `tool_docs.a(key, text)`, not `tool_docs.cite(key)`. Wire the
  `toggle` event to `postHeight()`.
- Check every panel's lead/result against the bullets. `QUARTILE.EXC` does NOT
  exclude the median; both Excel quartile functions interpolate.

## The answer value — rounding rule (non-negotiable)

The answer shown in the prompt headline, the sr-only `<h4>`, and every panel's
`Result:` line is the **technology** answer: the tool's **full-precision** value
rounded **HALF-UP** to the example's display precision. It is **NOT** the table
value. (The Table GT tab keeps the table rounding; this widget must not.)

- Classic failure: an exact half like binomial `P(X>2)`, n=6, p=0.5 = `0.65625`.
  Table -> `0.6562`; technology -> `0.6563`. Show `0.6563`. (This is exactly the
  Example 5.2.6 bug that was fixed repo-wide.)
- Set the answer **once**: `ANSWER_EXACT` (paste the tool's full-precision output)
  and `ANSWER_DP` (display decimals) at the top of the generator. `ANS =
  fmt_answer(ANSWER_EXACT, ANSWER_DP)` is derived by `round_half_up`, and the
  headline / summary / all panels read `ANS`. **Never hand-type an answer into a
  panel** — the generator's build-time `assert`s fail if any displayed answer
  differs from `ANS`.
- After building or editing any widgets, run the auditor across the chapters:
  `python3 scripts/audit_other_technologies_rounding.py <Other_Technologies dir>`
  It recomputes every widget's answer from the Excel formula embedded in its own
  steps, rounds half-up, and reports (exit 1) any file whose shown value is wrong.

## MATHS IN A WIDGET IS MathML + A SPOKEN TWIN (BINDING, Aug 9 2026; shape updated Aug 13 2026)

Widget maths goes through **MathML**, not entities and `<i>` tags, and every
`<math>` element gets a spoken twin —
`<span aria-hidden="true"><math…></span><span class="sr-only">…</span>`.
`role="img"` + `aria-label` is **retired** (official standard, 2026-08-13).
Because this widget is self-contained it must **ship its own `.sr-only` rule**
in its CSS, or the spoken half renders on screen; the generator now does.
Canonical rules:
`hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md` §0, §1b.
Current state: 1247 elements across 122 widgets.

- **MathML because the platform already uses it** — 5.2.CQ9 ships 103 `<math>`
  elements and no TeX. Copy its conventions: namespace-only `<math>`,
  `<mo stretchy="false">` on parentheses, numeric entities (`&#8804;`).
- **The label is not optional.** MathML reads correctly in QB because the
  platform runs MathJax and its speech component injects a label at render time.
  A widget is served directly and loads no MathJax, so nothing injects anything.
  Correct markup and an audible formula are different claims.
- **Never convert `<code>` / `.mono` / `.kbd` / `<b>`.** Those are keystrokes and
  control names; they take §1's whole-formula label instead. `SUM(C1*C2)` as
  maths reads "SUM of C sub 1 times C sub 2" — useless as an instruction.

Tools (`stat-tools/automation/`), all idempotent, all with dry-run:
`mathjax_convert.py` (shared rules) → `tex_to_mathml.py` → `label_math.py`.
Run `mathjax_convert_ot.py` for the widget corpus. **Validate after every pass**:
parse each `<math>` as XML, confirm `.mono` blocks and base64 blobs are unchanged
byte-for-byte, and confirm no existing `<math>` was lost. A non-greedy regex once
spanned two elements and corrupted 56 of them.

## ACCESSIBILITY — how a Technology Instructions card must SOUND (BINDING, Aug 2026)

From the NVDA pass on 3.1.CQ6. A tech card is mostly symbols, so it is the single
worst offender in the bank for screen-reader students. Canonical rules:
`hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md`.

**What NVDA does with an unlabeled card:** `x` with a bar → "x" (the bar is
silent, so the sample mean and a raw value sound identical); `A1:A4` → "A1 colon
A4"; `*` → "star"; `/` → "slash"; `^` → "caret"; parentheses → **nothing at all**.
A student hears `=AVERAGE(A1:A4)` as "equals AVERAGE A1 colon A4" and cannot
reconstruct it.

**The rule — one spoken label per emitted formula.** Every `<code>` string a card
shows (Excel formula, R command, SPSS Compute expression, Minitab/Rguroo dialog
entry, Desmos syntax, TI-84 keystroke path) is wrapped:

```html
<span aria-hidden="true"><code>=1-NORM.S.DIST(1.25,TRUE)</code></span><span class="sr-only">equals 1 minus NORM dot S dot DIST, open parenthesis, 1.25, comma, TRUE, close parenthesis</span>
```

The visual string leaves the accessibility tree and the spoken form is **real
text**, which every reader speaks in every reading mode. `aria-label` on the
`<code>` — what this section used to prescribe — is retired: it announces the
element as a picture and long labels are unreliably spoken in full.

**Spoken forms to use** (full table in the canonical doc): `x` with a bar → "x
bar"; `p` with a hat → "p hat"; a cell range `A1:A4` → "**A1 to A4**" (never
"colon"); `/` → "**divided by**"; `*` → "**times**"; `^` → "to the power of";
`(` `)` → "**open parenthesis** / **close parenthesis**"; `,` → "comma";
`-` → "minus"; a leading `=` → "equals"; a menu separator (`>` or `&rsaquo;`) →
"**then**" (e.g. "Transform then Compute Variable"); Greek letters by name (mu,
sigma).

**Prose in the steps** — write the word, not the glyph: "divide by <var>n</var>
minus 1", not "/ n-1". Reserve the labeled `<code>` wrapper for strings the
student retypes verbatim into the tool.

**Roman numerals** anywhere in a card or its surrounding copy get the spoken
twin, paired with the word they qualify and read as a **number word**:
`<span aria-hidden="true">Type I Error</span><span class="sr-only">Type one Error</span>`.
Not "Roman numeral one". `<ol type="I">` is not a substitute — CSS-generated
markers are largely unannounced.

**Also binding in every card:** step lists are `<ol><li>` (never `&bull;` lines);
single-character variables are `<var>n</var>`; screenshots carry a real `alt` that
states the value the tool displays, not "Excel screenshot".

**Screenshot `alt` text.** `alt="Excel screenshot"` says nothing. State what the
shot shows and the value the tool displays: `alt="Excel worksheet showing
=AVERAGE(A1:A4) in cell B1 with the result 71.5."` The Desmos MP4 needs the same
treatment (a text description adjacent to the video, since `alt` does not apply).

**Alt text says "negative" (BINDING, Hala 2026-12-03, OT walk 11.1 D3; 11.2.2 round 2
decision #2).** A negative number in an `alt` or a picture/video `aria-label` is written
"negative 1.65074", never "-1.65074" or "&minus;1.65074": screen readers read a hyphen as
"dash" or drop it. Ranges ("1-2") and names ("mu1 - mu2") keep their hyphen. Sweep script:
QB-source `Claude outputs/OT_walk_11.1_2026-12-03/fixes/p17_alt_negative.py`;
`check_ot_drift.py` flags any that come back.

**Generator note — PATCHED 2026-08-20. The generator is now compliant.**
`scripts/other_technologies_widget_generator.py` labels its own output:

- **Chips.** Write the panel data in plain `<span class="mono">` /
  `<span class="kbd">` as before. `twin_chips()` wraps every one at render
  time as `<span aria-hidden="true">…</span><span class="sr-only">…</span>`.
  Do not hand-write twins in the panel data — they would be double-wrapped.
  In the content repo the BUILD PATH does this instead (`ot_spoken.py`, run by
  `ot_a11y.tablist()`), and there a typed chip is `<kbd class="kbd">` with the twin
  INSIDE it, so it is still announced as keyboard input -- see the 6.2.10a review section.
- **Screenshot `alt`.** `shot_alt()` builds it from the mock screenshot's own
  title, lines and result, so it states what the shot shows and the value the
  tool displays, and it stays correct when `ANSWER_EXACT` changes:
  `alt="R, R Console: greater than qnorm open parenthesis 0.7357 close
  parenthesis, showing [ 1 ] 0.63."` The old `alt="<Tool> screenshot"` is gone.
- **Spoken forms** come from `scripts/speech.py`, a copy of `mathml_speech.py`
  from the stat-tools automation folder. **That copy is upstream — change it
  there first, then sync.** Two implementations is how `!=` came to be spoken
  "factorial equals" in one artefact and correctly in the other.

`references/Example_6.4.1_other_technologies.example.html` predates the patch
and still shows the pre-standard markup; treat it as a layout reference only,
not an accessibility reference, until it is regenerated.

## Two things that bit every OT file in chapters 2-6 (BINDING, 2026-08-27)

Both were found by the Beginning Statistics 4E accessibility review and fixed
across 91 files. Build them in; do not wait for a review to catch them again.

### 1. En-dash class intervals need a spoken twin

A frequency table's class column is written `1.0&ndash;2.9`. A screen reader says
**"1.0 minus 2.9"**. In a statistics table that is not a harmless mis-read — it
turns a class interval into a subtraction, which is a different quantity.

```html
<td><span aria-hidden="true">1.0&ndash;2.9</span><span class="sr-only">1.0 to 2.9</span></td>
```

Same rule for any numeric range in prose. It does NOT apply to a hyphen inside a
command a student types — `=COUNTIF(A1:A135,"<=21.1")`, `names.arg = c("1.0-2.9", ...)`,
the tab-separated Raw data block. Those must stay literal ASCII: a typographic
minus there breaks the paste or the formula. Keep command text inside
`<kbd class="kbd">` / `<span class="mono">` so the distinction is visible in the
markup, and so a checker can tell them apart. (Since 2026-09-30 a typed chip is the
`<kbd>` element, never `<span class="kbd">` -- see the 6.2.10a review section.)

### 2. Name the Desmos video with the caption it already has

Every tool panel carries a `<span class="cap">`. Giving the `<video>` its own
`aria-label` as well means a reader hears the same words twice — once as the
element's name, once as caption text on the way down the panel.

```html
<video ... aria-labelledby="desmos-cap"></video>
<span class="cap" id="desmos-cap">Desmos live session &middot; click to enlarge</span>
```

`aria-label` on a media element is not wrong in itself; the duplication is.

### Verify with the repo audit, not by eye

`python tools/a11y/audit_a11y.py <file-or-dir>` exits 1 on any ERR, so it gates
a build. It carries the rules above plus the WCAG criteria they assume. Chapters
2-6 sit at 0 ERR as of 2026-08-27.

### While you are in the stylesheet

- **Nothing below 12px.** The tool-bar label, the screenshot caption and the
  Sources / Raw data disclosures were all at 11–11.5px. 12.5px is the house size.
- **`min-height`, never `height`** on `#hw-otech` — see the frame section above.
- **The scoped `.sr-only` rule must be present.** 20 chapter-4 files hid their
  screen-reader heading with an inline `clip` style and defined no class, so the
  next plain `sr-only` span added to them would have rendered visibly.

## Keyboard order in the tool picker (BINDING, 2026-09-29)

From the accessibility review of Example 6.2.10a (NVDA, keyboard only). The
required order is: **selected tool chip, then Tab, then that tool's panel**,
then any controls inside the panel (Minitab's Dialog / Output), then Sources.

- **Chips are a roving tab stop.** The selected chip has `tabindex="0"`, every
  other chip `tabindex="-1"`; Left/Right/Up/Down/Home/End move FOCUS between chips,
  and Enter or Space selects the focused chip (manual activation, 2026-09-30 -- see
  the 6.2.10a review section below).
- **Every panel is a Tab stop: `role="tabpanel"` with `tabindex="0"`**, never
  `-1`. Excel, R and Hawkes panels hold only text and a picture, so with `-1`
  Tab had nowhere to land and jumped straight to Sources, skipping the steps.
  This is the ARIA APG rule for a panel that may hold nothing focusable.
- **The focused panel shows a ring** matching the chips:
  `#hw-otech .pan:focus-visible{outline:2px solid #1F4A3C;outline-offset:2px}`.
- Hidden panels are `display:none`, so they drop out of the Tab order on
  their own; the idle start keeps `.panels` `inert` until a tool is chosen.

**Where it lives: the BUILD PATH.** `_build/ot_a11y.py` (`panel_stop()`, called
by `tablist()`, which every chapter builder runs), so a rebuild cannot drop it.
`_build/apply_panel_stop.py` applies the same function to widgets already built
(`--check` must report **0 would change**), and `check_ot_drift.py` fails any
widget missing it (`panelstop` column). Never hand-edit the tabindex into a
widget. The skill's standalone reference generator does not emit the tablist
markup at all; a widget built with it must go through `ot_a11y.tablist()`
before it ships.

**Test it with the keyboard, not by reading the markup:** click the first chip,
arrow to a tool with no controls (Excel) and one with controls (Minitab), press
Tab from each, and confirm focus lands on the panel before anything else.

## The 6.2.10a accessibility review -- what every widget must do (BINDING, 2026-09-30)

The accessibility reviewers tested Example 6.2.10a with JAWS, NVDA and VoiceOver and
filed 25 issues. All 25 are fixed in all 141 widgets (chapters 2-9). A second round on
the same widget (2026-10-01) filed issues 26-29, also fixed in all 141 and in the front
matter page. This section is the rule set they left behind. Where it and an older line in this skill disagree, THIS
section wins.

### The build path carries every rule -- never the output

Each `build_ch<NN>_otech.py` writes `ot_a11y.tablist(build(e, inline=True))`. That one
call runs, in order: `ot_dimstart` -> `ot_toolfilter` -> `ot_methods` -> `panel_stop` ->
`manual_activation` (= `panel_headings`, `straight_apostrophes`, `kbd_markup`,
`ot_spoken.spoken`) -> `ot_zoom.zoom_buttons`. All are idempotent. A rule added by
hand-editing built HTML is lost on the next rebuild (eca5dabf was, six days later).
So:

- A NEW rule goes into one of those modules, never into a widget.
- A chapter patched IN PLACE (2, 3, 5.1, 8, and anything not rebuilt) gets the build
  path by running `_build/apply_manual_activation.py` after the patch.
- A new chapter's builder MUST end with `ot_a11y.tablist(...)`.

### The rules (issue numbers from the review)

| # | Rule | Where it lives |
|---|---|---|
| 1, 24 | Tool tabs: the keyboard order in "Keyboard order in the tool picker" above, with MANUAL activation -- arrow keys/Home/End move FOCUS only and the tab announces "not selected"; Enter or Space selects it and shows its panel. | `ot_a11y` |
| 2 | Every screenshot's `alt` says what the screen holds and the values on it, as that tool prints them. Never "Excel screenshot" / "SPSS output". Text lives in `_build/ot_alt<N>.py`, keyed by capture file, and an in-place chapter applies it by the picture's bytes (`apply_ch08_alt.py`, `apply_ch09_alt.py`). A value on no picture never goes in the text. | `ot_alt<N>.py` |
| 3 | A caption names the tool ("Excel", "R"), never a file name. | builder |
| 4, 23, 25 | Every `.shot img` sits in `<button class="zoom">` with a hidden " Opens a larger view." -- Tab reaches it before Sources, Enter/Space opens it, clicking it reads only the picture. The in-page view moves focus to Close and back to the picture on close. | `ot_zoom` |
| 5 | Each panel's title bar is `<h5 class="badge">` (looks the same), under the sr-only `<h4>` (round 5, 2026-10-23: the panel sits inside the example's tab box under the page's Solution `<h3>`; it was `<h3>` under an `<h2>`). | `panel_headings` |
| 6, 14 | Result lines are MathML + spoken twin (section above). Every math glyph in VISIBLE PROSE gets a twin: `<` less than, `>` greater than, `≤ ≥`, `≈` approximately equal to, `√` the square root of, `÷` divided by, `−` minus (negative before a leading number), `·` between non-spaces times, `²` squared, `x̄` x bar, `p̂` p hat, `₁` sub 1. | `ot_spoken` |
| 7 | Excel layout step names each cell: "In A1 type z and in B1 type 1.45. In A2 type P(z < 1.45)." SPSS: "Replace the three question marks in order: ...", never "Change the ?s". | `ot_wording` |
| 8, 10, 11 | Dialog/Output (and JMP Calculator/Column Info/Result) are a real tab set: `role="tab"`, `aria-controls`, `aria-selected`, views `role="tabpanel"`. After a view is chosen, one Tab press reaches that view's picture. | `ot_zoom` |
| 9 | OK, keys, and the text a student types are `<kbd class="kbd">` -- never `<span class="kbd">`, never `<b>OK</b>`. | `kbd_markup` |
| 12 | Method-title dashes (`——METHOD 1: ...——`) are `aria-hidden`; nothing is said for them. | `ot_spoken` |
| 13 | A menu arrow `›` (and `→`) is read "then"; Rguroo's `Values ⇒ Probability` reads "Values to Probability". The glyph stays on screen. | `ot_spoken` |
| 15 | Every TYPED FORMULA (`<kbd>`, `<code>`, `.mono` holding brackets, operators, `=`, `;`, `$`, `|`, `!`, `?`, `_` or a minus) gets the spelled-out twin a student can retype from: "pnorm, open parenthesis, 1.45, close parenthesis"; `CDF.NORMAL(?,?,?)` reads every question mark. Inside a `<kbd>` the twin goes INSIDE the kbd. Plain words, keys and bare number lists ("Enter", "t-test", "84, 80, 82") stay as they are. | `ot_spoken` (speller: `ot_alt6.say`) |
| 16 | The ellipsis in `P( … ) =` is NOT read (reviewer agreed); the next step names each part. | -- |
| 17, 18, 28 | The Desmos copy button is named "Copy expression"; a copy announces "Copied to clipboard." through a polite live region, and the message is CLEARED 3 seconds later. Left in place it sits at the end of the page, and a reader arrowing down hears it after Sources as if it were content (28). | widget script + `ot_zoom` |
| 19 | The Desmos video has Pause/Play and Enlarge buttons, takes its name from its caption, and is described "The video is silent and carries out the steps above in Desmos." With reduced motion it waits paused on its LAST frame (the answer). | `ot_zoom` |
| 20 | `μ` `σ` are `<var class="sym">` with a twin; "Mean (μ)" reads "Mean, mu", "SD (σ)" reads "SD, the standard deviation, sigma". `var.sym` keeps the upright look. | `ot_spoken` |
| 21 | One apostrophe: the straight one, everywhere. | `straight_apostrophes` + `ot_spoken` |
| 22 | No space inside parentheses in step text ("( 1.47 )"). | builder |
| -- | A numeric range in prose or a table reads "to" (`1.0–2.9`, `§23.1–23.3` reads "section 23.1 to 23.3"). | `ot_spoken` |
| -- | A data table students copy has an sr-only `<caption>` naming its columns ("Data to copy: Class, Midpoint and Frequency"). | builder (`fix_ch02_table_captions.py` for ch02) |
| -- | Every widget defines the scoped `.sr-only` rule (9.5.1a shipped without it). | `ot_spoken` |
| 26 | A short form that is OUR wording, not a label the tool prints, is written out on screen: the R lead says "mean 0 and standard deviation 1 are the defaults", never "SD 1" (R has no "SD" label to match). Author's decision, 2026-10-01. | builder (`build_ch6_otech.py`) |
| 27 | A tool's own abbreviated label stays as the tool prints it, so the student can find it, and gets a twin that says it and then the full form: Desmos `stdev` reads "stdev, the standard deviation"; also `pop stdev`, JMP `Std. Dev.` / `Std Dev`, SPSS `Std. Deviation`, Rguroo `Population Std. Dev.`. Any bare "SD" left in prose reads "SD, the standard deviation". Typed text (`.mono`, `<kbd>`) is not touched. | `ot_spoken` (`SD_LABELS`) |
| 29 | The show/hide triangle on every `<summary>` (Sources, Raw data, the mode note) is drawn on an empty `<span class="mk" aria-hidden="true">` inside the summary, never as `summary::before` generated content, which a reader speaks as "filled right-pointing triangle". The reader says "Sources, button, collapsed". | `ot_spoken` |

**What a student SEES never changes** -- except where the author approves a wording change,
as for 26. Every twin is `<span aria-hidden="true">GLYPH</span>
<span class="sr-only">WORDS</span>`; the source stays pure ASCII (`ot_spoken` writes
entities). Prove it after any pass: no line or panel changes height (`pixcmp_layout.js`),
and no `<script>` or picture byte changes.

### The gate -- run after every build or patch

1. `python tools/a11y/audit_a11y.py <chapter dir>` -> **0 ERR**. (Remaining `s0-dyn` WARNs
   are the overlay's Close button, a control, and are correct.)
2. The rendered-page checks in `tools/a11y/ot_runtime/` (see its README):
   `sigma_check.js` (issue-by-issue; only JMP one-value alts may remain),
   `kbd_test.js`, `zoom_test.js`, `mtview_test.js`, `copy_test.js`, `video_struct.js`
   -> all pass. `spoken_text.js` shows what a reader now hears in changed lines; read it.
3. `python _build/check_ot_drift.py` -> no drift. Its `a11y` column fails any widget
   that `ot_a11y.manual_activation()` would still change (a rebuild that skipped the
   build path), `alt` fails a generic screenshot description, `ascii` a raw symbol.

## Colour contrast (BINDING, 2026-08-13)

Caption text under every screenshot uses `#6d7681`. The old `#8a96a3` was
3.01:1 on white and failed AA in 130 built files; it is retired, and
`scripts/other_technologies_widget_generator.py` now emits the new value.
Secondary text of any kind needs 4.5:1 against its real surface; graphics and
control borders need 3:1. Vendor swatches and disabled controls are exempt.

Full rule + retired-grey table:
`hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md` §7.
Verify before delivering: `python hawkes-interactive-html/scripts/check_contrast.py
file.html` → `all clear`. Same standard as the Interactive and CYU widgets — this
is delivered HTML on the same frame, so it is a gate here too, not a spot check.

## Panel prose — house style (BINDING, 2026-08-23)

- **Em dashes are CLOSED UP. No space either side.** `share&mdash;the number of` , never
  `share &mdash; the number of`. This applies to the literal character too. Normalised
  across all nine `build_ch*_otech.py` on 2026-08-23 (247 occurrences); a new spaced one
  is a regression. Check with `grep -c ' &mdash;\|&mdash; ' build_ch*_otech.py`, which
  must print 0 for every file.
- **A step says what to set and what the control MEANS. It does not narrate the
  consequences of setting it wrong.** One clause of definition is the ceiling:
  > Set `Digits` to 3&mdash;the number of significant figures, not decimal places.

  and not the same thing followed by what happens at 2, what the labels then total, and
  which two categories are affected. The author's words for the long version were "no
  need for redundancy and elaboration". Failure modes belong in the row's `note` in the
  capture spec, where the person re-shooting the picture will read them; the panel is for
  the student.
- **Offer customising once, briefly, naming the route and nothing else** — e.g.
  "Use `Details` to customize colours, text size, the legend and the title, or
  `Level Editor` to change one category at a time." Do not enumerate a tab's contents.

## Excel summary values come as a Copy table (BINDING, Hala 2026-12-05)

When the Excel panel puts the example's summary statistics in cells (labels in column A,
values in column B), step 1 is a Copy table, never "In A1 type ... and in B1 type ..." for
each value. Hala: "the cards for the same tool for the same chapter look different" (11.1.x
had a Copy table, 11.2.x-11.5.x typed every value); "ok fix all" moved 30 panels in ch8,
ch10 and ch11 to this form.

- **The form is 11.1.1's Excel step 1**, copied exactly: `<li class="otdata-step">Copy the
  table, click cell <b>A1</b> and paste (Ctrl+V). The labels fill <b>A1:An</b> and the
  values <b>B1:Bn</b>.` then `<details class="rawdata otdata">` with "Open for the table",
  "2 columns, tab separated, no headings.", the `copybtn` (`data-copycol="1"`,
  `data-copy` lines `label&#9;value` joined by `&#10;`), a `table.tbl` with an sr-only
  caption "Data to copy: labels and values", and a hidden `pre.rawvals`.
- **A label with a spoken twin keeps it** in its table cell (aria-hidden shown text +
  sr-only spoken text, no trailing `&nbsp;`); `data-copy` and `rawvals` carry the shown text.
- **Same cells as before**, so the pictures still match. What the old step 1 said after the
  values stays: a label-only cell (ch8 "In A5 type lower endpoint (mean)") and the
  double-click sentence become the next step; a note about the values (11.4.2 "1843 is
  44.8% of 4114 ...") stays in the Copy step.
- **Formulas are still typed** (key box with spoken twin): the table carries only the given
  values.
- Raw data (one column of observations) keeps its own Copy block form (8.3.4,
  `otdata-h` header); this rule is for label/value summaries.
- Gate: `_build/check_ot_drift.py chNN` and `_build/check_same_tool_look.py chNN`
  (0 "copy" rows). The patch script that did ch8/ch10/ch11:
  `QB-source/Claude outputs/OT_walk_11.6_2026-12-05/fixes/apply_xl_copy_blocks.py`.

## Build rules

- **Two checks, two surfaces — neither substitutes for the other.** The capture
  `.bat` verifies the *tool*: it compares what Excel/SPSS/Minitab printed against
  the spec's `expected` value and re-runs on a mismatch, so it validates the
  SCREENSHOT. The rounding auditor verifies the *text*: the headline, the sr-only
  summary and each Result line the widget writes next to that screenshot. A
  correct screenshot with a wrong headline passes capture and fails the auditor —
  which is precisely Example_5.2.6. The true value is exactly 0.65625; Excel
  displayed it correctly; the widget text rounded half-even to 0.6562 where the
  house standard is half-up, 0.6563. No capture check can see that, because
  nothing the tool produced was wrong.
- **Capture-time verification is NOT universal — do not assume the shots are
  value-checked.** Only the shared `spec_ch<NN>.csv` files carry an `expected`
  column, so only the scripts that read them compare anything
  (`spss_shots_capture.py`, `minitab_desc_capture.py`, `jmp_shots_capture.py`,
  `chart_capture.py`, and the graph captures). The per-tool CSVs — Excel
  `functions_ch<NN>.csv`, `r_ch<NN>.csv`, `minitab_capture_ch<NN>.csv`,
  `rguroo_capture_ch<NN>.csv`, `desmos_live_ch<NN>.csv` — have no `expected`
  column at all, and `excel_func_shots.py`, `r_capture.py`, `minitab_capture.py`
  and `spss_capture.py` contain no comparison logic. Those shots are captured
  unverified; `hawkes-tech-capture-excel/scripts/validate_excel_csv.py` reports
  this as a known gap. For those tools the auditor is the ONLY value check.
- **Run the rounding auditor before delivery — it is the gate, not a spot check:**
  `python3 scripts/audit_other_technologies_rounding.py <Other_Technologies dir>`
  It recomputes every widget's answer from the Excel formula embedded in its own
  steps, rounds half-up, and exits 1 on any file whose shown value is wrong.
  **0 mismatches required.** The generator's build-time `assert`s only prove the
  panels agree with each other; the auditor is what proves they agree with the
  maths. It caught Example_5.2.6 (shown 0.6562, correct 0.6563), and a widget
  that displays a wrong answer is worse than no widget.
- Pure ASCII source (entities / `\uXXXX`); verify `grep -nP '[^\x00-\x7F]'` returns
  nothing.
- Scope all CSS under the unique id `#hw-otech`.
- Tabs via JS — fine for a hosted page (this is NOT the strict QB renderer), but REAL tabs
  with manual activation, never a bare `aria-selected` / `aria-hidden` swap. `node --check` the inline script before delivery. The
  keyboard order (roving chip, panel `tabindex="0"`) is set by `ot_a11y.tablist()`;
  see "Keyboard order in the tool picker".
- Start each widget with a visually-hidden `<h4 class="sr-only">` one-line summary (level 4: the panel sits under the page's Solution `<h3>`; round 5, 2026-10-23).
- Web-safe fonts only: Georgia for prose/steps, system-ui for chips/badges.

## Deliverables & output location

**Finding the content repo:** save into the connected folder that contains the top-level
`BEG/`, `DBS/`, and `DIS/` product folders (the content repo, e.g. `beg-evaluation`). If no such
folder is connected, ask the user to connect it before saving — never leave the final file in the
scratch/outputs folder.

Save every Other-Technologies build into the content repo's learn-screen folder,
keyed by product family, version, and chapter — **never at the repo root**:

    <FAMILY>/<VERSION>/learn-screen/Other_Technologies/ch<NN>/

- `<FAMILY>/<VERSION>` = e.g. `BEG/BEG4`, `DBS/DBS2`, `DIS/DIS4`
- `ch<NN>` = `ch` + two-digit chapter from the example number (6.4.1 -> `ch06`; 5.1.2 -> `ch05`)
- Example 6.4.1 (BEG4)  ->  `BEG/BEG4/learn-screen/Other_Technologies/ch06/`

Always name files off the example number (`Example_<chapter.section.activity>_...`),
the identical pattern every time:

1. `Example_X.Y.Z_other_technologies_v2.html` — external-image version for local editing.
2. `Example_X.Y.Z_other_technologies_inline.html` — GT upload (images base64-inlined).
3. `Example_X.Y.Z_xl.png` (Excel) and `Example_X.Y.Z_r.png` (R). Desmos ships an inline
   live-session MP4 (`ex_<c>_<s>_<n>.mp4` from `_build/desmos_live_video/`, embedded as
   `data:video/mp4` — see the Desmos pipeline). Minitab, Rguroo, AND SPSS each ship TWO
   captures behind the Dialog/Output toggle — `<slug>_dialog.png` and `<slug>_output.png`
   (plus a combined `<slug>.png`) — produced by `minitab_capture.py`, `rguroo_capture.py`,
   and `spss_shots_capture.py` respectively. JMP/Hawkes get no capture.

**Nothing is delivered until the rounding auditor is clean.** Run it over the
chapter folder you just wrote and require 0 mismatches:

    python3 scripts/audit_other_technologies_rounding.py \
        <FAMILY>/<VERSION>/learn-screen/Other_Technologies/ch<NN>/

## Which skill owns which tool

The captures are **not** built here. Each tool has its own skill that owns its
syntax, its capture driver, and its spec CSV — load that skill before
regenerating any shot, rather than calling the capture script from memory:

| # | Tool | Skill |
|---|---|---|
| 1 | Excel | `hawkes-tech-capture-excel` |
| 2 | R | `hawkes-tech-capture-r` |
| 3 | Minitab | `hawkes-tech-capture-minitab` |
| 4 | Rguroo | `hawkes-tech-capture-rguroo` |
| 5 | SPSS | `hawkes-tech-capture-spss` |
| 6 | Desmos | `hawkes-tech-capture-desmos` |
| 7 | JMP | `hawkes-tech-capture-jmp` |
| 8 | Hawkes | *no capture skill* — instructions-only panel, hand-authored here |
| 9 | TI-84 | *no capture skill* — has its own GT tab, out of scope for this widget |

Tools 8 and 9 are the two of the nine with no skill of their own, by design: JMP
and Hawkes get no capture, and TI-83/84 and Tables have separate GT tabs. Every
other panel's screenshots come from the skill named above.

Sibling: `hawkes-interactive-html` owns the Interactive / CYU widgets that share
this frame and CSS.

## Scripts

- `scripts/audit_other_technologies_rounding.py` — **the delivery gate.** Recomputes
  every widget's displayed answer from the Excel formula in its own steps, rounds
  half-up, exits 1 on any mismatch. Run it over the chapter folder before delivery;
  see Build rules.

- `scripts/other_technologies_widget_generator.py` — builds the widget HTML from the
  per-tool panel spec (lead + numbered steps + result; screenshot slot for Excel, Desmos,
  R, and Minitab), then base64-inlines those images into the GT file.
- `scripts/other_technologies_mock_screenshots.py` — draws the placeholder app
  screenshots (landscape) used until real captures arrive.
- **Content-repo build pipeline (the operative one).** In `beg-evaluation`,
  `.../Other_Technologies/_build/build_ch<NN>_otech.py` is the builder actually used per
  chapter: it reads the per-tool shot folders (`excel_shots/`, `r_shots/`,
  `minitab_shots/`, `rguroo_shots/`) and base64-inlines them into the widgets. The per-tool
  shot generators + CSVs (see Screenshots) regenerate those folders. The Rguroo panel branch in
  `build_ch<NN>_otech.py` renders the Dialog/Output toggle when both `<slug>_dialog.png` and
  `<slug>_output.png` exist, a single image if only `<slug>.png` is present, else
  instructions-only. The `other_technologies_widget_generator.py`
  here is the skill's standalone reference builder — keep the two in sync when tools change.
- **Desmos live-video pipeline scripts (content repo `_build/`).** `desmos_live_shots.py`
  (the recorder; actions CSV in, gif master + png + b64 out), `convert_live_videos.py`
  (masters -> `desmos_live_video/<slug>.mp4` + `.mp4.b64.txt`), `embed_live_videos.py`
  (swaps the widgets' Desmos media for the `<video>` embed). New chapter flow:
  author `desmos_ch<NN>.csv` -> generate the actions CSV -> record (`--headed`, watch it)
  -> convert -> embed -> spot-check frames against the noted hand values.
- **Repo hygiene: keep capture folders OUT of the deploy.** `_build/desmos_live_shots/`,
  `_build/desmos_graph_shots/`, and `_build/_widget_baks/` are gitignored — raw masters
  and b64 twins are ~600 MB and once pushed the Azure Static Web App (500 MB TOTAL limit)
  rejected the deploy. Never commit capture folders; never re-run a failed Azure deploy
  (push a fresh commit instead).

See `references/Example_6.4.1_other_technologies.example.html` for a worked build
(inverse normal: area to the left 0.7357 -> z = 0.63).

## Related QB rule (for the picker baked into a QB question)

When this picker is used inside a Hawkes QB question (hawkes-qb-method-blocks), the
**Solution** shows plugged-in values and the answer; each **Step-By-Step** panel shows the
**generic** function (placeholder `z`, nothing pre-filled) plus a line naming which value
to plug in for that step ("replace z with z_1"). No result and no "combine" wording in the
per-step panels — combine belongs only to the final step. This protects SBS credit.

## DOT PLOTS (`op="dotplot3"`) — the locked process, Desmos + JMP

Added 2026-08-06 building BEG4 3.1.8b ("Plot the mean, median, and mode using a
dot plot. Compare these measures of center to the outlier value of 42.").
**Read this before building any dot plot; every line cost a capture round.**

### A dot plot is its own op, not another `all3`

`all3` is three numbers read out of a summary table. `dotplot3` is a GRAPH with
three reference lines — a different dialog, a different menu path and a different
KIND of screenshot in every tool. Sharing the op makes one panel body claim to do
both. Split the example (`3.1.8a` / `3.1.8b`) the way 3.1.3, 3.1.5 and 3.3.4
already are.

**Derive two precisions and say which is which.** The PLOTTED position is the
exact mean (75.25); the REPORTED answer is the house half-up rounding (75.3). A
marker drawn at 75.3 is in the wrong place; a Result line reading 75.25 breaks
the rounding rule. Panels that type the mean into a position box carry one
sentence reconciling them, or the panel reads as self-contradictory.

### Per-tool routes (verified against vendor docs, 2026-08-06)

| Tool | Dot plot | Reference lines |
|---|---|---|
| **R** | `stripchart(x, method = "stack")` | `abline(v = c(...), col = , lty = )` — one call, vectorised |
| **Minitab** | `Graph > Dotplot > One Y > Simple` | same dialog: `Scale > Reference Lines` |
| **SPSS** | Chart Builder > Scatter/Dot > Simple Dot Plot | Chart Editor `Options > X Axis Reference Line` |
| **JMP** | Graph Builder, Points element, **Jitter Grid + Positive** | Axis Settings > Reference Lines |
| **Desmos** | `dotplot(L)` | `x = mean(L)` etc. — equations not solved for y |
| **Excel** | **none** — build from an XY scatter + COUNTIF stacking | **none** — two-point "Scatter with straight lines" series per measure |
| **Rguroo** | `Plots > Create Plot > Dotplot` | **not documented** — read the values off Numerical Summaries |
| **Hawkes** | one-variable tool | — |

Excel's two absences are evidenced by Microsoft's own COMPLETE lists (chart types;
the series/drop/high-low lines page). Rguroo's is scoped to the DOCUMENTATION, never
to the product — that is the ch4-permutations and ch3-mode mistake for a third time.

### Desmos — one row, one bat

Spec **per KIND of recording, not per chapter**: `desmos_live_dotplot.csv` +
`dotplot_capture.py` + `Capture Desmos Dot Plots (double-click me).bat`. Add a row,
run the bat; the driver resolves the chapter from the slug (`ex_2_...` ->
`build_ch02_otech.py`), converts only those slugs, rebuilds only those chapters.

- **`graph=1` and `pw=native`.** A forced expression-panel width covers `pw - 396`
  px of the plot.
- **PACING IS THE POINT.** Draw the dot plot and hold it ALONE for ~2.6 s, THEN
  land mean, median and mode one at a time with a beat between. Typing all five
  lines back to back produces something that reads as three vertical lines with
  the dots hidden behind them. End with `enter` so the last frame is not a focused
  expression box showing its slider prompt.
- **Do NOT reach for the chapter bat.** `Capture Desmos Ch<NN>` re-records the whole
  chapter to add one example, and `Record NEW Desmos Ch3 only` is hard-wired to
  `desmos_live_ch03_new.csv` — it will not see a row added elsewhere.
- The row lives in BOTH its chapter CSV and the kind CSV (existing convention).

### JMP — unattended, no Ctrl+R

In the GENERATOR (`jmp_shots_capture.py`, `op == "dotplot3"`), never in
`jmp_ch<NN>.jsl`, which is auto-generated. Then:

```
python jmp_shots_capture.py --ch N --route formula --only <slug>
```
and double-click the bat it writes. It runs JMP, saves the PNG, waits for a DONE
sentinel and rebuilds the widget itself.

Three things make it unattended, all documented:

- **`//!` as the FIRST LINE of the JSL** — "the script runs automatically when
  opened in JMP (the script editor does not open)". There is NO jmp.exe switch
  that runs a script; `-jsl`, `/jsl`, `-r`, `/runcscript` are folklore.
- **A DONE sentinel written as the script's last action**, deleted by the bat
  before launching. JMP documents no synchronous "run and wait", so this is the
  only honest completion signal.
- **The bat rebuilds the widget.** "Capture, then remember to rebuild" is the step
  that gets forgotten and makes a correct capture look like it never happened.

**JMP traps, each of which cost a capture:**

1. **`Jitter( "Grid" )` + `Jitter Side( "Positive" )` IS the dot plot.** On the
   default `Auto`, JMP adds NO jitter for a single continuous column, so repeated
   values overplot and the picture silently is not a dot plot.
2. **X ONLY.** `Variables( X( :"col"n ) )`. A harvested script may carry the column
   in both X and Y; that titles the graph "col vs. col", stretches the frame over
   the full data range and leaves ~90% white.
3. **AxisBox indices are REVERSED from the docs here.** The documented "Y is
   AxisBox(1), X is AxisBox(2)" is for Bivariate. On a one-variable Graph Builder
   graph `AxisBox(1)` is the **X** axis. Probe, never trust an index from another
   platform.
4. **The Y range is NOT the problem.** It already comes out 0..1. The stack is ~2
   MARKER HEIGHTS tall in PIXELS, so in a tall frame it reads as one row on the
   bottom edge. Only FRAME HEIGHT and MARKER SIZE change that: `Size( 700, 110 )`
   + `Marker Size( 6 )` (0-6 scale; the help tip's "such as 20" is a UI custom
   value with no JSL equivalent).
5. **A hand-built column arrives as Character**, which puts the dots on category
   positions 1..k while the reference lines sit at real values. Tell: Continuous is
   greyed out in the Modeling Type menu. The generator is immune — it emits
   `Numeric, Continuous`.
6. **Output only, no dialog shot.** Graph Builder has no launch dialog; the widget
   builder promotes a lone `_output.png` into the single-shot slot.

### Method rules that generalise beyond dot plots

- **A harvested script is a starting point, not an authority.** Take the tokens you
  could not have known (`Jitter( "Grid" )`, the `Add Ref Line` signature) from the
  capture — then LOOK AT THE PICTURE and fix what it shows you.
- **Sweep variants in ONE script** (frame height x marker size, one PNG each) rather
  than burning a capture round per guess.
- **`Try()` around an unverified message is a trap, not a safety net.** A wrong
  AxisBox index was Try-guarded, so the run reported success and produced an
  identical picture twice.
- **JMP re-runs a cached editor buffer, not the file on disk.** `//!` removes the
  editor entirely and with it this whole failure mode.
- **Adding an op to a chapter's `EX` changes what OTHER generators emit for it.**
  `jsl_for()` had no `dotplot3` branch, so it fell through to Distribution and
  `_customize()` defaulted to `["Mean","N"]` — valid JSL photographing the WRONG
  THING, no error anywhere. An op a generator cannot handle must return
  `(None, why)`.
- **Never re-run a chapter-wide capture to add one example.** `SaveShot` deletes
  each PNG before rewriting it, so seventeen good shots are put at risk for one.
  Use `--only`, and REGENERATE THE FULL SCRIPT afterwards so it does not keep the
  old block.

## Chapter 1: Example 1.3.3, a random sample (2026-10-29)

`scripts/build_ch01_otech.py` (run copy: `_build/`) builds the chapter 1 widget on chapter 4's
renderer, and `scripts/Capture Ch01 1.3.3 Random Sample (double-click me).bat` reruns every
scripted capture (Hawkes, Desmos, Excel, Minitab, Rguroo, SPSS, JMP, R) then rebuilds;
`Capture <Tool> Ch01 1.3.3 Random Sample (double-click me).bat` runs one tool. The capture
guide (stat-tools/automation/Screenshot_Capture_Guide.html) lists launchers by the
`Capture <Tool>` name, so a launcher that covers several tools needs per-tool ones too,
and a new example's scripts go into `tools.json` (driver, input_files, caveats). Rules set by
the author for this example:

- **Two methods per tool where the tool has both**: with replacement plus the book's 1.3.3
  Note rule ("ignore the repeat and generate another number until you have 10 different
  IDs"), and without replacement. Students learn both.
- **A copy-ready ID list** (the chapter 2/3 Raw data block, Copy button via `data-copy`) for
  tools that sample a dataset (Rguroo, SPSS, JMP).
- There is no answer to round, so the rounding auditor does not apply; each Result line
  says what the student gets, and each picture's alt text names the IDs from that tool's
  capture log.
- **Hawkes:** the Stat Tool gained Data Tools > Random Samples (`src/calcs/random.js`);
  `scripts/hawkes_stattool_shots_ch01.py` photographs it.
- **Editing a .bat from a shell heredoc:** a backslash before `r` became a carriage return
  and broke a path. Edit batch files with a script that writes `chr(92)`, keep CRLF endings,
  and check for stray CR bytes afterwards.

## Panel height and picture size (author, 2026-10-29, Example 1.3.3)

**Target: each tool panel about 700-800px tall at 740px wide**, so a learn screen does not
need long scrolling. Measure every panel (and every Method / Dialog / Output view) before
delivery; 1.3.3 went from up to 1695px to 561-821px.

- **Pictures use the shared OT sizing, the same as every other card** (500px wide, centred; the Desmos video full width). A custom size (`max-height:220px`, `width:auto`) made 1.3.3's pictures too small and the Desmos video sit left (author, 2026-10-29). Fix a picture that looks wrong by reframing the CAPTURE (Excel-style, wide and short), never with card CSS.
- **Click-to-enlarge must FILL the window.** The shared script opened a picture at its own
  size, so a small list sat in a big empty window. `enlarge_fill()` makes the new-tab view
  `width:96vw;height:92vh;object-fit:contain` and the in-frame fallback `width:94%;height:86%`.
- **Text is the other half of the height.** With method headings, drop the panel's opening
  line (it repeats them), merge short steps, and cut explanation clauses the picture shows.

## Frame a result picture like the Excel one (author, 2026-10-29, Example 1.3.3)

The Excel picture is the model: the program's own ribbon or toolbar on top, several columns of
the sheet (most of them empty), and rows down to the last one the example needs. Every
worksheet-style result picture should look like that and have a similar WIDE, SHORT shape, so
the pictures in one card are about the same length.

- **Do not crop to the data alone.** The first 1.3.3 crops were Rguroo's one column (120 px wide)
  and Minitab's used cells; both read as slivers. Neither is a picture of the program.
- Landed frames: Minitab `Worksheet 1` tab + C1-C6 (680x404); SPSS menus + toolbar, no title bar
  (720x351); JMP table window widened, cut below the last row (746x252); Rguroo report toolbar +
  grid (760x286). Excel is 1150x509 at 1.67 px per point.
- **Width decides how small the text gets.** A 1134 px Minitab sheet shrunk to 500 px made its
  numbers too small to read; C1-C6 keeps them readable. Show a few empty columns, not eleven.
- **Park the mouse before shooting a desktop app**, or a toolbar tooltip lands in the picture
  (SPSS showed "Redo a user action").

## Function Finder sync for a two-method card (author, 2026-10-29, Example 1.3.3)

After an OT card ships, the Finder card for the same operation must teach the same procedure.
For 1.3.3 that is `stat-tools/automation/sync_ff_random_ch01.py` (the pattern of
`sync_ff_normal_ch06_binom.py`): steps copied from the panels, written for any N and n with the
example's numbers as "for example", the panel's pictures copied to `stat-tools/img/<tool>/`, and
each picture's description read from the built panel, never retyped. Then:

- `python check_ot_ff_sync.py --ch N` must show the example matching on every menu tool. It now
  reads EVERY `<p class="mhead">` block of a panel (it used to read the first list only), ignores
  screen-reader-only text, and treats a Finder `SET UP` heading like a METHOD heading.
- `python ff_a11y_audit.py`: 0 for the card (the dashes around METHOD headings are decoration).
- `python build_client_instructions.py` so the tool pages (and the Hawkes source anchors) follow.
- Content.Interactives keeps its own copy: the Finder with the Azure instructions host rewritten to
  `Instructions/`, and the pages with `img/` rewritten to `../img/`. Check the rewrite reproduces
  the current company copy before writing over it.

## Chapters 4 and 8 are PATCHED IN PLACE: never run their builder on its own (2026-10-29)

Running `build_ch04_otech.py` by itself rewrote all 20 chapter 4 cards and stripped every
picture description (back to "Excel screenshot") and every spoken twin on the Result lines.
Those come from in-place passes that run after the build, not from the builder. To refresh
one tool's panel, do what the chapter's capture `.bat` does:

```
python splice_panel.py ch04 hk 4.5.10 4.5.11      # only that tool's panel, only those cards
python apply_result_overrides.py ch04
python apply_ch04_math.py                          # spoken Result lines
python apply_alt_inplace.py 04                     # descriptions from ot_alt4.py
python check_ot_drift.py ch04
```

Then diff each card against the last commit with the base64 stripped: only the picture,
its description and any step that quotes the screen should change. Content.Interactives
copies of the cards point Hawkes links at `../../../Shared/StatTools/Instructions/` instead
of the Azure host; check that rewrite reproduces the company copy before writing over it.

## Hypothesis tests show BOTH methods (BINDING, author, 2026-11-03)

"Some instructions use the rejection region, not the p-value, so if a tool can give
that we need to show it." Every chapter 10 panel shows the **Rejection Region
Method** (critical value) and the **P-value Method**, in that order, with the
shared steps (given values, test statistic) first and then one step per method.
The Result line carries the statistic, the critical value(s) and the p-value.

- Excel and R: two pictures behind a **Rejection Region Method / P-value Method**
  toggle; each picture ends on its own method's answer only.
- Desmos: one recording; the steps name the three-dot export (p-value) and Export
  Diagram > Bounds > alpha (critical value).
- Minitab: one tab row grouped by method (the toggle script does not nest).
- The intro is ONE sentence naming the function(s), as chapters 6-9 do ("NORM.S.INV
  returns the critical value, and NORM.S.DIST ..."). No explanation of why.
Builder: `_build/build_ch10_otech.py`; decisions:
`stat-tools/CH10_HYPOTHESIS_TEST_TOOL_METHODS.md`; author flags:
`stat-tools/CH10_AUTHOR_FLAGS.md`.

## A confidence statement beside a test (BINDING, author, 2026-11-03)

When a tool prints a confidence interval or bound beside a hypothesis test, set its
level to 100(1 - alpha), so the printout agrees with the test (Minitab Options >
Confidence level; R `conf.level`). Keep a picture only if it shows that level.

For a ONE-TAILED test the printout is a one-sided bound, not an interval: left-tailed
-> upper bound, right-tailed -> lower bound. Every such panel carries a Be aware! box
above step 1 (`<div class="warn top">`), with the numbers on screen:
"For this left-tailed test Minitab reports a one-sided 99% upper bound, 1.78, not a
two-sided confidence interval." (The bound as the output prints it, minus sign twinned
"negative "; Hala 2026-12-03, OT walk 11.2.1 D8 and 11.2.2 D2: "two-sided" in every bound
note, Minitab and R alike, because R prints "99 percent confidence interval: NA 1.783035".)

DESMOS ROUTE (BINDING, Hala 2026-12-03, OT walk 11.2.2): the panel uses Desmos's own menus
(inference test, Export Diagram, Cumulative Probability), never a typed formula the menu can
give. See hawkes-tech-capture-desmos "Menu first".

WELCH df NOTE (Hala 2026-12-03; BEG4 says "Welch's df" and "conservative df"). Every
panel whose tool uses Welch's df carries, at the top, with the tool's own numbers:
"Be aware! <Tool> uses Welch's df, <df as shown>, so its critical value is <crit>.
With the conservative df, the smaller of n1 - 1 and n2 - 1, df = 14 and the table value
is t0.05 = 1.761. The test statistic, t ~ <t>, is less than both, so the conclusion is
the same." (t0.05 as <var>t</var><sub aria-hidden="true">0.05</sub><span class="sr-only">
sub 0.05</span>.) Order at the top: Hawkes availability note, df note, other notes. Two-tailed tests print an ordinary interval and get no box. A tool
whose output shows no interval (Excel, SPSS with CITYPES=NONE, Rguroo with the CI
methods unticked, Desmos with Confidence Interval folded) gets no box -- check the
picture, do not assume. Chapter 10 has it on Minitab 10.2-10.5 and R 10.4.2/10.4.4.

## Sources: every function and method links to the tool's own latest docs (BINDING, 2026-11-03)

Every panel cites the vendor's own, most recent documentation for each function it
calls and each dialog it opens -- not only Excel. Chapter 10 shipped with links on the
Excel and R panels only; the other tools had `refs=[]`. Read each page before adding it
to `tool_docs.py` (quote + date), use the newest version the vendor publishes, and let
the builder fail when a key is missing. Where the vendor documents nothing (Rguroo has
no Variance Inference chapter), cite nothing rather than a page that does not support
the step. To refresh links in a SHIPPED widget, replace only its Sources block: a plain
rebuild throws away picture descriptions patched in after the build.

The Hawkes Stat Tool's Chapter 10 panels show both methods like every other tool:
two verified captures per example (Critical value approach, P-value approach), built by
`ot_hk_ch10.py` from `hawkes_stattool_shots_ch10.py`.

## Hawkes Stat Tool pages added for the Finder (2026-11-04)

Continuous Distributions > Chi-Square (inverse) (`chiinv.js`) and Chi-Square (probability)
(`chiprob.js`), built like F inverse / Student t probability, with smoke tests; captured by
`hawkes_ff_chicrit_shots.py` / `hawkes_ff_chiprob_shots.py`. A card note names no lesson
example (the Finder is shared by BEG, DBS and DIS) and never compares tools.
