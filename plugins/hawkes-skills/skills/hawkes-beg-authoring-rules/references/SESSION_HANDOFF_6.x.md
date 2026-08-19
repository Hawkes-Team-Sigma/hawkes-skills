# BEG 4e Normal-Distributions Authoring — Handoff / Rule Summary

Read this (plus the `hawkes-qb-authoring` skill) before starting **Lesson 6.2**.
It captures every convention locked in while building Lesson 6.1. Companion files
in this folder: `TUTOR_HEADER_STANDARD.md`, `EXPRESSION_BUILDER_RULE.md`,
`validate_format_b.py` (the upgraded validator — run it before every save).

> To make these permanent in the skill itself: install via **Settings →
> Capabilities** (the assistant cannot edit the installed skill from chat).

---

## 1. Tutor header standard  → see TUTOR_HEADER_STANDARD.md
- GEE / Hint / Solution / SBS-header: open with **"You were asked to …"** + the
  **full statement INCLUDING the graph/table**, all above the first
  `<br />\n<br />\n` divider.
- Per-distractor EE: **no** "You were asked to", **no** graph/table, start with
  "Remember that …", end with **"You may want to check your work and try again."**
- Enforced by `validate_format_b.py` (hard errors).

## 2. Multi-step (multiStepMixed)
- Use `_writerMode: "multiStepMixed"` (never plain `multiStep`).
- Shared scenario + graph live in top-level **`questionHeader`** (shown above
  every step). Each step has its own `questionStatement`, `answers`, `hint`,
  `solution`, `explainError`, plus `step` / `totalSteps`.
- **Every step's tutor header still repeats "You were asked to …" + the full
  shared scenario + graph** (the questionHeader does NOT exempt the steps).
- Two-step pattern we used: step 1 = read/compare the graph; step 2 = reasoning
  ("Based on your answer in **Part 1**, which statement best describes why …").
  The student-facing prompt says **Part**, never Step — QB numbers the steps
  itself. See `hawkes-qb-authoring/references/ANATOMY.md` §13.

## 3. Expression Builder — STRICT  → see EXPRESSION_BUILDER_RULE.md
- **Every number, %, and equation** in stem, answers, and tutor goes through the
  top-level `expressions[]` and is referenced inline as `@Expression[N]`.
- Variable columns hold **bare numbers only** (no `%`). The `%`, `=`, `( )` are
  added in the expression.
- Each entry needs `id` (uuid4), `index` (= array position = the N), `value`
  (LaTeX, vars as `\variable[VAR][COL]`, escape `\%`), AND `mathml` (vars as
  `@Variable.VAR[COL]` inside `<mtext>…</mtext>`).
- Center a standalone formula **with** its graph by wrapping BOTH in
  `<p class="text-center">…</p>` (a bare centered `<p>` centers on the page while
  a raw `<svg>` sits left — they won't line up otherwise).
- Exceptions: numbers baked inside a graph/SVG figure (axis ticks), and citation
  labels (e.g. "Table 226.40").

## 4. Data-table design (Hawkes `data-table`)
> **SUPERSEDED Aug 2026** — the fixed width is gone and the Copy Data button moved.
> The current pattern is SKILL.md §4 + `references/ACCESSIBILITY_MARKUP_STANDARDS.md`.
```html
<table class="data-table" data-clipboard-source="questionStatementTable1" summary="<only if it adds context beyond the caption>">
  <caption><caption text></caption>
  <thead><tr><th scope="col">Header A</th><th scope="col">Header B</th></tr></thead>
  <tbody><tr><th scope="row">…</th><td>…</td></tr> … </tbody>
</table>
<div style="text-align:right"><button class="btn btn-default" data-clipboard-target="questionStatementTable1" type="button">Copy Data</button></div>
<br />
```
- Always `class="data-table"`, a `<caption>`, and `scope="col"` on every header
  `<th>` (`scope="row"` on row-header `<th>`s). Attribute order: `class`,
  `data-clipboard-source`, `summary`. **No fixed width** on the `<table>`.
- **`summary` only when it adds information the `<caption>` does not** — otherwise
  omit the attribute rather than duplicating the caption.
- **KEEP the "Copy Data" button** — directly after `</table>`, inside
  `<div style="text-align:right">`, followed by a `<br />`, even when the table
  lives in a variable column. Place it in the question statement / shared `questionHeader`; it is
  **never** repeated in a tutor field.
- **Numeric `<td>` cells go through the Expression Builder** — in a baked
  variable-column table each value cell holds the expression MathML:
  `<td><math xmlns="http://www.w3.org/1998/Math/MathML"><mn>975,000</mn></math></td>`.
  Text cells (addresses, labels) stay plain.
- The table is a visual: it must appear in the tutor Header just like a graph.

## 5. Separators (exact)
- `SEP = "<br />\n<br />\n"` — the Header/Body divider in tutor fields; also a
  paragraph break in the stem. Use the divider **once** per tutor field.
- `BR = "<br />\n"` — in-paragraph / keep-together break (use to hold graph+table
  inside the Header).
- `SEP_PARA = "<br /><br />"` — paragraph break with NO newline (never acts as a
  tutor divider).

## 6. UUIDs
RFC 4122 v4 on `questionId`, every `variables[].id`, every `expressions[].id`,
every `visuals[].graphId`. Stamp with `uuid.uuid4()`. Non-UUID strings → 400.

## 7. SVG bell-curve conventions (what the helper scripts do)
- Gaussian path; **area-normalized heights** so a wider curve is shorter (equal
  area). Narrower/taller = smaller SD.
- Shade the relevant region (tail or central band); dashed line at the mean;
  solid markers + axis ticks at the key values.
- **No answer-giveaway labels**: do NOT print the percentage/area on the curve
  when the task is to find it; show the cut value/decimal only as required.
- Helper scripts (in the working set): `means_svg.py` (different means, equal
  SD), `position_svg.py` `build_svg_two` (two curves, mean+SD differ),
  plus per-question inline builders for tails / central bands.

## 8. Content rules (every question)
- **Verify real data** against the cited source; JSON values must match exactly.
  Put the **source line at the bottom** of the stem (italic `<em>`).
- **Balanced answer lengths** — the correct answer must NOT be the longest /
  most detailed; pad distractors or trim the key so lengths are even.
- **No giveaways in the stem** — don't state the classification the question is
  testing (e.g. don't say "this is a continuous random variable" if that's the
  answer). When the answer must lead with a term, put it in the **answer**, not
  the stem.
- **Diverse names** in scenarios (e.g. Aisha, Mateo, Priya, Kwame, Mei, Diego,
  Fatima, Arjun, Yuki, Tariq). For critique items the correct answer leads with
  the variable **label**, not the student's name.
- Iterate ≥ 8–10; rows = iterations, columns = cells; bake per-iteration SVG /
  table strings into variable columns and inject with `@Variable.VAR[COL]`.

## 9. Scope notes for this textbook (confirmed by SME)
- **6.1 = reading / interpreting normal curves, NOT calculating.** Students read
  a graph, interpret area as a percentage, compare means/SDs — no probability
  computation, no z-scores.
- **The Empirical Rule (68-95-99.7) is NOT in 6.1.** It lives in **3.2 (Measures
  of Dispersion)**. (We built `BEG 4e 3.2.CQ8` there.)
- Verified SAT data source: NCES Digest of Education Statistics, **Table 226.40**
  (College Board SAT). State-level SAT means/SDs differ clearly by participation
  rate — good for compare + self-selection reasoning.

## 10. Deliverables per question
1. The Format B JSON (validated, 0 errors) → `…/json writer/Chapter N/`.
2. A paired **iteration .xlsx** (one row per iteration, columns labeled to match
   `@Variable.VAR[ ]`, notes explaining the design).
3. For a whole lesson: a **Word summary doc** styled like the 4.1 reference —
   Title → "Concept Questions (CQ)" → per-question (Objective, Field/Major,
   Question with embedded graph/table, Choices ✓/○, Iterations) → "Read-Data (RD)
   Questions". Show one representative iteration; embed the rendered curve;
   render `@Variable`/`@Expression` to concrete values. (Build script:
   `build_doc_61.py`.)

---

## 11. Lesson 6.1 inventory (built this session)
| Name | Topic | Field | Type |
|------|-------|-------|------|
| 6.1.CQ2 | spread (3 curves, equal mean, diff SD) | Medicine | MC |
| 6.1.CQ3 | spread (3 funds) | Finance | MC |
| 6.1.CQ4 | mean (3 curves, equal SD, diff mean) | Medicine | MC |
| 6.1.CQ5 | mean (3 funds) | Finance | MC |
| 6.1.CQ6 | synthesis: B right AND wider (risk-return) | Medicine | MC |
| 6.1.CQ7 | synthesis (2 funds) | Finance | MC |
| 6.1.CQ8 | critique the error (continuous var shown in a discrete table) | General | MC |
| 6.1.RD1 | 2-step: compare two states' SAT curves, then explain why (self-selection) | Education | multiStepMixed |
| 6.1.RD2 | read shaded area given as decimal P(X>v)=…, express as % | Education | MC, expressions |
| 3.2.CQ8 | Empirical Rule (68-95-99.7) | General | MC |

Objectives used (reuse where they fit 6.2):
- "Interpret and compare the standard deviations of normal distributions using graphical representations" (CQ2/CQ3)
- "Interpret and compare the means of normal distributions using graphical representations" (CQ4/CQ5)
- "Interpret and compare the means and standard deviations of normal distributions using graphical representations" (CQ6/CQ7)
- "Identify a continuous random variable and its appropriate display" (CQ8)
- RD2 objective (pending final wording) — candidate: "Given a normal curve,
  interpret the area of a shaded region as a percentage of the data."

## 12. Housekeeping still open
- Obsolete file to delete manually: `…/Chapter 6/BEG_4e_6.1.RD2_SAT_why.json`
  (+ its xlsx) — superseded by RD1 Step 2.
- Apply the all-expressions treatment (§3) to CQ2–CQ8 + RD1 if you want full
  consistency (only RD2 currently routes every number through the builder).
