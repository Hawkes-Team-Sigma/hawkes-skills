---
name: hawkes-qb-objectives
description: >
  Single source of truth for Hawkes learning objectives. Use this WHENEVER a
  question is being authored, reviewed, or re-tagged and it needs an objective —
  to prevent duplicate objectives and keep new ones aligned to the framework.
  Given a candidate objective it (1) checks the existing objective bank
  (Master_Objective + the Objective Framework) for an equivalent, catching
  plural/singular, article, tense, and wording variants; (2) proposes the
  existing objective and its ObjectiveID when one matches; and (3) when nothing
  matches, drafts a NEW objective and assigns its framework slot (topic/subtopic,
  cognitive type, GAISE, verb) — the ObjectiveID itself is COMPUTED downstream by
  formula, never hand-assigned. Triggers: "what objective for this question", "is
  this objective a duplicate", "find/match an objective", "assign an objective",
  "new objective", "objective id", "does this objective already exist", "tag this
  objective's question", authoring or reviewing a QB question's objective. Pairs
  with hawkes-qb-authoring (build), qb-question-review (proof), and
  question-evaluation (score).
---

# Hawkes QB Objectives (bank + framework matcher)

Every question must map to exactly one objective. Two failure modes this skill
prevents: (a) inventing a near-duplicate of an objective that already exists
(e.g. "Interpret the meaning of the mean" vs "Interpret the meanings of the
means"), and (b) writing a new objective that ignores the framework's
topic/subtopic and cognitive type.

**Always run the matcher before attaching an objective to a question — new or
under review. Do not eyeball it.**

## Source of truth (read this first)

The objective bank's source of truth is **`objectives_seed.json`** in QB-source,
which is itself derived from the **question JSONs** (`"objective"` field). The old
`BEG4CQL.xlsx` is **archived — do not use it**. Refresh the matcher snapshot from
the seed:
```
python scripts/refresh_from_seed.py
```

The **ObjectiveID is a formula, not a hand-typed value.** The publish pipeline
computes it from each objective's classification via `assign_codes.py`:

```
ID = <UnitCode>-<SubNum>-<CognitiveType>-<seq>
     UnitCode/SubNum  <- topic + subtopic
     CognitiveType    <- R / U / A
     seq              <- anchored by the pipeline; existing codes NEVER renumber
```

So your job — authoring or re-tagging — is to get the **topic, subtopic, and
cognitive type** right. The code follows automatically and stays consistent
across the objective bank, the QB tracker, the BEG4 New TOC, and the Objective
Manager. Publishing runs `harvest -> prune_orphans -> dedup -> assign_codes ->
sync_toc -> build`, so adding a question flows its objective in, and deleting or
re-tagging one prunes the orphan — the JSONs stay the single source of truth.

## The rule

1. Take the candidate objective text (what the question actually assesses).
2. Run the matcher:
   ```
   python scripts/match_objective.py "the candidate objective text"
   ```
3. Act on the verdict:
   - **EXACT / NEAR** → **reuse** the existing objective and its `ObjectiveID`.
     Do not create a new one. If authoring, set the question's objective to the
     matched wording verbatim.
   - **WEAK** → judgment call. If the existing objective means the same skill,
     reuse it. If it's genuinely a different skill, draft a new one (next step).
   - **NONE** → **draft a new objective from the framework** (below).

4. When drafting a new objective, pass the target slot:
   ```
   python scripts/match_objective.py "..." --unit ND --sub 30 --cog U
   ```
   Then write the objective using the framework slot's topic/subtopic,
   recommended verb, question type, Bloom level, and GAISE component. Record the
   **topic, subtopic, and cognitive type** — NOT a hand-picked ID. The proposed
   ObjectiveID is a **preview**; the authoritative code is computed by the
   pipeline's `assign_codes.py` (anchored, so it never renumbers existing codes).

Use `--json` for machine-readable output when chaining into another step.

## ObjectiveID scheme (reference)

`{UnitCode}-{SubNum}-{CognitiveType}-{seq}` — e.g. `ND-10-U-04`.

- **UnitCode** — the topic unit (DS, GD, ND, CP, DP, SD, EP, HT, CH, SM, PR, CE …).
- **SubNum** — the subtopic number within the unit (10, 20, 30 …).
- **CognitiveType** — `R` Reasoning · `U` Understanding · `A` Application.
- **seq** — two-digit sequence within that unit-sub-cognitive series. The
  **pipeline** (`assign_codes.py`) assigns and anchors it; the matcher only
  previews it. Never hard-code a sequence into a question or the seed.

A new objective's cognitive type should match how the question thinks: recall/
explain a concept = `U`; apply a procedure/compute = `A`; analyze/decide/justify
= `R`.

## Do NOT

- Do **not** hand-assign, edit, or hard-code an ObjectiveID anywhere (question
  JSON, seed, or tracker). Set topic/subtopic/cognitive type instead.
- Do **not** classify by editing the code. In the Objective Manager, use **Edit**
  to set the topic + subtopic; the code recomputes on the next publish.
- Do **not** refresh from `BEG4CQL.xlsx` (archived). Use `refresh_from_seed.py`.

## What's in the bank

`data/objectives_bank.json` — the matcher snapshot, regenerated from
`objectives_seed.json`. Each entry: `objective`, `objectiveId`, `topic`,
`subtopic`, `cognitiveType`, `gaise`, `questionType`, `source`.

`data/framework.json` — the FrameWork taxonomy: one entry per subtopic with
`unit`, `subNum`, `subtopic`, `recommendedVerb`, `questionType`, `bloom`,
`gaise`, plus the id scheme and cognitive-type codes. This is what you build
*new* objectives from.

## Matching notes

The matcher normalizes case, punctuation, HTML entities, and dashes; singularizes
words; drops stop-words; and compares order-independently — so plural/singular,
article, and word-order variants collapse to the same objective. It also reports
a similarity score so borderline (WEAK) cases surface for review rather than
silently passing.

## When authoring or reviewing (integration)

- **Authoring a new question** (with `hawkes-qb-authoring`): decide what the
  question assesses, run the matcher, and either reuse the matched objective (use
  its wording) or draft a new one from the framework — recording topic/subtopic/
  cognitive type. The pipeline computes the code and syncs all three views.
- **Reviewing / proofing** (with `qb-question-review` or `question-evaluation`):
  run the question's current objective through the matcher; flag it if it's a
  near-duplicate of an existing objective (should be merged) or if it has no
  framework home (should be re-tagged).
