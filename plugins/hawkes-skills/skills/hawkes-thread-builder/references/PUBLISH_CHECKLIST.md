# Thread publish checklist (Rule 14 — one clean push)

- [ ] Every section JSON passes `validate_format_b.py` (hawkes-qb-authoring).
- [ ] `validate_thread.py` PASS — GAISE coverage (Rule 0), naming, cited data.
- [ ] `lint_answers.py` reviewed; findings resolved or explicitly accepted.
- [ ] Build review done (`REVIEW_RUBRIC.md`); contradictions resolved; **JSONs approved**.
- [ ] Objectives resolved via `hawkes-qb-objectives`; `objectiveId` + `objective`
      in every JSON (new objectives harvested into the seed, not hand-coded).
- [ ] Data verified against source and cited in scenario, JSON (`realData:"Yes"`,
      `dataSource`), and the Excel (with access date).
- [ ] Files named exactly `BEG_4e_<sec>_THn.json`; saved under `Threads/THn/`.
- [ ] `BEG_4e_THn_Dataset.xlsx` built and `recalc.py` green.
- [ ] Student + Instructor Thread Guides built.
- [ ] `_build/datasets2.json` → this thread `built: true` + `gaise`; general guide rebuilt.
- [ ] TOC rows present (`sync_toc_threads.py` or interim manual append); `.bak` written.
- [ ] Commit + push; run **Publish QB library** action; confirm tracker / TOC /
      objective manager updated.
