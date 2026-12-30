# QB multi-reviewer walk: common brief ({{LABEL}}, {{DATE}})

Copy this file to the walk folder as COMMON_BRIEF.md and fill every {{…}}.

You are one of {{REVIEWER_COUNT}} independent reviewers of the same {{COUNT}} Question Bank questions ({{LABEL}}). One merger
reads all nine reports afterwards.

## Read-only
Never edit, move or commit anything. Never edit the question files. Return your checklist and findings as text in
your structured result (subagents may not be allowed to write report files; the orchestrator saves them).
Scratch work (scripts, copies) goes in `{{WALK}}\work_<role>\`.

## The walk material (the same for every reviewer)
- `questions\*.json`: frozen copies of the writer (Format B) JSONs, the source of truth for settings, answers,
  feedback, tolerance, DecimalAccuracy, objective, field, difficulty. `questions\SHA256.txt` ties the review to them.
- `tags.md`: objective, field, difficulty, versions and parts per question.
- `student_view\<name>.txt`: EVERY version filled the way Learn's server fills it: stem, part question, key, each
  choice or free-response wrong answer with its Explain Error, the general error explanation, Hint, Step-By-Step,
  Solution. Search it for version-specific problems.
- `student_view\<name>.json`: the same as HTML (MathML intact) for markup checks.
- `preview\<name>_all.html`, `_v1.html`: the Learn-look page (Learn's CSS, MathJax 4.1.0, Learn's page scripts).
- `shots\<name>_v1.png` (+ `.txt`, the rendered innerText with the assistive MathML twin): version 1 with Hint and
  Solution opened.
- `voice\packet_*.md`: passages for the voice reviewer only; other reviewers do not open `voice\`.
- `DECIDED.md`: everything already decided (commit messages, settled rulings, earlier walk/gate/note folders).
- Not in the material: live Learn grading, Explain Error as Learn draws it, Try Similar, choice shuffling. Grading is
  covered by the grading reviewer running the content gate on copies. {{LIVE_WALK_NOTE}}
- Repo source: `{{SOURCE_FOLDER}}` (read only). Book: {{BOOK}}.
- Thread mode only (delete otherwise): `thread\` holds ORDER.md (read the questions in this order), the guides as
  text, the arc file, the GAISE map, the dataset workbook summary and checks.txt. The thread's earlier review and its
  decisions: {{THREAD_DECISIONS_FILE}} (read it with DECIDED.md). Learn shuffles practice questions 4 onward, so each
  question must stand on its own.

## Decisions already made
Read `DECIDED.md` before reviewing. A finding that re-raises a decided or declined item, or reverses a decision, is
dropped. **A decision settles only what it ruled on (Hala 2026-12-11, BINDING).** "CQ3 blank order stated" approved
WORDING; it did not rule that the part is worth asking. Never drop as decided: a giveaway, a part that can be
answered without the skill (copied from the page, the question says which value goes where), or a problem that an
earlier approved fix created. Report those as findings and quote the decision beside them, so Hala sees what changed.
Why: the 9.2 walk of 2026-12-11 dropped CQ3 Parts 2-3 twice (student, adversary) as "decided in fab878b2", though
the 12-04 fix had made them a copy-the-endpoint giveaway. Hala's standing rules: memory folder `C:\Users\hassaf\.claude\projects\C--Users-hassaf-GitHub-QB-source\memory\`
(index MEMORY.md); read every memory your role names and any other the index shows applies.

## Rule sources (load what your role needs; list each in your checklist)
- Skills: `C:\Users\hassaf\GitHub\hawkes-skills\plugins\hawkes-skills\skills\`: hawkes-beg-authoring-rules
  (SKILL.md, references\, scripts\validate_format_b.py, scripts\settled_rules.py), hawkes-qb-authoring,
  hawkes-qb-tech-answers, hawkes-qb-method-blocks, hawkes-qb-objectives, hawkes-tool-availability-note,
  hawkes-widget-accessibility, hawkes-qb-rebuild (walk + gate), qb-question-review (reference\review_rubric.md).
- Rule registry: `...\plugins\hawkes-skills\RULES.json` and `RULE_COVERAGE.md` (when two documents disagree, the
  registry names the winner; if it does not, report the conflict as a process note, not a finding).
- Team rules: `C:\Users\hassaf\GitHub\hawkes-skills\content_overrides\hawkes-beg-authoring-rules\references\TEAM_CONTENT_RULES.md`
- Citation format (no older rule; Hala 2026-12-03): `Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).`
  (hawkes-beg-authoring-rules "Source line format"). Applies to every real-data source line.
- Book: BEG3 chapter PDFs `C:\Users\hassaf\Desktop\Book chapters\BEG3\` (`pdftotext -layout`); BEG4 changes in
  `C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\edition-map\`.

## Binding process
1. **Phase A, checklist first.** Before reviewing, write your checklist: every rule for your role, QUOTED, with
   file + section, numbered, plus the RULES.json entries that belong to your role. A rule source you were told to
   load and did not is a failure.
2. **Every finding must** quote the exact written rule it breaks (checklist number + quote + source); be checked
   against DECIDED.md; name what the student sees (question, part, version(s), screen: stem / choices / Explain Error /
   general error explanation / Hint / Step-By-Step / Solution / tech card / figure); give ONE concrete fix (exact
   new text or setting, with its rendered character count when it is feedback or a choice). No written rule ->
   "Dropped (no rule)" with the reason. Exception: student and sme may raise NO-RULE / JUDGMENT items (Hala decides).
3. Every visual oddity is a finding, never a side note.
4. Real issues only. Severity: MUST (wrong answer/key, wrong statistics, broken display, giveaway, a rule break a
   student would notice) / SHOULD (rule break, minor) / NIT.
5. **Stay in your lane** (lane table in ROLES.md). Other lanes' issues go under "Cross-lane notes", one line each.
6. **Independent:** never read another reviewer's output.

## Output (returned as text)
- checklist: numbered quoted rules.
- findings: a table `ID | Question | Part | Version(s) | Screen | What the student sees (quote) | Rule (# + quote +
  source) | Fix (exact) | Severity`, then "Dropped (no rule)", "Cross-lane notes", "What I could not check".
  IDs `<ROLE>-<n>`.
