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

**Data-tables are NOT exempt.** Every numeric `<td>` in a Hawkes data-table goes
through the Expression Builder. In a baked variable-column table that means the
cell holds the expression MathML directly:
`<td><math xmlns="http://www.w3.org/1998/Math/MathML"><mn>975,000</mn></math></td>`.
Text cells (addresses, category labels) stay plain HTML.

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
- `mathml` references variables as `@Variable.VAR[COL]` inside `<mtext>…</mtext>`.
- `index` must equal the array position (0,1,2,…) and is the N in `@Expression[N]`.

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

- [ ] No raw `%`, no `=`, no bare numeric answer values in stem/answers/tutor HTML.
- [ ] Every such value is an `@Expression[N]` whose entry has `id`, `index`,
      `value`, AND `mathml`.
- [ ] Variable columns contain bare numbers (no `%`).
- [ ] Every summation in a `value` is `\displaystyle \sum`, not a bare `\sum`.
- [ ] Standalone formula centered together with its graph (both in
      `<p class="text-center">`).
