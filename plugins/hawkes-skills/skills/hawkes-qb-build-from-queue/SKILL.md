---
name: hawkes-qb-build-from-queue
description: >
  Build the next Hawkes BEG4 TB question(s) straight from the textbook BUILD QUEUE
  (BEG_TEXTBOOK_BUILD_BACKLOG.xlsx "BUILD QUEUE" tab + the new-edition BEG4 exercises)
  so the author just names a target instead of hand-specifying the question. Use
  whenever the user says "build priority 1", "build the next 5 tier-1 tasks", "build
  BEG 4e 6.3.TB6 from the queue", "build 6.3 from the plan/backlog", "work the build
  queue", or points at the Build Plan page and says build one. It resolves the queue
  row to the exact PROPOSED QB NAME, target file, skill/part, leverage (which book
  exercises it closes), directions, and real textbook text, then authors the question
  with the other hawkes-qb-* skills and names it EXACTLY as the sheet — which is what
  keeps the coverage tracker + Build Plan status-sync working. This is the
  queue-driven BUILD driver; it orchestrates hawkes-qb-authoring, not replaces it.
---

# Hawkes QB — Build from the Queue

The **BUILD QUEUE** is the single source of truth for *what to build* and *what to
name it*. This skill turns a one-line request ("build priority 1") into a fully
authored, correctly named TB question, so naming never drifts and the tracker /
Build Plan status-sync (which keys on the question `name`) always matches.

## Why exact naming matters (non-negotiable)

The Build Plan and the coverage tracker detect a task as built by matching the QB
question **`name`** to the queue's **Proposed QB name** (e.g. `BEG 4e 6.3.TB5`).
The library's shared status store is keyed the same way. So the authored JSON's
`name` MUST equal the Proposed QB name verbatim, and the file MUST be named its
transform (`BEG 4e 6.3.TB5` → `BEG_4e_6_3_TB5.json`). Get this wrong and the
question is invisible to the plan/tracker. This skill takes naming out of your hands
by reading it from the sheet.

## Step 0 — resolve the task from the queue (always first)

Run the resolver with the user's selector; it prints the exact name, target file,
"already built?", the skill/part, leverage, and the textbook text/directions:

```
python scripts/queue_task.py --name "BEG 4e 6.3.TB6"     # a specific one
python scripts/queue_task.py --priority 1 --tier 1        # by priority within a tier
python scripts/queue_task.py --section 6.3                # everything in a section
python scripts/queue_task.py --tier 1 --next 5            # next 5 not-yet-built tier-1
python scripts/queue_task.py --next 5                     # next 5 not-yet-built overall
```

Paths auto-detect (C:\dev\QB-source\coverage\…); override with
`--backlog / --beg4 / --qb-dir`. Add `--json` for machine output.

The queue has four tiers plus a NEW BEG4 group:
- **NEW BEG4 (tier 0)** — new-edition exercises not in BEG3 (directions = the actual
  textbook text; name like `BEG 4e 5.2.TB25`). Build the single exercise.
- **TIER 1–3 (DRILL)** — one iterating drill that closes the whole listed exercise
  range (`leverage`/`Exercises`), for one skill/part. High leverage: one question
  closes many book exercises.
- **TIER 4 (APPLICATION)** — one application question, 1:1 with its exercise.

## Step 1 — author the question (use the existing skills)

With the spec in hand, author a Format B JSON using, together:
`hawkes-qb-authoring` (schema + writer), `hawkes-beg-authoring-rules` (tutor header,
all-numbers-as-expressions, multiStepMixed, data tables, diverse names, SD ≤ μ/3,
balanced answers), `hawkes-qb-method-blocks` (table / Technology-Instructions tabs),
`hawkes-qb-tech-answers` (answer value, tolerance, collision, **full precision in the
tool cards / rounded in solution+answer**), and `hawkes-qb-objectives` (objectiveId).

Map the queue row into the build:
- **`name`** = the Proposed QB name, **verbatim**. **File** = its transform, saved to
  `BEG4/json writer/Chapter <ch>/` (the resolver prints `TARGET FILE`).
- **`field`** = the scenario discipline (controlled vocab in beg-authoring-rules).
- **`difficulty`** = the objective's level from student data, never a guess:
  `python tools/new_lod.py <ObjectiveID>` in QB-source (the same value as the
  question's `LOD` in `beg4_toc.json`). See "Level of difficulty" in
  `hawkes-beg-authoring-rules`.
- **Skill / part** drives the objective and the step(s); a DRILL that lists parts
  a/b/c (e.g. "Qualitative or quantitative" / "Discrete/continuous" / "Level of
  measurement") is one multi-step question, one part per step.
- **Leverage / Exercises** = the book exercises this question must cover — iterate
  (≥ 8–10) so the scenarios span them; for NEW BEG4, build the one exercise from its
  textbook text (directions field).
- **Directions / Sample stem** = the real textbook wording — match it (the user's
  house rule is the stem tracks the book; see the 6.3.TB5 precedent).
- **Method check first** (author, 2026-11-01): before any iteration is built,
  show the method card for every computed part and wait for the author's OK
  (`hawkes-qb-authoring`, intake item 6). After the build, ask for the TI-84 or
  hand check (`hawkes-qb-rebuild`, "The sign-off").

## Step 2 — validate, save, done

- Run `hawkes-beg-authoring-rules/scripts/validate_format_b.py` — 0 errors. It is
  the one validator: the structural checks QB rejects on save plus every house rule
  (tutor header, data tables, TextBoxSize, `<var>`/`<em>`, DecimalAccuracy,
  tolerance, accessibility). `hawkes-qb-authoring/scripts/validate_format_b.py` is
  only a shim that runs it; the old structural copy it replaced passed files the
  real validator fails (Chapter 8, 2026-10-30).
- Save to the resolver's `TARGET FILE`. Deliver the paired iteration `.xlsx` for an
  iterated question, and save its build script in the author's local QB build
  scripts folder, never in the repo (`_build_<code>.py`, starting rows at the top
  with their `BASIS` sources; `hawkes-qb-authoring`, Iteration).
- **Publish, then check the logs (Hala 2026-12-21, BINDING).** The publish is NOT automatic:
  the "Publish QB library" workflow runs only when someone starts it. Until it runs, the new
  question is missing from the TOC, the Objective Manager, the Instructor Guide (it still says
  "Not in the Question Bank yet"), the coverage tracker and the Build Plan. Right after the
  question is committed, run it: GitHub Actions > Publish QB library > Run workflow, or, with no
  GitHub sign-in, run its steps in a clean worktree of origin/main (never in a working copy with
  someone else's open edits) and push that commit. Then open the BEG4 Instructor Guide and
  confirm each exercise the question closes shows the question. The build is not finished until it
  does. (8.3.TB9/TB10, 2026-12-21: built, walked and signed off, but not on any tracker, because
  this line said "nothing else to track".)
- Do NOT set review status here: the team sets SME/Sigma review → Approved → Done in the QB
  library, and the Build Plan reads it live.

## Batch mode

For "build the next N", resolve with `--next N` and author them one at a time,
validating each, so a failure never blocks the rest. Report which names were built.

## Pairs with
`hawkes-qb-authoring` · `hawkes-beg-authoring-rules` · `hawkes-qb-method-blocks` ·
`hawkes-qb-tech-answers` · `hawkes-qb-objectives`. This skill is the *selector/driver*;
those own the actual authoring.
