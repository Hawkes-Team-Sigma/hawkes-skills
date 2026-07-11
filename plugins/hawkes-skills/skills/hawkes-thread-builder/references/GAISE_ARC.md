# Laying a dataset across the GAISE arc

A thread is chosen so **one dataset can genuinely carry a purposeful question in
each GAISE stage**, ending on a decision. Coverage of all four stages is a hard
rule (SKILL.md Rule 0). Analyze usually holds several sections; the other three
need at least one each.

## What a question in each stage does
- **Formulate** — turn the real-world concern into a statistical question worth
  answering (and identify population/sample/parameter/statistic). Often a §1.x
  "language of statistics" section.
- **Collect** — gather/evaluate the data and judge its limits: classification,
  levels of measurement, sampling/design. Often §1.2 / §1.4.
- **Analyze** — display, summarize, estimate, compare, model with each chapter's
  tools (graphs, CIs, t, two-sample, regression…). The technique-heavy middle.
- **Interpret** — draw the conclusion and make the decision (a hypothesis test
  whose result answers the driving question). This is the FINAL, purpose-bearing
  question of the thread.

## The backbone principle (from the TH1 Blueprint)
Inference must be **load-bearing**: for a single unit the noise is as large as
the signal, so the data do NOT answer the question by inspection — only the
pooled/aggregated analysis reveals it. Design the dataset so this is true, or the
thread collapses into skill practice.
_TH1: one city's year-to-year swing (SD ≈ 1–2°F) ≈ the ≈1°F decadal change;
pooling 12 cities (paired) cancels shared noise and the signal emerges (d̄≈1°F,
significant)._

## TH1 arc (the model)
| Section | GAISE | What the question does |
|---|---|---|
| 1.1 | Formulate | Parameter vs statistic for the average change across 12 cities |
| 1.2 | Collect | Classify the temperature variable / level of measurement |
| 2.3 | Analyze · Display | Read a time-series display of the annual series |
| 8.2 | Analyze · Estimate | t-based CI for a decade mean (σ unknown) |
| 9.2 | Analyze · Compare | Compare two decades (independent) |
| 9.3 | Analyze · Aggregate | Paired CI for the mean decade difference |
| 11.3 | Interpret · Decide | Paired hypothesis test → advise the board |

## Building a new arc
1. Pick a dataset whose driving question needs inference (backbone holds).
2. List candidate sections the dataset can *honestly* support across chapters.
3. Assign each a GAISE stage; confirm ≥1 Formulate, ≥1 Collect, ≥1 Interpret,
   ≥1 Analyze. End on Interpret (the decision).
4. Order by CaseSort = GAISE order. Validate with `scripts/validate_thread.py`.
