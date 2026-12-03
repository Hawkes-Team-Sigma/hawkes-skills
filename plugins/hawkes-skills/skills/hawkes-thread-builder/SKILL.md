---
name: hawkes-thread-builder
description: "Build a complete Hawkes threaded dataset: one real dataset carried across several lessons through the five stages of the 2026 GAISE College Report's process of working with data (Understand Research Context, Data Gathering, Data Investigation, Data Analysis, Communicating Results) to reach a decision, not skill-drill practice. Use WHENEVER building, updating, planning or reviewing a BEG/stats thread (TH1 to TH12), a threaded project or investigation, the Student and Instructor Thread Guides, the per-thread dataset Excel, TH rows in the BEG4 TOC, the thread GAISE map, the general Threads Instructor Guide, or the thread trackers. Triggers: build a thread, threaded dataset, TH2, Flight thread, thread guide, GAISE arc, GAISE map, remap a thread, carry one dataset across lessons, thread blueprint, update a thread to the new process. It orchestrates hawkes-qb-authoring, hawkes-qb-objectives, hawkes-qb-method-blocks and hawkes-qb-tech-answers."
---

# Hawkes Thread Builder

Build one **threaded dataset**: a single real dataset carried across several
lessons so a student walks a whole statistical investigation and reaches a
**decision**. A thread is a project, not single-skill practice — the reasoning
is the point, and the data is fixed and shared across every question.

Exemplar: **Thread 7 "Absolute Zero, Relative Delay"** (Transportation, BTS
on-time data), under `BEG4/json writer/Threads/TH7/`. It was rebuilt on 2026-10-13
to follow the 2026 GAISE College Report and is the model for every new or updated
thread: its questions, guides, workbook and GAISE map. Study it first.
Thread 1 "Warming or Weather?" is the older worked example for the build engine and
the golden spec (`references/known_good_thread/`); it still carries GAISE II labels.

## Rule 0 — the 2026 GAISE process is the framing (HARD requirement)

Every thread follows the process of working with data in the **2026 GAISE College
Report** (Recommendation 1) and MUST reach **each of its five stages: Understand
Research Context, Data Gathering, Data Investigation, Data Analysis, Communicating
Results**, with at least one question step in each. It opens with the research
question and ends on Communicating Results (the decision, then the whole-picture
check). Record it in the thread's GAISE map (`references/GAISE_MAP.md`); tag every
question's `gaise` field with its main stage name; validate with
`scripts/validate_thread.py`, which reads the map. A spec that misses a stage is
invalid; fix the lesson list before doing anything else.
_TH7: every stage reached; see the coverage table in `GAISE_MAP.md`._

This replaces the GAISE II four-stage rule (Formulate, Collect, Analyze,
Interpret). TH1–TH6 keep their old labels until each is remapped the TH7 way, one
thread at a time, when the author says to start. Always name the report ("the 2026
GAISE College Report"); the Explore the Concept widgets use the same report's
teaching recommendations, which are a different thing.

A **census thread** (the data hold every member of the group, as in TH7) has no
inference: no confidence interval, no test, no chapter 12 regression (the lead's
ruling, 2026-10-13). It reaches Data Analysis through hypotheses and predictions in
the book's own chapter language (THREAD_AUTHORING_RULES rule 26).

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
- **Shape.** One `1.4.TH<n>` question per thread (CaseSort places it), in the
  thread's own scenario with its own data (no new data). A thread that already has a 1.4 question (TH7: data wrangling)
  gets the ethics item as a step in that question, since one file holds one lesson.
  Stage tag: Data Gathering (it is about how the data are gathered and protected).
  Rule 0 is unchanged; this question adds to the arc, it does not replace a stage.
- **Worked example (TH3, Flagged by AI).** "The committee pulls archived essays
  from past courses to test the detector. Before running it, the committee
  replaces each student's name with a code number, and the chair keeps a list
  matching codes to names in a password-protected file that only the chair can
  open. How is the essay data protected?" Correct: Confidential: the data is
  protected, but a link to each student still exists. Distractors: Anonymous
  (the code numbers mean no essay can be traced back to a student); Not protected
  (since the names are removed, no protection is needed). Wrong-answer feedback
  is one sentence naming the mistake (REVIEW_RUBRIC), e.g. "The chair's list links each code to a student,
  so the data is not anonymous."
- **Second option, for threads with a hypothesis test** (TH3 at 10.4, TH5 at
  10.7): one question near the test on p-hacking, i.e. what it would mean if the
  analyst kept testing subgroups until one came out significant and reported only
  that one. Stage tag: Communicating Results (it is about what gets reported).
- **Before building.** Read the authors' final 1.4 text (wording may still
  change); match the 1.4 ethics objective with `hawkes-qb-objectives` (the TOC
  already lists "Identify the correct ethical review board required for
  conducting legal experiments"); then follow the normal pipeline and its gates.

## The pipeline (staged and GATED — do not skip the gates)

```
design-check ──▶ author JSONs ──▶ GAISE map ──▶ build review ──▶ [JSON APPROVAL]
   (gate 9,11)     (rules A+B)     (rule 23)      (gate 10)            │
                                                                       ▼
   objectives ─▶ guides + Excel ─▶ general guide + trackers ─▶ push
      (12)           (13)          (update_general_guide.py,    (14: tracker, TOC,
                                    datasets2.json, links)       manager, showcase,
                                                                 GAISE map page)
```

1. **Design check — ASK FIRST (gate, rules 9 & 11).** Before designing any
   question, confirm with the author: *does the question and its process make
   sense — is this really the appropriate procedure to answer it?* Check the
   topic's conditions and limitations (is the variable right for the test, are
   the assumptions met). Say whether the data are a sample or a census. Do not
   generate JSON until the approach is signed off. A step added to reach a GAISE
   bullet is shown to the author as proposed wording first (rule 28).
2. **Author the section JSONs** to the content rules (see *Authoring rules*).
   Each is a Format B question — build it via `hawkes-qb-authoring`. **Every
   thread question is ALSO a full QB question:** it must satisfy the
   `hawkes-qb-authoring` + `hawkes-beg-authoring-rules` conventions and pass
   the validator, `hawkes-beg-authoring-rules/scripts/validate_format_b.py`
   (structural checks and house rules; `hawkes-qb-authoring/scripts/validate_format_b.py`
   is only a shim that runs it), plus `scripts/lint_answers.py`.
   The thread rules are ADDITIONAL to — never a replacement for — the QB
   authoring rules.
3. **GAISE map (rule 23).** Write `THn/_build/thn_gaise_map.json`, following the
   format in `references/GAISE_MAP.md`; set each question's `gaise` to its main stage name,
   run `scripts/validate_thread.py` (every stage reached) and
   `python build_thread_gaise_maps.py` (QB-source root) to check the page.
4. **Build review (gate, rule 10).** Read the finished scaffolding as BOTH a
   student and an instructor; hunt for inconsistencies and contradictions.
   Resolve them before approval.
   Once the guides exist, run the **instructor read** and **student read** in
   `references/GUIDE_RULES.md` §7 (separate readers, findings resolved, re-run clean).
   For a full independent review of a built thread (eleven reviewers + one merger, questions, guides and story),
   use hawkes-qb-multireview-walk in thread mode (Hala 2026-12-03, piloted on TH10).
   That review is the only review: one fix batch follows, and the Learn walk after the upload only checks the
   fixes, grading and display (hawkes-qb-rebuild "The live student walk"). No walk 1, 2, 3 before it, no new
   items after it (TH9 went through five rounds, Hala 2026-12-03).
5. **JSON approval.** Author signs off on the questions.
6. **Objectives (rule 12).** Match each question's objective; mint a new one
   only if none fits — via `hawkes-qb-objectives` (never hand-pick a code).
7. **Guides + Excel (rule 13).** Build the Student Guide and Instructor Guide to
   **`references/GUIDE_RULES.md`** (stage names in the headings and lesson map, §8),
   and the dataset Excel — values verified and cited from the source. The author
   uploads the three files to SharePoint (see *SharePoint links*).
8. **General guide + trackers.** Update the thread's entry in the general
   Threads Instructor Guide with `scripts/update_general_guide.py`, starting from
   the newest SharePoint copy, and bring every tracker input up to date (see
   *Trackers: what updates itself and what you keep current*).
9. **Push (rule 14).** Commit to main; the author pushes in GitHub Desktop. The
   pipeline auto-populates the QB tracker, the BEG4 TOC, the objective manager,
   the BEG4 Showcase and the GAISE map page.

## Authoring rules (the content contract)

Full text: **`references/THREAD_AUTHORING_RULES.md`** (rules 0–33). In brief:

- **Scenario & purpose.** A shared main scenario opens EVERY question, then
  question-specific context that continues it ("*As part of this
  investigation…*"). State the goal up front (the payoff). Every question has a
  purpose; multi-step is fine but the final step carries it. The thread's last
  question makes the decision, then closes with the whole-picture check (rule 27).
- **Answer craft.** Solutions detailed for every step. Hints, EE, GEE, and step
  Hints follow the hint level rule (hawkes-beg-authoring-rules, 'Hint and Step-By-Step levels', 2026-11-20): general form only.
  prompts are brief, non-redundant, and give nothing away. Correct answer and
  distractors are ~ equal length; the CA is not obvious and does not
  over-explain (keep the detail for the solution); distractors are plausible and
  target common misconceptions.
- **Integrity.** The decision must depend on the work — the data must not answer
  the question by inspection. With sample data, inference is load-bearing; a
  census thread has no inference and the backbone is that correct summaries
  disagree until the analysis shows which one the decision may use (GAISE_ARC.md). Answers are derived from the DISPLAYED (rounded) data
  so by-hand work matches.
- **Verified, cited real data (required).** Every number is verified against its
  primary source before use and cited with an access date — in the scenario
  text, in the JSON (`realData: "Yes"`, `dataSource`), and in the Excel.
  The on-screen source line follows the book's citation pattern (Hala, 2026-12-03):
  `Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).`
  (organization as author when no person; dates like `17 Sep. 2018`; access date in brackets). No
  invented or unverified values; if a figure can't be traced to the source, it
  doesn't ship.

- **TH7 additions (rules 15–22, 2026-10-02).** One measure per calculation step,
  each with a line-by-line worked solution; an identical shared opening with exact
  definitions; the decision is a concrete action; a step that needs earlier
  results names the parts, not the values (rule 19, 2026-12-02); GAISE is the question's place in the thread; figures are
  accessible, centered SVGs; guides follow `GUIDE_RULES.md`. Guide steps are open,
  essay-style prompts even where the QB step is multiple choice (rule 33).
- **TH7 GAISE remap (rules 23–31, 2026-10-13).** A GAISE map for every thread; open
  with the research question; Data Gathering in the book's 1.4 and 1.5 words; a
  census thread has no inference and reaches Data Analysis through hypotheses and
  predictions; close with the whole-picture check; every added step belongs to the
  thread and is approved as wording first; the opening states the data's scope;
  no length tell; renumber step references after an insert.
- **Interactives that show thread answers (2026-10-14).** The Instructor Guide
  carries a USING THE INTERACTIVE box (what, when, how): with all students after
  they submit or in the discussion after; with struggling learners while they work.
  The Student Thread Guide never points to it (GUIDE_RULES §9).

For per-question mechanics (Format B schema, tutor headers, EE/GEE wording,
data-table HTML, separators) defer to **`hawkes-qb-authoring`** and its
references — do not restate them here.

## Structure, naming & files

Full conventions: **`references/THREADS_WORKFLOW.md`**. Essentials:

- One folder per thread: `BEG4/json writer/Threads/THn/`. `Threads/` also holds
  the general `BEG_4e_Threaded_Datasets_Instructor_Guide.docx` and `_build/`.
- Each `THn/` holds: the section JSONs, `BEG_4e_THn_Student_Thread_Guide.docx`,
  `BEG_4e_THn_Instructor_Guide.docx`, `BEG_4e_THn_Dataset.xlsx`,
  `BEG_4e_THn_GAISE_Map.html` (built), and a `_build/` with `thn_gaise_map.json`.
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

## SharePoint links (the tracker's guide and workbook buttons)

The thread files live on SharePoint under
`Projects/BEG4/Threads ACs and Docs/<thread folder>/` with the exact filenames
(`BEG_4e_THn_Student_Thread_Guide.docx`, `BEG_4e_THn_Instructor_Guide.docx`,
`BEG_4e_THn_Dataset.xlsx`). The author uploads them; this session cannot reach
SharePoint. The QB tracker (`build_library.py`) links each file in one of two ways:

- **`DOC_LINK_OVERRIDE`** (a per-file SharePoint link) wins when present. When the
  author replaces a file on SharePoint, the file gets a new address and the old
  link stops working: ask the author for the new link and update that entry (TH7
  student guide, 2026-10-13).
- Otherwise the link is built from the filename:
  `<SHAREPOINT_DOCS_BASE>/<folder>/<filename>?web=1`, where `<folder>` comes from
  **`THREAD_FOLDER`**. Thread folders were renamed to include the title ("TH7;
  Absolute Zero, Relative Delay"); add the entry when a folder is created or
  renamed.

The general guide's at-a-glance table links each built thread's dataset name to
its SharePoint folder; keep the link when editing the row.

## Objectives, TOC & push (rules 12–14)

- **Objectives** flow through the objective manager: `harvest_objectives.py` →
  `stamp_objective_ids.py` → overrides baked in CI. Resolve via
  `hawkes-qb-objectives`; write `objectiveId` + `objective` into each JSON.
- **Difficulty** is the objective's level from student data (a thread question is
  new): `python tools/new_lod.py <ObjectiveID>` in QB-source; write it as the
  JSON's `difficulty` and the TOC row's `LOD` (0/1/2). Never raise it for length.
  See "Level of difficulty" in `hawkes-beg-authoring-rules`.
- **TOC rows** (`beg4_toc.json`, sheet "BEG4 New TOC", 33 cols), one per case:
  `Chapter="TH"`, `Lesson Prefix="TH.n"`, `LessonName`=thread name, `Lesson="TH.n
  <name>"`, `LessonID=""` (blank for now), `CaseSort`=1..k in GAISE order,
  `BaseCase="BEG 4e <section>.THn"`; also fill `ObjectiveID/ObjectiveName/GAISE/
  Scenario Field/Real data=Yes/Data Source` from the JSON.
- **Thread rows sync automatically.** The repo's `sync_toc_threads.py` runs in the
  publish pipeline after `sync_toc.py`: it adds or reconciles each thread row,
  orders CaseSort by GAISE stage (old or new stage names), and takes GAISE from
  the question's own `gaise` field (THREAD_AUTHORING_RULES rule 20). It never
  removes rows. Run `python sync_toc_threads.py --write` after relabeling.

## General guide update (`BEG_4e_Threaded_Datasets_Instructor_Guide.docx`)

The general Threads Instructor Guide is edited by hand and kept on SharePoint;
the repo copy (`Threads/`) must match the newest SharePoint copy. **Never rebuild
it with `build_general_guide.js`** (retired 2026-10-13: it is the old four-stage
layout and would wipe later edits). Instead:

1. Ask the author for the newest copy from SharePoint and work from it.
2. Update `_build/datasets2.json` for the thread first (see *Trackers*).
3. Run `scripts/update_general_guide.py <guide> --threads <Threads dir> --toc
   <QB-source>/beg4_toc.json --thread n --dry-run`, read the changes, then run it
   without `--dry-run`. It sets the heading's status, the lesson list (stage icon,
   bold lesson number, BEG4 title from the TOC; icons from the GAISE map) and the
   at-a-glance row (lessons, chapters, re-summed total). `--refresh-text` also
   rewrites the heading title (to datasets2's short `name`), Field, Source and "Why
   it works" from datasets2.json; use it only when those are the newer wording.
4. Render the guide to PDF and look at every page; then save the repo copy and
   send the file to the author to upload.

The guide's layout (settled 2026-10-13): Part I has "What are threaded data
sets?", "How is each thread built?" (the five stages as colored icon lines: 🔎
Understand Research Context, 🗂️ Data Gathering, 📊 Data Investigation, 🧮 Data
Analysis, 🎯 Communicating Results, with the report linked in the lead sentence),
then "How can I use a threaded data set?". Part II has the at-a-glance table and
one entry per thread: heading "n.  <emoji> <title> (built | in progress | planned)", bold labels
Field, Source (a link), Why it works, Lessons, and lesson lines "<icon> **x.y**
<title>". No boxes for the stages, no highlights, no empty spacer lines; numbered
headings start at the left margin.

## Trackers: what updates itself and what you keep current

| Tracker | Built from | Updates |
|---|---|---|
| QB tracker (`index.html`, Threads folder) | question files, guide/workbook files, `DOC_LINK_OVERRIDE` / `THREAD_FOLDER`, the GAISE map page | `python build_library.py`, and on every push |
| Thread GAISE map page | `THn/_build/thn_gaise_map.json` + question files + `gaise_2026_process.json` | `build_library.py` and the site deploy |
| BEG4 TOC (`beg4_toc.json`) | question files (`gaise`, objective, field, data source) | `python sync_toc_threads.py --write` and the publish pipeline |
| BEG4 Showcase (beg-evaluation `scripts/build_dashboard.py`) | `datasets2.json` (status, secs, emoji, name, teaser, field, chrange) + the GAISE map (stage ribbon; datasets2 `gaise` words for unmapped threads) | the site deploy |
| BEG4 progress dashboard (beg-evaluation `scripts/build_progress.py`) | `datasets2.json` (built, secs) + files on disk | the site deploy |
| General Threads Instructor Guide | the newest SharePoint copy + `update_general_guide.py` | by hand, step 8 above |

So for every new or changed thread, keep these current in the same commit:

- **`Threads/_build/datasets2.json`** (the threads' source of truth): `status`
  (`planned`, `in_progress`, `built`) and `built`, `secs` (every lesson, in order),
  `count`, `chrange`, `gaise` (one "x.y Word" per lesson, Word from: Formulate,
  Collect, Prepare, Source, Organize, Display, Summarize, Center, Spread, Measure,
  Detect, Compare, Probability, Combine, Model, Compute, Estimate, Aggregate,
  Errors, Analyze, Present, Decide, Interpret, Conclude; the Showcase and
  `update_general_guide.py` use these words only until the thread has a GAISE map,
  after which the map wins and the words may stay as they are), `emoji`, `name`, `teaser` (the hook in one
  line), `field`, `src`, and `why` matching the general guide's "Why it works".
- **The GAISE map** for any changed step (rule 23).
- **`DOC_LINK_OVERRIDE` / `THREAD_FOLDER`** in `build_library.py` when a file is
  replaced or a folder renamed on SharePoint.
- Then run `python build_library.py` and `python sync_toc_threads.py --write`, and
  commit the regenerated `index.html` and `beg4_toc.json` with the change.

What the author does: pushes QB-source (and beg-evaluation when its scripts
changed) in GitHub Desktop, re-uploads changed questions to QB (the editor must
already have the new step count), and uploads changed guides and workbooks to
SharePoint, sending back any new file link.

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
- `references/THREAD_AUTHORING_RULES.md` — rules 0–33: GAISE coverage,
  scenario/purpose, answer craft, integrity gates, and the build pipeline.
- `references/THREADS_WORKFLOW.md` — folder layout, naming, Excel & TOC specs,
  per-thread build pipeline, objective/push handoff.
- `references/GAISE_ARC.md` — how to lay one dataset across lessons so each of the
  five 2026 GAISE stages gets a purposeful question (TH7 arc as the model; sample
  vs census backbone).
- `references/GAISE_MAP.md` — the thread GAISE map: file format, stage ids and
  bullet indexes, rules, and TH7's coverage table.
- `references/gaise_2026_process.json` — copy of the stages and bullets, word for
  word from the report (the repo copy in `Threads/_build/` is the one the map
  page uses).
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

All present. `validate_thread.py` and `update_general_guide.py` are tested against TH7; the TH1 golden spec (`references/known_good_thread/`) is a regression for the build engine and the dataset scripts only (TH1 fails `validate_thread.py` until it is remapped):
- `scripts/validate_thread.py` — Rule 0 coverage of the five 2026 GAISE stages,
  read from the thread's GAISE map (checks the map against the questions: every
  file mapped, step numbers exist, `gaise` = main stage), plus naming,
  verified/cited data and per-step solutions; lists the report bullets not
  reached. Run once the JSONs and the map exist (pipeline step 3) and again
  before approval. TH7 passes; TH1–TH6 fail
  Rule 0 until they are remapped (GAISE II's Analyze cannot be split by label).
- `scripts/update_general_guide.py` — updates one thread's entry in the general
  Threads Instructor Guide in place (heading status, lesson list with stage icons,
  at-a-glance row and total). `--dry-run` first.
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
  order (old and new stage names), objective columns from the seed, GAISE from
  the question's `gaise` field.
  Dry run by default; `--write` saves (a `.bak` first). Never removes rows.
- `scripts/engine/` — the working build engine from `TH1/_build`: `exprlib.py`,
  `widgets.py`, `rules.py`, `ttable.py` (generic helpers), `build_guides.js`
  (parametrized: reads `thread`/`threadName`/`folder` from `content.json`),
  `datasets2.json` (a copy; the repo's `Threads/_build/datasets2.json` is the
  source of truth), `names.json`. `build_general_guide.js` is **retired**: do not
  run it (see *General guide update*). A thread whose `_build` content model is
  older than its guides (TH7) has its `.docx` guides as the source: edit them in
  place (`GUIDE_RULES.md` §6).

Golden specs: `references/known_good_thread/TH1.thread.json` (thread arc) and
`TH1.dataset.json` (workbook spec) — a regression for the build engine and the
dataset workbook only. Model a new thread's arc, stages and wording on TH7
(`GAISE_ARC.md`, `GAISE_MAP.md`), not on the TH1 spec, which carries GAISE II labels.
