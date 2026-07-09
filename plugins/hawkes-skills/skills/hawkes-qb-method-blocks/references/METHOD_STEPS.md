# Steps-driven method-block cards (current house standard)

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

## Building the widget

`scripts/steps_cards.py`:

- `build_tech_steps(suf, tail, table_inner, refs, title="Find the Area")` — the pill-tab
  widget (Table + the 9 tool tabs) with steps-driven cards. `tail` ∈ `"right"`, `"left"`,
  `"between"`. `refs` supplies the value refs the steps interpolate:
  - right / left: `{"z", "phi", "ans"}`
  - between: `{"z1", "z2", "phi1", "phi2", "ans"}`
  Pass `@Expression[...]` refs (so the steps value-fill per iteration).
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
