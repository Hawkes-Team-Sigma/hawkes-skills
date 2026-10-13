# Laying a dataset across the 2026 GAISE process

A thread is chosen so **one dataset can carry a purposeful question in each stage
of the 2026 GAISE College Report's process of working with data**, ending on a
decision. Every stage must be reached by at least one question step (SKILL.md
Rule 0); the thread's GAISE map records it (`GAISE_MAP.md`).

TH1–TH6 were built on GAISE II's four parts (Formulate, Collect, Analyze,
Interpret) and still carry those labels until each is remapped. Remap a thread
the TH7 way, one thread at a time, only when the author says to start it.

## What a question in each stage does

- **Understand Research Context**: turn the real-world concern into a research
  question the data can answer, and later raise new questions from the results.
  The first lesson's first step is about the question the records can answer
  directly (TH7 1.1 Step 1); in the guide, students state it themselves (rule 33). The closing step asks what new question the result
  raises (TH7 4.3 Step 8).
- **Data Gathering**: where the data came from and what it records: population or
  sample, variables and levels of measurement, the codebook, who collected it and
  whether that source has a stake in the result (provenance, book 1.5), and how
  the data were prepared, wrangled and cleaned (book 1.4). Use the book's own
  wording from those lessons.
- **Data Investigation**: explore, transform, display and summarize with each
  chapter's tools (graphs, center, spread, position, probabilities from a table).
  The technique-heavy middle.
- **Data Analysis**: develop hypotheses, check assumptions, make predictions, and,
  in threads whose data are a sample, test or estimate. A census thread has no
  inference (see below), so it reaches this stage through hypotheses and
  predictions in the book's own chapter language.
- **Communicating Results**: bring the results together to answer the research
  question and make the decision, say it for the audience, and check whether the
  result fully answers the question. The thread ends here.

## The backbone principle

The data must not answer the question by inspection; the decision has to depend on
the work.

- **Sample data (the default; 2026-10-02):** inference is load-bearing. For one
  unit the noise is as large as the signal, so only the pooled analysis reveals it.
  _TH1: one city's year-to-year swing (SD ≈ 1–2°F) ≈ the ≈1°F decadal change;
  pooling 12 cities (paired) cancels shared noise and the signal emerges._
- **Census data (TH7; the lead's ruling, 2026-10-13):** every member of the group
  is in the data, so there is nothing to infer. No confidence interval, no test,
  no chapter 12 regression. The thread stays descriptive, and the backbone is that
  two correct summaries disagree and only the analysis shows which one the decision
  may use. Data Analysis comes from hypotheses and predictions checked against the
  data: TH7 4.3 Step 2 (the analyst suspects exactly-on-time arrivals depend on the
  airline; which comparison checks independence), 4.2 Step 2 (an analyst predicts
  an outcome; find the probability the prediction is correct), 3.2 Step 2 and 1.5
  Step 2 (predict what a change would do, then check).

## TH7 arc (the model)

| Lesson | Main stage | What the lesson does |
|---|---|---|
| 1.1 | Understand Research Context | Which question the 2025 records can answer; population, parameter, descriptive study |
| 1.2 | Data Gathering | Arrival delay is interval, delay minutes is ratio; on time/late is qualitative |
| 1.4 | Data Gathering | Delay minutes is a transformation; the 122,135 records with no value are cleaning; the effect on the late rate |
| 1.5 | Data Gathering | The airlines record the data and set the published times (vested interest); what a claim may cover |
| 2.2 | Data Investigation | Bar chart of late rates by airline |
| 2.3 | Data Investigation | The two weekly means in a line graph |
| 2.4 | Communicating Results | A display labeled with the wrong measure misleads; label it |
| 3.1 | Data Investigation | Center of both measures; which describes a typical flight |
| 3.2 | Data Investigation | Spread; the coefficient of variation needs a true zero |
| 3.3 | Data Investigation | Outliers on one measure and not the other |
| 4.2 | Data Analysis | An analyst's prediction from mutually exclusive outcomes |
| 4.3 | Communicating Results | Conditional probability, independence, the decision, and whether the figure tells the whole picture |

## Building a new arc

1. Pick a dataset whose decision depends on the analysis (backbone holds). Say
   whether it is a sample or a census; a census thread has no inference.
2. List the lessons the dataset can honestly support across chapters, with the
   book's lesson titles from `beg4_toc.json`.
3. Give each lesson a main stage and list the bullets its steps will meet. Confirm
   every stage is reached; start with the research question; end on Communicating
   Results with the decision and the whole-picture check.
4. Order CaseSort by stage, then section. Write `_build/thn_gaise_map.json` as the
   steps are built, and validate with `scripts/validate_thread.py`.
