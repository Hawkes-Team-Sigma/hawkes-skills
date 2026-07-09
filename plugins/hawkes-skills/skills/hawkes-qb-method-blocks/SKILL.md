---
name: hawkes-qb-method-blocks
description: >
  Build the "how to find the value" method block for a Hawkes QB question whose
  solution or Step-By-Step shows a lookup (area under the normal curve, a
  probability, a cumulative or critical value). ALWAYS use this when a BEG/DBS/CLC
  stats question needs the table method, the technology method, or both. House
  standard: ask the author "table, technology, or both", then emit renderer-safe
  HTML. Table method is a scrollable standard-normal table with textbook-style row,
  column, and intersection highlighting in the solution. Technology method is the
  embedded "Technology Instructions" tool filtered to the function (a compact op
  iframe via tech_embed), NOT hand-built TI/Excel/Desmos cards (those are legacy).
  Triggers: table or technology, using technology, Technology Instructions,
  external technology software, standard normal table in the solution, show both
  methods, method tabs, embed the function finder, filtered function, 6.2 area
  question with table and technology.
---

# Hawkes QB Method Blocks — table / technology / both

Use this WITH `hawkes-qb-authoring` and `hawkes-beg-authoring-rules`. It owns one
thing: the block in a Solution / SBS that shows **how** the student finds a value
(an area, a probability, a critical value) — by reading a **table**, by the
embedded **Technology Instructions** tool (the filtered function finder), or
**both**.

**Process change (current standard):** the technology method is now the embedded
**Technology Instructions** tool filtered to the function — a compact iframe with
`?op=<slug>` — **instead of** hand-built TI / Excel / Desmos formula cards. The old
cards (`tech_cards`) are legacy, kept only for questions that still want
value-filled cards. The section header reads **"Technology Instructions"** (not
"external technology software").

> **Answer VALUE, tolerance & decimals live in `hawkes-qb-tech-answers`.** This
> skill owns the *instructions* block (table / Technology Instructions). For the
> ANSWER VALUE of a calculation question -- the real number each of the 9
> technologies produces, the FR `Tolerance` / `DecimalAccuracy` (2-4 dp) that
> accepts every technology and table variant with no distractor collision, and the
> TWO 100%-credit answers when a by-hand method and technology diverge (e.g. the
> 11.2 degrees of freedom) -- use `hawkes-qb-tech-answers` and its `tech_answers.py`
> engine. The binomial table/tech 0.0001 tolerance below is the same idea,
> generalized there.

## Step 0 — ALWAYS ask which tool(s)

Before writing any method block, ask the author with tappable options:

> **Which tool should this question's instructions cover?**
> - Table instructions
> - Technology Instructions (embedded tool)
> - Both (table + Technology Instructions)

Do not assume. The objective wording follows the answer ("using a table",
"using technology", or "using a table or technology").

## What each choice emits

- **Table** -> a **scrollable standard-normal table** (cumulative, area to the
  LEFT of z; z = -3.4 ... 3.4; sticky header). In the **Solution**, highlight the
  looked-up row + column teal and the intersection cell(s) yellow, textbook-style.
  In the **SBS** (practice), show the table **plain** (no highlight) so the
  student reads the value themselves.
- **Technology** -> the embedded **Technology Instructions** tool filtered to the
  function: `tech_embed("<op-slug>")` -> a compact `?op=<slug>` iframe showing
  TI-84 / Excel / Desmos / Minitab / R / Rguroo / SPSS / JMP / Hawkes + their steps
  for that one operation, with the filter bar hidden. It shows GENERIC syntax (no
  plugged-in values), so it does not reveal the answer; state THIS question's
  computed value in the solution prose. Same embed in Solution and SBS.
- **Both** -> the two blocks together. Default layout = **two checkbox
  collapsibles** ("Using a table" / "Technology Instructions"). Radio "tabs" are an
  alternative the author may prefer -- but read Gotchas first.

## Steps-driven cards (CURRENT standard for cdf-type questions)

For area / probability questions (normal, and by extension t / chi-square / binomial),
the Technology Instructions cards now show each tool's **actual documented steps**
(from the Function Finder `STEPS`), **customized** with this iteration's values, with
the extra `1 -` / difference step **inside** the card of any tool that has no direct
region (Excel, Minitab, SPSS, JMP) -- never a blanket "subtract from 1" after the
widget. Build with `scripts/steps_cards.py` `build_tech_steps(suf, tail, table_inner,
refs)` (`tail` = right / left / between) and the bell curves with
`scripts/normal_curve_svg.py`. Always pair with `hawkes-qb-tech-answers` so the table
and technology values actually agree. Full spec + how to extend to more operations:
`references/METHOD_STEPS.md`. The single-line value-filled tabs below are the prior
pattern, kept for reference.

## Value-filled 9-tool tabs (the BEG 4e 6.2.28 house pattern)

When the question wants **per-tool, value-filled instructions** (not the generic
embed), use `tech_tabs()` -- one pill tab-bar with a **Table** tab plus a
**Technology Instructions** group of nine tool tabs: TI-84, Excel, Desmos, R,
Minitab, Rguroo, SPSS, JMP, Hawkes. Each tab is a card whose syntax/steps are
filled with THIS iteration's values. Reference question:
`BEG_4e_6.2.28_RD_table_tech_tabs.json`; lesson 6.4 CQ2-CQ6 use it for
`inverse-normal`.

```python
from method_blocks import normal_table, table_highlight, build_table_tab, tech_tabs
# build time, bake highlight into a variable column (Solution only):
#   VARSET = [row + [table_highlight(row[zcol], both_tails=False)] for row in set]
table_html = re.search(r'<table class="zt">.*?</table>', normal_table(), re.S).group(0)
readoff = ("In the body of the table, find the area @Expression[7] and read off "
           "the matching z-score, z &asymp; @Expression[8].")
tab_inner = build_table_tab("@Variable.V[K]", table_html, readoff)
section = tech_tabs("cq2solm", "inverse-normal", tab_inner,
                    {"a": "@Expression[7]", "res": "@Expression[8]"})
```

- `suf` is a unique class token per widget (e.g. `cq2solm`); the editor keeps
  class-based `:checked` selectors, and `@media print` expands every panel.
- `op` is a `TAB_OPS` key: `"inverse-normal"` (area -> z) or
  `"normal-probability-cdf"` (bounds -> area). `vals` supplies the card refs:
  inverse-normal needs `{"a", "res"}`; the cdf op needs `{"lo", "hi", "z", "res"}`.
- Confirmed on the live student screen. Two-arg `vals` only -- do not nest
  collapsibles inside the tabs.

### Descriptive-statistics variant — mean / variance / SD / E(X) (no embed, no TAB_OPS)

For the **mean, variance, and standard deviation (or expected value) of a discrete
probability distribution** (Lesson 5.1) there is **no deployed `?op=` page and no
`TAB_OPS` entry** — the Function Finder's only matching operation is the raw-data
**"Descriptive Statistics: One Variable"** — so `tech_embed` / `tech_tabs` do not
apply. Hand-build the `mp-solm` 9-tool widget instead (no Table tab; mean/SD has no
lookup table). Reference: `BEG_4e_5_1_RD2_writer.json` + `build_rd2_risk.py`
(`_TOOLS` / `_card` / `_row`).

Each card = **colored header** (`Tool &middot; context`) + a **Setup** line (what to
enter where) + **one labeled `&rsaquo;` row per step** — `Mean`, `Variance`,
`Std. dev.` — each with the tool's syntax (monospace) and its **result in green**
(`color:#1e7e34;font-weight:600`); for a two-case decision question, a closing line
with the second case's `&mu;` / `&sigma;`. One step per row — never cram all three
functions onto one line.

**Weight by P(x)** — the mean is `&Sigma; x&middot;P(x)`, not the unweighted average.
Pull per-tool syntax from the Function Finder "Descriptive Statistics: One Variable"
(`STEPS` / `syn` / `sc` in `BEG_Function_Finder.html`):

| Tool | Mean | Variance | Std. dev. |
|---|---|---|---|
| TI-84 | `L3=L1×L2`, 1-Var Stats L3 → Σx | `L4=(L1−μ)²×L2`, 1-Var Stats L4 → Σx | √variance |
| Excel | `=SUMPRODUCT(A1:A7,B1:B7)` | `=SUMPRODUCT((A1:A7−μ)^2,B1:B7)` | `=SQRT(var)` |
| Desmos | `total(L_1 L_2)` | `total((L_1−μ)^2 L_2)` | `sqrt(var)` |
| R | `sum(x*p)` | `sum((x-μ)^2*p)` | `sqrt(var)` |
| Minitab | `SUM(C1*C2)` (Calc ▸ Calculator) | `SUM((C1−μ)**2*C2)` | `SQRT(var)` |
| Rguroo / SPSS | build product columns, then total/ΣΣ | `(x−μ)²·P(x)` column, total | √variance |
| JMP | formula column `x×P(x)`, then Sum | formula column `(x−μ)²×P(x)`, Sum | √variance |
| Hawkes | `Σ x·P(x)` (One-Variable Stats) | `Σ (x−μ)²·P(x)` | √variance |

Lead the widget in the Solution with one sentence, e.g. *"You can also use technology
to find the mean and standard deviation instead of building the table by hand. Choose
a tool below."* Same rendering rules as the value-filled tabs: widget CSS in **one
`<style>` at the top of the Solution** (the BEG validator's "Header must start with
'You were asked to'" warning is expected here, as in 6.2.31); **class-based**
`:checked ~` selectors; `@media print` expands every panel; place in the **Solution**
(cards are value-filled). TODO: once a `descriptive-statistics-one-variable` page is
deployed, add it to `TAB_OPS` so this can move to `tech_tabs()`.

## The Technology Instructions embed (op slug + snippet)

Find the slug in `Technology_Instructions_Embed_Links.xlsx` (Functions sheet, all
55 operations) or build it from the operation name (lowercase, non-alphanumerics ->
hyphens). Examples: Normal Probability (cdf) -> `normal-probability-cdf`; Inverse
Normal -> `inverse-normal`; Confidence Interval: Proportion ->
`confidence-interval-proportion`.

`tech_embed("normal-probability-cdf")` emits:

```html
<iframe src="https://thankful-meadow-030410610.7.azurestaticapps.net/BEG_Function_Finder.html?op=normal-probability-cdf&compact=1" style="width:100%;max-width:640px;height:480px;border:1px solid #d0d7de;border-radius:8px;display:block;margin:8px 0" title="Technology Instructions: Normal Probability (cdf)" loading="lazy"></iframe>
```

Notes: the iframe lives on the tutor page (does not print -> Word-safe). For an
exam question STATEMENT, link the tool instead of embedding (a hyperlink survives
export). The host URL is temporary until the official Hawkes BEG4 site is ready --
then update `_FINDER` in `scripts/method_blocks.py` and re-emit.

## Desmos coverage in the embed

The embedded Function Finder now fully covers **Desmos** for all 46 operations:
copy-ready syntax, numbered step-by-step instructions, the official Desmos help-page
link, and a Desmos help-center screenshot/GIF for **all 46** — the original 32 plus
14 generated to fill the gaps (chi-square, inverse t, Poisson, counting, descriptive
stats, hypergeometric, and the variance/SD CIs), all stored under
`BEG/BEG4/tools/img/desmos/`. So `tech_embed("<slug>")` surfaces Desmos
automatically; never hand-build Desmos cards.

**Correct Desmos syntax (use these exact forms in any value-filled card** — they
match `syn.ds` / `STEPS.ds` in the Function Finder and Desmos's official Supported
Functions list, May 2026):

| Operation | Desmos |
|---|---|
| Normal Probability (cdf) | `normaldist(mean, SD).cdf(lower, upper)` — two-arg interval; left tail `lower = -∞`, right tail `upper = ∞` |
| Inverse Normal | `normaldist(mean, SD).inversecdf(area)` |
| Inverse t | `tdist(df).inversecdf(area)` |
| Chi-Square left-tail cdf | `chisqdist(df).cdf(x)` |
| Chi-Square right-tail | `1 - chisqdist(df).cdf(x)` |
| Chi-Square critical value | `chisqdist(df).inversecdf(area)` |
| Binomial P(X = x) / P(X ≤ x) | `binomialdist(n, p).pdf(x)` / `.cdf(x)` |
| Poisson P(X = x) / P(X ≤ x) | `poissondist(mean).pdf(x)` / `.cdf(x)` |
| Descriptive statistics | `stats(L)`, `mean(L)`, `median(L)`, `stdev(L)` (sample) / `stdevp(L)` (pop.), `var(L)` |
| Combination / Permutation / Factorial | `nCr(n, r)` / `nPr(n, r)` / `n!` |
| Hypergeometric | `nCr(K,k)*nCr(N-K,n-k)/nCr(N,n)` |
| Plots | `boxplot(L)`, `dotplot(L)`, `histogram(L)` |
| Random sample | `random(L)` |

**The chi-square distribution is `chisqdist(df)` — NOT `chisquaredist`.** The latter
was a typo in older steps (now fixed in the Function Finder); confirmed against
Desmos's official Supported Functions list. The geometric distribution, if ever
needed, is `geodist(p)`.

`tech_tabs()` and the legacy `tech_cards`/`_f` in `scripts/method_blocks.py`
already emit the normal forms. Help links — distributions:
`https://help.desmos.com/hc/en-us/articles/360022401451-Distributions`; full
function list: `https://help.desmos.com/hc/en-us/articles/212235786-Supported-Functions`.

**Source of truth for Desmos** (use these, don't improvise): the `STEPS.ds` (steps +
images), `syn.ds` (copy syntax), and `DS_LINK` (help link) data inside
`BEG/BEG4/tools/BEG_Function_Finder.html`, plus the reference doc
`BEG/BEG4/docs/Desmos_Technology_Instructions.docx`. Every operation now has a Desmos
image, so `tech_embed` surfaces a screenshot/GIF for all of them — do not describe any
operation as "text steps only."

## RENDERING RULES — the student renderer is strict (read before building)

Learned the hard way; breaking these ships a question that looks fine in the QB
editor but is blank/broken for students.

1. **`<details>` / `<summary>` are STRIPPED.** Never use them for collapsibles.
2. **`<input type="checkbox">` collapsibles work** — the `qbcoll` pattern
   (hidden checkbox + `label[for]` + `.collapse-content`, class-based
   `:checked ~` selectors) placed at the **top level of the tutor field**.
3. **Do NOT nest an interactive widget inside another.** A checkbox-collapsible
   placed *inside* a radio-tab panel does **not** render for students. If you use
   tabs, put the table **directly** in the tab (the tab itself hides it until
   clicked) -- no inner collapse.
4. **Do NOT hoist a pile of `<style>` blocks before the `You were asked to`
   header.** It can break the whole field. One leading table-CSS block is fine;
   keep widget CSS with its widget.
5. **Always add `@media print { ... display:block ... }`** so every collapsible /
   tab expands for Word/PDF export.
6. **Per-iteration highlight = position, not id.** The editor rewrites element
   ids, so target cells with `nth-child(row)`/`nth-child(col)`, bake the tiny
   `<style>` into a variable column, inject it **only in the Solution**, and
   **scope it** with a wrapper class (`.zthl`) so it never bleeds into SBS tables.
7. **Class-based selectors only** in any `:checked ~` rule
   (`.mt input.rt:checked ~ .pans .pt`), never id-based (`#x:checked`) -- id
   selectors break in SBS sub-steps (the editor re-ids those elements).

The safest "both" layout fully confirmed on the student screen is **two top-level
checkbox collapsibles**. Radio tabs render in the editor and look nicer, but treat
them as unconfirmed until tested in the live student view.

## Scripts

`scripts/method_blocks.py` — importable, dependency-light (`statistics`):

- `tech_embed(op_slug, title=None, height=480)` — **house standard**: the
  Technology Instructions tool filtered to one function (compact `?op=` iframe).
- `tech_tabs(suf, op, table_inner, vals, title=None)` — **the 9-tool value-filled
  Table + Technology Instructions tab widget** (BEG 4e 6.2.28 pattern). `op` is a
  `TAB_OPS` key (`inverse-normal` / `normal-probability-cdf`); Desmos uses the
  latest two-arg `.cdf` / `.inversecdf` forms.
- `build_table_tab(highlight_var, table_html, readoff)` — assembles the Table tab
  inner (highlight ref + scoped table + read-off line) for `tech_tabs`.
- `tech_cards(rows)` — **legacy** TI/Excel/Desmos formula cards (`rows` = list of
  `(z_arg, result_or_None)`; `None` -> SBS, function only); kept only for
  value-filled-card questions. Desmos now emits the two-arg `.cdf(-∞, z)` form.
- `normal_table()` / `ZTSTYLE` — static scrollable cumulative table + its CSS.
- `table_highlight(zstr)` — per-iteration solution highlight `<style>` (bake into
  a variable column; inject inside a `.zthl` wrapper in the Solution only).
- `collapsible(suf, label, content)` — checkbox collapsible (qbcoll).
- `method_section(method, table_inner, tech_inner, layout)` — assembles
  `"table"` / `"technology"` / `"both"`.

See module docstrings and `references/METHOD_PATTERNS.md` for exact HTML, the
z-arg/result conventions, and worked Solution vs SBS examples.

## Deliverable conventions

- Question JSON -> `.../json writer/Chapter N/`, named like
  `BEG_4e_<section>_RD_<desc>.json`; keep a preview HTML alongside.
- Validate with both `validate_format_b.py` scripts (0 errors) before delivery.

## Binomial method blocks + table/technology answer tolerance (REQUIRED)

Binomial cumulative questions now use `tech_tabs()` with a binomial op, the same
9-tool widget as the normal ops. Ops available in `method_blocks.py`:

- `binomial-upper`   → P(X > x) = 1 − P(X ≤ x)   · vals: `{n, p, x, res}`
- `binomial-atleast` → P(X ≥ m) = 1 − P(X ≤ m−1) · vals: `{n, p, xm1, m, res}`
- `binomial-equal`   → P(X = x)                   · vals: `{n, p, x, res}`

Build the **Table** tab from `cum_binom_table(n, p_used, x_look, pcols, caption)`
(cumulative P(X ≤ x), the looked-up cell pre-highlighted).

**The table answer can differ from technology by 0.0001** — the table method reads
an already-rounded cumulative value and subtracts, while technology rounds the
full-precision result. So for EVERY binomial cumulative FR answer you MUST:

1. Call `binom_table_tech(n, p, event, k)` to get both rounded answers plus the
   tolerance metadata:
   ```python
   v = binom_table_tech(n, p, "upper", seats)
   # v["ans_tech"], v["ans_table"], v["cdf_table"], v["cdf_arg"], v["tolerance"]
   ```
2. Store `ans_tech` as the FR answer value, and attach `v["tolerance"]`
   (== `TABLE_TECH_TOLERANCE` = `{"Tolerance":"0.0001","DecimalAccuracy":"4"}`) to
   the FR **step**'s `metadata`, so a student who used the table (`ans_table`) and
   one who used technology (`ans_tech`) BOTH get full credit.
3. In the Solution, show each method's own rounded result — the table-derived
   answer (`1 − cdf_table = ans_table`) inside the Table tab read-off, and the
   technology value (`ans_tech`) in the tool cards — plus a one-line note that the
   two can differ by 0.0001 and either is accepted.
4. Guard: reject any iteration where a distractor lands within the tolerance of the
   correct answer (this also catches degenerate setups, e.g. an "all show up"
   distractor that equals P(X > n−1)).

This validation is not optional — a binomial cumulative FR answer without the
tolerance will mark a correct table-read answer wrong whenever the two methods'
last digit differs.
