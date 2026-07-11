# Build review rubric (Rule 10) — read as student, then as instructor

Run after the JSONs build, before approval. Produce a findings list; resolve
everything before the JSON-approval gate. A subagent can run this against the
built THn folder and return the findings.

## Student lens (can a student actually do this?)
- Each question is **self-contained** — understandable without seeing the other
  thread questions; no cross-references ("as in the previous question").
- The shared scenario reads the same way every time; the question-specific
  context flows from it ("As part of this investigation…").
- Every stem number a student needs is present and matches what they'd compute
  from the displayed (rounded) data.
- The **final step is clearly the point** (the decision), not another drill.
- No answer is guessable from length, grammar, or format (see `lint_answers.py`).

## Instructor lens (is it correct and teachable?)
- **Process fit & conditions:** the procedure is appropriate and its conditions
  are met (see `CONDITIONS.md`). The variable type suits the test.
- **Every step's solution justifies the step** (Rule 4); hints/EE/GEE are brief
  and give nothing away (Rule 5).
- **Distractors map to real misconceptions**; each per-distractor EE names the
  misconception and corrects it in ≤ 1 sentence.
- **Objective** matches the task; **GAISE** tag is right; CaseSort is in arc order.
- **Thread consistency:** scenario wording identical across questions; later
  steps refer to earlier results generically ("your Part (a) result"), never
  restating the computed value; naming exact.
- **Data:** every figure verified against the cited source; access date recorded.

## Output
A list of concrete findings (file, step, issue). Empty list = ready for approval.
