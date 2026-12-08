---
name: hawkes-qb-objectives
description: "Single source of truth for Hawkes learning objectives. Use WHENEVER a question is authored, reviewed or re-tagged and needs an objective, to prevent duplicates and keep new ones aligned to the framework. Given a candidate objective it checks the objective bank (Master_Objective and the Objective Framework) for an equivalent, catching plural, article, tense and wording variants; proposes the existing objective and its ObjectiveID when one matches; and otherwise drafts a NEW objective with its framework slot (topic, subtopic, cognitive type, GAISE, verb). The ObjectiveID is computed downstream by formula, never hand-assigned. Triggers: what objective for this question, is this objective a duplicate, find or match an objective, assign an objective, new objective, objective id, does this objective already exist. Pairs with hawkes-qb-authoring, qb-question-review and question-evaluation."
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

**The question JSON is the source of truth. The ID is assigned when the JSON is
built, and the JSON carries it** in an `"objectiveId"` field alongside `"objective"`.
Everything downstream — `objectives_seed.json`, the QB tracker, the BEG4 New TOC,
and the **read-only** Objective Manager — is *derived* from the JSONs. The old
`BEG4CQL.xlsx` is **archived — do not use it**. Refresh the matcher snapshot from
the seed:
```
python scripts/refresh_from_seed.py
```

The **ObjectiveID is a formula, never hand-typed**:

```
ID = <UnitCode>-<SubNum>-<CognitiveType>-<seq>
     UnitCode/SubNum  <- topic + subtopic (the framework slot)
     CognitiveType    <- R / U / A (from the verb)
     seq              <- next free in that series; existing codes NEVER renumber
```

When authoring a question, **this skill assigns the code and the authoring skill
writes it into the JSON**: match the objective against the bank — if it already
exists, **reuse its `objectiveId`**; if it's new, pick the framework slot from the
objective's meaning and **mint the next-in-series code**. Write `objective` +
`objectiveId` into the question JSON. That's it — do not classify anything in the
Manager (it's read-only), and do not tie the slot to the lesson (lessons move).

Publishing then runs `harvest -> prune_orphans -> dedup -> assign_codes ->
stamp_objective_ids -> question_index -> sync_toc -> build`. `harvest` reads each
JSON's `objectiveId` and rebuilds the bank from it (deriving topic/subtopic/cog from
the code); `assign_codes` anchors it so it never renumbers; `stamp_objective_ids`
keeps the JSON's id in sync if a code ever changes. Add a question and its objective
flows in with its code; delete one and its orphan is pruned — JSONs stay the truth.

## The rule

1. Take the candidate objective text (what the question actually assesses).
2. Run the matcher:
   ```
   python scripts/match_objective.py "the candidate objective text"
   ```
3. Act on the verdict:
   - **EXACT / NEAR** → **reuse** the existing objective. Set the question's
     `"objective"` to the matched wording verbatim and its `"objectiveId"` to the
     matched objective's code.
   - **WEAK** → judgment call. If the existing objective means the same skill,
     reuse it (and its code). If it's genuinely a different skill, mint a new one.
   - **NONE** → **mint a new objective from the framework** (below).

4. When minting a new objective, pass the target slot to get the next code:
   ```
   python scripts/match_objective.py "..." --unit ND --sub 30 --cog U --json
   ```
   Pick the slot from the objective's **meaning** (never from the lesson). Then
   write into the question JSON both `"objective"` (the wording, using the slot's
   recommended verb) and `"objectiveId"` (the code the matcher returns). The
   sequence is the next free one in that unit-sub-cog series; the pipeline anchors
   it so it never renumbers. You are done — nothing goes into the Manager.
   The proposed code skips **every ID ever used** in the slot: the bank, both
   `oldId` and `newId` in QB-source `tools/objective_crosswalk.json`, and the
   `ObjectiveID` / `Old ObjectiveID` columns of `beg3/dbs2/dis4_audit.json`
   (QB-source found via `--qb-source`, `HAWKES_QB_SOURCE`, a nearby folder or
   `~/GitHub/QB-source`). Reusing an old ID re-files the new objective under
   another one through the crosswalk (2.3.PCN8 got `GD-50-U-02`, an old ID of
   `DS-60-U-01`, 2026-11-19). If it warns that QB-source was not found, do not
   use the code until you rerun with `--qb-source`.

Use `--json` for machine-readable output when chaining into the authoring step.

5. **Every question file carries an `objectiveId`.** A file with an objective and
   no code is unfinished: the library harvest copies its wording into the bank
   with no code, and before 2026-12-08 the matcher then called that wording EXACT
   with nothing to reuse (15 BEG3 8.5 split questions, built 2026-11-16, stayed
   uncoded that way). The matcher now matches coded objectives only and prints
   a NOTE when the wording sits in the bank without a code; settle it by the
   verdict like any other candidate and write the code into the file.

### Rewording an objective that already has a code (Hala 2026-12-08)

A walk or review may approve new wording for the same skill (8.2.RD2, 2026-12-05:
"... affects it" became "... affects the width of the interval", code stays
EP-40-R-11). Keep the code and change the wording in the question file **and**,
in the same commit, in QB-source `objectives_seed.json`, `tools/objective_crosswalk.json`
and `question_tags.json`. Then `refresh_from_seed.py`. If only the file changes,
the harvest saw new wording under a code another wording owns, added an uncoded
copy and printed `CODE CLASH` on every build. The harvest now rewords the bank
entry itself when every live question with that code uses the one new wording
and no live question still uses the old one (it prints `REWORDED`); a code
shared by questions with different wordings still clashes and needs a person.
Rewording to a different skill is not a reword: run the matcher for a new code.

## ObjectiveID scheme (reference)

`{UnitCode}-{SubNum}-{CognitiveType}-{seq}` — e.g. `ND-10-U-04`.

- **UnitCode** — the topic code. One standard framework covers BEG3, DBS2 and DIS4 (agreed 2026-10-21; QB-source/standard_framework.json): DS Statistical Thinking, Data, and Study Design · GD Graphical Displays of Data · ND Numerical Descriptions of Data · PR Probability · DP Discrete Probability Distributions · CP Continuous Probability Distributions · SD Sampling Distributions · EP Estimation: One Population · HT Hypothesis Testing: One Population and Chi-Square · CM Comparing Two or More Populations (two-population intervals and tests, ANOVA) · CR Correlation and Regression · TS Time Series and Forecasting · NP Nonparametric Methods · SP Statistical Process Control. The old CE, CH and SM codes are retired.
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

**GAISE** (2026 GAISE College Report, Recommendation 1) is one of five stages of the
investigative process: Understand Research Context, Data Gathering, Data Investigation,
Data Analysis, Communicating Results. A new objective takes its subtopic's stage from
`framework.json`, except an objective whose main skill is interpreting a result in context
or judging whether a conclusion holds, which is Communicating Results. An objective that
performs the analysis and then interprets it keeps the subtopic's stage. The four 2016
stages (Formulate, Collect, Analyze, Interpret) are retired.

## Matching notes

The matcher normalizes case, punctuation, HTML entities, and dashes; singularizes
words; drops stop-words; and compares order-independently — so plural/singular,
article, and word-order variants collapse to the same objective. It also reports
a similarity score so borderline (WEAK) cases surface for review rather than
silently passing.

### Template collisions — read a NEAR before you trust it (2026-08-20)

`score = min(surface, concept)`, where `surface` is the difflib ratio on the whole
string and `concept` is an **IDF-weighted Jaccard** over content tokens.

Surface similarity alone is dominated by shared boilerplate, and house objectives
are written from templates — *"… for a real data context and determine an
appropriate decision based on the result"*. Two objectives about entirely
different skills therefore scored as high as **0.99** and the matcher said
"reuse". Measured across the bank, **205 pairs of distinct objectives scored
NEAR**, including the pairs where a single token flips the meaning:

| | |
|---|---|
| `PR-40-A-04` vs `PR-40-A-05` | **dependent** vs **independent** events |
| `HT-20-A-02` vs `HT-30-A-01` | sigma **known** vs sigma **unknown** |
| `HT-20-U-02` vs `HT-30-U-05` | **z**-test vs **t**-test |

IDF weighting makes the rare operative term (`bayes`, `dependent`, `unknown`)
outweigh the common template tail: **205 → 46 false NEARs**, with **100% recall
retained** on 2,138 plural / article / word-order / dash / entity control pairs.

The 46 that remain differ by one scope word (`interpret`, `two`, `variance`) and
are genuine review candidates, so they stay visible. Every verdict now prints the
**differing tokens**:

```
[NONE  0.62] PR-20-R-05  Apply the addition rule for a real data context and …
             differs by: yours=['baye','theorem'] | theirs=['addition','rule']
```

**If the differing tokens name a different skill or cognitive type, it is a
template collision, not a duplicate — mint a new objective.** Pass
`--unit/--sub/--cog` to get the code; `proposedId` is now emitted on any verdict,
not just `NONE`.

### Keep the snapshot fresh

`match_objective.py` warns when `QB-source/objectives_seed.json` is newer than the
bundled bank. This is not hypothetical: on 2026-08-20 the snapshot was missing the
**entire `PR-35` (Bayes' Theorem) subtopic** — `PR-35-A-01` and `PR-35-U-01`…`U-04`,
all already in use by 4.4.TB1–TB14. Every Bayes candidate matched `NONE`, so the
matcher was actively inviting duplicates of objectives that already shipped. Run
`python scripts/refresh_from_seed.py` when the warning appears.

## When authoring or reviewing (integration)

- **Authoring a new question** (with `hawkes-qb-authoring`): decide what the
  question assesses, run the matcher, and either reuse the matched objective (use
  its wording) or draft a new one from the framework — recording topic/subtopic/
  cognitive type. The pipeline computes the code and syncs all three views.
- **Reviewing / proofing** (with `qb-question-review` or `question-evaluation`):
  run the question's current objective through the matcher; flag it if it's a
  near-duplicate of an existing objective (should be merged) or if it has no
  framework home (should be re-tagged).
