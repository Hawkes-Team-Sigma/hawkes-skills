# Build review rubric (Rule 10) — read as student, then as instructor

Run after the JSONs build, before approval. Produce a findings list; resolve
everything before the JSON-approval gate. A subagent can run this against the
built THn folder and return the findings.

Once the guides are built, run the full **instructor read** and **student read**
in `GUIDE_RULES.md` §7 over the guides and the questions together, each by a
separate reader that did not build the thread.

## Student lens (can a student actually do this?)
- Each question is **self-contained** — understandable without seeing the other
  thread questions; no cross-references ("as in the previous question").
- The shared scenario reads the same way every time; the question-specific
  context flows from it ("As part of this investigation…").
- Every stem number a student needs is present and matches what they'd compute
  from the displayed (rounded) data.
- The **final step is clearly the point**: the decision, or, in the thread's last
  question, the whole-picture check right after it (rule 27). Not another drill.
- No answer is guessable from length, grammar, or format (see `lint_answers.py`).

## Instructor lens (is it correct and teachable?)
- **Process fit & conditions:** the procedure is appropriate and its conditions
  are met (see `CONDITIONS.md`). The variable type suits the test.
- **Every step's solution justifies the step** (Rule 4); hints/EE/GEE are brief
  and give nothing away (Rule 5).
- **Distractors map to real misconceptions**; each per-distractor EE names the
  misconception and corrects it in ≤ 1 sentence.
- **Objective** matches the task; **GAISE** tag is the question's main stage in the
  thread's GAISE map; each map "why" matches what the cited steps really ask (a bullet
  is claimed only when the step asks students to do that work); CaseSort is in arc order.
- **Thread consistency:** scenario wording identical across questions; later
  steps refer to earlier results generically ("Using your answer to the previous part", rule 19), never
  restating the computed value; naming exact. A step that needs two or more
  earlier results names those parts ("Based on your answers to Parts 3 and 5") and
  the Solution states the values (rule 19, Hala 2026-12-02; the old exception that
  restated them in the stem is withdrawn).
- **Data:** every figure verified against the cited source; access date recorded.

## Output
A list of concrete findings (file, step, issue). Empty list = ready for approval.

## Guide and question agreement (GUIDE_RULES.md §5)
- Every number, step, decision and term in the Instructor and Student guides
  matches the QB questions, the dataset workbook and any linked interactive.
- Resource titles match the resource; lesson numbers match everywhere after any
  restructuring.
- Guide steps are open prompts (rule 33): no lettered option list unless the author
  approved multiple choice for that step, and no prompt that hands the student the
  choices in its sentence (multiple choice in essay form: "A, B, or C", or naming
  the wrong answers to rule out). Answer boxes do not mention options the student never saw.
- "Watch for" boxes appear only for a real misconception; the Instructor Guide
  carries no status or production notes; the Student Guide has no map and no
  answers.
