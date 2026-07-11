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
- **TOC (14):** `sync_toc.py` adds a row per `BaseCase` and reconciles objective from `objectives_seed.json`; it never removes CaseSort rows. It currently targets CQ/RD/TB — **extend it to recognize `TH` thread JSONs** and emit `Chapter="TH"`, `Lesson Prefix="TH.n"`, CaseSort in GAISE order. (TH1 rows added manually for now.)
- **Objectives (12):** `harvest_objectives.py` → `stamp_objective_ids.py` → objective-manager overrides baked in CI (`bake_overrides`).
- **Tracker/deploy (14):** `publish-qb-library.yml` rebuilds `index.html` and bumps `beg-evaluation` (Azure deploy).

## Ordering summary (one thread)
design-check (9,11) → author JSONs to A+B → build review (10) → **JSON approval** → objectives (12) → guides + Excel (13) → push auto-populates tracker/TOC/manager (14).
