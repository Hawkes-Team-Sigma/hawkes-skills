# Thread publish checklist (Rule 14 — one clean push)

- [ ] Every section JSON passes `validate_format_b.py` (hawkes-qb-authoring).
- [ ] `validate_thread.py` PASS — GAISE coverage (Rule 0), naming, cited data.
- [ ] `lint_answers.py` reviewed; findings resolved or explicitly accepted.
- [ ] Build review done (`REVIEW_RUBRIC.md`); contradictions resolved; **JSONs approved**.
- [ ] **Instructor read and student read** (`GUIDE_RULES.md` §7) run by separate readers
      on the finished guides and questions; every finding resolved; re-run clean.
- [ ] Objectives resolved via `hawkes-qb-objectives`; `objectiveId` + `objective`
      in every JSON (new objectives harvested into the seed, not hand-coded).
- [ ] Data verified against source and cited in scenario, JSON (`realData:"Yes"`,
      `dataSource`), and the Excel (with access date).
- [ ] Files named exactly `BEG_4e_<sec>_THn.json`; saved under `Threads/THn/`.
- [ ] `BEG_4e_THn_Dataset.xlsx` built and `recalc.py` green; lesson map, tab titles
      and column labels match the current lessons; every frequency column sums to its
      stated total (each column checked separately).
- [ ] Student + Instructor Thread Guides built to `GUIDE_RULES.md`; text compared with
      the previous build; guides, questions, workbook and interactive agree (§5).
- [ ] `_build/datasets2.json` → this thread `built: true` + `gaise`; general guide rebuilt.
- [ ] TOC rows present (`sync_toc_threads.py` or interim manual append); `.bak` written.
- [ ] Commit + push; run **Publish QB library** action; confirm tracker / TOC /
      objective manager updated.
- [ ] **Read every saved file back from the author's computer** and compare it with the
      final copy before reporting it done. A re-save under the same name has delivered
      an older copy without any error (TH7, 2026-10-02); save each new version under a
      fresh transfer name.
- [ ] When a question's step count changed, the QB editor has the same number of steps
      **before** the file is loaded; the writer fills only steps that already exist.
- [ ] Guides + Excel also copied to the SharePoint synced folder (see SKILL.md).
