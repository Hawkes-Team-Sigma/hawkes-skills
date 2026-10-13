# Per-question design brief (gate 9 — approve the arc in one pass)

Before authoring any JSON, emit one short brief per planned question and get the
author's sign-off on the whole arc at once. This is what prevents the most
expensive rework: discovering mid-build that the process doesn't fit.

For each section produce:

- **Section & GAISE stage** — the main stage from the 2026 GAISE College Report and
  the bullet each step meets, e.g. §4.3, Communicating Results (main); Step 2 Data
  Analysis "develop hypotheses"; Step 8 "consider if results have fully answered".
- **Purpose** — the one thing this question is for; for the final question, the
  decision it delivers.
- **Procedure** — the exact statistical method (e.g. paired-t CI for the mean
  difference, df = n−1; for a census thread, the descriptive method and no
  inference).
- **Conditions** — the method's conditions and why the data meets them
  (`CONDITIONS.md`); note the variable type.
- **Computed result** — the answer at displayed precision (from
  `precompute_thread.py` for t procedures; otherwise, as for a census thread, from
  live formulas on the full records in the dataset workbook), and confirmation it is **non-degenerate** (inference
  is load-bearing: the data don't answer by inspection; the test resolves the
  way the narrative needs. For a census thread: the summaries disagree and only the
  analysis shows which one the decision may use).
- **Added to reach a GAISE bullet?** — if so, the book lesson and wording it uses,
  and how it ties to the hook and decision (rule 28).
- **Answer type & steps** — MC/FR, number of steps, where the purpose lands.

Sign-off on all briefs = gate 9 passed. Only then author the JSONs.
