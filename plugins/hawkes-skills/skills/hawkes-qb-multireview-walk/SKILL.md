---
name: hawkes-qb-multireview-walk
description: "Review a set of Hawkes QB questions (a lesson or a chapter) with nine independent reviewers in one walk, then one merger who writes a single conflict-free fix list for one approval. Reviewers: student in an intro stats class, math (answers, hints, feedback, Solution), platform/accessibility/display, language and voice, statistics SME, grading on every version (content gate), book alignment, adversarial student, tags (objective, field, LOD checked against the student's run). Each reviewer first writes a checklist of every rule for its role, quoted. Use for: multi-agent review, multi-reviewer walk, independent reviewers, review this lesson with agents, SME review plus student review, check objective field and LOD, review all questions in 7.1. Thread mode (TH1-TH12, Hala 2026-12-03) adds a story-arc reviewer and a guides reviewer and walks the questions in lesson order: review thread 4, multi-agent thread review, review TH4 with agents. THE one check a question gets after its build and before Elite (Hala 2026-12-05): it includes the fix batch, the content gate, Hala's sign-offs and the Learn walk after upload, and its close is the Walk mark on the QB Writer page. Triggers also: run the walk, walk 9.3, mark the walk done. Not for learn-screen widgets (hawkes-cyu-walk / hawkes-explore-walk)."
---

# Hawkes QB multi-reviewer walk

One walk, nine reviewers who never see each other's work, one merger, one approval. Built and piloted on BEG4
lesson 7.1 (2026-12-03, Hala): 12 questions, 36 fix items, no wrong key, 1 MUST ("1 hours"), 12 decisions; every
lane found something only it caught. Pilot folder: QB-source `Claude outputs/QB_multireview_pilot_7_1_2026-12-03/`.

## The process (Hala 2026-12-05, BINDING)
The walk is the ONE check after a question is built and before Elite's check. It replaces the separate math,
concept and Practice (Learn walk) marks: those checks still happen, inside the walk. Hala asks for it after the
build; it runs in this order and closes with the Walk mark on the QB Writer page.
1. **Specialist reviewers** (Step 2): each agent is loaded with its own rules (its checklist, quoted) and checks
   only its own job; none sees another's work.
2. **Merger** (Step 2): validates every finding against the written rules and the decisions (DECIDED.md), drops
   what a rule or decision settles, resolves contradictions, and writes ONE list with an exact fix for each item.
3. **One proposal, one approval** (Step 3): Hala approves; her decisions go into the walk's ledger at once.
4. **All fixes at once** (Step 4): every approved item in one batch; gate, sign-off sheets, upload list.
5. **Hala re-uploads; walk 2** (Step 5): the Learn walk checks every fix as students see it (grading, Explain
   Error, display), and the merger checks anything new against the rules and the ledger before it is proposed,
   WITH its fix, in one list. Approved fixes again go in at once, re-upload, recheck only those.
6. **Close** (Step 6): the walk is added to `tools/walk_closures.json`; Hala records it; the tracker shows it.
**The merger keeps the ledger so the walk does not drift.** DECIDED.md in the walk folder is the record of every
rule applied and every decision Hala made in this walk (approved, declined, "leave it"). Each approval is appended
to it the moment she gives it; every later check (walk 2, a recheck) reads it first. An item the ledger settles is
never proposed again; an item that contradicts the ledger goes to Hala as that conflict, not as a new finding.
**Gate status: once, at the close (Hala 2026-12-05: "I dont want to get the gate check every single message").**
Run the gate as the steps need it, but do not report its table or step list in messages along the way. Hala sees
the gate's result once, in the Step 6 close message. Before that, mention the gate only when it blocks the next step.

Fixing is done under hawkes-qb-authoring + hawkes-beg-authoring-rules, after Hala approves. Real grading,
Explain Error as Learn draws it and Try Similar are only tested live, so Step 5 is part of the walk.

## Before you start
- Check no other session is editing the same question files (list sessions; `git status` on the folder). If one is,
  review but do not fix until it is idle, and say so.
- **Scope = the WHOLE section, every question in it, walked at once (Hala 2026-12-05: "each section must be
  completed").** All of `BEG4/json writer/Chapter N/BEG_4e_N_M_*.json`: new questions, Elite's (`_elite`), RD, TB
  and CQ alike; never a subset (9.1 left RD1 out and 9.2 left CQ1_elite out, so neither section could close). A
  thread is walked as one whole folder (thread mode below). If Hala names part of a section, say the walk covers
  the whole section and include the rest.
- **Elite's questions are treated the same as ours (Hala 2026-12-05: "treat elite questions the same").** Every
  lane reviews them, their findings go in the one list, and approved fixes are applied in the same batch. They are
  not set aside as "Elite's content" or left for Elite to fix.
- Running it is Workflow-scale (about 10 agents, ~2.5M subagent tokens and ~45 minutes for 12 questions). Hala asked
  for it by name when she asks for this walk; otherwise say the cost and ask.

## Step 1: walk material (scripts, no agents)
```
python scripts/prep_walk.py "<walk folder>" "<question files or folder>"
python scripts/decided_list.py "<walk folder>" "<question files or folder>" --notes-glob "Claude outputs/BEG4_Ch7_*"
```
Walk folder: QB-source `Claude outputs/<BOOK>_<lesson>_multireview_<date>/`. prep_walk writes frozen copies + SHA,
tags.md, every version filled the way Learn fills it (with each choice's / wrong answer's Explain Error and the
general error explanation), Learn-look previews, and a full-page screenshot of version 1 with Hint and Solution
open. decided_list writes DECIDED.md (commit messages of every file, settled rulings, earlier walk/gate folders,
the approved findings of every earlier gate review.json, and an earlier Learn walk's findings marked LOGGED, NOT
DECIDED; 9.2 walk, 2026-12-05). Pass `--notes-glob` so it finds them (e.g. "Claude outputs/BEG4_9*2*").
prep_walk also writes HINTS.md (scripts/hint_table.py): every Hint on its own row (H01, H02, ...) with the
Solution's formulas and the key; the math reviewer gives each one PASS or FAIL (Hala 2026-12-07).
prep_walk also runs the voice scan (hawkes-voice-scan; Hala 2026-12-30: "yes, inside every walk") and writes its
packets to `voice/` for the voice reviewer; its findings go to the merger with the rest, on the same page. A thread's
two guides are in the packets too. If it prints VOICE SCAN FAILED, fix that before Step 2.
Then copy `references/COMMON_BRIEF.md` to the walk folder and fill every {{…}}.

## Step 2: run the review
Run `scripts/workflow.js` with the Workflow tool (scriptPath) and args
`{dir: <walk folder>, skill: <this skill folder>, label: "BEG4 lesson 7.1", count: 12, book: "BEG3 chapter 7 section 7.1 (BEG4 edition map 7.1)"}`.
- Eight reviewers run in parallel; **tags runs after the student** and gets the student's effort record, so the LOD
  check compares the stored level with how the student actually did (Hala 2026-12-03).
- Roles, lane ownership and each role's rule sources: `references/ROLES.md`. Rules every lane follows: the common
  brief (checklist first, every finding quotes a written rule, checked against DECIDED.md, one exact fix, stay in
  lane, independent).
- Reviewers RETURN their checklist and findings as text (subagents may be refused report-file writes; the pilot's
  first merge ran on nothing because of that). The merger gets all of it in its prompt.
- After the run: `python scripts/save_returns.py "<walk folder>" "<run transcript dir>/journal.jsonl"` saves
  checklist_<role>.md, findings_<role>.md, MERGED_FINDINGS.md and merged_findings.json.
- If a reviewer is missing, the log and the report say so; rerun with resumeFromRunId (finished agents come from cache).
- **Then `python scripts/check_merged.py "<walk folder>"` (BLOCKING, Hala 2026-12-05).** It counts every proposed
  "Remember ..." Explain Error text, whole quote, against the C10 limit (120); a Hint that starts "Recall" is not
  counted (Ch6 walk 2026-12-05). Label each feedback quote "EE" or put "Explain Error" in the item's screen. Exit 1 = the list is not ready: trim each failing text (the
  shortest change that keeps its meaning), update MERGED_FINDINGS.md and merged_findings.json, rerun until it passes.
  Hala never sees a list it fails. It also fails when the voice reviewer did not read every voice passage or missed the
  hidden test passages (rerun the voice lane), and when any Hint in HINTS.md has no PASS/FAIL line in
  findings_math.md (2026-12-07). Why: 8.1 item 6 was shown at "(125)", approved and applied; MERGER.md already
  said "check every fix against length limits".

## Step 3: one page, one approval
Show Hala the merged list in two parts: (A) items that follow a written rule, one line each, approved together;
(B) decisions, each with the options and your recommendation; (C) enhancements (Recommended / Optional), which
are never applied without Hala's yes. One "ok" approves A plus the recommendations in B. **Write her answer into the
ledger at once:** append to the walk folder's DECIDED.md a dated "Hala <date>: '<her words>'" block listing each
item with approved / declined / changed, and the rule each approved item follows. Name
items that change content Elite owns (they need Elite's concept read) and items that change grading (math sign-off). Also name every question whose math or
concept sign-off the batch will clear (any change to data, a key, an expression or an answer setting clears the
math sign-off; any change to the stem, a part's question or a choice clears the concept one), so Hala knows the
sign-offs come back with the fixes.

## Step 4: fix, check, commit
- **A finding in a tech block (the 9-tool Technology Instructions) is fixed in its TEMPLATE, never in the one
  question (Hala 2026-12-09, BINDING until the templates are walked in phase II).** Every static tech block is
  mapped to a template (QB-source `tools/tech_block_map.json`; the templates are listed on the QB site's Tech Block
  Template Library, `tech_block_library/index.html`). Put the item on the Step 3 page as a template change and list
  every question on that template (the library's "Used by"), since all of them change. **Every version is read
  before the change is decided (Hala 2026-12-15):** make the change in the working copy, run QB-source
  `python tools/check_tech_block_text.py --base HEAD <every question on the template>`, fix its defects, and show
  its list (every different filled sentence per changed step) with the item. 5a3d3ad8 pointed a Rguroo slot at
  JMP's column and Learn showed "tab, Replace the value ..." in 8.1.RD2 and 8.1.TB17-24. After Hala's yes: change
  the recipe in `tools/tech_block_templates.json`, rebuild the template (`make_tech_block_templates.py --only <name>
  --unlock`), re-apply it to every block on it (`align_tech_blocks.py ... --apply --only <sec.q>`), run
  `tools/check_tech_block_match.py` (must pass), rebuild the library (`tools/build_tech_block_library.py`) and
  commit them together. A wording that belongs to one question only goes in its slot (`SLOT_HAND`), never as
  literal text. See QB-source CLAUDE.md, "Tech blocks: the template is the source".
- Fix only what was approved, one script per question file that asserts each old text and keeps the file's JSON
  form (indent, ensure_ascii, no trailing newline). Parallel agents per file are fine; no two touch one file.
- Approved wording that breaks a written rule on the way in (an excluded objective verb, feedback over 120
  characters) is adjusted minimally and reported.
- **Close everything the batch can close (Hala 2026-12-05: "why you keep open items?").** Before reporting: the
  validator's C10 length check (`check_wrong_choice_length`, ERROR) passes on every file, including texts the walk
  did not touch in the questions it fixed; every gate step the batch can make PASS is made PASS (tool check
  refreshed, Question Changes rows written, fresh check run); every sign-off the batch cleared has its sheet
  prepared (method, one version worked, key) for Hala to confirm. Only steps that need a person (sign-off
  confirmation, Elite's concept reads, the Learn walk after upload) may be left, each named with what it needs.
- **Re-test every Hint the batch changed (Hala 2026-12-07, BINDING).** Run
  `python scripts/hint_table.py "<walk folder>/fixes" <fixed files> --before "<walk folder>/questions"`; it writes
  HINTS_changed.md with each changed Hint. A fresh agent that has not seen the fix list gives each one PASS or FAIL
  under the hint-level test (Step 2, math role) and writes the verdicts into that file. A FAIL is fixed before the
  batch is reported, and the report says how many changed Hints were tested. Why: the 7.2 walk replaced the steps in
  7.2.TB31 Part 1 with "Recall that a single value varies by the population standard deviation, and a sample mean
  varies by the standard error of the mean.", which picks the answer; the check after the fixes did not test it.
- Validator 0 errors on every file; the content gate on a copy (the grading reviewer's `grading/writer files`
  setup) compared with the same gate on the HEAD copies: no new FAIL except sign-offs the change itself needs.
  When a new choice text makes the practice student's calculator say "cannot-read-choice", teach the calculator the
  new text (hawkes-qb-rebuild/scripts/practice_student/topics) and commit that in hawkes-skills.
- Commit and push the question files (QB-source) and any tool change (hawkes-skills); put Hala's upload list
  ("<QB folder> | <QB question name>", one per line) on the clipboard and save it in the walk folder as well.

## Step 5: walk 2, after Hala re-uploads
- **Display agent (Hala 2026-12-11, BINDING).** One agent whose only job is display: it opens and reads EVERY
  screen of EVERY question in the section in Learn, as a student does it, with the mouse: the stem, each part,
  each choice's Explain Error, the general error explanation, the Hint and its link, every Step-By-Step step,
  the Solution to its last line, every tool tab of every technology block (each one clicked), every route switch
  (conservative/Welch), Copy Data, and the Correct Answer box. After each click it checks the page did not move
  and nothing went blank, then reads what is shown for display defects (blanks, overlap, broken math, a table or
  figure off its house form, text cut off). It judges nothing else. Its log lists every screen opened, so a
  screen not opened is visible as a gap; the walk does not close with one. Why: the 9.2 walk switched RD2's tool
  cards by script, never clicked a tab, and passed; a click scrolled the whole page to the footer (the F1
  keyboard change of 2026-12-10 left the hidden tab radios far from their tabs, in 105 templates).
- **Run the QB Chapter Runner first (Hala 2026-12-21)** on the walked section (hawkes-qb-rebuild "The live student
  walk"): every seed, version and answer graded, Explain Error, Hint, Solution, blanks, and every tech block panel's
  text and width. Check each finding against the writer file before calling it a fault, put the report in the gate's
  `live_walk.json` "runner" (the "Learn walk after the upload" row needs it from 2026-12-21), and propose a fix for
  each real one. The walk by hand below then covers the look, the clicks and speech; it does not re-grade every
  version.
- **Before Elite reviews a chapter,** run the runner on the whole chapter folder (Ch8, 2026-12-21: 47 questions,
  15,225 checks). **After any upload or deploy**, run it on the questions that changed (the filter box takes a name).
- Open every question with **Go To Problem**, Any QB Question (steps: hawkes-qb-rebuild "The live student walk"; Hala
  2026-12-20). It opens any uploaded question by name, assigned or not, so "could not reach it" is not a reason to
  leave a question unwalked.
- Fresh Learn practice (exit without saving, start again; a practice keeps the versions it served). Walk every
  question the batch changed: each fixed part, a wrong answer per changed feedback, the key credited, both routes
  where there are two, and a screenshot of every changed part compared with the book's form (display rules in
  Thread mode below apply to every walk).
- Every new item goes through the merger's check first: the written rule it breaks, the ledger, the file history.
  Settled items are logged as SETTLED with their rule; the rest go to Hala in ONE list, each with its fix. Approved
  fixes go in at once (Step 4 rules), Hala re-uploads, and only those are rechecked.
- Record the walk in the gate (`live_walk.json`) and the walk log, then rerun the gate on the gate copy:
  `python <hawkes-qb-rebuild>/scripts/content_gate/gate.py run "<walk folder>/fixes/gate_after/writer files"`
  (`run`, not `status`: `status` reads the old report and marks it STALE). Its "Learn walk after the upload" row must
  read PASS. Then commit.

## Step 6: close and mark the tracker
**No outstanding items (Hala 2026-12-05: "I already said no outstanding items").** The walk is closed only when
EVERY question in the section is walked, every approved fix is on screen in Learn, and nothing proposed is
waiting; the only step left may be Elite's concept read. A question not reached, a fix not landed, or a question
changed after its walk is not a leftover to report: walk it, fix it, recheck it, then close. Then:
- **Whole section clean before it goes to Elite (Hala 2026-12-08: "our goal is to get questions pass Elite
  reviews on its own").** Run `validate_format_b.py` and `tech_card_prose.py` on EVERY question file of the
  section, not only the files the batch touched, and fix every finding to 0 errors and 0 prose findings. The
  commit gate blocks only what a commit adds, so old findings stay unless this step clears them: on 2026-12-08
  four Ch7 files still carried C10 feedback-length errors from before, and 7.2.RD1/RD2 reached Elite with a JMP
  label and Excel cell text no check looked at. A finding is fixed, never listed as open (validator-flags rule).
- **Quick voice check before Elite (Hala 2026-12-30).** `python <hawkes-voice-scan>/scripts/voice_check.py "<walk folder>"
  --accept` (add `--declined P012 ...` for a change Hala declined), then `voice_scan.py quick --files "<the section's
  files>"` must end with 0 passages to fix. What it lists slipped in with the fixes: fix it. Before Elite reviews a
  chapter, run `quick --chapter N`. A chapter walked before 2026-12-31 has not had the readers: run one full scan first.
- **Commit the walk folder (Hala 2026-12-07).** The whole walk folder (checklists, findings, HINTS.md,
  HINTS_changed.md, MERGED_FINDINGS.md, DECIDED.md, fixes) is committed to QB-source with the close, so a later
  question about what the walk checked can be answered from the record. The 7.2 and 7.3 walk folders were never
  committed and are lost.
- Add an entry to QB-source `tools/walk_closures.json` (lesson, walk folder, closed date, the closing commit,
  a one-line summary, every question file walked) and commit it.
- **Ask in the session, with a button (Hala 2026-12-05: "show here in the session the button I need to click";
  never point her to a file to open).** The close message ends with one question and a button ("Record the walk").
  Her click is her approval: then run `tools/math_signoff.py walk <files> --by Hala --run "<walk folder>"
  --date <closed> --as-of <close_commit> --note "approved by Hala in the Claude session"` for that walk only,
  rebuild the page (`python build_library.py`), commit `math_signoff.json` and `index.html`, push, and deploy
  (beg-evaluation `update.ps1`). **When beg-evaluation's `git status` shows other changes** (another session's
  work), do not run `update.ps1`: it commits everything. Move only the qb-writer pointer:
  `git -C qb-writer checkout main && git -C qb-writer pull --ff-only origin main`, then
  `git add qb-writer && git commit -m "..." -- qb-writer && git push`, and check `git ls-tree HEAD qb-writer`
  shows the new QB-source commit (2026-12-05, 9.1.RD1 close). Never record without her click. (`tools/Record walks (double-click me).pyw`
  does the same for her outside a session.)
- The walk_closures.json entry lists EVERY question file of the section (check with a glob before adding it).
  **Finish walk** (only the questions changed after the section's walk or never walked, e.g. 7.2/9.2 finish and
  9.1.RD1, 2026-12-05): the entry lists only the files that walk covered; the section's earlier entry covers the
  rest. Before closing, check every file of the section reads `ok` with `math_signoff.walk_status` once the new
  walk is recorded.
- The page shows each question its own mark (Hala 2026-12-22 "Yes, per question"; replaces the whole-section mark of
  2026-12-05): a check mark when it is walked and unchanged since, an arrow "Changed after its walk" when it was edited
  later, nothing when it was never walked. "Approved (needs sync)" still waits for the whole section: every question
  walked and unchanged. **Before any fix to walked questions, tell Hala which walk marks it will clear** and that they
  need a recheck; 68 questions in Ch3, 6, 7 and 8 lost theirs to later fixes without a word to her.

## Thread mode (TH1-TH12)
Piloted on TH10 (2026-12-03, QB-source `Claude outputs/TH10_multiagent_2026-12-03/`; fixes a847911f). A thread is
one investigation told across lessons, so the review adds what a lesson walk cannot see.
- **Scope:** the whole thread folder `BEG4/json writer/Threads/THn/` (every BEG_4e_*_THn.json, the two guides, the
  dataset workbook, the GAISE map, `_build/`). Walk folder: `Claude outputs/THn_multireview_<date>/`.
- **Step 1:**
  ```
  python scripts/prep_walk.py "<walk folder>" "<thread folder>" --thread "<thread folder>"
  python scripts/decided_list.py "<walk folder>" "<thread folder>" --thread "<thread folder>"
  ```
  `--thread` orders the questions by lesson (1.1 before 10.1), and writes `thread/`: ORDER.md (lesson order), the
  two guides as text, the arc file and GAISE map from `_build/`, the dataset workbook's sheets (summary sheets in
  full, the record sheet's first rows) and `checks.txt` (QB-source `tools/check_thread_arc.py` and
  hawkes-thread-builder `validate_thread.py` output). decided_list adds the guides' and builders' commit history and
  every earlier `Claude outputs/THn_*` folder. **Put the thread's earlier review/decision file in the brief by
  name** (TH10: `TH10_review_2026-12-02/TH10_findings.md`); in the pilot, lanes re-raised items it had settled.
- **Step 2:** run workflow.js with `mode: "thread"` and `label: "BEG4 Thread 10 (TH10)"`. It adds two lanes, 11 in
  all: **arc** (the story across lessons) and **guides** (Student and Instructor Guide, dataset workbook, GAISE map
  against the questions). The student works the questions in lesson order and records where the story breaks.
- **Learn shuffles practice questions 4 onward** (TH10, 2026-12-03). The review reads in lesson order. The student
  also notes any question that does not stand on its own when met out of order (each must restate what it needs),
  and the Student Guide asks students to work in lesson order.
- **The live Learn walk** of the lesson the thread is assigned to (TH10: 10.5) is still the hawkes-qb-rebuild live
  walk, run in the session's Chrome tab. In the pilot the student agent ran it and saved text and HTML of every page
  (`walk/`); the lanes then checked what Learn served (phase B). Do it when Hala asks for a live walk; say the cost.
- **One review, one fix batch, one check (Hala 2026-12-03, BINDING).** The comprehensive review (the multi-reviewer walk, with its student read) happens ONCE. All its findings are fixed in ONE batch. The live Learn walk after that batch is the ONE check: it confirms the fixes landed, every key is credited, Explain Error shows, both routes get full credit and nothing is blank on screen. **Every walk ALWAYS looks for display issues, most of all where the question changed (Hala 2026-12-05).** For each changed question, take a screenshot of every changed part (stem, tables, figures, choices, Hint, Explain Error, Solution) as Learn draws it and look at it before passing it. **Display means the LOOK, not only blanks:** every table, plot and figure on screen is compared with the form the book draws (a stem-and-leaf plot: leaves spaced and aligned left beside the stem line; a table: header row, alignment, caption) and with any written house form; a fix that changed a display is checked for how it now looks, not only for the defect it fixed. 9.1.TB5: the walk confirmed the leaves were spaced and passed centered leaves, which no stem-and-leaf plot has. It does NOT redo the student read. **After the check, propose (Hala 2026-12-05, BINDING; replaces "never a new fix round").** The whole flow: all agents walk; the merger checks and proposes; Hala approves; every approved fix is applied at once; the Learn walk checks the fixes; THEN any issue still open is checked and, if it needs a fix, proposed to Hala with the fix. The walk never ends with a bare log. Its report has two lists, each line with its fix and an offer to do it: (1) **failed checks**: a fix not on screen, a key not credited, an Explain Error missing, something blank, or a part or question the walk could not reach (with how to reach it); (2) **new issues that break a written rule** (after the rule check below). Only a new item a rule or past decision settles is logged, as SETTLED with that rule; the walk does not redo the student read or invent issues (TH9). 9.1 walk 2026-12-05: TB5's leaves still ran together, RD2's Part 2 Solution was not opened and CQ1_elite was not walked; all three were logged with no fix, which is wrong. Hala on TH9: "its supposed to be one comprehensive walk, a fix and one walk to make sure those issues are fixed not make up new issues". Brief the walk agent with this scope. Each new item is first checked against the rules, DECIDED.md and the file history like a merger finding; an item a rule or decision settles is logged as SETTLED with its rule (hawkes-qb-rebuild "The live student walk", Hala 2026-12-05).
- **Step 4 for threads:** fix in the thread's builders (`_build/build_thn_questions.py`, `thn_qb_core.py`,
  `thn_tech.py`, `thn_guide_content.py`), never in the JSONs by hand; rebuild the questions, the guides (TH2
  prototypes) and the workbook; `tools/check_thread_arc.py n` PASS and validator 0 errors on every question; a
  question fix that changes a key, a wording the guides quote, or a number carries to both guides in the same commit.
  Upload list: "<QB folder exactly as QB shows it> | BEG 4e x.y.THn" (thread folders are "BEG4 Thread n: <title>"; TH9 is "BEG4 Thread 9; A Matter of Heart"; never guess it).

## What the pilot taught (keep)
- Most dropped findings were decisions a reviewer had not seen -> DECIDED.md for every lane.
- 9.2 (2026-12-11): DECIDED.md also over-drops. CQ3 Parts 2-3 were a copy-the-endpoint giveaway created by an
  approved wording fix; two lanes dropped it as "decided" and tags passed them as "Interpret". Now: a decision
  settles only what it ruled on (brief, merger), the adversary asks whether each part can be answered without the
  skill, and tags checks that each part requires the objective's skill.
- Voice and student overlapped most -> lane ownership table; wording rules belong to voice.
- Several proposed feedback texts ran over the length limit -> every fix carries its character count.
- Written rules that disagree (closer period inside vs outside the quote; GEE with or without values; correct option
  "never longest" vs "half the versions") go to Hala as rule-source conflicts, fixed in the skills.
- A figure-format change (numbers as MathML) silently blinded a gate calculator; the grading lane catches that, so
  keep it even when it finds no wrong key.
- Ch7 hints (2026-12-07): 11 Hints in 9 questions broke the hint rule after the 7.1 and 7.2 walks. Two had been
  found by reviewers and dropped as "passed an earlier audit"; one was put in by the walk's own fix; the rest no
  lane was made to read. Hence: no pass carries over (MERGER.md), every Hint gets a verdict (HINTS.md, blocking),
  every changed Hint is re-tested (Step 4), and the walk folder is committed.
- Hint completeness (2026-12-14): the hint test read the Hint's words (giveaways, level) and only the Solution's
  formulas, so a Hint that left out the condition the Solution checks (np >= 10, n(1 - p) >= 10) passed. Elite found
  it on 7.3.RD1; 8 more Hints had the same gap. Hence: HINTS.md shows the whole Solution and the math reviewer lists
  what it uses and checks each piece is in the Hint (ROLES.md math, Test 1).
- TH10: the four lanes were complementary and agreement across lanes was a strong signal; a merged sentence was
  wrong for its question (intervals named in a lesson with none), so the merger checks each fix against the
  question it lands in; the closer rule (7c) had been dropped as "no rule" in an earlier walk, so DECIDED.md is
  checked against the rule sources, not only trusted.
