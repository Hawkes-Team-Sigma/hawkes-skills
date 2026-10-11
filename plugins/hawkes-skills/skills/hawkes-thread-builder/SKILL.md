---
name: hawkes-thread-builder
description: >
  Build a complete Hawkes "threaded dataset" — one real dataset carried across several lessons
  through the full GAISE cycle (Formulate → Collect → Analyze → Interpret) to reach a decision,
  not skill-drill practice. Use this WHENEVER building, updating, planning, or reviewing a
  BEG/stats thread (TH1…TH12), a "threaded project/investigation", a multi-lesson dataset spine,
  the Student/Instructor Thread Guides, the per-thread dataset Excel, or appending TH rows to the
  BEG4 TOC. Triggers: "build a thread", "threaded dataset", "TH2"…"TH12", "Warming or Weather",
  "thread guide", "GAISE arc", "carry one dataset across lessons", "thread blueprint", "dataset
  workbook for a thread", "update TH2 to the new process". This is the THREAD layer that
  ORCHESTRATES the per-question skills — it composes hawkes-qb-authoring (Format B JSON),
  hawkes-qb-objectives, hawkes-qb-method-blocks, and hawkes-qb-tech-answers rather than replacing
  them.
---

# Hawkes Thread Builder

Build one **threaded dataset**: a single real dataset carried across several
lessons so a student walks a whole statistical investigation and reaches a
**decision**. A thread is a project, not single-skill practice — the reasoning
is the point, and the data is fixed and shared across every question.

Reference implementation: **Thread 1 "Warming or Weather?"** (Climate, NOAA
GHCN-Daily), fully built under `BEG4/json writer/Threads/TH1/`. Study it before
building a new thread; it is the worked example for every convention here.

## Rule 0 — GAISE coverage is the framing (HARD requirement)

Every thread walks the full GAISE investigative cycle and MUST contain **at
least one question in each stage: Formulate, Collect, Analyze, Interpret**
(Analyze may hold several). A spec that misses a stage is invalid — flag it and
fix the section list before doing anything else. Tag every question with its
stage. Validate with `scripts/validate_thread.py`.
_TH1: Formulate ×1 (§1.1), Collect ×1 (§1.2), Analyze ×4 (§2.3, 8.2, 9.2, 9.3), Interpret ×1 (§11.3)._

## Planned: an ethics checkpoint in every thread (NOT built yet; noted 2026-10-11)

Status: agreed as an idea to add later. It is not a rule yet. Do not add these
questions to a thread until Hala says to start.

- **Why.** The 2026 GAISE College Report, recommendation 7: emphasize
  responsible and ethical conduct in the collection and use of data. Threads
  already carry recommendations 1 and 4; this adds 7.
- **Where.** Section 1.4, "Data Science: The Art of Data Storytelling", which now
  holds the authors' Research Ethics subsection: Institutional Review Board
  (IRB), informed consent, confidentiality vs. anonymity (removing names does not
  make data anonymous; ZIP code, birth date and sex identify about 87% of
  Americans), consent in big data (the 2014 Facebook news-feed study), research
  misconduct (fabrication, falsification, p-hacking) and reproducibility. Use the
  book's terms and definitions from that subsection, word for word.
- **Shape.** One `1.4.TH<n>` question per thread, placed after the thread's
  Collect question, in the thread's own scenario with its own data (no new data).
  Stage tag: Collect (it is about how the data are gathered and protected).
  Rule 0 is unchanged; this question adds to the arc, it does not replace a stage.
- **Worked example (TH3, Flagged by AI).** "The committee pulls archived essays
  from past courses to test the detector. Before running it, the committee
  replaces each student's name with a code number, and the chair keeps a list
  matching codes to names in a password-protected file that only the chair can
  open. How is the essay data protected?" Correct: Confidential: the data is
  protected, but a link to each student still exists. Distractors: Anonymous
  (the code numbers mean no essay can be traced back to a student); Not protected
  (since the names are removed, no protection is needed). Wrong-answer feedback
  states the mistake only, e.g. "The chair's list links each code to a student,
  so the data is not anonymous."
- **Second option, for threads with a hypothesis test** (TH3 at 10.4, TH5 at
  10.7): one question near the test on p-hacking, i.e. what it would mean if the
  analyst kept testing subgroups until one came out significant and reported only
  that one. Stage tag: Interpret.
- **Before building.** Read the authors' final 1.4 text (wording may still
  change); match the 1.4 ethics objective with `hawkes-qb-objectives` (the TOC
  already lists "Identify the correct ethical review board required for
  conducting legal experiments"); then follow the normal pipeline and its gates.

## The pipeline (staged and GATED — do not skip the gates)

```
design-check ──▶ author JSONs ──▶ build review ──▶ [JSON APPROVAL]
   (gate 9,11)     (rules A+B)      (gate 10)            │
                                                         ▼
              objectives ─▶ guides + Excel ─▶ update main guide ─▶ push
                 (12)           (13)          (placeholder→built)   (14: auto-populates
                                                                     tracker/TOC/manager)
```

1. **Design check — ASK FIRST (gate, rules 9 & 11).** Before designing any
   question, confirm with the author: *does the question and its process make
   sense — is this really the appropriate procedure to answer it?* Check the
   topic's conditions and limitations (is the variable right for the test, are
   the assumptions met). Do not generate JSON until the approach is signed off.
2. **Author the section JSONs** to the content rules (see *Authoring rules*).
   Each is a Format B question — build it via `hawkes-qb-authoring`. **Every
   thread question is ALSO a full QB question:** it must satisfy the
   `hawkes-qb-authoring` + `hawkes-beg-authoring-rules` conventions and pass
   **both** validators: `hawkes-qb-authoring/scripts/validate_format_b.py`
   (structural pre-flight) *and* `hawkes-beg-authoring-rules/scripts/validate_format_b.py`
   (house rules — the one that gates delivery). The thread rules are ADDITIONAL
   to — never a replacement for — the QB authoring rules.
3. **Build review (gate, rule 10).** Read the finished scaffolding as BOTH a
   student and an instructor; hunt for inconsistencies and contradictions.
   Resolve them before approval.
   Once the guides exist, run the **instructor read** and **student read** in
   `references/GUIDE_RULES.md` §7 (separate readers, findings resolved, re-run clean).
4. **JSON approval.** Author signs off on the questions.
5. **Objectives (rule 12).** Match each question's objective; mint a new one
   only if none fits — via `hawkes-qb-objectives` (never hand-pick a code).
6. **Guides + Excel (rule 13).** Build the Student Guide and Instructor Guide to
   **`references/GUIDE_RULES.md`**, and
   the dataset Excel — values verified and cited from the source. **Also save all
   three into the SharePoint synced folder** (see *SharePoint doc publishing*) so
   they auto-upload and the tracker links resolve.
7. **Update the main Instructor Guide.** Move the thread from placeholder to
   built: set `built: true` (and its GAISE map) for this thread in
   `_build/datasets2.json`, then rerun `build_general_guide.js` so
   `BEG_4e_Threaded_Datasets_Instructor_Guide.docx` shows the new thread as
   built (out of the "recommendations" placeholders). See *Main guide update*.
8. **Push (rule 14).** Commit + push; the pipeline auto-populates the QB
   tracker, the BEG4 TOC, and the objective manager. See *TOC & push*.

## Authoring rules (the content contract)

Full text: **`references/THREAD_AUTHORING_RULES.md`** (rules 0–22). In brief:

- **Scenario & purpose.** A shared main scenario opens EVERY question, then
  question-specific context that continues it ("*As part of this
  investigation…*"). State the goal up front (the payoff). Every question has a
  purpose; multi-step is fine but the FINAL step carries the decision.
- **Answer craft.** Solutions detailed for every step. Hints, EE, GEE, and step
  prompts are brief, non-redundant, and give nothing away. Correct answer and
  distractors are ~ equal length; the CA is not obvious and does not
  over-explain (keep the detail for the solution); distractors are plausible and
  target common misconceptions.
- **Integrity.** Inference must be load-bearing — the data must not answer the
  question by inspection. Answers are derived from the DISPLAYED (rounded) data
  so by-hand work matches.
- **Verified, cited real data (required).** Every number is verified against its
  primary source before use and cited with an access date — in the scenario
  text, in the JSON (`realData: "Yes"`, `dataSource`), and in the Excel. No
  invented or unverified values; if a figure can't be traced to the source, it
  doesn't ship.

- **TH7 additions (rules 15–22, 2026-10-02).** One measure per calculation step,
  each with a line-by-line worked solution; an identical shared opening with exact
  definitions; the decision is a concrete action; a step that needs two earlier
  results restates them; GAISE is the question's place in the thread; figures are
  accessible, centered SVGs; guides follow `GUIDE_RULES.md`.

For per-question mechanics (Format B schema, tutor headers, EE/GEE wording,
data-table HTML, separators) defer to **`hawkes-qb-authoring`** and its
references — do not restate them here.

## Structure, naming & files

Full conventions: **`references/THREADS_WORKFLOW.md`**. Essentials:

- One folder per thread: `BEG4/json writer/Threads/THn/`. `Threads/` also holds
  the general `BEG_4e_Threaded_Datasets_Instructor_Guide.docx` and `_build/`.
- Each `THn/` holds: the section JSONs, `BEG_4e_THn_Student_Thread_Guide.docx`,
  `BEG_4e_THn_Instructor_Guide.docx`, `BEG_4e_THn_Dataset.xlsx`, and a `_build/`.
- Case name **and** TOC `BaseCase`: `BEG 4e <section>.THn` (e.g. `BEG 4e 1.1.TH1`).
  Section JSON file: `BEG_4e_<section>_THn.json`. QB folder: `BEG 4e Thread n`.

## Dataset Excel (rule 13)

`BEG_4e_THn_Dataset.xlsx`: a **Summary** tab (thread name, source, lesson→dataset
map, key stats as live formulas) plus **one tab per distinct dataset**. Blue
cells = source values, black = formulas; use `AVERAGE`, `STDEV` for a sample and
`STDEVP` for a population (legacy names, LibreOffice-safe,
per the `xlsx` skill); cite the source on each tab; every displayed value must be
traceable to the source with an access date. Build with
`scripts/build_dataset_xlsx.py`.

## SharePoint doc publishing (auto-links in the tracker)

The tracker (`build_library.py`) links each thread's Student Guide, Teacher Guide,
and dataset Excel to SharePoint, **derived from the filename** — no per-file link
sharing, no GUIDs:

```
<SHAREPOINT_DOCS_BASE>/THn/<filename>?web=1
SHAREPOINT_DOCS_BASE = https://hawkeslearning.sharepoint.com/sites/statistics/Shared%20Documents/Projects/BEG4/Threads%20ACs%20and%20Docs
```

So when a thread's guides + Excel are built, **also write the three files into the
SharePoint synced folder** (a OneDrive-synced SharePoint library on the desktop):

```
…\Team Sigma - Documents\Projects\BEG4\Threads ACs and Docs\THn\
   BEG_4e_THn_Student_Thread_Guide.docx
   BEG_4e_THn_Instructor_Guide.docx
   BEG_4e_THn_Dataset.xlsx
```

Keep the exact filenames — the tracker URL is derived from them, and the file
auto-uploads to SharePoint on sync. Nothing to record. (If the library ever moves,
update `SHAREPOINT_DOCS_BASE` at the top of `build_library.py`.)

## Objectives, TOC & push (rules 12–14)

- **Objectives** flow through the objective manager: `harvest_objectives.py` →
  `stamp_objective_ids.py` → overrides baked in CI. Resolve via
  `hawkes-qb-objectives`; write `objectiveId` + `objective` into each JSON.
- **TOC rows** (`beg4_toc.json`, sheet "BEG4 New TOC", 33 cols), one per case:
  `Chapter="TH"`, `Lesson Prefix="TH.n"`, `LessonName`=thread name, `Lesson="TH.n
  <name>"`, `LessonID=""` (blank for now), `CaseSort`=1..k in GAISE order,
  `BaseCase="BEG 4e <section>.THn"`; also fill `ObjectiveID/ObjectiveName/GAISE/
  Scenario Field/Real data=Yes/Data Source` from the JSON.
- **Thread rows sync automatically.** The repo's `sync_toc_threads.py` runs in the
  publish pipeline after `sync_toc.py`: it adds or reconciles each thread row,
  orders CaseSort by GAISE stage, and takes GAISE from the question's own `gaise`
  field (THREAD_AUTHORING_RULES rule 20). It never removes rows.

## Main guide update (placeholder → built)

The general `BEG_4e_Threaded_Datasets_Instructor_Guide.docx` lists all 12
threads; unbuilt ones render as "recommendations" placeholders. When a thread is
finished, edit its entry in `_build/datasets2.json` — set `"built": true`, add
its `gaise` array (section → stage), and confirm `secs`, `field`, `src`, `why`,
`count`, `chrange` — then rerun `scripts/build_general_guide.js`. The thread then
shows as built with its GAISE mapping instead of a placeholder. Never hand-edit
the .docx; it is regenerated.

## Composition — lean on the sibling skills, don't duplicate

- `hawkes-qb-authoring` — the Format B JSON for each question (schema, save flow).
- `hawkes-beg-authoring-rules` — BEG house conventions (tutor header, expression
  builder, data-table design, SVG bell curves).
- `hawkes-qb-objectives` — match/mint the objective + ObjectiveID.
- `hawkes-qb-method-blocks` — table/technology method blocks in a solution.
- `hawkes-qb-tech-answers` — the answer value across all 9 technologies + FR
  tolerance / decimal accuracy.

## Bundled references

- `references/GUIDE_RULES.md` — Instructor and Student Thread Guide rules: layout,
  what each guide carries, "Watch for" only for a real misconception, no status in
  the instructor guide, and agreement between guides, questions, workbook and
  interactive (TH7 review, 2026-10-02).
- `references/THREAD_AUTHORING_RULES.md` — rules 0–22: GAISE coverage,
  scenario/purpose, answer craft, integrity gates, and the build pipeline.
- `references/THREADS_WORKFLOW.md` — folder layout, naming, Excel & TOC specs,
  per-thread build pipeline, objective/push handoff.
- `references/GAISE_ARC.md` — how to lay one dataset across sections so each
  GAISE stage gets a purposeful question (with the TH1 arc as the model).
- `references/THREAD_SPEC_TEMPLATE.md` — the per-thread input the author fills
  (identity, driving question, backbone, dataset spine + source + access date,
  section→GAISE map, intake choices). Start every new thread by filling this.
- `references/DESIGN_BRIEF.md` — the gate-9 brief (one per question) the author
  signs off before any JSON is authored.
- `references/CONDITIONS.md` — Rule 11 as a lookup: each technique's conditions
  and how to confirm the data meets them, plus how to pick the test.
- `references/REVIEW_RUBRIC.md` — Rule 10 dual student+instructor review checklist
  (run before the JSON-approval gate).
- `references/PUBLISH_CHECKLIST.md` — the one-clean-push checklist (Rule 14).
- `references/known_good_thread/TH1.thread.json` — the golden TH1 spec; the
  regression/worked example a new spec is modeled on.
- `references/TH1_Blueprint.docx` — the Thread 1 blueprint (narrative example).

## Scripts

All present and tested against golden TH1 (see `references/known_good_thread/`):
- `scripts/validate_thread.py` — Rule 0 GAISE coverage + naming + verified/cited
  data + per-step solutions. Run at the design gate and before approval.
  (Calibrated so golden TH1 passes.)
- `scripts/lint_answers.py` — answer-craft linter (rules 5–8): correct-answer
  length-tell / over-explain, give-away phrasing in hints/EE/step prompts,
  over-length hints. Advisory (exit 0) unless `--strict`.
- `scripts/precompute_thread.py` — item 1: computes every answer at displayed +
  full precision (one-sample t, paired t, Welch two-sample) and flags distractor
  collisions, so the numbers are LOCKED before authoring. Reproduces TH1
  (d̄=1.05, s_d=0.45, paired t=8.08, df=11). Needs numpy + scipy.
- `scripts/build_dataset_xlsx.py` — spec-driven dataset workbook (Summary +
  per-dataset tabs, blue source cells, live AVERAGE/STDEV). Reproduces the TH1
  workbook (green recalc). Recalc with the `xlsx` skill's `recalc.py` after.
- `scripts/sync_toc_threads.py` — copy of the repo tool the publish pipeline runs:
  adds or reconciles one `Chapter="TH"` row per thread question, CaseSort in GAISE
  order, objective columns from the seed, GAISE from the question's `gaise` field.
  Dry run by default; `--write` saves (a `.bak` first). Never removes rows.
- `scripts/engine/` — the working build engine from `TH1/_build`: `exprlib.py`,
  `widgets.py`, `rules.py`, `ttable.py` (generic helpers), `build_guides.js`
  (parametrized: reads `thread`/`threadName`/`folder` from `content.json`),
  `build_general_guide.js`, `datasets2.json`, `names.json`.

Golden specs: `references/known_good_thread/TH1.thread.json` (thread arc) and
`TH1.dataset.json` (workbook spec) — model a new thread on these and re-run the
scripts as a regression.
