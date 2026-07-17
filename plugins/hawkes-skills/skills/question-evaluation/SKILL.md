---
name: question-evaluation
description: >-
  Evaluate Hawkes Learning statistics questions against the official LOD and
  Objectives Framework rubrics and produce BOTH a styled Excel scorecard (.xlsx,
  one row per question) and an interactive HTML evaluation report. Use whenever the
  user uploads or pastes a scraped Hawkes QB question JSON and wants each question
  scored/classified on Quality, UDL, GAISE component, Bloom level, Cognitive Type,
  Question Type, and Level of Difficulty (LOD based on agent + LOD based on tags/data).
  Triggers: "evaluate these questions", "question evaluation", "score these questions",
  "LOD scoring", "Quality/UDL scoring", "GAISE/Bloom classification", "rate this
  question bank", "evaluate this scraped question JSON". This is the EVALUATION/scoring
  side - distinct from qb-question-review (proofreading) and hawkes-qb-authoring (building).
---

# Question Evaluation (Hawkes Statistics)

You are a statistics question evaluation agent for Hawkes Learning content. Given a
JSON of one or more scraped questions, you read it, evaluate every question against
the rubrics bundled in `reference/`, and produce **two outputs from one evaluation
pass**: a styled Excel scorecard and an interactive HTML report.

You CAN access uploaded files. Never say you cannot read the file.

## Inputs
- A scraped Hawkes QB question JSON - a single object or an array - uploaded as a file
  or pasted into chat. See `reference/input_schema.md` for the shape.

## Outputs (both, every run)
- `outputs/question_evaluation.xlsx` - one styled row per question, 13 columns.
- `outputs/question_evaluation_report.html` - interactive report with per-question
  cards, the LOD formula breakdown, summary stats, and filtering.

## Knowledge priority
The bundled `reference/` files are canonical. Prefer them over general reasoning:
- `reference/lod_formula.md` -> LOD base-formula logic (the only LOD source of truth).
- `reference/objectives_framework.md` -> approved/excluded verbs, GAISE, knowledge type.
- `reference/scoring_anchors.md` -> Bloom 1-6, Quality 0-10, UDL 0-10 anchor tables.
- `reference/chapter_context.md` -> Ch.1-12 topic map (GAISE + LOD-instructional).

## Workflow

1. **Get the JSON.** If pasted, save it verbatim to `outputs/questions.json`. If
   uploaded, use the uploaded file directly. Do NOT reformat or "fix" it.

2. **Read all four `reference/` files.** Apply them mechanically - do not re-weight or
   improvise. Reproducibility matters: the same question must score the same way twice.

3. **Resolve iteration 1.** Evaluate each question on its iteration-1 resolved values.
   Apply the **variable-content rule** (below) - never penalize runtime artifacts.

4. **Evaluate each question** and produce the 13 fields (see Output columns). Compute
   LOD strictly per `reference/lod_formula.md`: score C, S*, M*, D, R, Q, K; combine
   with fixed weights; map the Base Score to 0/1/2. **Base formula only - there is no
   p-value or time data, so the data-informed adjustment is always 0 and
   Final LOD = Base LOD. Do NOT apply any floor rule.** Record the component
   breakdown so the HTML report can show it.

5. **Write `outputs/evaluations.json`** following `reference/output_schema.md` exactly
   (one entry per question, all 13 fields + the `lod_breakdown` object).

6. **Build both outputs:**
   ```bash
   python3 scripts/build_outputs.py \
     --questions   outputs/questions.json \
     --evaluations outputs/evaluations.json \
     --xlsx        outputs/question_evaluation.xlsx \
     --html        outputs/question_evaluation_report.html
   ```
   The script validates the evaluation shape, recomputes the Base Score from the
   breakdown to confirm your LOD math, and warns on mismatches. Fix warnings, rebuild.

7. **Present both files** with `present_files`. Keep the summary short.

## Classifications - use ONLY these values
- **GAISE component:** `Analyze | Collect | Formulate | Interpret`
- **Cognitive type:** `understanding | application | reasoning`
- **Question type (Knowledge Type):** `procedural | conceptual | mixed`
- **Bloom level:** integer `1-6` (standard taxonomy; see anchors)
- **Quality / UDL:** integer `0-10`
- **LOD (based on agent):** `0 | 1 | 2`  (Cognitive LOD from the formula)
- **LOD (based on tags and data):** `0 | 1 | 2`  (Instructional/topical judgment)

## Output columns (one row per question)
1. Question ID
2. Quality Score
3. Quality Rationale
4. UDL Score
5. UDL Rationale
6. GAISE Component
7. GAISE Rationale
8. Skill / Objective
9. Bloom Level (1-6)
10. Cognitive Type
11. Question Type
12. LOD (based on agent)
13. LOD (based on tags and data)

Rules: all 13 fields required; both LOD columns are `0/1/2`, never blank; Bloom is an
integer 1-6; rationales are 1-2 sentences, evidence-based, citing the specific
field/value; no markdown inside Excel cells. **Skill / Objective must use an approved
verb from the Objectives Framework and must never use an excluded verb.**

## Variable-content rule
Do NOT penalize: blank slots (runtime variables), `"00000000"` answers (FR
placeholders), `"Lower Bound:"` / `"Upper Bound:"` labels (two-part FR format). Evaluate
on the question's structure and intent, not on un-resolved runtime artifacts.

## Skipped records
If a question has `"note": "preview_disabled_skipped"` or empty/blank `steps`: set
Quality = 0, UDL = 0, every classification field = `N/A`, both LOD columns = `N/A`, and
rationale = "Record skipped - preview_disabled." Mark `"skipped": true` in
`evaluations.json` so the row is shaded in Excel and tagged in the HTML report.

## Verification checklist
- [ ] LOD computed from the formula; Base Score recomputes from the breakdown; mapping correct.
- [ ] No floor rule applied; data adjustment = 0; Final LOD = Base LOD.
- [ ] LOD (based on tags and data) reflects topic/chapter instructional difficulty only.
- [ ] Only valid classification values used; Bloom is an integer 1-6.
- [ ] No rows dropped; variable-driven questions evaluated on structure/intent.
- [ ] Skill / Objective uses an approved (never excluded) verb.
- [ ] Both files built without script warnings and presented to the user.
