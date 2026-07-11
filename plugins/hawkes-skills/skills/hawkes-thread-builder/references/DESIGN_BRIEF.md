# Per-question design brief (gate 9 — approve the arc in one pass)

Before authoring any JSON, emit one short brief per planned question and get the
author's sign-off on the whole arc at once. This is what prevents the most
expensive rework: discovering mid-build that the process doesn't fit.

For each section produce:

- **Section & GAISE stage** — e.g. §9.3, Analyze (Aggregate).
- **Purpose** — the one thing this question is for; for the final question, the
  decision it delivers.
- **Procedure** — the exact statistical method (e.g. paired-t CI for the mean
  difference, df = n−1).
- **Conditions** — the method's conditions and why the data meets them
  (`CONDITIONS.md`); note the variable type.
- **Computed result** — the answer at displayed precision (from
  `precompute_thread.py`), and confirmation it is **non-degenerate** (inference
  is load-bearing: the data don't answer by inspection; the test resolves the
  way the narrative needs).
- **Answer type & steps** — MC/FR, number of steps, where the purpose lands.

Sign-off on all briefs = gate 9 passed. Only then author the JSONs.
