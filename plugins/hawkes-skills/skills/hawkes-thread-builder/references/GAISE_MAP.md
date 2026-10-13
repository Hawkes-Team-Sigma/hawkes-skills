# The thread GAISE map (2026 GAISE College Report, Recommendation 1)

_Settled on TH7 "Absolute Zero, Relative Delay", the exemplar thread (2026-10-13).
Every thread follows the 2026 GAISE College Report's process of working with data,
not GAISE II's four parts (Formulate, Collect, Analyze, Interpret). Always name the
report: "the 2026 GAISE College Report", never just "GAISE"._

## What the map is

- **Data:** `Threads/THn/_build/thn_gaise_map.json`, written by hand, one entry per
  question file. It says which stage each question is built around and which
  stages its steps reach, with the report bullet each step meets and why.
- **Page:** `Threads/THn/BEG_4e_THn_GAISE_Map.html`, built by
  `build_thread_gaise_maps.py` (QB-source root). It quotes every step's text from
  the question file on each build, so a reworded step shows up on its own. It lists
  any question with no map entry as "Not mapped yet" and any mapped step number the
  question no longer has as a warning.
- **What the page shows (2026-10-13):** the five stages drawn as a wide cycle with
  arrows (laid out like the report's Recommendation 1 diagram, flattened to save
  height), each box listing the lessons built around that stage (the thread's path; there is no separate path list) and "k of n points"; then one card per stage whose bar is
  the points reached out of that stage's points (TH7: 2/2, 2/3, 3/4, 3/4, 3/3), not
  questions out of all questions, since no one lesson is meant to cover a stage.
  The BEG4 Showcase draws the same cycle, without counts, from the same code
  (`cycle_svg()` in `build_thread_gaise_maps.py`).
- **Where it shows:** the QB tracker's Threads folder ("GAISE Map" badge on the
  thread), rebuilt by `build_library.py` and by the site deploy. Run
  `python build_thread_gaise_maps.py` locally only to check the page.
- **Stages and bullets:** `Threads/_build/gaise_2026_process.json` (a copy is in
  this skill's `references/`). Stage names and bullets are word for word from the
  report's diagram. A change there reaches every thread on the next build.

## The five stages (ids, names, bullet index)

| id | Stage | Bullets (index: text) |
|---|---|---|
| `context` | Understand Research Context | 0: Formulate research question(s) to be answered with data · 1: Consider new questions based on results |
| `gathering` | Data Gathering | 0: Collect an appropriate dataset to address the research question · 1: Prepare, wrangle, clean the dataset · 2: Define variable and data provenance and understand the codebook (metadata) |
| `investigation` | Data Investigation | 0: Initially explore the data · 1: Define and transform the data to answer the research question(s), e.g. create new variables, convert classes · 2: Create visualizations and statistical summaries · 3: Build models and classifications |
| `analysis` | Data Analysis | 0: Develop any hypotheses appropriate based on the research question(s) · 1: Determine basic assumptions · 2: Perform statistical test, estimate parameters, and/or build models to address research question(s) · 3: Make predictions |
| `communicating` | Communicating Results | 0: Synthesize results from data investigation and data analysis to answer the research question · 1: Communicate results to the necessary audience(s) · 2: Consider if results have fully answered the research question(s) |

## File format

```json
{
 "_about": "THn questions mapped to the five stages of the 2026 GAISE College Report's process ...",
 "thread": "TH7",
 "decision": "Which delay figure the watchdog's 2025 report may publish, and how to label it",
 "questions": {
  "BEG_4e_1_4_TH7": {
   "main": "gathering",
   "evidence": [
    {"stage": "investigation", "steps": [1], "bullet": 1,
     "why": "Students name the part of data wrangling that produced delay minutes: transforming arrival delay by recording every early arrival as 0, the choice the whole thread turns on."},
    {"stage": "gathering", "steps": [2], "bullet": 1,
     "why": "Students identify deciding what to do with the 122,135 records that have no value as cleaning the data."}
   ]
  }
 }
}
```

## Rules

1. **One entry per question file**, keyed by the file name without `.json`.
2. **`main`** is the stage the question is built around. The question's JSON
   `gaise` field holds the same stage by its full name (`Understand Research
   Context`, `Data Gathering`, `Data Investigation`, `Data Analysis`,
   `Communicating Results`); the guides' lesson headings and lesson map use it too.
3. **`evidence`** lists every stage the question's steps reach. `steps` are 1-based
   step numbers; `bullet` is the index of the report bullet those steps meet; `why`
   is one or two plain sentences on what students do in those steps and how that
   meets the bullet, in the thread's own facts. No jargon, no rule numbers.
4. **Claim a bullet only when the step asks students to do that work.** Reading a
   finished graph is not "create visualizations"; being told a variable was
   transformed is not "transform the data".
5. **Every stage is reached by at least one step** (Rule 0): coverage counts
   `evidence` entries only, and each question's `main` stage also appears in its own
   evidence. `scripts/validate_thread.py` reads the map and fails a thread that
   misses a stage, cites a step the question does not have, has a question with no
   entry, or whose `gaise` labels are not the map's main stage names.
6. **Bullets a thread does not reach are fine when its design rules them out**, and
   the page shows them as not reached; the thread spec records why
   (THREAD_SPEC_TEMPLATE). TH7 is a census, so it has no test or
   estimate, no model, and it does not collect its own data.
7. **Change the map in the same commit as the question.** When a step is added,
   removed or renumbered, update every `steps` list after it. The page warns on a
   stale step number; fix it before pushing.
8. **A new step or lesson added to reach a bullet must belong to the thread.** It
   uses the book's wording and scope for that lesson, ties to the thread's hook,
   goal and decision, and is not there only to fill a gap. Show the author the
   proposed wording and wait for approval before building it.

## TH7 coverage (the model)

| Stage | Bullet | Reached by |
|---|---|---|
| Understand Research Context | Formulate research question(s) | 1.1 Steps 1–4 (Step 1: which question the records can answer directly) |
| | Consider new questions based on results | 4.3 Step 8 |
| Data Gathering | Collect an appropriate dataset | not reached (the Bureau collected the data) |
| | Prepare, wrangle, clean | 1.4 Steps 2–5 |
| | Variable and data provenance, codebook | 1.2 Steps 1–4; 1.5 Steps 1–2 |
| Data Investigation | Initially explore | 2.3 Steps 2, 4; 3.3 Steps 4–5 |
| | Define and transform | 1.4 Step 1; 2.2 Step 3; 3.1 Step 3; 3.3 Step 6; 4.3 Step 6 |
| | Visualizations and summaries | 2.2–4.3 (most calculation steps) |
| | Build models and classifications | not reached |
| Data Analysis | Develop hypotheses | 4.3 Steps 2 and 5 (the analyst's suspicion, checked against independence) |
| | Determine basic assumptions | 3.2 Steps 3, 6; 4.2 Steps 1, 3 |
| | Statistical test / estimate / model | not reached (census: no inference) |
| | Make predictions | 1.5 Step 2; 3.2 Step 2; 4.2 Step 2 |
| Communicating Results | Synthesize results to answer the question | 4.3 Step 7 (the decision) |
| | Communicate to the audience | 1.5 Step 3; 2.4 Steps 1–2; 3.1 Steps 5–6 |
| | Consider if results fully answered | 4.3 Step 8 |
