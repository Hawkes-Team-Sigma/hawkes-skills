# STRICT RULE — every number / equation / expression goes through the Expression Builder

**Scope:** the question stem, the answer choices, and every tutor field (hint,
solution, GEE, per-distractor EE, SBS). Applies to all Hawkes QB authoring.

## The rule

Do **NOT** write numbers, percentages, or equations as raw HTML text. Render
each one as a top-level `expressions[]` entry and reference it inline with
`@Expression[N]`. This includes:

- standalone equations (e.g. `P(X > 691) = 0.0668`)
- every numeric quantity used in an answer choice (cut values, percentages,
  counts, means, SDs, etc.)
- every numeric quantity quoted inside hint / solution / EE text

**Only exceptions:**
1. Numbers that are *inside a graph/SVG figure* (axis ticks, labels baked into
   the visual) — they are part of the image, not the HTML.
2. Bibliographic citation labels (e.g. "Table 226.40") — these are reference
   identifiers, not math quantities.
3. Truly incidental small integers in prose where ExpressionBuilder would hurt
   readability (e.g. "multiply by 100", "two places"). When in doubt, expression.
4. **Years and other date labels** (2020, the 2024 NFL season, Q3 2019). A year
   names a point in time; nothing in the question computes with it, so it is a
   label in the same class as exception 2 — and routing it through the Builder
   makes the speech *worse*, not better: `<mn>2020</mn>` is spoken "two thousand
   twenty" where a year reads "twenty twenty". *(SME precedent, 5.4.RD2,
   2026-08-14: in one sentence the SME left "In 2020" as plain text while every
   quantity beside it — 491 tagged, 136 caught, 106 recaptured, 630 estimated —
   went through the Builder.)*

**Data-tables are NOT exempt.** Every numeric `<td>` in a Hawkes data-table goes
through the Expression Builder, and what the AUTHOR writes is always a
reference: `<td>@Expression[7]</td>`. Text cells (addresses, category labels)
stay plain HTML.

> **CORRECTED 2026-09-09, and SCOPED the same day.** This paragraph used to end:
> "In a baked variable-column table that means the cell holds the expression
> MathML directly: `<td><math …><mn>975,000</mn></math></td>`." That sentence is
> true of a BAKED table and false of every other one, and it was written as if it
> covered them all — so it read as blanket permission to type `<math>` into any
> data table. That is what shipped on 2.1.RD1 and 2.1.RD2, both of which carry a
> LITERAL table in the question statement, and both of which the reviewer
> flagged: *"Even in static cases, all mathematical numbers and other
> math-related content should be added only through the Expression Builder."*
>
> The two cases, which are not the same case:
>
> **A table written into a FIELD** — `questionStatement`, `questionHeader`, a
> step statement, a tutor field. Every numeric cell is `@Expression[N]`, in a
> STATIC question too: a literal takes its own `expressions[]` entry
> (`"value": "54"`) and the cell references it by index. One expression per
> cell, so an index names one place in the table. **ERROR-enforced.**
>
> **A table BAKED INTO A VARIABLE COLUMN** — the whole table is one HTML string
> in `variables[N].set[row][col]`, injected with `@Variable.VAR[K]`. The cell is
> substituted whole, so what it holds is the rendered form:
> `<td><math …><mn>@Variable.VAR[G]</mn></math></td>`, or a literal `<mn>`. This
> is the bank's established shape — 538 cells across 40 files — and it is NOT
> the defect the reviewer described. Not enforced, deliberately.
>
> One file (10.7.CQ7, 8 cells) does put `@Expression[…]` inside a baked cell.
> Whether a reference resolves through variable substitution has never been
> verified, so that is not the standard and is not something to copy until
> someone checks it in the student view.

**LOOKUP tables ARE exempt — exception 5** (scope resolved 2026-09-03). A table
the student reads a published constant *from* (standard normal, t, chi-square, a
Table F Poisson excerpt, at any size) keeps every cell as plain text. `<math>` in
such a cell is announced by MathJax's own speech string as "number 0 period 2 6 7
8"; see `ACCESSIBILITY_MARKUP_STANDARDS.md` §0a, which is BINDING. The test is
what the table is *for*, not how big it is: read-from is a lookup table,
compute-with is a data table.

## An INTERVAL is two expressions and a text dash — never one cell
## (3.1.TB26, 2026-09-03)

A frequency-distribution class was stored as a single variable cell:

```
❌  col C = "14.5–15.49"      <td>@Variable.var[C]</td>
✅  col AB = "14.5", col AC = "15.49"
    <td>@Expression[22]<span aria-hidden="true">&ndash;</span><span class="sr-only">to</span>@Expression[23]</td>
```

Three rules land on that one cell:

1. **Variable columns hold bare numbers** — `"14.5–15.49"` is a number, a dash
   and another number.
2. **An interval of math content splits**: math for each bound, the en dash is
   text (author ruling — the same reading as `14–15`).
3. **A data table is not exempt.** The student computes with a frequency
   distribution, so every numeric cell goes through the Builder. (A *lookup*
   table — read a published constant from it — is exception 5 and stays plain
   text. The test is what the table is for.)

There is an accessibility gain on top: a dash buried inside a variable cell can
carry no §0 twin, so the reader ran the two bounds together. Split out, the dash
takes `aria-hidden` + `sr-only "to"` and the class reads "14.5 to 15.49".

**Watch the neighbouring column.** In the same table the Frequency column was
already correct (`<td>@Expression[0]</td>` → `\variable[var][M]`). One column
right, one wrong, in one table — check every column, not the table as a whole.

Audited across BEG4: 3.1.TB26's five class columns were the only instance.

**The STATIC case — and why that audit missed it** (2.1.RD1 / RD2 / RD3,
2026-09-09). The sweep above looked for an interval stored in a VARIABLE cell,
and concluded TB26's five columns were the only instance. An interval typed
straight into the table as a §0 twin is the same defect and was invisible to it:

```
❌  <th scope="row"><span aria-hidden="true">50&ndash;54</span>
                    <span class="sr-only">50 to 54</span></th>
✅  <th scope="row">@Expression[5]<span aria-hidden="true">&ndash;</span>
                    <span class="sr-only">to</span>@Expression[6]</th>
```

The twin is right for the DASH and wrong for the BOUNDS. 50 and 54 are numbers:
they go through the Builder whether the question iterates or not. The same holds
for a class named in prose ("the 60–64 class") and in an answer choice — the
bounds are two expression references there too, not a plain-text label.

## A cell serves BOTH the LaTeX and the MathML — so `{,}` never reaches an `<mn>`
## (measured on 3.2.TB40, 2026-09-03; REVISED 2026-09-25)

> **REVISED 2026-09-25 — this section's fix is superseded for display numbers.**
> Elite sent 3.2.TB40 back again: *"We usually use a comma separator for values
> greater than 9,999, such as 10{,}000, so that the values are displayed
> correctly when used through the Expression Builder."* The plain-comma cell
> below renders with LaTeX comma spacing, and Elite reads that as wrong. The
> fix that satisfies both sides is the second dialect: the cell holds
> `62{,}500` and the expression's `mathml` wraps it in **`<mtext>`**, not
> `<mn>` — the form the live, SME-edited 1.4.CQ2 and 1.4.CQ3 already carry.
> The braces-on-screen defect below came from `{,}` inside `<mn>`; it does not
> apply to `<mtext>`. TB40 was changed to that form. Keep `<mn>` plus a plain
> comma only for a column a grader compares against.


`62{,}500` in a variable cell rendered to the student as **`62{,}500 psi²`**,
braces and all.

`{,}` is LaTeX comma-grouping and it is correct in an expression's `value` — the
writer's `generateMathMLForFRValue` strips it (v2.11.32). But QB substitutes a
cell's **raw text** wherever the reference appears, and the same column is
usually referenced from both sides: `\variable[var][F]` in the `value` *and*
`<mn>@Variable.var[F]</mn>` in the `mathml`. One cell cannot be `{,}` for one
and `,` for the other.

**Superseded 2026-11-16:** a cell writes `62{,}500` in every column (Elite's rule,
4.6.TB6/TB13). The braces reached the student only through the table's student copy
(SetMathML); HQ Writer v2.11.56 and `make_bulk.js` now write that copy with the plain
comma, tested live on a copy of 4.6.TB6. The old advice follows for the record.

**So a column whose value lands inside `<mn>` holds a plain comma** —
`62,500` — which is also the bank's own form for a literal (`<mn>1,057,315</mn>`).
The cost is standard comma spacing in the LaTeX rendering instead of the tight
`{,}` kerning; the alternative is a defect the student can see.

Audited across BEG4 the same day: 901 cells carry `{,}`, but only **9 columns**
in 2 files reach an `<mn>`. The other 27 are LaTeX-only and are correct as they
stand — check where a column is *referenced* before changing it.

## A UNIT in an answer-box suffix is BUILT, never typed
## (reviewer, 2.1.RD2, 2026-09-09)

The rule that everything mathematical goes through the Builder does not stop at
the prose. An answer box's `prefix` / `suffix` is mathematical content too:

```
❌  "suffix": "%"                ❌  "prefix": "$"
❌  "suffix": "\percent"         ← the affix box is PLAIN TEXT, so this puts
                                   the literal characters on the screen
✅  "suffix": "@Expression[21]"   with expressions[21].value = "\percent"
✅  "prefix": "@Expression[3]"    with expressions[3].value  = "\unit{$}"
```

`\unitapplication` is **omitted** when the unit is the answer box's own affix
(wiki, § Units) — it belongs only where a unit follows a number inside an
expression. Spacing and punctuation between boxes are NOT units and stay plain
text: `&nbsp;&nbsp;`, `,`, `;&nbsp;&nbsp;`.

**The affix field holds a REFERENCE, never the macro** (screenshot, 2.1.RD2,
2026-09-09). QB's prefix/suffix box does not run LaTeX. This is the shape the
bank already uses for every other mathematical affix: 12.3.RD1's suffix is
`@Expression[18]` with `value: "\unit{mpg}"`, and 4.1.RD1's prefix is
`@Expression[0]` with `value: "P\left(E\right)="`.

Audited across BEG4 on 2026-09-09: 22 answer-box affixes in 7 files were typed
units, and 2.2.TB9-10's `\percent` was wrong the same way — the macro in the
text box rather than a reference. All were converted to `@Expression[N]`.

## A technology formula is ONE expression, `1 -` included
## (Elite, 5.2.CQ7/CQ8, 2026-11-06)

A right-tail formula typed into a tool ("=1-BINOM.DIST(B1,B2,B3,TRUE)",
"1-binomialdist(20,0.75).cdf(18)", "1-CDF.BINOM(18,20,0.75)") is one expression.
Chapter 5 split it three ways: an expression holding only `1-` or `=1-`, the
function name as plain HTML with its spoken twin, then an expression for the
arguments. On screen that is three objects for one formula; Elite asked for
"the whole in a single expression".

The function name keeps its spoken form inside the MathML as an `aria-label`:

```
value:  =1-\text{BINOM.DIST}\left(\text{B1},\text{B2},\text{B3},\text{TRUE}\right)
mathml: <math ...><mo>=</mo><mn>1</mn><mo>&#8722;</mo>
        <mrow aria-label="Binom dot Dist"><mtext>BINOM.DIST</mtext></mrow>
        <mo stretchy="false">(</mo><mtext>B1</mtext>...<mo stretchy="false">)</mo></math>
```

Spoken names used: `Binom dot Dist`, `Poisson dot Dist`, `binomial dist` and
`dot CDF` (Desmos), `CDF dot Binom`, `CDF dot Poisson`. R already writes it as
one expression with the name split (`1-\text{p}\text{binom}(...)`). A function
with no `1 -` in front (the bare `CDF.BINOM(?,?,?)` that SPSS pastes) may stay
as HTML text. WARN: `check_one_minus_split` flags an expression whose whole
value is `1-` / `=1-` followed directly by an `aria-hidden` function name.

## Variable columns hold BARE NUMBERS only

Put the raw number in the variable set (no `%`, no surrounding math). Add the
`%`, parentheses, `=`, etc. in the expression. Example columns:

| col | holds | example |
|-----|-------|---------|
| B | cut value | `691` |
| C | correct percent (number) | `6.68` |
| D | complement percent (number) | `93.32` |
| F | decimal | `0.0668` |

## Expression entry format (both `value` AND `mathml` required)

```json
{
  "id": "<uuid4>",
  "index": 0,
  "value": "P\\left(X>\\variable[VAR][B]\\right)=\\variable[VAR][F]",
  "mathml": "<math xmlns=\"http://www.w3.org/1998/Math/MathML\" display=\"block\"><mi>P</mi><mo>(</mo><mi>X</mi><mo>&gt;</mo><mtext>@Variable.VAR[B]</mtext><mo>)</mo><mo>=</mo><mtext>@Variable.VAR[F]</mtext></math>"
}
```

- LaTeX `value` references variables as `\variable[VAR][COL]`. **A percent sign is
  `\percent`, never `\%`** (QB editors, 2026-08-05).
- **A summation is `\displaystyle \sum`, never a bare `\sum`** (QB editors,
  2026-08-05). Without `\displaystyle` the sigma renders at inline size with its
  limits crammed to the right; `\displaystyle` gives the full-height sigma with
  limits above and below, which is how the textbook sets it.
- **Parentheses are `\left( \right)`, never bare `(` `)`** (QB editors). The
  auto-sizing pair grows to whatever it wraps; bare parens stay one character
  tall and clip a fraction, radical or summation sitting inside them.
- **A multi-line calculation is ONE expression using `\eqalign{}`**, never two
  stacked expressions — see the section below.
- `mathml` references variables as `@Variable.VAR[COL]` inside `<mtext>…</mtext>`.
- `index` must equal the array position (0,1,2,…) and is the N in `@Expression[N]`.

## A negative number is BRACED: `{-1.45}`, `{\variable[V][D]}`
## (Elite, 6.3.RD1, 2026-08-26)

**When a value in the Expression Builder can be negative, wrap the whole
negative number — sign included — in curly braces.** Unbraced, the leading `-`
is parsed as a *binary* operator and typeset with operator spacing, and the
speech engine reads it as the word "minus" attached to nothing. Braced, the sign
and its digits are one ordinary token, and the reader says "negative 1.45".

```
❌  \text{lower}=-1\text{E}99\ \left(-\infty\right)      ❌  \text{pnorm}\left(\variable[V][D]\right)
✅  \text{lower}={-1\text{E}99}\ \left({-\infty}\right)  ✅  \text{pnorm}\left({\variable[V][D]}\right)
```

Elite found it in the **technology instructions, across all nine tools** — every
card that passes the z-score into a function call. Brace it in every card, not
just the one that was reported.

**Which references to brace.** Any `\variable[…][…]` whose column is negative in
*any* iteration. Check every row of the set, not just the first — a column is
often negative in only some of them. A column that is negative in every
iteration may instead take the "lift" form (`-\variable[var][ABS]` against an
absolute-value column, §"a real MINUS SIGN" in `SKILL.md`); **brace the lift
too**: `{-\variable[var][ABS]}`.

**What NOT to brace.** A genuine binary minus stays bare — it *is* an operator:

```
✅  z=\dfrac{{\variable[V][C]}-\variable[V][A]}{\variable[V][B]}
```

Here `V[C]` is braced because it can be negative; the `-` between it and `V[A]`
is subtraction and is left alone.

The `mathml` side is unaffected — it stays `<mn>@Variable.V[D]</mn>`, and the
sign inside a stored value is still **U+2212 MINUS SIGN**, never an ASCII
hyphen. Bracing governs the LaTeX `value`; the two rules are independent and
both apply.

## Multi-line calculations: `\eqalign{}` (QB editors, 2026-08-11)

**We usually should not use separate expressions when they are part of a single
continuous expression.** When an expression needs to be displayed on multiple
lines, use `\eqalign{}` and `\\` to move to the next line:

```
\eqalign{line 1\\line 2}
```

This keeps the related calculations together as one mathematical expression while
displaying them on separate lines.

```json
// ❌ one calculation split across two expressions
{ "index":10, "value":"\\mu=np=\\variable[VAR][A]\\left(\\variable[VAR][B]\\right)" },
{ "index":11, "value":"\\sigma=\\sqrt{npq}" }

// ✅ one expression, two rendered lines
{ "index":10,
  "value":"\\eqalign{\\mu=np=\\variable[VAR][A]\\left(\\variable[VAR][B]\\right)\\\\\\sigma=\\sqrt{npq}}" }
```

Why it matters beyond appearance: two expressions need hand-tuned spacing between
their `<div>`s (the defect §5b existed to patch), they can drift apart if one is
edited, and a screen reader reads them as two unrelated statements instead of one
derivation. `\eqalign` fixes all three at once.

**Separate expressions are still right** when the two results are independent and
a sentence of prose sits between them. The test: if the lines run back-to-back
with nothing between them, they belong in one `\eqalign`.

**A general formula and the same formula for the question's case are TWO
expressions** (Elite, 4.5.TB35, 2026-10-29: "When there are two different
formulas, they should be written as two separate expressions"). The row that
restates a different left-hand side is a new formula, not a continuation:

```
❌ \eqalign{{}_{n}C_{r}&=\dfrac{n!}{r!\left ( n-r\right )!}\\{}_{n}C_{n}&=\dfrac{n!}{n!\left ( n-n\right )!}}

✅ @Expression[1]   {}_{n}C_{r}=\dfrac{n!}{r!\left ( n-r\right )!}
   "Substituting r = n into the formula gives the following."
   @Expression[14]  {}_{n}C_{n}=\dfrac{n!}{n!\left ( n-n\right )!}
```

Rows that continue with `&=` (the same left-hand side, simplified) stay in one
`\eqalign`. The validator WARNS on an `\eqalign` whose second row is its first
row with the variable substituted (`formula-then-case-separate`). Paired
statements such as H₀/Hₐ or np ≥ 10 / n(1 − p) ≥ 10 are not covered by this
ruling and are not flagged.

In JSON the line break is written `\\\\` — the macro's backslash is escaped once,
and the `\\` line break is two escaped backslashes.

### How `\eqalign` is actually STORED — do not "fix" the `<br />`

Confirmed against the SME-edited 5.3.TB7-10 in QB (2026-08-11). The editor's
source box keeps its newlines as `<br />\n`, so the saved `value` looks like this:

```
\eqalign{<br />
P(X = \variable[VAR][B])& = \dfrac{...}<br />
\\<br />
P(X = \variable[VAR][B])& \approx \variable[VAR][C]<br />
}
```

**Those `<br />` are the editor's line-break encoding, not HTML leaking into the
maths, and not a defect.** The generated `mathml` carries a `data-latex`
attribute holding the same expression with *real* newlines and **no** `<br />` at
all, which is what MathJax typesets. A scraped question therefore shows `<br />`
inside a perfectly healthy `\eqalign`. Do not strip them; you would be editing
the editor's own storage format.

The alignment marker is `&` before the `=` on each line, so the two lines line up
on their relational operator.

## Baked variable-column cells: inline `<math>`, NOT `@Expression[N]`
## (QB editors, 2026-08-11)

The **Table tab** of a 9-tool method block is baked into a *variable column* —
one cell per iteration, injected as `Table @Variable.VAR[G]`. Its numbers change
per row, so it **cannot** use `@Expression[N]`: an expression is one value shared
by the whole question. The house form for a baked cell is **inline MathML**.

Four places inside such a cell carry maths, and all four were missed on the first
pass through 5.3 because only the prose *above* `<table>` was checked:

| Where | Wrong | Right |
|---|---|---|
| Lead-in prose | `P(X = x)`, `&lambda; = 1.80`, `x = 2` | inline `<math>` each |
| `<caption>` | `Table F excerpt—Poisson P(X = x), &lambda; = 1.80` | inline `<math>` |
| `<th>` | `x`, `P(X = x)` | `<var>x</var>`, inline `<math>` |
| Read-off after `</table>` | `P(X = <math>2</math>) = <math>0.2678</math>` | **one** `<math>` |

The read-off line is the instructive one: the numbers were already MathML and the
`P(X =`, `)` and `=` around them were left as text, so a reader announced the
numbers correctly and the structure as loose characters. Per §5c it is one
continuous expression and belongs in a single `<math>`.

**Merge the symbol with its value.** `&lambda; = <math><mn>1.80</mn></math>`
becomes one expression `<mi>&#x3BB;</mi><mo>=</mo><mn>1.80</mn>` — not a bare
symbol beside a marked-up number.

### A long read-off must WRAP — `\eqalign` in its compiled form

One flat `<math>` **cannot line-break**, so a long read-off
(`P(X ≥ 12) = 1 − (0.0001 + … + 0.1083) = 1 − 0.7414 = 0.2588`, 145 chars) runs
off the panel and is clipped. The rule is unchanged — it is still ONE expression
(§5c) — but it must be *displayed* on several lines.

In a baked cell that means emitting what `\eqalign{}` itself compiles to.
Verified against the SME-edited 5.3.TB7-10 expression 13:

```html
<mtable rowspacing=".5em" columnspacing="0.278em" displaystyle="true"
        columnalign="right left">
  <mtr><mtd>P(X ≥ 12)</mtd><mtd>= 1 − (0.0001 + … + 0.0240</mtd></mtr>
  <mtr><mtd></mtd>         <mtd>+ 0.0460 + … + 0.1241</mtd></mtr>
  <mtr><mtd></mtd>         <mtd>= 1 − 0.7414 = 0.2588</mtd></mtr>
</mtable>
```

**Two `<mtd>` per row** — that is what the `&` in `\eqalign{lhs& = rhs}` produces:
a right-aligned left cell and a left-aligned right cell, so every line stacks on
its `=`. Continuation rows leave the left cell empty and break at `+`.

Break at top-level `=` first; if a row is still over-wide (a ten-term sum is
indivisible at `=`), continue it at `+`. Keep rendered rows under ~58 characters.

> **Re-reading your own output.** A rebuild must be able to parse the `<mtable>`
> it produced last time. MathML carries **no whitespace** between elements, so a
> second pass sees `P(X≥12)=1−(0.0001+0.0007…)` with every space gone, and any
> space-dependent rule (splitting on `" + "`) silently does nothing — the row
> stays over-wide and the run reports success. Re-space the operators when
> stripping back to plain text, and assert idempotence: rebuild twice, compare.

### Punctuation does not belong inside `<mn>`

Seen in 5.3.TB11-12: `<math><mn>2,</mn></math>`. The comma is sentence
punctuation captured inside the numeric element, so it is announced as part of
the number. Emit `<mn>2</mn></math>,` — number inside, punctuation outside.

## `\left(` and `\right)` — the SME's exact form

```
P\left (X = \variable[VAR][B] \right)
```

Note the **space after `\left`** and **before `\right`**. That is the form the
reviewer applies by hand throughout, and it renders identically to the tight
form — so match it rather than "correcting" the spacing, and never rewrite a
reviewer's `\left (` back to a bare `(`.

## Reading the Expression Builder preview

A variable reference is a **chip** in the source box (`VAR[B]` in a rounded box).
The preview pane underneath shows it as the literal text `@Variable.VAR[B]` —
**this is normal and does NOT mean the reference is broken.** The builder does not
substitute iteration values in preview; substitution happens when the question
renders. Judge a reference by whether it is a chip, not by the preview.

## A fraction that renders SMALL is a REAL defect: missing `displaystyle`
## (Elite, 6.3.RD1, 2026-08-26 — diagnosed 2026-08-26)

`z=\dfrac{x-\mu}{\sigma}` came back from review rendering smaller than the
expected expression size. Elite filed it as "a display/rendering issue rather
than an issue with the expression itself" and cleared it by cutting and pasting.
**Both halves of that read are wrong, and this section previously repeated
them.** It is a genuine defect, it is in our hand-authored `mathml`, and it is
in 67 expressions across 25 files.

**The cause.** `\dfrac` means *display-style fraction* — full-height numerator
and denominator. Hand-authored MathML routinely renders it as a bare `<mfrac>`
inside `<math display="inline">`, which drops that instruction, so MathJax
typesets it at cramped inline size:

```
❌  <math display="inline"><mi>z</mi><mo>=</mo><mfrac>…</mfrac></math>
✅  <math display="inline"><mi>z</mi><mo>=</mo><mstyle displaystyle="true"><mfrac>…</mfrac></mstyle></math>
```

**Why cut-and-paste "fixed" it.** A round trip through the Builder regenerates
the `mathml` from the LaTeX (see the next section), and the generated form
honours `\dfrac` by wrapping the fraction in `<mstyle displaystyle="true">`. The
paste was not a workaround for a rendering quirk — it was supplying the
attribute our MathML omitted.

**The trap this creates.** The two shapes each fix one thing and break the
other:

| | renders full size | reads correctly |
|---|---|---|
| hand-authored (`<mfrac>`, `<mn>`) | ❌ | ✅ |
| regenerated by the Builder | ✅ | ❌ (`<mtext>`) |

That is why the finding kept returning: whichever version shipped, a reviewer
had something legitimate to report. **Emit both properties — `<mstyle
displaystyle="true">` around the fraction AND `<mn>` placeholders — and the
question is correct on the page and in speech at the same time.** Never resolve
a small-fraction report by re-saving in QB; that trades the speech defect back
in.

**Every `\dfrac` / `\frac` in a `value` needs `displaystyle` in its `mathml`.**
Check it whenever hand-authoring a fraction, and grep for `<mfrac` with no
`displaystyle` before delivery.

## OPENING an expression in the Builder REGENERATES its `mathml`
## (measured on the 6.3.RD1/RD2 scrape, 2026-08-26)

**Any round trip through the Expression Builder — double-click, save, or the
cut-and-paste used to clear the small-render quirk above — rewrites the stored
`mathml` from the LaTeX `value`. The hand-authored `mathml` is discarded.** This
is not an SME doing something unusual; it is what the editor does on every save.

It matters because of one specific expansion. The Builder expands
`\variable[V][C]` to `\mbox{@Variable.V[C]}`, and `\mbox` compiles to
`<mtext>` — so a regenerated expression comes back as:

```
value  (unchanged): z=\dfrac{{\variable[V][C]}-\variable[V][A]}{...}
mathml (was)      : <mn>@Variable.V[C]</mn>
mathml (now)      : <mstyle data-latex="\mbox{@Variable.V[C]}"><mtext>@Variable.V[C]</mtext></mstyle>
```

which is the banned `<mtext>` placeholder from `SKILL.md` §"a real MINUS SIGN"
— the shape that makes `-1.45` read "minus 1 period 45". **The Builder can never
emit `<mn>` for a variable reference**, because it does not know the substituted
value is numeric. `<mn>@Variable.NAME[COL]</mn>` exists only because it is
written into the Format B JSON by hand and loaded through the HQ Writer.

**Two consequences.**

1. **It renders identically.** MathJax typesets `<mtext>` and `<mn>` the same
   way on screen, so nothing looks wrong. The regression is audible only, which
   is why it survives visual review. Do not treat "it renders fine after I save"
   as evidence that the save was harmless.
2. **The `value` is safe; only the `mathml` is at risk.** Braces, `\percent`,
   `\left(`, `\eqalign` all survive a round trip untouched — they live in the
   LaTeX. Everything the house rules assert *about the mathml* does not.

**How to tell it happened:** the regenerated `mathml` carries `data-latex`
attributes and pretty-printed newlines; the hand-authored form is one flat line
with `display="inline"`. Diff a scrape against the repo and the re-saved
expressions are the ones that changed while their siblings matched byte for
byte.

**Handling it.** After ANY QB-side edit to a question whose expressions carry
`@Variable` references, re-scrape and diff the `mathml` before syncing, and
never sync a regenerated `mathml` back into the repo — push the repo's form to
QB instead. The repo is the authority for `mathml`; QB is the authority for
everything a reviewer typed.

## The failure mode this makes visible

If a formula was converted by selecting literal text and typesetting it, there is
**no chip** — the reference became words:

```
❌  \text{poissonpdf}\left(\text{Variable}.\text{VAR}\text{A}, ...\right)
      mathml: <mi>Variable</mi><mo>.</mo><mi>VAR</mi><mi>A</mi>

✅  \text{poissonpdf}\left(\variable[VAR][A], ...\right)
      mathml: <mtext>@Variable.VAR[A]</mtext>
```

The broken form renders as **"Variable . VAR A"** in the question and never picks
up the iteration's value. Diagnose it in the `mathml`: a real reference is
`<mtext>@Variable.NAME[COL]</mtext>`; anything spelling the words out in `<mi>`
elements is the defect. This is the technology-block conversion, and it is the
authoring side's job — the reviewer's other edits do not cover it.

### A percentage expression

```json
{ "id":"<uuid4>", "index":1,
  "value":"\\variable[VAR][C]\\percent",
  "mathml":"<math xmlns=\"http://www.w3.org/1998/Math/MathML\"><mtext>@Variable.VAR[C]</mtext><mo>%</mo></math>" }
```

> **`\percent`, not `\%`** (QB editors, 2026-08-05). `\%` is the LaTeX escape for a
> literal character; `\percent` is the Hawkes macro that marks it as a unit, the
> same reasoning behind `\unit{$}\invistimes` for currency (§2). The `mathml`
> side is unchanged — it stays `<mo>%</mo>`.

Answer choice then reads:
`About @Expression[1] of these scores are greater than @Expression[4].`

## Centering an expression WITH a graph

A bare `<p class="text-center">@Expression[0]</p>` centers across the full
content width, but a raw `<svg>` sits left-aligned — so they don't line up.
Wrap the **graph in the same centered paragraph** so both center identically:

```html
<p class="text-center">@Variable.VAR[E]</p><p class="text-center">@Expression[0]</p>
```

## Quick audit before saving

- [ ] Every `\dfrac` / `\frac` in a `value` has `<mstyle displaystyle="true">`
      around its `<mfrac>` in the `mathml`, or it renders cramped.
- [ ] Every negative number — literal or `\variable` reference — is braced,
      `{-1.45}` / `{\variable[V][D]}`, in every technology card, not just the
      one that was reported.
- [ ] No raw `%`, no `=`, no bare numeric answer values in stem/answers/tutor HTML.
- [ ] Every such value is an `@Expression[N]` whose entry has `id`, `index`,
      `value`, AND `mathml`.
- [ ] Variable columns contain bare numbers (no `%`).
- [ ] Every summation in a `value` is `\displaystyle \sum`, not a bare `\sum`.
- [ ] Standalone formula centered together with its graph (both in
      `<p class="text-center">`).
