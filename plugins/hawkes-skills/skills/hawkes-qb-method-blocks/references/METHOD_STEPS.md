# Steps-driven method-block cards (current house standard)

> ## THE CARD SHAPE IS FIXED — copy the lesson's sibling, don't compose one
> ## (Elite, 6.4.CQ4, 2026-08-30. HARD.)
>
> Elite's finding was *"the Technology Instructions are significantly different
> from the previously reviewed cases … no clear guidance on how to perform the
> required steps"*. The defect was a card written as a **paragraph of prose**
> instead of the house shape. Consistency here is checked by eye, across
> questions in the same lesson, so **open the sibling question that has already
> passed review and match it** — for an inverse-normal item in 6.4 that is
> 6.4.CQ2. Do not invent wording.
>
> ```html
> <div style="border:1px solid #e1e4e8;border-radius:8px;margin:6px 0;overflow:hidden">
>   <div style="background:#3a3a3c;color:#fff;font-weight:600;padding:7px 12px">TI-84 Plus &middot; [fn]</div>
>   <ol style="margin:8px 0 8px;padding-left:22px;font-size:13px;line-height:1.55">
>     <li>Press 2nd then VARS to open DISTR; scroll to <code>@Expression[n]</code> and press ENTER;</li>
>     <li>Enter area = @Expression[a], <var>&mu;</var> = @Expression[m], <var>&sigma;</var> = @Expression[s] (tail: LEFT);</li>
>     <li>The <var>z</var>-score is <span style="color:#1e7e34;font-weight:600">@Expression[r]</span>.</li>
>   </ol>
> </div>
> ```
>
> Binding details, all of them findings someone has already had:
>
> - **`<ol>`/`<li>`, never a prose `<span>`.** One step per action the student
>   performs — open the menu, fill the fields, read the result.
> - **List punctuation §5a.4:** every item ends `;`, the last ends `.`
> - **The last step states the result**, in `color:#1e7e34;font-weight:600`.
> - **Every value is an `@Expression[…]` ref** — including the distribution's
>   mean and standard deviation. `Mean 0, SD 1` typed as text is the §2 defect
>   Elite reported alongside the shape one; build `0` and `1` as expressions.
> - **Dotted and run-together names take their twin** — `NORM dot S dot INV`,
>   `IDF dot NORMAL`, `inv Norm`, `dot inverse cdf`.
> - **Menu paths are written out as chips or plain words**, one per step:
>   *"Choose Calc then Probability Distributions then Inverse Cumulative
>   Distribution Function;"*
> - **The header names the tool and the function**, `Tool &middot; function`.
> - **Card colours are per tool and fixed:** TI `#3a3a3c`, Excel `#217346`,
>   Desmos `#2f9e44`, R `#276DC3`, Minitab `#4b2e83`, Rguroo `#6f42c1`,
>   SPSS `#1f5fa6`, JMP `#e36c0a`, Hawkes `#b8121b`.
> - **LaTeX in the card's expressions follows the sibling too** —
>   `\text{inv}\text{Norm}\left(`, `\text{qnorm}\left({\variable[V][D]}\right)`,
>   split function names, `\left( \right)`, braced refs.
>
> **The refs contract (all four tails, corrected 2026-08-30).** The templates no
> longer compose any mathematics; the caller supplies it built:
>
> | ref | what it holds |
> |---|---|
> | `{z}` `{phi}` `{ans}` | the z-score, the left area, the answer |
> | `{one}` | a built `1`, for "subtract from …" |
> | `{mu}` `{sd}` | the standard normal's mean and SD |
> | `{e99}` `{ninf}` | the TI bounds `1E99` / `{-1E99}` |
> | `{ncmd}` | the TI DISTR entry, `\text{normal}\text{cdf}\left(` |
> | `{dnorm}` `{dargs}` | `normaldist(0,1)` and the `.cdf` argument list |
> | `{xlargs}` `{rcmd}` `{spargs}` `{jmp}` | the per-tool argument lists / whole commands |
> | `{sub}` | the subtraction, as ONE expression |
> | `{z1}` `{z2}` `{phi1}` `{phi2}` `{sub2}` `{xlargs1/2}` `{spargs1/2}` | the between-tail equivalents |
>
> **Dotted names keep the twin, only their ARGUMENTS are built** — `NORM.S.DIST`
> and `CDF.NORMAL` cannot enter the Builder, because every MathML variant speaks
> "period". Run-together names are split in the Builder (`{ncmd}`) or twinned in
> the header (`normalcdf`, `invNorm`).
>
> **Where a leading `1 −` would sit as literal text, the step is reworded** —
> "enter `CDF.NORMAL(…)`, then subtract the result from `{one}`" — rather than
> building a dangling operator expression. Author's ruling, 2026-08-30.
>
> **Infinity bounds are glossed in words** — "(for positive infinity)", not
> "(for +∞)". The character and the minus entity both read unpredictably.

> **The "You may also use technology" sentence has a carve-out.** §4's rule
> (linked in the Hint, plain above the block in the Solution) assumes a
> technology-only block. When the widget's first tab is **Table**, the lead-in
> names both routes and there is no separate house sentence:
> `<p>Read the <var>z</var>-score with a table or technology.</p>`
> (Elite's own edit on 6.4.CQ4, 2026-08-30.)

The **Technology Instructions** cards in a method block show, per tool, the **actual
documented steps** to get *this* value — not a single syntax line, and not a generic
example followed by a "for this problem" line. The steps are **customized**: the
iteration's values are written directly into each step, and the last step shows the
result in green. Where a tool has no direct way to get the region asked for, the extra
step (e.g. Excel/Minitab/SPSS/JMP's `1 −`) appears **inside that tool's card** — never
as a blanket "subtract from 1" after the widget.

This supersedes the older single-line `tech_tabs()` cards for cdf-type questions.

## Source of the steps

The authoritative per-tool steps live in the **BEG Function Finder**
(`BEG/BEG4/tools/BEG_Function_Finder.html`), in the `STEPS` object:
`STEPS[tool]["<Operation Name>"]` → a list of `{t: step_html, img}`. Tools carry real
steps for most ops; some (SPSS, JMP, Hawkes on several ops) have none — use a concise
authored fallback that follows the same method. Read the documented steps before
writing a card so the method (and any `1 −` step) matches what each tool actually does:

- **TI-84** `normalcdf(lower, upper, μ, σ)` — handles any tail via the bounds
  (`-1E99` / `1E99` for ±∞). No `1 −`.
- **Excel** `NORM.S.DIST(z, TRUE)` returns the **left** area only → right tail needs
  `1 − …`; a between-area needs the **difference** of two cumulatives.
- **Desmos** `normaldist(0,1)` + Cumulative Probability with a **Region** picker
  (Left / Right / Inner) — direct for every tail; shortcut `.cdf(lower, upper)`.
- **R** `pnorm(z)` (left) / `pnorm(z, lower.tail=FALSE)` (right) / difference (between).
- **Minitab** cumulative returns the **left** area → right tail `1 −`, between = difference.
- **Rguroo** Probability Calculator with a **region** selector (Below / Above / Between)
  — direct for every tail.
- **SPSS / JMP / Hawkes** — CDF.NORMAL / Normal Distribution / the Normal tool; left
  directly, right via `1 −`, between via the difference.

### Minitab is the WEB app, and Rguroo starts at the toolbox (2026-09-17)

Two routes that the cards used to get wrong, found by checking chapters 6 and 7
against the Other Technologies panels and the Function Finder:

- **Minitab web, not desktop.** The card goes `Calc > Probability Distributions >
  Cumulative Distribution Function` (or `Inverse Cumulative Distribution
  Function`), then **Form of input: A single value** and **Value**. The desktop
  dialog &mdash; `Calc > Probability Distributions > Normal`, *Cumulative
  probability*, *Input constant* &mdash; is a different app and does not belong in a
  BEG4 card. Chapter 7 shipped five cards on the desktop route before this was
  caught.
- **The Value goes in with Form of input.** The dialog reads Form of input, Value,
  Distribution, Mean, Standard deviation, so the steps go down it in that order.
  Setting the distribution first and typing the Value afterwards is not how the
  box reads. The only exception is a between-area, whose two runs take different
  values &mdash; there the Value stays in its own step.
- **Rguroo names the way in and the radio.** `Probability-Simulation` toolbox, then
  `Probability > Probability Calculator > Continuous`; then **Values &rArr;
  Probability** (or **Probability &rArr; Values** for an inverse) before the
  distribution and the region. "Open Probability Calculator then Continuous then
  Normal" is where you arrive, not how you get there, and the forward cards used
  to leave the radio unmentioned though the inverse cards named theirs.

Still on the desktop route, for whenever chapter 5 gets the same pass: the
binomial and Poisson entries in `scripts/method_blocks.py`.

## Building the widget

`scripts/steps_cards.py`:

- `build_tech_steps(suf, tail, table_inner, refs, title="Find the Area")` — the pill-tab
  widget (Table + the 9 tool tabs) with steps-driven cards. For the normal distribution
  use the **Other Technologies templates** (2026-10-29, the OT panels are the source of
  truth):
  - `left-z`, `right-z`, `between-z`: 6.2, a z-score;
  - `left-x`, `right-x`, `between-x`: 6.3 on, x with μ and σ;
  - `invnorm-z`, `invnorm-x`: 6.4;
  - `left-binom`, `right-binom`, `between-binom`: 6.5;
  - the `-prop` set: 7.3.

  Pass each tool's own value as `refs["_ans"]`, from `ff_cards.precision(x, op)`; JMP takes `"jmp_calc"`. The Hawkes card gets the availability note automatically, and the widget carries the `<br />&nbsp;` before its panel. The refs contract is in `steps_cards.py`, at the head of the OT section. The older `"right"`, `"left"`, `"between"` and `"invnorm"` keys are superseded; they standardize first and show one value for every tool. `refs` supplies EVERY mathematical string the steps interpolate —
  see the refs-contract table at the top of this file. It is no longer just the
  values: since 2026-08-30 the templates compose no mathematics at all, so the
  argument lists, commands, bounds and the standard normal's mean and SD are
  passed in built too. Pass `@Expression[...]` refs throughout (so the steps
  value-fill per iteration); a missing key raises `KeyError` at generation
  time rather than shipping a literal `{placeholder}`.
- `STEP[tail][toolkey]` — the per-tool customized step templates. To add an operation
  (t-interval, chi-square, binomial, …), add a `STEP` section keyed by that op/tail,
  transcribing the tool's documented steps from the Function Finder and weaving the
  value refs in. Keep the `1 −` / difference step only for the tools that need it.

`table_inner` comes from `method_blocks.build_table_tab(highlight_ref, table_html,
readoff)` exactly as before. For a **between** question the highlight column holds a
**dual** highlight (both z cells) — see `scripts/normal_curve_svg.py` callers.

## The normal-curve SVG

`scripts/normal_curve_svg.py` (self-contained; the invariant bell outline is embedded):

- `make_svg(mu_label, x_label, z, tail)` — one-bound curve, `tail` ∈ `"left"`/`"right"`,
  shaded from the z-tick to the open end.
- `make_svg_between(mu_label, a_label, b_label, z1, z2)` — middle-band curve shaded
  between the two z-ticks, with a, μ, b labels (a-label suppressed when it sits on μ).

Both place the mean at pixel x = 230 with scale `200/3.7` px per z. The SVG depends only
on z (and the labels), so changing σ while keeping μ/z leaves it valid. Round-trip the
generator against a question's existing rows before trusting it on new data.

## Dual highlight (between)

Highlight **both** z cells: for each z, teal its row + column and yellow the
intersection. Bake the combined `<style>` into a variable column and inject it inside
the Solution's `.zthl` wrapper (Solution only — SBS tables stay plain), same as the
single-highlight rule in the parent skill.

## Answer accuracy (always pair with hawkes-qb-tech-answers)

Steps-driven cards make the divergence between the table (rounded z) and technology
(full precision) visible, so the **values must actually agree**. Before shipping, run
the `hawkes-qb-tech-answers` engine on every iteration: regenerate any iteration whose
table and technology results differ (for cdf questions, pick bounds giving clean 2-dp
z-scores), set the FR Tolerance / DecimalAccuracy, and confirm no distractor collision.
The steps show the method; that skill guarantees the number.

## Gotchas

- **Negative z in a LaTeX context:** store z with a plain `-`, NOT the `&#8722;` entity.
  The z column is rendered inside the LaTeX z-formula (`z=\dfrac{x-\mu}{\sigma}=…`), and
  `&` is LaTeX's alignment character → "Misplaced &". Entities are fine only in the HTML
  card text, never in a value that feeds an expression.
- Keep the render-safety rules from the parent SKILL.md (class-based `:checked`
  selectors, `@media print` expansion, one leading table `<style>`, no nested widgets).

## House rules the cards must follow

- **Every equation is one Expression Builder entry.** The z-formula, the `1 − Φ`
  subtraction (right tail), and the `Φ₂ − Φ₁` difference (between) are each a single
  `expressions[]` entry (LaTeX `value` + `mathml`) referenced by `@Expression[N]` —
  never built inline from literal operators and separate refs. Pass the subtraction
  expression into the card templates via the `{sub}` (right) / `{sub2}` (between) ref;
  the lead-in reuses the existing z-formula expression(s). See the
  `hawkes-beg-authoring-rules` reference `EXPRESSION_BUILDER_RULE.md`.
- **Em-dashes take no surrounding spaces** (`word&mdash;word`, not `word &mdash; word`).
- **Do not duplicate a main-flow lead-in.** Between questions already carry a z-formula
  lead-in region; cut the header at the SVG and add exactly one lead-in.

## Inverse-normal cards (percentile → cutoff, added for lesson 6.4)

`STEP['invnorm']` carries the per-tool inverse-normal steps (from the Function
Finder's "Inverse Normal" entry). Each tool takes the **area to the LEFT** of the
cutoff and returns the cutoff *x* directly (non-standard invNorm): TI `invNorm(`,
Excel `NORM.INV`, Desmos `normaldist(μ,σ).inversecdf(area)`, R `qnorm`, Minitab
inverse cumulative, Rguroo Probability⇒Values Lower-Tail, SPSS `IDF.NORMAL`, JMP
`Normal Quantile`, Hawkes Normal (inverse). The **Table** card finds *z* from the
body, then `x = μ + zσ` (a single Expression Builder entry).

Refs: `{area}` (left-tail area), `{mu}`, `{sd}`, `{ans}` (cutoff x). Headers come
from `HDR_INV` (via `HDR_BY_OP`/`_hdr_for`), so the cards show the inverse function
names rather than the forward-area ones.

**Table-vs-technology divergence.** Inverse-normal amplifies the 2-dp table-z: the
table cutoff `μ + (table z)σ` and the technology cutoff `invNorm(area, μ, σ)` can
differ once the display precision is fine. Whether they collide depends on the
rounding: nearest ms / 0.1% / nearest-10 usually absorbs it (table == technology),
but nearest **cent** does not. When they differ, the correct answer is the
technology value and the Table card carries a one-line note that the 2-dp read-off
is a close estimate while technology returns the precise cutoff.

### The boxes show the technology's EXACT value (core principle)

Each tool card's green result is the **exact value the technology returns**, shown
to full working precision &mdash; NOT the final rounded answer. The rounding to the
keyed answer is a separate closing step in the conclusion ("Rounding to the nearest
dollar/ms/&hellip; gives &hellip;"). The Table card likewise shows its own exact
computation `x = μ + (2-dp z)σ` (which can differ in the trailing digits from the
technology value); both then round to the same keyed answer. This is the point of the
block: surface the exact per-tool result independent of the display rounding.
