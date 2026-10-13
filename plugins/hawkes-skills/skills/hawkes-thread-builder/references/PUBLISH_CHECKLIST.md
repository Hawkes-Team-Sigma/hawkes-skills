# Thread publish checklist (Rule 14 — one clean push)

- [ ] Every section JSON passes both `validate_format_b.py` checks: hawkes-qb-authoring
      (structural) and hawkes-beg-authoring-rules (house rules, the one that gates delivery).
- [ ] `validate_thread.py` PASS — all five 2026 GAISE stages reached (Rule 0, read from
      `_build/thn_gaise_map.json`), map matches the questions, naming, cited data.
- [ ] GAISE map page builds clean (`python build_thread_gaise_maps.py`): no "Not mapped
      yet", no stale step numbers; each question's `gaise` = its map main stage.
- [ ] `lint_answers.py` clean on every new or changed step (rule 30); older findings
      resolved or explicitly accepted.
- [ ] Every added step was approved as wording by the author before it was built
      (rule 28); step references renumbered after any insert (rule 31).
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
- [ ] `_build/datasets2.json` current for this thread: `status`/`built`, `secs`, `count`,
      `chrange`, `gaise`, `emoji`, `name`, `teaser`, `field`, `src`, `why` (matches the
      general guide).
- [ ] General Threads Instructor Guide updated with `update_general_guide.py`, starting
      from the newest SharePoint copy; rendered and checked; repo copy saved; file sent
      to the author to upload. Never rebuilt with `build_general_guide.js` (retired).
- [ ] Tracker links: `THREAD_FOLDER` has the thread's SharePoint folder; any file the
      author replaced on SharePoint has its new link in `DOC_LINK_OVERRIDE`.
- [ ] `python build_library.py` run and `index.html` committed (thread docs, GAISE Map
      badge).
- [ ] TOC rows present and relabeled (`python sync_toc_threads.py --write`); `.bak` written.
- [ ] Commit to main (the author pushes QB-source, and beg-evaluation if its scripts
      changed, in GitHub Desktop); confirm tracker / TOC / objective manager / BEG4
      Showcase (stage ribbon, lesson count) updated after the deploy.
- [ ] **Read every saved file back from the author's computer** and compare it with the
      final copy before reporting it done. A re-save under the same name has delivered
      an older copy without any error (TH7, 2026-10-02); save each new version under a
      fresh transfer name.
- [ ] When a question's step count changed, the QB editor has the same number of steps
      **before** the file is loaded; the writer fills only steps that already exist.
- [ ] Guides + Excel handed to the author to upload to the thread's SharePoint folder
      (this session cannot reach SharePoint); new file links recorded (SKILL.md
      *SharePoint links*).
