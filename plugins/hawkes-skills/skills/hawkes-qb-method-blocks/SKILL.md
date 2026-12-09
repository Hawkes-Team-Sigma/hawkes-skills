---
name: hawkes-qb-method-blocks
description: "Build the how-to-find-the-value method block for a Hawkes QB question whose solution or Step-By-Step shows a lookup (area under the normal curve, a probability, a cumulative or critical value). ALWAYS use when a BEG/DBS/CLC question needs the table method, the technology method, or both: ask the author table, technology, or both, then emit renderer-safe HTML. The table method is a scrollable standard normal table with textbook-style row, column and intersection highlighting; the technology method is the value-filled 9-tool tab widget (TI-84, Excel, Desmos, R, Minitab, Rguroo, SPSS, JMP, Hawkes), steps-only cards, never an iframe. Triggers: table or technology, tech block, Technology Instructions, 9-tool widget, standard normal table in the solution, show both methods, method tabs, method-disagreement note, you may also use technology, technology link in a new tab, hint link vs solution plain text, accessibility, NVDA, aria-label on a formula."
---

# Hawkes QB Method Blocks — table / technology / both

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


Use this WITH `hawkes-qb-authoring` and `hawkes-beg-authoring-rules`. It owns one
thing: the block in a Solution / SBS that shows **how** the student finds a value
(an area, a probability, a critical value, a quartile) — by reading a **table**,
by the **Technology Instructions 9-tool widget**, or **both**.

**Process change (CURRENT standard):** the technology method is the **value-filled
9-tool tab widget** — one pill tab-bar over nine steps-only cards (TI-84, Excel,
Desmos, R, Minitab, Rguroo, SPSS, JMP, Hawkes), each card showing that tool's own
steps and the value **exactly as that tool displays it**. **NO IFRAMES — EVER.**
The Function Finder iframe embed (`tech_embed` / `?op=<slug>`) is **retired**: do
not emit an `<iframe>` in any question field, Solution, SBS, or statement. The old
single-line formula cards (`tech_cards`) are also legacy. The section header reads
**"Technology Instructions"** (not "external technology software").

> **The Hawkes card carries an availability note — see
> `hawkes-tool-availability-note`.** The Hawkes Tool ships with **BEG4 only** and
> a BEG4 instructor can hide it, but the 9-tool widget runs in BEG4, DBS and CLC
> alike. That skill owns the approved string, the slate tint, the QB-only border,
> and the rule that Hawkes stays **last** and never opens by default. Do not
> reword the sentence here.

**Card content rules (the TH6 3.3 standard):**

- **Steps only** — a Setup line plus one labeled `&rsaquo;` row per step. Do NOT
  add prose explaining or comparing the tools inside or around the cards.
- **Each card shows what the student would SEE in that tool** — the tool's own
  displayed full-precision value in green (e.g. Excel `QUARTILE.EXC` shows
  `555.35` / `801.075`, R `quantile()` shows `559.475` / `766.25`, SPSS shows
  `555.3500` / `801.0750`) — never the rounded answer.
- **The Solution prose uses the ROUNDED answer**; the accepted FR answers come
  from `hawkes-qb-tech-answers` (multi-CA per method cluster, per-answer
  `textBoxes` when a step has several boxes).
- When tools legitimately disagree (quartiles, IQR, mode, Welch df), close the
  widget with a note. For **quartiles / IQR (3.3) and mode (3.1)** paste the full
  method-breakdown block from `references/METHOD_NOTES.md`; for other cases (Welch
  df, etc.) one line is fine: values vary with the tool's convention and each
  method-consistent answer is accepted.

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
> - Technology Instructions (9-tool widget)
> - Both (table + Technology Instructions)

Do not assume. The objective wording follows the answer ("using a table",
"using technology", or "using a table or technology").

## The "You may also use technology" sentence — in the hint AND the Solution (author, 2026-10-24)

> **DECIDED 2026-10-24 by the author; this replaces the 2026-09-02 "hint only"
> ruling.** A step that carries a tech block has the sentence in BOTH places
> it has: **linked in the hint, plain (no link) in the Solution**. The 9.2
> rebuilds and later builds already put the plain sentence in the Solution; the
> hint-only rule is retired.
>
> **A step has either a hint or a Step-By-Step, never both** (author,
> 2026-10-24). So the linked sentence goes in the hint only when the step HAS a
> hint. A step with a Step-By-Step gets no hint, and no hint is added to carry
> the link (BEG 3e 9.2.6 was given one by mistake and it was removed).

**Sentence:** "You may also use technology" (**not** "You can also use…", **not**
"You can also solve this using…" — that older phrasing is retired).

| Field | Markup | Why |
|---|---|---|
| **Hint** (only when the step has a hint, i.e. no Step-By-Step) | "You may also use technology." with the link on the word `technology`, opening in a new tab | the hint is where the student is sent to go learn the tool |
| **Solution** | "You may also use technology to calculate <the quantity>." as plain text, no link, after the worked result and a blank line, right before the block | the student is told technology is an option before the widget; the instructions are right there, so no link |

The Solution order is: worked result, the plain sentence, the block, the final
answer ("Therefore, ..."), then the method-difference note last (below).

**Carve-out (unchanged):** when the block's first tab is **Table**, the Solution's
lead-in names both routes ("Read the <var>z</var>-score with a table or
technology.") and there is no separate sentence there; the hint still carries the
linked one when the step has a hint. See `references/METHOD_STEPS.md`.

> **A topic still in production keeps the nearest one as a PLACEHOLDER — never
> remove the link** (author, 2026-09-23, settling Elite's 3.3.TB8 note). Elite
> flagged TB8's hint for linking `topic=One%20Variable` behind a percentile
> found by counting: *"either replace it with the correct Technology
> Instructions… or remove the hyperlink if the appropriate instructions are not
> available."* Of those two, **replace is the house answer and remove is not**:
> a percentile page exists and is being built, so the link stays on the nearest
> topic until its URL lands, and is then repointed in one pass.
>
> Removing it looks tidy and costs more than it saves. The sentence without a
> link is the Solution's form, not the hint's, so the question drifts out of
> the hint-vs-Solution shape above; `validate_format_b.py` reports the missing
> link (correctly); and nothing then records that a link is owed. **The rule is
> that every hint carrying a tech block carries a linked "technology" — a
> placeholder topic does not suspend it.**
>
> Chapter 3 points all 11 of its links at `topic=One%20Variable`, so they
> repoint together. Resolve any NEW anchor against
> `Function_Finder_Link_Map.html` rather than typing a topic string.

**Hint (linked):**

```html
<p>You may also use <a href="https://www2.hawkeslearning.com/Statistics/technology-table.html?view=topic&amp;topic=Chi-Square%20Distribution%20%3E%20Critical%20Value" target="_blank" rel="noopener">technology</a>.</p>
```

**Solution (plain):**

```html
<br /><br />You may also use technology to calculate the critical <var>t</var>-value.<style>…</style><div class="mp-…">…</div>
```

Never put the linked form in the Solution.

## The method-difference note, last in the Solution (author, 2026-09-30)

Every free-response part with a table (or hand) route and a technology block ends with ONE
note after the final answer: *"Note: Technology may show more decimal places than the table,
but both give the same answer when rounded."* ("may show", author 2026-10-25: a tool can show the exact value) when every route rounds the same; otherwise
the other route is a second 100% answer (Tolerance "0") and the note says the answers may
differ, why, and that both are accepted. The note never names a tool. The full rule, the
reasons and the one exception live in `hawkes-qb-tech-answers`, "The method-difference
note".

## Technology instruction links ALWAYS open in a new tab (QB editors, 2026-08-04)

**Every** link to the technology instructions carries `target="_blank"` (add
`rel="noopener"`). A same-tab navigation drops the student out of the question they
are working on and loses their entry. This applies to the hint sentence above and
to any other technology-instructions anchor anywhere in a question.

**The URL is the legacy Hawkes lesson page**, not the new Function Finder host:

```
https://www2.hawkeslearning.com/Statistics/technology-table.html?view=topic&topic=<URL-encoded topic>
```

- The topic value is the **old topic label** — the third element of each `MAP` row
  in `beg-evaluation/stat-tools/Function_Finder_Link_Map.html`, which is the source
  of truth for old-label ↔ op-slug pairs. Hierarchical topics use a URL-encoded
  `>`: `Chi-Square%20Distribution%20%3E%20Critical%20Value`.
- Encode the `&` as `&amp;` inside the HTML attribute.
- **Host:** use `https://www2.` — that is `OLD_BASE` in the link map. The shipped
  bank also contains `http://www.` (120 links) and `https://www.` (112) variants
  from earlier rounds; do not copy those forward, and prefer `https`.
- Regenerate/verify a link from the link map rather than hand-typing a topic
  string — the labels contain spaces, parentheses, and `>` that are easy to
  mis-encode.

> **This is a link, not the retired iframe.** The no-iframes rule below still
> stands: `tech_embed` / `<iframe>` must not appear in any question field. A
> plain anchor opening in a new tab is the supported way to point at the
> instructions.

## What each choice emits

- **Table** -> a **scrollable standard-normal table** (cumulative, area to the
  LEFT of z; z = -3.4 ... 3.4; sticky header). In the **Solution**, highlight the
  looked-up row + column teal and the intersection cell(s) yellow, textbook-style.
  `table_highlight()` also emits the **spoken announcement** of the highlighted
  cell — colour is not an accessible name, so a screen-reader student otherwise
  meets 700 four-decimal numbers with nothing marking the one that was looked up
  (`ACCESSIBILITY_MARKUP_STANDARDS.md` §4a; `scripts/a11y_table.py`).
  In the **SBS** (practice), show the table **plain** (no highlight) so the
  student reads the value themselves — no highlight, no announcement, or it
  hands over the answer.
- **Technology** -> the **value-filled 9-tool tab widget**: a pill tab-bar
  (Technology Instructions: TI-84 / Excel / Desmos / R / Minitab / Rguroo / SPSS /
  JMP / Hawkes) over one steps-only card per tool, each filled with THIS
  question's values and the result exactly as that tool displays it. Build with
  `tech_tabs()` when the operation has a `TAB_OPS` entry, otherwise hand-build
  with `scripts/solm_widget.py` (`scard` + `solm_tech_only`). **Never an iframe.**
- **Both** -> one widget whose first tab is **Table** followed by the nine tool
  tabs (the 6.2.28 layout), or two top-level checkbox collapsibles. If the
  operation has no lookup table (quartiles, descriptive stats), use the
  technology-only widget — no Table tab.

## Steps-driven cards (CURRENT standard for cdf-type questions)

For area / probability questions (normal, and by extension t / chi-square / binomial),
the Technology Instructions cards now show each tool's **actual documented steps**
(from the Function Finder `STEPS`), **customized** with this iteration's values, with
the extra `1 -` / difference step **inside** the card of any tool that has no direct
region (Excel, Minitab, SPSS, JMP) -- never a blanket "subtract from 1" after the
widget. Build with `scripts/steps_cards.py` `build_tech_steps(suf, tail, table_inner,
refs)` and the bell curves with `scripts/normal_curve_svg.py`. Always pair with
`hawkes-qb-tech-answers` so the table and technology values actually agree. Full spec +
how to extend to more operations: `references/METHOD_STEPS.md`. The single-line
value-filled tabs below are the prior pattern, kept for reference.

### Normal distribution: the Other Technologies templates (USE THESE, 2026-10-29)

**The Other Technologies panels are the source of truth** (team rule). The templates
below copy the OT panels' route for each tool (BEG4 ch06), so a new question teaches
what the learn screen teaches. Pick the `tail` by what the question gives the tools:

| `tail` | lesson | the tools are given |
|---|---|---|
| `left-z` `right-z` `between-z` | 6.2 | a z-score; mean 0, SD 1 (Excel `NORM.S.DIST`) |
| `left-x` `right-x` `between-x` | 6.3 on | the value x, μ and σ directly (Excel `NORM.DIST`) |
| `invnorm-z` `invnorm-x` | 6.4 | the area to the left; the tool returns z or x |
| `left-binom` `right-binom` `between-binom` | 6.5 | the corrected bound, the mean np, and σ = sqrt(np(1−p)) typed as an expression (to 6 decimals in Minitab and JMP, whose fields take a number only) |
| `left-prop` `right-prop` `between-prop` `twotail-prop` | 7.3 | p and the standard error |

What every card does, as the OT panels do:
- **Excel:** labels in column A, values in column B, then a formula of cell references. A right tail subtracts from `{one}` in its own step; no formula opens with a literal `1-`.
- **Desmos:** the Distribution builder with the mean and stdev filled in, and the caret step for full precision.
- **Minitab:** Calc › Probability Distributions › (Inverse) Cumulative Distribution Function, with a column of values for between.
- **SPSS:** a variable `z` (`a` for an area).
- **JMP:** the Distribution Calculator.
- **Hawkes:** Region, values, Calculate. The availability note is added automatically.

**Each tool shows its own value.** Pass `refs["_ans"] = {tool: ref}`, built from
`ff_cards.precision(x, "Normal Probability")` (or `"Inverse Normal"`):

| tool | shows |
|---|---|
| TI-84 | the TI-84's own value: pass `ti=(lo, hi, mu, sd)` and normalcdf comes from the TI-84's formula (hawkes-qb-tech-answers rule 7); 7 significant digits only without inputs (invNorm, no model yet) |
| Excel | 9 dp |
| Desmos | 12 significant digits |
| Minitab | 6 significant digits |
| R | 7 significant digits |
| Rguroo | 5 significant digits |
| SPSS | 5 dp |
| JMP | `"jmp_calc"`, 4 dp |
| Hawkes | 6 dp |

The refs contract is at the top of the OT section of `steps_cards.py`. A missing ref raises `KeyError` instead of shipping a literal `{placeholder}`.

**The old normal keys `right`, `left`, `between` and `invnorm` are superseded.** They standardize first and show one value for every tool. They stay only so that questions already built from them can be regenerated.

## Every static tech block comes from a template (Hala 2026-12-09, BINDING)

Until every template is walked and approved (phase II, after BEG 4e Ch12), a template and the questions on it are
always fixed together:

- **A new question's tech block is never written by hand.** Pick its template on the QB site's Tech Block Template
  Library (`tech_block_library/index.html`, built from QB-source `tools/tech_block_templates/`). Paste the template's
  block into the Solution or SBS, then run `python tools/build_tech_block_map.py`, give any slot the map leaves open
  a `SLOT_HAND` column, fill it with `python tools/align_tech_blocks.py <ch> --book "<book>" --apply --only <sec.q>`,
  and run `python tools/check_tech_block_match.py "<question>"` (must pass). No template fits: propose a new
  template to Hala first (its recipe in `tools/tech_block_templates.json`), never a one-off block.
- **A fix to a block (walk finding, Elite note, house rule) goes into the template**, is re-applied to every question
  on it after Hala's yes on one before/after page, and the library is rebuilt
  (`python tools/build_tech_block_library.py`). Details: QB-source CLAUDE.md, "Tech blocks: the template is the source".

## Templates stay in step with the tool experts (Hala 2026-12-06)

The templates in QB-source `tools/tech_block_templates/` (listed in `tools/tech_block_templates.json`,
built by `tools/make_tech_block_templates.py`) are read by each tool expert (hawkes-tool-excel, -minitab,
-r, -desmos, -rguroo, -spss, -ti84) every time its route builder runs, through the shared
`scripts/template_drift.py` here (`python scripts/template_drift.py <tool>` runs it alone). It writes
`references/template_drift.json` and `references/TEMPLATE_DRIFT.md` in that expert and adds `tpl` to
the route's where-used entry, so `<tool>_impact.py <route>` lists the templates a change touches.
Cards are read by panel (`qbx-p-<code>-<tool>`), up to the last `</ol>`; an Expression Builder slot is
read as the code it becomes.

| Check | Flags |
|---|---|
| A | a template with no card for the tool (a block has all nine tools or none) |
| B | a card where no route is recognised (not flagged when the operation is "not in" the tool, or the card is a table or typed-formula read) |
| C | a template built from a Finder card (`kind` ff) that teaches routes the card does not; any other template teaching a route no Finder card teaches |
| D | a card that differs from a rebuild from its source today (whitespace and the trailing `&nbsp;` of a spoken twin ignored): the source moved on, or the template was edited by hand |
| R | a recipe that no longer rebuilds (its source question or page changed) |
| E | a QB question of the same section that shares a route but teaches others (advisory) |

Rules:
1. **Fix the source, then rebuild.** A template change goes in its source (the Finder card, the OT page
   or the source question) and its recipe in `tech_block_templates.json`, then
   `make_tech_block_templates.py --only <name>`. Never edit the template's .html alone: the next rebuild
   undoes it, and the drift check reports it as D.
2. **Locked chapters (5, 7, 8, 9) are signed off.** They are rebuilt only with `--unlock`, after Hala has
   seen the card-by-card difference.
3. **The drift report goes to Hala as one fix list** with a recommendation per item; no template is
   rebuilt or edited without her OK.
4. **Built questions keep their copy.** A template change lists, from the impact report, the QB files that
   teach the same route; updating them is a separate writer-file batch, Hala's call.

## The Hawkes tab is labeled "Hawkes" (author, 2026-10-15)

The ninth tab and its card are labeled **"Hawkes"**, never "Hawkes Tool". (The
availability note's sentence, owned by `hawkes-tool-availability-note`, is a
separate thing and keeps its own approved wording.)

## All nine tools or none (author, 2026-11-06)

A QB technology block carries **all nine tools** (TI-84, Excel, Desmos, R,
Minitab, Rguroo, SPSS, JMP, Hawkes) **or no block at all**. Never ship a block
with some of them.

- **A template copied from a book Other Technologies panel has no TI-84 card**:
  the book gives the TI-84 its own tab, so OT panels never include it. Every such
  template must ADD the TI-84 card: from the Function Finder's TI-84 steps
  (`ti_op`), and where the Function Finder has no op for the quantity, its nearest
  steps plus the extra lines written for the template (`ti_keep` + `ti_add` in
  QB-source `tools/tech_block_templates.json`; `tools/tb_ot.py`). Example:
  `9.1_margin_of_error_ot` keeps the Inverse Normal steps and adds the home-screen
  line invNorm(1 - alpha/2) x sqrt(s1^2/n1 + s2^2/n2).
- **The TI-84 card's value needs evidence** (a TI-SmartView read-off or a model
  built from one, e.g. the BEG3 9.1 `ti84_model.py`). Where the TI-84 can differ in
  the last place, its value is accepted as another answer and the card carries a
  Be aware! note.
- **normalcdf has a model (2026-11-18):** the TI-84 uses A&S 26.2.17, not the exact
  area (hawkes-qb-tech-answers rule 7, `tech_answers.ti84_normalcdf` / `ti84_show`;
  reproduced 34 of 34 SmartView screens). A TI-84 card quotes that value; when the
  card's Result column is shared with cards that show the exact value (Excel, Desmos),
  the TI card gets its own column. Check a built block with
  `hawkes-qb-tech-answers/scripts/ti84_card_check.py`.
- **Check by card count, not by tool names.** A file can name all nine tools in
  one block and miss one in another: count the `qbx-p-<code>-<tool>` panels of
  each block (BEG3 9.1 PCN3, PCN4, PCN9-12 shipped an 8-card margin-of-error block
  until 2026-11-06).
- **No block** is right where there is nothing to compare: a point estimate from
  two given means, or from raw data (BEG3 9.1.PCN1, PCN2, 9.1.1-2, 3-4, 6).

## A card shows only what its part asks (Hala 2026-12-08, BEG4 Ch11)

Each part's block answers that part and nothing more. A part that asks for the test
statistic shows the test statistic: its steps stop at the statistic and its Result
line gives the statistic only. No critical value, no p-value, no P-value or
Rejection Region method. Those go in the part that asks for them, and in an earlier
part they hand over a later part's answer. A template cut from a full-test block
(the walked OT example) is trimmed to the part's scope: build a "_statistic"
template (`11.4_two_proportion_z_statistic`, `11.2_welch_t_statistic`,
`10.7_association_statistic`), never reuse the full test. 11.4.TH10 Parts 1 and 3
and 11.4.TH9 Part 1 gave "z, p" and "z, critical value" in every card until
2026-12-08; the walk passed them because it checked each card against its tool, not
against the part. Checked by `validate_format_b.py` `check_card_scope` (ERROR).

## Card wording: one expression per command, each field "is" its value (Elite, 2026-11-18)

Elite's 5.3 technology notes, applied to every tool card in every chapter (they were missed on
the Hawkes and Desmos cards until a fresh review, and the same Hawkes wording was still in 5.2
and 5.4 when the validator check was added):

- **Each field is linked to its value with "is":** "Value (x) is 4", "Mean (λ) is 1.80",
  "Number of trials (n) is 20", "both bounds are 4", "the bound is 3". Never "set Value (x) to
  4", "Enter Number of trials (n) 20", "enter 4 as the bound". Choosing from a menu reads
  "Choose exactly from Region". Validator: `check_card_field_is` (WARN).
- **A function and its arguments are one expression** in every card: `=NORM.S.DIST(z, TRUE)`,
  `CDF.NORMAL(z, 0, 1)`, never the name as `<code>` text followed by an argument expression
  (Elite, 6.2.RD1, 2026-11-19; missed on the Excel and SPSS cards after the 2026-11-18 rule).
  Validator: `check_card_function_one_expression` (WARN).
- **Hawkes cards name each box as the page names it** (stat-tool/src/calcs/normal.js, checked
  2026-11-18; Chapter 6 said "Enter Mean 32" and "Pick the region to the right, enter 46"):
  - Normal: "Enter the values: **Mean (μ)** is 32 and **Standard deviation (σ)** is 8;"
    "Choose **Right tail** from **Region**; **x value** is 46;" (two values: **Between two
    values**, **Lower x value** is … and **Upper x value** is …), then "Click **Calculate** and
    read the area: …". Region choices: Left tail, Right tail, Between two values, Outside two values.
  - Normal (inverse): "Choose **Left tail** from **Region**;" then "Enter the values: **Mean (μ)**
    is …, **Standard deviation (σ)** is …, and **Area in the left tail** is …;" (the area box is
    named for the region: Area in the right tail, Total area in the two tails, Central area).
  - Binomial, Poisson, Hypergeometric: "Enter the values: **Number of trials (n)** is …";
    "Enter the mean: **Mean (λ)** is …"; "Choose **at least** from **Region**; **Value (x)** is …".
  On the Hawkes card the validator also flags a field with no "is" ("Enter **Mean** 32") and a
  value with no field ("enter 46", "the values are …", "the area 0.90").
- **One expression per command:** an Excel, SPSS or Desmos command the student types is ONE
  expression (=POISSON.DIST(4,7,FALSE), PDF.POISSON(4,7), poissondist(7).pdf(4)), never split
  into pieces with HTML between them.
- **Desmos names its parameter:** poissondist(λ = 7), so the value is read with its symbol.
- **JMP options in math:** "Value 1 is … and Value 2 is …" with the values as expressions.
- **TI-84 prompt line:** "If prompted: input two values—the mean is … and the number of
  successes is …" (no double colon, the values named).
- **The card's number is the tool's screen** (hawkes-qb-tech-answers rules 6-8): full
  precision as shown, TI-84 its own value without trailing zeros, and every screen value must
  round to the key.

## Value-filled 9-tool tabs (the BEG 4e 6.2.28 house pattern)

When the question wants **per-tool, value-filled instructions** (not the generic
embed), use `tech_tabs()` -- one pill tab-bar with a **Table** tab plus a
**Technology Instructions** group of nine tool tabs: TI-84, Excel, Desmos, R,
Minitab, Rguroo, SPSS, JMP, Hawkes. Each tab is a card whose syntax/steps are
filled with THIS iteration's values. Reference question:
`BEG_4e_6.2.28_RD_table_tech_tabs.json`; lesson 6.4 CQ2-CQ6 use it for
`inverse-normal`.

> **`both_tails=False` is not optional here — it is what makes the highlight
> correct.** The parameter defaults to `True`, which lights the mirror row as
> well. For an inverse-normal (and any one-tail lookup) that is wrong: Step 2
> names one area, so one row may be lit. Left at the default the student can
> scroll to the mirror and find a highlighted cell holding `1 − area`. Shipped
> that way in 6.4.RD4, CQ5, CQ6 and RD6; caught 2026-09-02 when RD4's
> instruction said "find the area 0.8000" above a highlight reading 0.2005.
>
> **Verify, don't assume:** the highlighted cell's value must equal the area the
> prose names. That check also tells you when two rows ARE right — a symmetric
> interval looks up ±z legitimately, and 6.2.CQ2 / 6.3.CQ3 / 6.3.CQ6 / 6.3.TB5
> light two rows because theirs are two *distinct* z-values, not a ± pair.
>
> **`table_highlight()` itself is sound** (re-verified 2026-09-02): it splits `z`
> into a one-decimal row and a hundredths column correctly. Questions carrying
> the integer-split defect — row = ⌊z⌋, column = the *first* decimal, so `1.64`
> lit row `−1.0`/col `.06` = 0.1446 — were built before the `zthl` → `qbx-zthl`
> rename and predate this helper. **Detection:** a highlight `<style>` still
> scoped to `.zthl` rather than `.qbx-zthl` is a pre-rename build; re-check its
> rows against the areas. Found in 6.4.RD3 and 6.4.RD5, all 8 iterations each.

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

### Descriptive-statistics variant — mean / SD / quartiles / IQR / mode (no TAB_OPS)

For operations with **no `TAB_OPS` entry** — mean/variance/SD of a discrete
distribution (5.1), and **quartiles / IQR** (3.3) via "Descriptive Statistics: One
Variable" — hand-build the `mp-` 9-tool widget with `scripts/solm_widget.py`
(`scard` + `solm_tech_only`; no Table tab — these have no lookup table).
References: `BEG_4e_3_3_TH6.json` (quartile widget `q33qrt` + IQR widget `q33iqr`)
and `BEG_4e_5_1_RD2_writer.json` + `build_rd2_risk.py`.

**Quartiles/IQR specifics (the TH6 3.3 standard):** each tool's card shows ITS OWN
displayed values. **Three method clusters** — see `references/METHOD_NOTES.md`, the
source of truth (verified against the live tools, 2026-07):

- **Exclude the median** (median-of-halves, drop the middle value for odd n): this
  textbook, TI-83/84 Plus, Hawkes, **Desmos**. Desmos's `quartile(L, k)` is the
  function that does this — it is NOT in the generic `stats(L)` output, so a quartile card
  must call it explicitly.
- **Include the median (Tukey hinges)** (median in BOTH halves for odd n):
  **Rguroo**, R `fivenum()`.
- **Interpolate** (position formula): Excel `QUARTILE.EXC` **and** `QUARTILE.INC`,
  Minitab, SPSS, R `quantile()`. (JMP: verify Q1/Q3 on the data before assigning.)

Exclude vs include agree for even n but differ for odd n; `QUARTILE.EXC` (n+1)·p and
`QUARTILE.INC` (n−1)·p+1 also differ — **do NOT treat "EXC/exclusive" as the
exclude-the-median method; it is an interpolator.** Pair with
`hawkes-qb-tech-answers` `percentile` to plan one 100%-credit answer (box) per
DISTINCT value that appears across the nine tools for this data — a Q1+Q3 step is
answer boxes with 2 `textBoxes` each (method-consistent pairs, never mixed), IQR is
answer boxes of 1. **Close the widget with the full quartile closing-note block
from `references/METHOD_NOTES.md`** (the 3-method list, not a one-liner) so the
method breakdown shows on the tech block.

**Mode (3.3's sibling in 3.1):** mode is not a lookup — build the same `mp-` 9-tool
widget (no Table tab). **Rguroo's Summary Statistic has no Mode checkbox, but Rguroo
does report the mode** - Analytics > Numerical Summaries > Univariate > Mode - so its
card must send the reader there (never say Rguroo lacks a mode, never invent a value); Excel splits into `MODE.SNGL` (#N/A when
nothing repeats) and `MODE.MULT` (lists every tie); SPSS shows the smallest with a
"multiple modes" footnote. Close the widget with the **mode closing-note block from
`references/METHOD_NOTES.md`**.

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

Lead the widget in the Solution with the house sentence — **"You may also use
technology."**, plain text, no link (see the hint-vs-solution rule above); a second
clause is fine if it earns its place, e.g. *"You may also use technology to find the
mean and standard deviation instead of building the table by hand."* Same rendering
rules as the value-filled tabs: widget CSS in **one
`<style>` at the top of the Solution** (the BEG validator's "Header must start with
'You were asked to'" warning is expected here, as in 6.2.31); **class-based**
`:checked ~` selectors; `@media print` expands every panel; place in the **Solution**
(cards are value-filled). TODO: once a `descriptive-statistics-one-variable` page is
deployed, add it to `TAB_OPS` so this can move to `tech_tabs()`.

## NO IFRAMES — retired pattern

The Function Finder iframe embed (`tech_embed("<op-slug>")` -> `?op=<slug>&compact=1`)
is **retired and must not be used**. Do not emit `<iframe>` anywhere in a question —
not in the Solution, not in the SBS, not in the statement. Every technology method
block is the value-filled 9-tool tab widget instead. If you find `tech_embed` or an
`<iframe>` in an existing question during review, replace it with the widget. (The
Function Finder itself remains the **source of truth for each tool's steps/syntax** —
pull from its `DATA`/`STEPS`/`syn`/`sc`, but render the steps into cards.)

## FUNCTION FINDER SYNC — never write a card from memory

The Function Finder is the source of truth and it is edited **independently of this
skill**, so anything hardcoded here goes stale silently. Three scripts close that
loop. Use them; do not retype a menu path you remember.

**1. Snapshot it** — `scripts/ff_snapshot.py` parses the live
`BEG_Function_Finder.html` into `references/ff_snapshot.json` (every operation's
`syn`, `sc`, `hk`, `link` and full per-tool `STEPS`). It finds the file by walking
up from the cwd and **rejects the 1 KB redirect stub** at `BEG/BEG4/tools/` in
favour of the deployed `stat-tools/` copy.

```bash
python scripts/ff_snapshot.py            # refresh the snapshot
python scripts/ff_snapshot.py --diff     # what moved since last time; writes nothing
```

Run `--diff` at the start of any tech-block work. It prints per-operation,
per-tool changes (`CHANGED  Descriptive Statistics: One Variable [sc.rg] was:… now:…`)
and exits 1 when the FF has moved — so it drops straight into a pre-commit hook.

**2. Author from it** — `scripts/ff_cards.py` reads the snapshot and hands you the
taught route for each tool, so the card starts from the FF's own words:

```python
from ff_cards import op_routes, op_steps, precision, build_cards, report
print(report("Descriptive Statistics: One Variable"))   # read this BEFORE writing cards
routes = op_routes("Weighted Mean")     # routes["rg"] -> the taught Rguroo path
cards  = build_cards(op="Weighted Mean", setup={...}, rows={...})
```

**`op_steps()` expands run-on function names on the way out** (QB editors,
2026-08-11). A screen reader segments `poissoncdf` on the word it recognises and
drops the rest — the student hears *"Poisson"* and cannot tell the cumulative
function from the pdf, which is the distinction the step exists to teach. So
`ff_cards.speakable()` names the function in prose the first time it appears in a
step:

```
Scroll down to <code>poissoncdf(</code>.
  -> Scroll down to the Poisson CDF function, <code>poissoncdf(</code>.
```

Three things to know about it:

- **It is applied on READ, not baked into the snapshot.** `ff_snapshot.json` is
  regenerated from `BEG_Function_Finder.html`, so an edit to the JSON is
  overwritten the next time anyone runs `ff_snapshot.py`. Normalising in
  `op_steps()` covers the current snapshot and every future one.
- **`aria-label` is not the fix.** QB stores `role`/`aria-*` verbatim (verified
  2026-08-12), so it would ship — but that is the 5.2.CQ9 failure mode: Elite
  tested that question *with* its labels in place and still reported the value not
  being announced (2026-08-06), then asked for the maths to go through the
  Expression Builder. Prose that names the function is what the student hears
  either way.
- **The upstream Function Finder HTML should be corrected too.** Nine cards
  currently carry a bare `<code>` name (`poissoncdf`, `poissonpdf`, `binomcdf`,
  `binompdf`, `normalcdf`). Once the FF itself names them, `speakable()` becomes
  a harmless no-op — it is idempotent and will not double-expand.

`build_cards()` defaults each card header to the tool name + the FF's own route, so
a card cannot silently name a tool the student was never shown. `precision(x)`
renders a value the way each of the nine tools displays it (see below).

**3. Check what already shipped** — `scripts/ff_drift.py` walks question JSON,
pulls every card out of the rendered HTML (both the legacy `pan-` and the
CSS-policy `qbx-pan-` class families) and reports:

| kind | meaning |
|---|---|
| `ROUTE` | the card uses a route in `DEPRECATED_ROUTES` — a path we have positively established the FF does not teach |
| `ANCHOR` | the card never names the taught route at all |
| `FUNCTION` | a function token absent from the FF syntax for that tool (`QUARTILE.INC` vs `.EXC`, `STDEV.S` vs `.P`) |
| `LEGACY` | retired markup: `<iframe>`/`tech_embed`, pre-CSS-policy class names, the retired quartile-note wording |

```bash
python scripts/ff_drift.py "<QB-source>/BEG4/json writer/Chapter 3"
python scripts/ff_drift.py <path> --csv drift.csv --quiet   # exit 1 if anything found
```

A lesson often maps to several FF operations (3.1 is Descriptive Statistics **and**
Weighted Mean **and** Grouped Data); the checker keeps only findings that hold
against *every* candidate operation, so a correct weighted-mean card is not flagged
for failing to look like a mean/median card.

**Why `ROUTE` uses an explicit deprecation list instead of inference.** The FF step
prose often *mentions* a wrong route in order to warn students off it — "the Data
toolbox's Summary Statistic has none". A substring test against the steps therefore
accepts the exact route the FF is steering away from, which is how the Chapter 3
Rguroo cards passed an earlier, looser check. `ANCHOR` matches against the route
fields (`sc`/`syn`) **only**, and known-wrong paths live in `DEPRECATED_ROUTES` in
`ff_drift.py`. **Add a row there whenever a review turns up another** — that list is
the skill's memory of routes we have already got wrong once.

### Live tool behaviour lives in the other-technologies skill — check it first

When a card and a method note disagree about what a tool *does*, do not open the
tool and do not guess. **`hawkes-other-technologies-widget/references/QUARTILE_METHOD_NOTE.md`
is the live-capture record** — dated, per-tool, with the observed values (Rguroo,
JMP, R's `boxplot()`, SPSS EXAMINE, Excel's Box and Whisker chart). The per-tool
capture skills (`hawkes-tech-capture-excel`, `-r`, `-minitab`, `-rguroo`, `-spss`,
`-desmos`, `-jmp` — all seven) hold the CSVs
and screenshots behind it. The 3.3.TH6 Rguroo quartile conflict was resolved
entirely from that file.

Its transferable rule, worth repeating here: **a tool's method bullet is a claim
about ONE function.** Moving a chapter to a different dialog of the same tool
re-opens the question and needs a fresh capture — which is exactly why the Rguroo
placement was re-verified when ch03 moved to Numerical Summaries.

Anything still genuinely unverified is tracked in `references/OPEN_LIVE_CAPTURES.md`. Known faults in the Other Technologies panels and the Function Finder (the sources
the cards are built from) are in `references/UPSTREAM_GAPS.md`; read it before copying a
panel or FF route into a card.

### Per-tool display precision

Cards show the value **as that tool prints it**. `ff_cards.precision(x)` applies:

| tools | rendering |
|---|---|
| TI-84, Excel, Desmos | 10 significant digits |
| R | 7 significant digits (R's default `options(digits = 7)`) |
| Minitab | an output table (Display Descriptive Statistics): 6 significant digits by default, e.g. 6.85714 (OT 3.1.1; Table Options changes it); test and interval tables vary with the data; a Calculator result in the worksheet: 6 significant digits (16.0383, Hala live 2026-11-30; Format Column changes it) |
| Rguroo, Hawkes | 4 decimal places |
| SPSS, JMP | 5 decimal places |

Reverse-engineered from the live 3.2.TH6 capture (s = 406.90794160 printed as
406.9079416 / 406.9079 / 406.91 / 406.9079 / 406.90794) — the rule reproduces all
nine captured values exactly. It is a sound **default, not a substitute for a live
capture**: a tool that switches to scientific notation or prints a fixed width
regardless of magnitude will break it. Re-verify when the magnitude is far from the
captured case, and never let a card show the *rounded answer* in place of the tool's
own display.

**The Other Technologies panels are the source of truth** (team rule, 2026-10-29):
for an operation they cover, a card shows what the panel's Result line shows. Pass the
operation, `precision(x, op="Normal Probability")` or `op="Inverse Normal"`, to apply
the rule read from the BEG4 Chapter 6 panels
(Content.Interactives `Source/BEG4/Other_Technologies/ch06`):

| tool | Normal Probability / Inverse Normal | e.g. 6.4.6 |
|---|---|---|
| TI-84 | 7 significant digits: not in the OT panels, and its normalcdf/invNorm drift from the exact value past about the 7th digit (6.5.3 screen 0.5376405433, exact 0.5376404813) | 198.6765 |
| Excel | 9 decimal places, at most 10 significant digits | 198.6765205 |
| Desmos | 12 significant digits (the value opened with the caret) | 198.676520499 |
| Minitab | 6 significant digits, trailing zeros kept | 198.677 |
| R | 7 significant digits | 198.6765 |
| Rguroo | 5 significant digits | 198.68 |
| SPSS, JMP | 5 decimal places | 198.67652 |
| Hawkes | 6 decimal places | 198.676520 |

Read the panel again for any other operation; do not assume these carry over.

**Full precision wherever the tool allows** (team rule). A card types the unrounded
value the tool can take, for example `sqrt(n*p*(1-p))` for σ in 6.5, not a hand-rounded
σ, even where the book rounds first. The OT panels do this on purpose. Known gaps in the
sources are in `references/UPSTREAM_GAPS.md`.

## Desmos coverage

The embedded Function Finder now fully covers **Desmos** for all 46 operations:
copy-ready syntax, numbered step-by-step instructions, the official Desmos help-page
link, and a Desmos help-center screenshot/GIF for **all 46** — the original 32 plus
14 generated to fill the gaps (chi-square, inverse t, Poisson, counting, descriptive
stats, hypergeometric, and the variance/SD CIs), all stored under
`BEG/BEG4/tools/img/desmos/`. Pull Desmos card steps/syntax from that data; do not
improvise Desmos syntax.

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
| Quartiles / five-number | `quartile(L, 1)`, `quartile(L, 2)`, `quartile(L, 3)`, `min(L)`, `max(L)` |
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
`BEG/BEG4/docs/Desmos_Technology_Instructions.docx`. Every operation has a Desmos
image there — do not describe any operation as "text steps only."

## CSS POLICY — READ `references/CSS_POLICY.md` BEFORE EMITTING ANY `<style>`

Engineering ruled 2026-07-27 that **inline CSS in question content is not an
officially supported path.** It renders, but QC and upkeep are ours; a platform
change that breaks custom styling is a **content** fix, not an engineering bug.
Two beliefs this skill previously relied on are false: CSS pass-through is
**CKEditor config in the editor, not a server-side guarantee** (nothing on the
server protects CSS, and that can change), and the global CSS is **mid Bootstrap
4 → 5 migration**, so "renders fine today" guarantees very little.

**THE HARD RULE — CSS may enhance content, never gate it.** The default
no-interaction state must show everything a student needs to answer.

- **Never put a reveal, tab, or `<style>` block in a pre-answer field** —
  `questionStatement`, `questionHeader`, `steps[].questionStatement`,
  `questionTemplate`, `directions`, answer-choice text. Method blocks belong in
  the **Solution / SBS / hint / explainError**, which is where this skill already
  puts them — keep it that way.
- **Check the variable channel.** A `<style>` block reaches the stem through
  `@Variable.var[X]`. `table_highlight()` output is baked into a variable column —
  make sure that column is only ever referenced from the Solution.
- **Mirror fields.** `questionHeader` / `questionTemplate` duplicate the stem, so
  a widget can exist in 2–3 copies. Fix every copy.

**Every class you emit must be `qbx-` prefixed and scoped to a container div.**
Never reuse `card`, `btn`, `badge`, `collapse`, `fade`, `show`, `active`,
`hidden`, `d-none` — or names derived from them (`collapse-label`,
`collapse-content` → use `qbx-toggle`, `qbx-body`). No bare tag selectors, no
`*` / `:root` / `:has()`, prefix `@keyframes`, no `@import` or external `url()`,
avoid `!important`, never style `qml_*` or `hotword`. Leave platform classes
(`btn`, `btn-default`, `data-table`, `qml_*`) alone. Full table: `CSS_POLICY.md` §4.

**Test scope depends on the field.** Tutor fields (`solution`, `stepByStep`,
`hint`, `explainError`) **do not print and do not go to Word export**, so a method
block there needs **two** checks: **student view** and **styles disabled**.
**Stem-resident** CSS needs all **four**: student view, paper-test print preview,
**Word export**, styles disabled. Either way this is authoring-side QC per
question now, not a one-time pattern check.

> **Legacy note:** `collapsible()`, `tech_tabs()`, `normal_table()`,
> `table_highlight()` and `solm_widget.py`'s `scard()`/`solm_tech_only()`/`solm()`
> still emit the pre-policy class families (`qbcoll_*`, `collapse-label`,
> `collapse-content`, `mp-`/`bar-`/`l-`/`pan-`, `zt`/`zthl`/`ztwrap`/`ztcap`) with
> heavy `!important`. 133 shipped questions inherit those names. Re-prefix the
> generators before authoring new questions; see
> `QB_CSS_Remediation_Worklist.xlsx` for the affected list.

## RENDERING RULES — the student renderer is strict (read before building)

Learned the hard way; breaking these ships a question that looks fine in the QB
editor but is blank/broken for students.

1. **`<details>` / `<summary>` render fine for students but are STRIPPED ON
   EXPORT.** They work on screen — this is *not* a student-view problem. What they
   do not survive is **Word export**, and on paper they print **closed**. So:
   - **Tutor fields (`solution`, `stepByStep`, `hint`, `explainError`): fine.**
     Those fields never print and never export, so there is nothing to lose. 14
     BEG3 Ch1/Ch3 PCN questions use `<details>` this way and are correct as built —
     **do not "fix" them.**
   - **Stems: never.** A `<details>` in student-facing content vanishes in Word
     export and prints collapsed, so anything inside it is lost.
   - For a *method block* prefer the checkbox collapse anyway — it is the pattern
     the rest of this skill builds on and it degrades more predictably.
2. **`<input type="checkbox">` collapsibles work** — hidden checkbox +
   `label[for]` + a `qbx-body` region, class-based `:checked ~` selectors, placed
   at the **top level of the tutor field**. (Historically `qbcoll` +
   `.collapse-content`; both names are now retired — see the CSS policy above.)
3. **Do NOT nest an interactive widget inside another — CHILD vs SIBLING is the
   whole distinction.** A checkbox-collapsible placed *inside* a radio-tab panel
   or inside another collapse's body does **not** render for students. If you use
   tabs, put the table **directly** in the tab (the tab itself hides it until
   clicked) — no inner collapse.
   - **Sibling is fine and is the house pattern.** A second widget placed *after*
     the panels, as a sibling inside the outer container, works — that is how the
     TH6 3.3 "Important — methods differ!" note is built, and why it renders. The
     rule is not "no collapse near a widget," it is "no collapse **inside a
     panel**."
   - **Why child nesting breaks.** `:checked ~` is a *sibling* combinator, but the
     descendant part after it is not scoped: `.qbx-tech input:checked ~ .qbx-tbl
     tbody tr` matches a `.qbx-tbl` at **any** depth inside the container,
     including one belonging to an inner widget. Two widgets sharing class names
     means the outer input silently drives the inner widget's elements. Nesting
     also multiplies `label[for]` / `id` collisions, which the editor worsens by
     rewriting ids in SBS sub-steps.
   - **Current bank: 0 of 137 interactive questions nest a widget inside a panel or
     reveal body.** You are compliant — keep it that way.
   - **Under the inverted default (see the CSS policy) the stakes drop.** With
     nothing hidden by default, a broken inner toggle leaves its content
     **visible** rather than permanently invisible — the failure becomes cosmetic
     instead of information-losing. Still avoid nesting; it just stops being a
     correctness risk.
   - **Practical rule: one level of interactivity per field.** Need a second
     control? Make it a sibling, not a child.
4. **Do NOT hoist a pile of `<style>` blocks before the `You were asked to`
   header.** It can break the whole field. One leading table-CSS block is fine;
   keep widget CSS with its widget.
5. **`@media print { ... display:block ... }` — know which field you're in.**
   **Tutor fields (`solution`, `stepByStep`, `hint`, `explainError`) do not print
   and do not go to Word export**, so a method-block widget there has **no
   print/export exposure**; keep the `@media print` block as cheap insurance, but
   its absence is not a defect. **On a stem-resident reveal it is mandatory** — it
   **does** rescue the paper test (which otherwise renders the unrevealed state),
   and it does **nothing** for Word export, which **drops CSS entirely** before any
   media query is considered: panels dump in raw markup order, inline SVG flattens
   to a static image, and the `<style>` block itself can appear as **visible text**
   in the document. The only Word protection is not hiding stem content. Never
   infer the Word result from `@media print` — check it by hand.
6. **Per-iteration highlight = position, not id.** The editor rewrites element
   ids, so target cells with `nth-child(row)`/`nth-child(col)`, bake the tiny
   `<style>` into a variable column, inject it **only in the Solution**, and
   **scope it** with a wrapper class (historically `.zthl`, now `qbx-`) so it
   never bleeds into SBS tables.
7. **Class-based selectors only** in any `:checked ~` rule
   (`.qbx-tabs input.qbx-r-table:checked ~ .qbx-panels .qbx-p-table`), never
   id-based (`#x:checked`) -- id selectors break in SBS sub-steps (the editor
   re-ids those elements).

The safest "both" layout fully confirmed on the student screen is **two top-level
checkbox collapsibles**. Radio tabs render in the editor and look nicer, but treat
them as unconfirmed until tested in the live student view.

## ACCESSIBILITY — how a Technology Instructions card must SOUND (BINDING, Aug 2026)

From the NVDA pass on 3.1.CQ6. A tech card is mostly symbols, so it is the single
worst offender in the bank for screen-reader students. Canonical rules:
`hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md`.

> **This section covers the CARDS. The TABLE half is §4a** — a highlighted
> lookup cell announces itself in words, because background colour has no
> accessible name. `table_highlight()` and `cum_binom_table()` emit it;
> `scripts/a11y_table.py` is the implementation.
>
> **Changed 2026-08-14:** the sentence goes **after** `</table>`, not before, and
> `<mark>` on the cell is withdrawn. When every row is highlighted, say so once
> (`all_highlighted_note()`) instead of listing each value. See §4a.

**Step lists take terminal punctuation** (SME 2026-08-14). Every `<li>` in a
Technology Instructions `<ol>` ends with a semicolon, except the last, which ends
with a period — the same rule the GEE lists have had since Aug 3 2026, now
explicit for tech cards because 5.3.TB7-10/11-12/13-14/15-16 shipped 98 items
without it. Punctuation goes **outside** any trailing `<code>`, `<span>` or
`@Expression[n]`:

```html
<li>Run the Poisson density function, <code>@Expression[9]</code>;</li>
<li>R returns <span style="color:#1e7e34;font-weight:600">@Expression[15]</span>.</li>
```

**Screen labels with a relation sign carry a spoken twin; typed cell text is code with a
spoken twin** (Elite 7.2.RD1, Hala 2026-12-08). Two shapes Elite flagged that no check caught:
- **JMP's Distribution Calculator Probability Options are ONE math expression** (agreed with Elite
  2026-11-20, restated by Elite 7.2.RD1/RD2/TB32 2026-12-09 after the 2026-12-08 bold-text form
  split `X >` and `q` onto two lines): a Builder expression `X\le q`, `X\gt q`,
  `q_{1}\lt X\le q_{2}`, `X\le q_{1}\text{ OR }X\gt q_{2}` (5.3.RD1's expressions 72-75), placed
  as `choose @Expression[n]`; in a template the slot `[Expression Builder: X&gt; q]`. JMP has no
  `X < q` option: the Normal calculator shows `X <= q` (Function Finder capture), so a left tail is
  `X\le q`. Never the bold label with a spoken twin for these.
- Any other control's label with `<`, `>`, `≤` or `≥` (`Prob > |t|`, `Prob>ChiSq`) keeps its
  on-screen text in bold and adds the spoken twin (authoring rules §7d):
  `<b><span aria-hidden="true">Prob &gt; |t|</span><span class="sr-only">Prob greater than absolute t&nbsp;</span></b>`.
  A menu path between two words (`Stat > Basic Statistics`) is prose and stays as it is.
- Literal text the student types into a cell ("In A2 type pop. mean (mu) and in B2 type …") is
  in `<code>` with a spoken twin from `ot_spoken.say_code`, like a formula. Words the student
  cannot easily type in the tool (μ, σ) stay as the letters they type (mu, sigma):
  `<code …><span aria-hidden="true">pop. mean (mu)</span><span class="sr-only">pop dot mean, open parenthesis, mu, close parenthesis</span></code>`.

Both are checked by `tech_card_prose.py` (`SCREEN`), which the commit gate runs; fix them in the
template too, so the next build carries them.

**Run-together function names split before the tail.** `poissoncdf` spoken whole
loses the tail — the voice segments on the word it recognises, so `pdf` and `cdf`
sound identical, which is the one distinction the step turns on. Split into two
adjacent `<mi>` tokens, which changes the speech string and not the rendering:
`\mmlToken{mi}{poisson}\mmlToken{mi}{cdf}`. **Split before `pdf`/`cdf`/`dist`/
`Norm`, never mid-word** — 5.3 shipped `poissond|ist`, which speaks "poissond
ist" and is worse than the defect it replaced. The validator now catches it.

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

The visible string leaves the accessibility tree and the spoken form is **real
text**, which every reader speaks in every reading mode. `role="img"` +
`aria-label` — what this section prescribed until 2026-08-13 — is **retired**
and is a hard ERROR in `validate_format_b.py`. `a11y.py`'s `say()` emits the
pair above for you.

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

**A letter naming the TOOL's own surface is a single-character variable too**
(Elite, 3.3.TB8, 2026-09-23) — a spreadsheet column (`column <var>A</var>`),
a dialog's role box (`<var>Y</var>, Columns`), a worksheet column (`<var>C1</var>`
stays as it is: two characters, and it is a cell name, not a letter). The `<var>`
rule had only ever been written about statistics variables, so the cards are
full of untagged letters. The tool's own NAME is not one of them — the `R` in
"R returns 79 values" is a product, and italicising it is wrong; Elite listed it
anyway, so it is tagged on 3.3.TB8 pending a ruling and nowhere else.

### PROVISIONAL — this pattern is awaiting SME/accessibility sign-off

The 3.1.CQ6 review **flagged** the Technology Instructions but did not ship a
corrected version, so unlike the table/Copy Data/text-box rules there is **no
approved house pattern to match**. What follows is a proposal built from the
review's own examples. Do not roll it across the bank until it is signed off; if
the ruling differs, `scripts/a11y.py` is the single place to change.

There is now a precedent for the shape: `BEG_4e_3_2_CQ1_elite.json` ships 128
per-symbol `role="img"` + `aria-label` pairs in its Solution, stored by QB
(verified 2026-08-12) and Elite-approved. What that does **not** cover is a
mathematical string, which goes through the Expression Builder, or a highlighted
table value, which is announced in real text (ACCESSIBILITY §1a, §4a).

**Per-symbol, not one label per formula — and why.** The hand-authoring rule is
one `aria-label` on the whole formula. Generated cards **cannot** use that shape:
their formula strings carry `{z}` / `{ans}` placeholders that resolve to
`@Expression[N]` refs which QB substitutes at render time. A whole-formula label
would carry a raw `@Expression[7]` into an attribute, and attribute-level
substitution is **not confirmed** — if QB does not reach into attributes, the
student hears "at Expression 7", which is worse than the status quo. So we label
the **static glyphs** and leave the **dynamic values** in normal text, where the
rendered digits are announced correctly either way.

*(Open question for engineering: does QB substitute `@Expression[N]` inside HTML
attributes? If yes, whole-formula labels become viable and this decision should be
revisited.)*

**Generator status — PARTIALLY applied.**

- `scripts/a11y.py` — **new.** `label_symbols()` (formulas), `label_prose()` (menu
  separators and cell ranges in step text, never nesting a label inside a label),
  `svg_label()`, plus `spoken()` / `spoken_unlabelled()` for reading a card back
  in QA.
- `scripts/steps_cards.py` — **patched** as the worked example. `_c()` routes
  through `label_symbols()`; `_stepcard()` runs `label_prose()`. Two helpers
  changed, no step strings touched, output visually identical.
- `solm_widget.py`, `ff_cards.py`, `method_blocks.py` — **not yet patched.** They
  emit formulas and menu paths as styled `<span>`s (`font-family:Consolas`, bare
  `&rsaquo;`) rather than `<code>`. Label by hand until the pattern is approved.
- `normal_curve_svg.py` — **patched 2026-08-13.** Emits the full four-part
  accessible shape (`role="img"` + `aria-labelledby`, `<title id>`,
  `<g aria-hidden>`, trailing `sr-only` div) with a description generated from
  the geometry. Pass `desc=` to override it; `reset_ids()` restarts the id
  counter, which you want once per question so ids stay stable.

## Scripts

`scripts/a11y_table.py` — the §4a highlighted-cell announcement.
`zcell_announcement(z)` (standard normal; `both_tails` names the mirrored row),
`lookup_sentence(...)` (any other lookup table — binomial, t, chi-square),
`all_highlighted_note([col])` (every row highlighted — say it once),
`row_highlight_sentence(row, cells, labels)` (one row highlighted),
`mark_cell(inner)` (**passthrough since 2026-08-14** — withdrawn),
`sr_only(text)` (the visually-hidden wrapper). **Place the sentence AFTER
`</table>`** (§4a, changed 2026-08-14).
**Real text + inline `style`, not `aria-*`** — QB does store `role`/`aria-*`
(verified 2026-08-12), but an aria-based fix does not achieve the announcement:
Elite tested 5.2.CQ9 with 24 aria-labels in place and reported the highlighted
value still not being announced as highlighted (2026-08-06). Real text is what
they approved (2026-08-09); the `<mark>` half of that approval was withdrawn on
2026-08-14. `table_highlight()` calls it for you — inject its return value after
the table.

`scripts/ff_snapshot.py` — parses the live `BEG_Function_Finder.html` into
`references/ff_snapshot.json`. `--diff` reports what moved and exits 1. Run it
first; everything below reads the snapshot.

`scripts/ff_cards.py` — the Function Finder as an API. `op_routes(op)` (taught
route per tool), `op_steps(op, tool)`, `ops_for_section("3.3")`, `report(op)`
(read before hand-writing any card), `precision(x)` (per-tool display rendering),
`build_cards(op, setup, rows)` (FF-defaulted headers, ready for
`solm_tech_only`).

`scripts/ff_drift.py` — audits shipped questions against the snapshot; emits
`ROUTE` / `ANCHOR` / `FUNCTION` / `LEGACY` findings, `--csv`, exit 1 when any.
Known-wrong routes live in its `DEPRECATED_ROUTES` table — extend it as reviews
find more.

`scripts/solm_widget.py` — importable, no dependencies. **The house widget
builder for any operation without a `TAB_OPS` entry** (and the reference
implementation of the card/tab HTML):

- `scard(header, bg, setup, rows)` — steps-only tool card: colored header
  (`Tool &middot; context`), Setup line, one `&rsaquo;` row per step
  (`(label, monospace_syntax, displayed_result_or_None)`), results in green.
- `solm_tech_only(suf, title, tools)` — the 9-tool tab widget with no Table tab
  (`tools` = ordered `(key, card_html)`; keys ti/xl/ds/r/mt/rg/sp/jmp/hk).
- `solm(suf, title, table_inner, tools)` — same widget with a leading Table tab
  (the 6.2.28 layout) for operations that DO have a lookup table.

`scripts/method_blocks.py` — importable, dependency-light (`statistics`):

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
- `table_highlight(zstr, both_tails, announce=True)` — per-iteration solution
  highlight `<style>` **plus the §4a spoken announcement** of the highlighted
  cell (bake into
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
2. (**Overruled 2026-09-30:** when `ans_table` differs from `ans_tech` in any iteration, add
   `ans_table` as a second 100% answer and keep Tolerance "0"; the tolerance below is the old
   route.) Store `ans_tech` as the FR answer value, and attach `v["tolerance"]`
   (== `TABLE_TECH_TOLERANCE` = `{"Tolerance":"0.0001","DecimalAccuracy":"4"}`) to
   the FR **step**'s `metadata`, so a student who used the table (`ans_table`) and
   one who used technology (`ans_tech`) BOTH get full credit.
3. In the Solution, show each method's own rounded result — the table-derived
   answer (`1 − cdf_table = ans_table`) inside the Table tab read-off, and the
   technology value (`ans_tech`) in the tool cards — plus the method-difference note, LAST,
   after the final answer ("The method-difference note, last in the Solution"): the "same
   answer when rounded" note when every iteration agrees, otherwise the "may give slightly
   different answers because the probabilities in the table are already rounded" note.
4. Guard: reject any iteration where a distractor lands within the tolerance of the
   correct answer (this also catches degenerate setups, e.g. an "all show up"
   distractor that equals P(X > n−1)).

This validation is not optional — a binomial cumulative FR answer without the
tolerance will mark a correct table-read answer wrong whenever the two methods'
last digit differs.
