# BEG 4e Threaded Questions — Authoring Rules & Pipeline

_Seed rules for the thread-builder skill. Sources: author spec (this list) + TH1 Blueprint §7. Reference implementation: Thread 1 "Warming or Weather?"._

## A. Scenario, goal & purpose
0. **GAISE coverage is the main framing (HARD requirement).** Every thread walks the full GAISE investigative cycle and must contain **at least one question in EACH stage: Formulate, Collect, Analyze, Interpret.** The skill validates this at design time and refuses/flags any thread spec that misses a stage. (Analyze may hold several; the others need ≥1.) _TH1 example: Formulate ×1 (§1.1), Collect ×1 (§1.2), Analyze ×4 (§2.3, 8.2, 9.2, 9.3), Interpret ×1 (§11.3)._
1. **Shared main scenario** appears in EVERY question of the thread, followed by question-specific context that continues it ("*As part of this investigation, …*"). Match the existing TH1 phrasing.
2. **State the goal up front** — the investigation's payoff ("*By the end of this investigation we will have an answer to whether …*").
3. **Every question has a purpose.** Multi-step is allowed, but the FINAL step must carry the purpose / the decision. This is an investigation, **not** skill-drill practice.

## B. Solution, hints & answer craft
4. **Solutions are detailed for ALL steps.**
5. **Hints, Explain-Error (EE), General Explain-Error (GEE), and step prompts are brief** — non-redundant, give away no answers, no over-explaining.
6. **Correct answer (CA) and distractors are ~ the same length.**
7. **CA is not obvious and does not over-explain** — preserve the detail for the solution.
8. **Distractors are plausible** and target common misconceptions.

## C. Statistical-integrity gates (human-in-the-loop)
9. **BEFORE designing — ASK:** does the question and its process make sense? Is this really the appropriate procedure to answer this question? *(approval gate — do not proceed without a yes.)*
11. **Always check the topic's conditions & limitations** — is the variable appropriate for the test type, are the assumptions/conditions met, etc.
10. **AFTER building — review the scaffolding as BOTH a student and an instructor**; hunt for inconsistencies or contradictions.

## D. Build & approval pipeline (staged, gated)
12. After the **JSONs are approved** → match the objective; if none exists, create a new one. *(objective manager; skill: `hawkes-qb-objectives`.)*
13. After approval → build the **Student Guide, Instructor Guide, and the Excel data sheet** (values verified from the source).
14. On **push** → files auto-populate the **QB tracker** (`/qb-writer` library), the **BEG4 TOC**, and the **objective manager**.

### How C & D map to the repo today
- **Design gate (9,11):** the skill must pause for author sign-off on the statistical approach *before* generating JSON, and run a conditions/assumptions check for the specific test.
- **Review gate (10):** after JSONs build, run a dual student+instructor read-through for contradictions before approval.
- **TOC (14):** the repo's `sync_toc_threads.py` runs in the publish pipeline after `sync_toc.py`. It adds or reconciles one row per thread question (`Chapter="TH"`, `Lesson Prefix="TH.n"`, CaseSort in GAISE order), fills the objective columns from `objectives_seed.json`, and fills **GAISE from the question's own `gaise` field** (rule 20). It never removes rows.
- **Objectives (12):** `harvest_objectives.py` → `stamp_objective_ids.py` → objective-manager overrides baked in CI (`bake_overrides`).
- **Tracker/deploy (14):** `publish-qb-library.yml` rebuilds `index.html` and bumps `beg-evaluation` (Azure deploy).

## Ordering summary (one thread)
design-check (9,11) → author JSONs to A+B → build review (10) → **JSON approval** → objectives (12) → guides + Excel (13) → push auto-populates tracker/TOC/manager (14).

## E. Rules added from the TH7 review (2026-10-02)

15. **One measure per calculation step.** A step that asks for the same quantities on two variables is two steps, one per variable (TH7 3.3: the interquartile range and both thresholds for arrival delay, then the same for delay minutes). Never one step with six boxes.
16. **Every calculation step has a full worked solution in the book's method:** read the givens, write the formula, substitute, compute each intermediate value, then state what the result means in context, and close by naming the quantity. A solution that jumps from the formula to the answers is not detailed (rule 4).
17. **The shared opening is identical in every question of the thread** (rule 1), including the variables list (`Variables<br />&nbsp;<ul>…</ul>`, plain names, no bold), and its definitions are exact. TH7: "never negative, as every early arrival is recorded as 0", not "only positive values", because 0 is not positive.
18. **The decision is a concrete action** the decision-maker takes, with its reason in the option ("Publish 60.70%, because…"), carried by the final step of the last question (rule 3). The guide's closing step makes the same decision in the same words.
19. **A later step that needs results from two or more earlier steps restates those results in its stem**, because "show previous step answer" displays only the step immediately before. A step that needs only the previous step's result uses "Using your answer to the previous part" and turns "show previous step answer" on. Turn it off on steps that do not depend on an earlier answer. (Exception to the generic-reference line in `REVIEW_RUBRIC.md`.)
20. **A thread question's GAISE stage is its place in the thread**, recorded in the JSON `gaise` field (`Formulate statistical questions`, `Collect data`, `Analyze data`, `Interpret results`). It can differ from the stage of the question's objective, which is only the default for that topic; the TOC takes the question's own stage.
21. **Figures:** accessible inline SVG built from the data (never from an old figure's description), every `<text>` carrying both `font-size` and `style="font-size:…px"`, centered in a `<div style="text-align:center">`, and render-checked before saving. Markup and the still-provisional `display:block` centering note live in `hawkes-beg-authoring-rules` (figure standard) — follow that skill, do not restate it here.
22. **Guides follow `GUIDE_RULES.md`** (layout, what each guide carries, and agreement between the guides, the questions, the workbook and any linked interactive).
