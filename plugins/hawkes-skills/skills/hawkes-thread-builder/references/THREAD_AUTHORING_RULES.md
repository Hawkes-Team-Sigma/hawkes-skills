# BEG 4e Threaded Questions — Authoring Rules & Pipeline

_Seed rules for the thread-builder skill. Sources: author spec (this list) + TH1 Blueprint §7. Reference implementation: TH7 "Absolute Zero, Relative Delay" (the 2026 GAISE exemplar, 2026-10-13); Thread 1 "Warming or Weather?" is the older example._

## A. Scenario, goal & purpose
0. **GAISE coverage is the main framing (HARD requirement).** Every thread follows the process of working with data in the **2026 GAISE College Report** (Recommendation 1) and must reach **each of its five stages: Understand Research Context, Data Gathering, Data Investigation, Data Analysis, Communicating Results**, with at least one question step in each. The thread's GAISE map (`GAISE_MAP.md`) records which steps reach which stage and report bullet; `validate_thread.py` reads it and refuses a thread that misses a stage. The thread starts with the research question and ends on Communicating Results (the decision). _TH7 example: Understand Research Context 1.1 (and 4.3 Step 8), Data Gathering 1.2, 1.4, 1.5, Data Investigation 2.2, 2.3, 3.1–3.3, Data Analysis 4.2 (and 1.5, 3.2, 4.3 steps), Communicating Results 2.4 and 4.3._ (Replaces the GAISE II four-stage rule, 2026-10-13.)
1. **Shared main scenario** appears in EVERY question of the thread, followed by question-specific context that continues it ("*As part of this investigation, …*"). Match TH7's opening (rules 17, 29).
2. **State the goal up front** — the investigation's payoff ("*By the end of this investigation we will have an answer to whether …*"). The goal names the decision, not the research question: it must not give away the first step's answer (rule 24).
3. **Every question has a purpose.** Multi-step is allowed, but the final step must carry the purpose. In the thread's last question that is the decision, followed only by the whole-picture check of rule 27 (2026-10-13). This is an investigation, **not** skill-drill practice.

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
14. Before the push, run `python build_library.py` and `python sync_toc_threads.py --write` and commit `index.html` and `beg4_toc.json`; the push then redeploys the **QB tracker** (`/qb-writer` library), the **BEG4 TOC**, the **objective manager** and the **BEG4 Showcase** (SKILL.md *Trackers*).

### How C & D map to the repo today
- **Design gate (9,11):** the skill must pause for author sign-off on the statistical approach *before* generating JSON, and run a conditions/assumptions check for the specific test.
- **Review gate (10):** after JSONs build, run a dual student+instructor read-through for contradictions before approval.
- **TOC (14):** the repo's `sync_toc_threads.py` runs in the publish pipeline after `sync_toc.py`. It adds or reconciles one row per thread question (`Chapter="TH"`, `Lesson Prefix="TH.n"`, CaseSort in GAISE order), fills the objective columns from `objectives_seed.json`, and fills **GAISE from the question's own `gaise` field** (rule 20). It never removes rows.
- **Objectives (12):** `harvest_objectives.py` → `stamp_objective_ids.py` → objective-manager overrides baked in CI (`bake_overrides`).
- **Tracker/deploy (14):** `publish-qb-library.yml` rebuilds `index.html` and bumps `beg-evaluation` (Azure deploy).

## Ordering summary (one thread)
design-check (9,11) → author JSONs to A+B → GAISE map (23) → build review (10) → **JSON approval** → objectives (12) → guides + Excel (13) → general guide + trackers (SKILL.md *Trackers*) → push auto-populates tracker/TOC/manager/showcase (14).

## E. Rules added from the TH7 review (2026-10-02)

15. **One measure per calculation step.** A step that asks for the same quantities on two variables is two steps, one per variable (TH7 3.3: the interquartile range and both thresholds for arrival delay, then the same for delay minutes). Never one step with six boxes.
16. **Every calculation step has a full worked solution in the book's method:** read the givens, write the formula, substitute, compute each intermediate value, then state what the result means in context, and close by naming the quantity. A solution that jumps from the formula to the answers is not detailed (rule 4).
17. **The shared opening is identical in every question of the thread** (rule 1), including the variables list (`Variables<br />&nbsp;<ul>…</ul>`, plain names, no bold), and its definitions are exact. TH7: "never negative, as every early arrival is recorded as 0", not "only positive values", because 0 is not positive.
18. **The decision is a concrete action** the decision-maker takes, with its reason in the option ("Publish 60.70%, because…"), carried by the decision step of the last question, which comes just before the closing check of rule 27 (rule 3). The guide's matching decision step makes the same decision in the same words, and the guide's closing task (the written report) reaches the same conclusion; in both the questions and the guide, the whole-picture check comes right after the decision step.
19. **A later step that needs results from two or more earlier steps restates those results in its stem**, because "show previous step answer" displays only the step immediately before. A step that needs only the previous step's result uses "Using your answer to the previous part" and turns "show previous step answer" on. Turn it off on steps that do not depend on an earlier answer. (Exception to the generic-reference line in `REVIEW_RUBRIC.md`.)
20. **A thread question's GAISE stage is its place in the thread**, recorded in the JSON `gaise` field as one of the five 2026 stage names (`Understand Research Context`, `Data Gathering`, `Data Investigation`, `Data Analysis`, `Communicating Results`), the same stage as `main` in the thread's GAISE map. It can differ from the stage of the question's objective, which is only the default for that topic; the TOC takes the question's own stage. The guides' lesson headings and lesson map use the same name. (Replaces the GAISE II labels `Formulate statistical questions`, `Collect data`, `Analyze data`, `Interpret results`, 2026-10-13; TH1–TH6 keep them until each is remapped.)
21. **Figures:** accessible inline SVG built from the data (never from an old figure's description), every `<text>` carrying both `font-size` and `style="font-size:…px"`, centered in a `<div style="text-align:center">`, and render-checked before saving. Markup and the still-provisional `display:block` centering note live in `hawkes-beg-authoring-rules` (figure standard) — follow that skill, do not restate it here.
22. **Guides follow `GUIDE_RULES.md`** (layout, what each guide carries, and agreement between the guides, the questions, the workbook and any linked interactive).

## F. Rules added from the TH7 GAISE remap (2026-10-13)

TH7 is the exemplar thread; these rules come from aligning it with the 2026 GAISE
College Report. Where they differ from an older rule, the older rule names them.

23. **Every thread has a GAISE map**, `THn/_build/thn_gaise_map.json`, written to `GAISE_MAP.md`: each question's main stage, and every step's stage, report bullet and a plain reason. The map page builds itself; keep the map in step with the questions in the same commit.
24. **The thread opens with the research question.** The first lesson's first step asks which question the data can answer directly, from what the records contain (TH7 1.1 Step 1: the 2025 records of the 14 reporting airlines can answer how punctual those airlines' completed arrivals were in 2025, not 2026 and not all U.S. airlines).
25. **Wrangling and provenance use the book's 1.4 and 1.5 lessons in their own words.** Wrangling (transforming, cleaning, and what a cleaning choice does to a result) comes from 1.4 "Data Science: The Art of Data Storytelling"; in the GAISE map, cleaning and preparing are Data Gathering bullet 1, while transforming a variable is Data Investigation bullet 1 ("Define and transform"), even when both come from 1.4 (TH7 1.4 Step 1). The source, its stake in the result, and what a claim may cover come from 1.5 "How to Interpret Data in Our World" (TH7 1.4 and 1.5).
26. **A census thread has no inference.** When the data hold every member of the group (TH7), there is no confidence interval, test or chapter 12 regression (the lead's ruling, 2026-10-13); the thread stays descriptive. It reaches Data Analysis through hypotheses and predictions checked against the data, in the book's own chapter language (TH7 4.3 Step 2: the analyst suspects exactly-on-time arrivals depend on the airline, and students choose the comparison that checks independence; 4.2 Step 2: an analyst predicts an outcome, find the probability the prediction is correct). Threads with sample data keep the default: data that support inference (2026-10-02).
27. **The thread closes by checking its own answer.** After the decision, a final step asks whether the result presents the whole picture and what question it raises next, in the book's 1.5 "Consider the Conclusions" language (TH7 4.3 Step 8: "60.70% of 2025 completed arrivals beat their published time" does not, because the airlines set the published times; a next question is whether those times are longer than needed).
28. **Every added step belongs to the thread.** A step or lesson added to reach a GAISE bullet uses the book's wording and scope, ties to the thread's hook, goal and decision, and is never there only to fill a gap. Show the author the proposed wording (stem, options, feedback) and wait for approval before building it, in the questions and the guides alike.
29. **The shared opening states the data's scope exactly**, in every question (TH7: "scheduled … domestic flights", because the Bureau's on-time data cover domestic flights only). A claim in any step may not reach past that scope.
30. **The correct answer is never the longest option by a margin** (rule 6). Run `lint_answers.py` on every new or changed step; shorten the correct answer before lengthening distractors, and keep its meaning.
31. **Inserting a step renumbers every reference to it.** Check the solutions, the guides (answers, Watch for, discussion prompts), the lesson map and the GAISE map for "Step n" references after the insertion point (TH7 4.3: two instructor answers still said Step 4 and Step 5 after the new Step 2).
32. **Do not define in the stem a term the lesson already teaches.** The lesson teaches it; the step asks students to use it. The definition, in the book's words, goes in the solution (and the wrong-answer feedback may restate the part that was missed). TH4 and TH7 1.4: the data wrangling definition sits in the Step 1 and Step 2 solutions, not in the opening (2026-10-13).
33. **The guides list multiple-choice options in the QB question's order, and the correct answer's position varies across the thread.** A guide where the answer is always option a) gives every answer away (TH4 review, 2026-10-13).
