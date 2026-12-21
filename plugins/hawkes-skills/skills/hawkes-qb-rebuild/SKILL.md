---
name: hawkes-qb-rebuild
description: >
  Rebuild and modernize a deployed Hawkes stat question (BEG3, DBS2, DIS4) for the
  Question Bank Enhancement: a code-based case rebuilt as a QB question, or a QB
  question fixed and updated. Use whenever someone says "rebuild lesson 1.2",
  "rebuild case 7", "fix the logged issues in 9.2", "modernize these questions",
  "start from the scrape", "check the three books", "log it on Question Changes",
  "update the tracker", "run the practice student", "check every version is graded
  right", or "make the bulk upload for this lesson". It is the
  step-by-step driver for the rebuild; it composes hawkes-qb-authoring,
  hawkes-beg-authoring-rules, hawkes-qb-objectives, hawkes-qb-method-blocks,
  hawkes-qb-tech-answers and hawkes-qb-bulk-upload, and keeps the tracker and the
  Question Changes page current so every helper works the same way.
---

# Hawkes QB Rebuild (Question Bank Enhancement)

The driver for rebuilding deployed BEG3 / DBS2 / DIS4 questions. It does not repeat
the house rules; it says **which skill owns each rule and in what order to work**.
Load these alongside it: `hawkes-qb-authoring`, `hawkes-beg-authoring-rules`
(rules + validator), `hawkes-qb-objectives`, and, when a step has a lookup or a
computed answer, `hawkes-qb-method-blocks` and `hawkes-qb-tech-answers`.

## One chapter at once, closed for good (Hala, 2026-12-02, BINDING)

Run ONE chapter (or lesson) at once, start to finish, then close it for good before the next
starts. No rounds, no bouncing between chapters, and never call a chapter finished unless it is closed.
On BEG4 the walks of Ch2/3/4/6 (2026-11-24 to 12-01) checked only changed text, the work moved on to
Ch8, Ch9 and Ch5, and 126 questions came back; Hala: "you made it look like we scrapped a chapter
and started a next", "why do you keep bouncing".

A chapter is **closed** only when every question the rebuild changed in it has: the gate PASS, one
full Learn walk (every screen: question, each wrong-answer feedback tried, Hint, Step-By-Step,
Solution, every step's key, with the student review), every finding fixed and re-walked, and a
Practice mark. Questions the rebuild did not change need nothing: never list them as open work (a raw
`practice_status` count of a chapter folder mixes them in; count only the gate folder's changed files).
A walk that checks only the changed text, or skips a screen, is not a walk. Hala's stops, per chapter:
1. one upload of the whole chapter;
2. ONE page with every finding of the walk and the review, before/after and the fix; one approval;
3. one upload of the fixed questions (Claude re-walks only those);
4. ONE window recording the review, sign-offs and Practice marks for the whole chapter.
A later whole-book edit that touches a closed chapter re-opens it: say so, and close it again
before anything else.

## The content gate (author, 2026-11-17, BINDING)

Nothing is "fixed", "done" or "ready to upload" until the **content gate** passes for
every question in the folder. This applies to every job that changes question files: a
rebuild, a ticket fix, a sweep, a custom folder for a school. It exists because a 56-question
fix (DIS 4e, Arkansas Tech, 2026-11-12/17) was reported "fixed" on spot checks, one Learn
version per question and validator counts, and shipped wrong keys, a choice reading "$7.2"
where the value was $325, and true distractors. The validator checks format, never truth.

1. **Every topic has a calculator.** Before checking, every answer screen must be covered by a
   practice-student topic (`scripts/practice_student/topics/`, auto-registered via
   `TOPIC_NAMES`). If a topic has none, build it first, from the book's method, computing from
   the inputs the student sees, never from the key. "Not checked by a calculator" is a FAIL.
2. **Run the gate:** `python scripts/content_gate/gate.py run <writer folder>`, with the specs
   in `<folder>/_content_gate/specs/*.json`. It runs the practice student on every version
   (every right route, every wrong answer, every multiple-choice key and distractor judged
   true/false), the house validator, and generic checks (unfilled references, a wrong answer
   equal to a right one, two wrong answers with the same value and different feedback). It
   writes `<folder>/_content_gate/report.json` and `report.md`, tied to each file's SHA-256.
2b. **A rebuild's concept reads may happen in the Learn walk** (Hala 2026-11-19). With
   `{"concept_at_walk": true}` in `<folder>/_content_gate/config.json`, a missing concept sign-off no
   longer blocks the test upload; the step "Concept reads" blocks replacing the live questions
   instead. Math sign-offs still block the upload. Record each read during the walk:
   `signoff.py concept <file> --scenarios-read N --by Hala`.
2a. **Student data first (2026-11-19, BINDING).** The gate's first step fails while any
   question the student data marks tricky has no design review decided by a person
   (`<folder>/_content_gate/design_review.json`, written by `scripts/student_data.py record`;
   see "Student data: the design review"). It reads QB-source `tools/lod_analysis.json`
   (config.json `qb_source`, `HAWKES_QB_SOURCE`, or the QB-source folder above the files).
3. **Exceptions only with an approver.** A finding that is right to keep goes in
   `<folder>/_content_gate/exceptions.json` as `{question, source, match, reason,
   approved_by, date}`; without `approved_by` it still fails. Propose each one to the author.
4. **Key changes are listed and justified.** `python scripts/content_gate/key_changes.py
   <original folder> <current folder> -o <folder>/_content_gate/key_changes.md` lists every
   change to what is graded. Each change needs a reason and a rule source (book page or house
   rule) before upload; show the list to the author.
4a. **A person signs off every changed method (2026-11-17, BINDING).** The gate compares each
   question with the baseline, the copy students use now (`<folder>/_content_gate/config.json`
   `{"baseline": "<folder>"}`; no baseline means a new question and every part needs it). Every
   part whose grading changed (correct answers, their number, DecimalAccuracy, Tolerance, a new
   part) FAILS until `<folder>/_content_gate/signoffs.json` holds a current sign-off by a person,
   recorded with `scripts/content_gate/signoff.py` (bundled copy of QB-source
   `tools/math_signoff.py`), run with `MATH_SIGNOFF_STORE=<folder>/_content_gate/signoffs.json`:
   math, `signoff.py add <file> --iter N --hand 1=<answer> --by <name> --method-ok`, only after
   the person approved the method card and worked version N themself (the most extreme one;
   never show them its key first); concept, `signoff.py concept <file> --scenarios-read N --by
   <name> --keys-ok`. Dropped versions alone need none. Any later change to the data, answers or
   settings makes it "redo". A record by Claude never counts, no exception covers a missing
   sign-off, and Claude never records one from its own work. Ask for the method approval BEFORE
   the fixes (moment 1), the hand check after the gate's other checks pass (moment 2).
4b. **Every workflow step is a gate step (gate 1.2, 2026-11-17, BINDING).** `gate.py run` ends with a
   status table: checks, sign-off, tool check, independent review, Question Changes rows (upload stage)
   and the Learn walk (live stage), each PASS / FAIL / NOT RUN; NOT RUN is FAIL. The Learn walk records, per
   question, a right answer, a mistake, every accepted route, and **display**: every number and sign of one
   version's stem and Solution read on screen, with no gap where a value belongs (2026-11-18: words, `27{,}000`,
   sums and `=`/`≈` cells held in `<mtext>` came out blank after a bulk upload; see hawkes-qb-bulk-upload). Evidence files in
   `_content_gate/` (`tool_check.json`, `review.json`, `live_walk.json`, formats in
   `scripts/content_gate/steps.py`) are tied to each file's SHA-256, so a fix makes them stale and the
   step is run again. A review finding passes only when fixed and re-reviewed, or approved by a person.
   `gate.py status <folder>` prints the table; `gate.py verify <folder> [--stage live]` is what builds
   and replacing live call. **Before saying anything is done, ready, fixed or next, paste the status
   table**; QB-source hooks (`tools/content_gate_hook.py`, `.claude/settings.local.json`, active folders
   in `.claude/content_gate_active.txt`) put it in front of Claude on every message and block a reply
   that claims ready/fixed/upload/done without it.
4c. **Math through the Expression Builder fails the gate (2026-11-17).** `scripts/content_gate/mathcheck.py`:
   the validator's math warnings (numbers or operators left in prose, sub/superscripts typed as HTML, short forms
   as letters, untagged single letters, maths as plain text, numeric columns raw in prose) are gate failures, not
   warnings; plus two checks the validator cannot make because it reads the template: a version's numeric cell
   placed straight into prose (54000 with no comma), and a cell holding a sum or sign as a direct child of a
   fraction, power, subscript or root (Learn splits it and MathJax prints "mfrac" in yellow; group it with
   `{...}` / `<mrow>`). Also failures: a TEXT cell with a plain number in it ("13 patients"; put the number
   in MathML inside the cell); a cell holding a LaTeX command (`6\text{, }16`) used inside an expression,
   which Learn shows BLANK (a plain subscript cell such as `Q_{3}` renders fine); a value's unit typed as
   text after the value (`@Expression[4]&nbsp;percent`: build it into the expression with
   `\unitapplication\unit{percent}`); a calculation line whose shown numbers do not give the shown result
   (recompute the cells from the values shown); and "=" before a value that is rounded (use "≈"; when
   some versions are exact and some rounded, a per-version sign cell shown as `<mo>@Variable…</mo>`).
   "degrees" of freedom is not a unit and is not flagged. Numbers in ordinals, Part/Step/Table labels,
   `<samp>` code, graph settings, SVG and figure descriptions are exempt.
5. **Builds refuse without it.** `make_bulk.js` (hawkes-qb-bulk-upload) runs
   `gate.py verify` and writes no file unless the report is fresh and PASS; the only way past is
   `--gate-override "<reason>"`, which is printed and saved next to the output. Writer files are
   handed over only with a fresh PASS report in the folder.
6. **Last, an independent check.** A fresh reviewer (an agent with no access to your reasoning)
   checks every version and reports to the author unfiltered.
7. **Words.** Say "fixed" or "ready" only with the gate report attached. Until then say what
   is done and what the gate still shows.

## Working with Hala (and any reviewer)

- **One question at a time.** Never sweep the same edit across a lesson in one go.
- **Propose, then wait.** Before changing anything a student reads (wording,
  versions, answers, feedback, solution, Step-By-Step), show the proposed change
  in a short table or list with the reason, and wait. "ok" means go ahead: apply
  it, do not ask again.
- **One message does one thing**, in plain language: no file names, function
  names or internal terms in what you tell her.
- Never use the word "rather", in student text or in your own messages.
- Say what is fixed and what is still open at the end of each question.

## The source of truth

1. **The scrape of the deployed question** decides stems, choices, keys and the
   live feedback. A draft in the repo, an iteration table or any other file never
   overrides it. Scrapes are `hawkes_unified_<lessonCMSID>_PCN<range>_<date>.json`
   in Hala's *Question data / Code-based scrapes / <title>* folder; if you cannot
   reach it, ask her to attach it. Read every seed: each seed's question, choices
   and key (`correctCaption`). The solution is captured for the first seed only;
   feedback for every wrong answer only when the scrape ran with "probe all wrong".
   **Pictures.** The scraper (5.8.0 on) saves the pictures Learn serves itself, but a QB
   question's picture sits on QB's image server, which a page cannot read, so the scrape
   holds only its address. Right after the scrape, run
   `python tools/scrape_add_qb_pictures.py <scrape.json>` in QB-source: it downloads every
   QB picture into the scrape's `images` as `qb_<uuid>` (2026-11-19, BEG3 2.3: 14 pictures).
2. **The audit** (`beg3_audit.json`, `dbs2_audit.json`, `dis4_audit.json` in
   QB-source) decides the objective (ObjectiveID, ObjectiveName) and the level of
   difficulty (0 = Low, 1 = Medium, 2 = High). Both can be changed later at
   deployment. The objectives shown in the live course are the old ones; the
   audit wins over the live course.
   **The level comes from the audit's `New LOD` column, never the old `LOD`
   column** (student-performance formula, Hala 2026-11-16). `New LOD` is the
   case's level from its own Certify results; `LOD basis` says why. Write it in
   the JSON's `"difficulty"` as `Low`, `Medium` or `High`:
   - **Case rebuilt as it is** (or split into parts that keep the case's skill):
     `New LOD`.
   - **`LOD basis` starts with "Held: Tricky"** (students answer fast but miss
     often, so the review checks for a design flaw first). A rebuild fixes the
     design, so the rebuilt question takes the **`Objective LOD`** column instead;
     its own results are rechecked after 100 students.
   - **New question with no case of its own** (a new split such as PCN1b, a new
     part): the level of its objective. Run
     `python tools/new_lod.py <ObjectiveID>` in QB-source; a new objective falls
     back to its subtopic (marked estimated). No objective ID means no level yet:
     flag it to Hala with the objective proposal.
   - Never raise a level because the question is long or has many steps; go one
     level up only when one answer bundles several skills.
   `python tools/new_lod.py <problem case ID or QB name>` prints the level and its
   basis for any case. State the level and its basis in the proposal.
   **The student data is also a design check** (Hala 2026-11-19, BINDING; see
   "Student data: the design review"). A question students answer fast but miss
   often is TRICKY in the analysis, whether or not its level is "Held". Its design
   is reviewed BEFORE its proposal; the gate blocks it otherwise.
   **Then check that the audit's objective is accurate for this question**
   (author, 2026-10-24): read what every part actually asks students to do and
   compare it with the objective's wording, verb and scope. If it does not match
   (for example, BEG 3e 1.2.PCN5 asks qualitative or quantitative, but the audit
   gave "Classify data as discrete or continuous"), **do not change it on your
   own: flag it to Hala** with what the question asks, why the objective does not
   fit, and a proposed objective from `hawkes-qb-objectives` (an existing one, or
   a new one with its framework slot). Change the audit and the file only after
   she approves.
3. **The books.** Check which titles use the question (look up its problem case
   ID in all three audits). When it is shared, read each book's definition of the
   terms involved and use wording all the books agree on, not BEG's alone (for
   example, discrete = "restricted to a set of distinct values with gaps between
   them", the DBS and DIS definition, which BEG's "countable" fits). Ask Hala for
   the book pages if they are not in the Project files.

## What you get (team workflow, author 2026-11-13)

Every build gives the person two kinds of files. Hand back both, and say how to use them:

1. **A bulk upload file.** In QB, open Bulk Upload, choose a folder, and pick the file. For new questions, choose the folder where they belong. For rebuilt or scraped questions, start a new folder for testing. The upload always creates new questions and never changes questions already in QB, so upload each file once. Set each question's objective in QB afterwards.
2. **A writer JSON for each question.** Keep these. They document the question and are used to sync the approved version back.

**To re-upload a folder later** (for example, after the questions are fixed in QB), use the QB Collector in Tampermonkey: open the folder, click Crawl folder, and upload the bulk upload file it makes. It builds the file from the questions as they are in QB now, with every edit made since.

## The lesson workflow (author, 2026-10-25)

Every helper works a lesson in this order; one lesson per person at a time.

**Before the first question**

0. **Read the lesson's student data** (Hala 2026-11-19, BINDING):
   `python scripts/student_data.py plan <QB-source> "<title> <lesson>"` (for example
   `"BEG3 2.3"`). Paste its table into the lesson plan: every question's students,
   share missed, seconds, pattern, level and its objective's average. Every row
   marked **DESIGN REVIEW REQUIRED** (tricky) gets the design review below before
   its proposal. Do not rely on the audit's "Held" note: in BEG3 2.3 only 1 of the
   4 tricky questions was held.
1. **Get the lesson's scrape** (the team folder holds the scrapes each helper is
   assigned) and its drafts in QB-source, if any. A draft marked "Draft" is NOT
   checked work: it gets the full
   per-question workflow below, starting from the scrape.
2. **Make sure the lesson's topic has a calculator.** The practice student grades
   with a topic module in `scripts/practice_student/topics/`. If the topic has none,
   build it first from the matching scrape-check module in
   `scripts/practice_student/scrape_check/` (its README maps every program code to
   a module and lists the rounding routes live keys use), then test it by planting
   mistakes (a wrong key in one version, a tolerance too wide, a missing technology
   answer) and confirming each is caught. Name the question's topic and input
   columns in `tools/practice_student_specs.json`.
3. **Run the scrape check on the lesson's live questions**
   (`scrape_check/build_extract.py`, then `harness.py <module> <program codes>`).
   A live key the calculator cannot reproduce by any route is NOT yet a wrong key:
   the code-based grader may accept a band. Test it in Learn with the tolerance
   tool's Check the wrong keys (one correct answer, plus a clearly wrong control
   per lesson that must be refused), with screenshot evidence. Only a correct
   answer proved marked wrong goes on the tracker as "Wrong answer key"; a key that
   is shown wrong but grades fairly is "Solution shows a wrong value".

**Each question** follows the per-question workflow below: scrape and draft side by
side, the check table and the proposal, "ok", apply, the validator and the practice
student both at 0 errors, log, iteration table, commit (no upload per question: the
whole lesson goes up together, see "Finishing a lesson"). The check table
includes the same work in every version (check 11): before proposing, compare the
versions' data sizes and kinds of numbers, and when they differ, propose regrouping
the versions by size across the questions that share the objective, or new numbers.

**When every question is done:** the separate read-through (below), then the bulk
upload file (`hawkes-qb-bulk-upload`).

## Per-question workflow

1. **Read the scrape and the current repo file side by side.** List every version
   (the data set or scenario), its key, the choices, the live solution and the
   live feedback.
2. **Check, then propose** (one message). **Every proposal OPENS with this check
   table, every row filled in with a result**, even when the result is "fine,
   nothing to change" (author, 2026-10-24: a test run skipped the realistic-
   scenario check because nothing made it show the check). A missing row means
   the check was skipped; do not send the proposal until every row has a result.

   | Check | Result |
   |---|---|
   | 0. Student data: students, % missed, seconds, pattern (`student_data.py plan`); a TRICKY question's design review (likely cause, the evidence, the fix proposed) | the numbers; "not tricky", or the review's finding and the fix offered for Hala's decision |
   | 1. Scenario and numbers realistic and modern; a version this rebuild ADDS or REPLACES has its numbers backed by a looked-up source (the build script's `BASIS` list); versions kept from the deployed question are not reopened for a source | every version named that changes, or "all N fine"; the sources for any new version |
   | 2. Every correct answer actually correct | checked in every version |
   | 3. Each wrong answer is a real misconception, with accurate feedback | |
   | 4. Every iteration checked, not a sample | how many checked |
   | 5. Language clear and unambiguous | |
   | 6. The book's wording (every book that shares the question) | which books checked |
   | 7. House rules (validator: 0 errors) | run after applying; say "to run" in the proposal |
   | 8. Detailed solution following the book's method | |
   | 9. Every condition the stem tells students to assume is true of the data, in every version | test used, versions that fail |
   | 10. Practice student: every correct route graded right, every misconception graded wrong, in every version | run after applying; say "to run" in the proposal |
   | 11. Same work in every version: the same number of data values and the same kind of numbers (negatives, decimals, a whole or decimal mean), so every student is graded on the same task | which versions differ; regroup them or change their numbers (practice student) |
   | Objective fits what every part asks | audit code, fits or flagged |
   | 12. Sign-off by a person: math (computed parts: method OK'd on the method card before the build, one iteration checked on the TI-84 or by hand after it) and concept (word-choice parts: every scenario read) | the method card goes in this proposal; "to do: Hala (TI-84 or hand); concept: Hala for a rebuild, Elite for new questions"; "signed off" once recorded |

   Then the proposed changes, using these checks:
   - **Keys.** Every version's key is correct.
   - **Versions.** Realistic and modern today (dated items such as CD players,
     taped TV shows, telephone calls; old money amounts). Sensitive topics follow
     team rule A8 (2026-11-10): politics, drugs and health stay when the data are
     real and cited and the question takes no position; religion is never
     introduced; a version that takes a side is replaced. Names and roles follow A10 (varied origins; men and women outside
     traditional roles). A value that
     only works because it is rounded or ambiguous (IQ "reported in whole
     numbers" as discrete) is replaced. Real names, titles and facts are checked
     against a source and cited (for example, a film's rating, runtime, director).
   - **Wording.** Grammar, spelling, units ("kelvins", not "degrees Kelvin"), the
     books' terms.
   - **Wrong answers.** Each one must carry a real student misconception. A choice
     with no misconception (terms that are not even the same kind of thing, such
     as "Extreme" or "Statistic" next to "Qualitative") is dropped, even if that
     leaves fewer than three. A wrong answer that a student could fairly defend is
     replaced.
   - **Feedback.** One "Remember that ..." explanation per wrong answer aimed at
     that misconception, ending `<br /><br />You may want to check your work and try again.`
     Exception (team rule C10): a wrong answer that is a correct but unfinished
     step of the right method gets "You're on the right track! Don't forget to ..."
     naming the missing step. When possible, add that "forgot the last step"
     value as its own wrong answer (FR steps too).
   - **Solution.** House tutor shape (below); keep the deployed explanation where
     it is right; drop "rather than".
   - **Step-By-Step.** Read it as a student: each step asks something, its key is
     right for every version, its choices fit its question.
   - **Conditions the stem states.** When the stem tells students to assume
     something about the populations, the data must actually support it in every
     version (author, 2026-10-24). Equal or unequal variances: run the F test for
     two variances (BEG3 9.5, two-tailed, 0.05 level) on each version's sample
     standard deviations. "Assume the variances are equal" needs p of at least
     0.05; "assume they are not equal" needs p below 0.05 (with samples of 10 to 20,
     the larger standard deviation is then about twice the smaller one). A version
     that fails gets new data, and every key, accepted technology route and wrong
     answer is rechecked. A failure in the deployed question is also logged on the
     tracker (problem "Condition not met").
   - **Structure.** A multi-skill question is split into one skill per step.
   - **Settings.** Objective from the audit, checked against what the question
     asks (any mismatch is flagged, not fixed). Difficulty from the audit's
     `New LOD` (or `Objective LOD` for a held Tricky case or a new split), as in
     "The source of truth", step 2.
   - **Method card** for EVERY computed part (see "The sign-off", moment 1), even
     when the rebuild keeps the deployed numbers: the deployed method itself may be
     wrong. The "ok" on the proposal approves the method only when the person says
     the method was checked.
3. **Apply after "ok"**, then:
   - Run the validator from `hawkes-beg-authoring-rules`
     (`scripts/validate_format_b.py <file>`). The target is **0 errors**. The known
     accepted warnings are the tutor-shape ones caused by Elite's div rule and the
     plain `<br /><br />` paragraph break before "You may want to check ...".
   - Run the practice student (below). The target is **0 errors**; every
     warning is fixed or explained to Hala.
   - Regenerate the iteration table:
     `python3 tools/json_to_iteration.py "<writer json>" "<iterations xlsx>" --force`.
   - Save or update the question's build script in the author's local QB build
     scripts folder (`_build_<code>.py`, starting rows at the top; never committed;
     `hawkes-qb-authoring`, Iteration), so a rerun reproduces the fixed file.
   - Log the change (below), rebuild the page, commit and push.
   - **Ask for the sign-off** (below): the TI-84 or hand check for computed parts
     (moment 2), concept for word-choice parts.
4. **Report** in two or three lines: what changed, validator result, what is next.

## Student data: the design review (Hala 2026-11-19, BINDING)

Why: DIS 3e 3.5.5 (BEG3 2.3 case 13) was marked "Held: Tricky, check for a design
flaw first" (126,790 students, 63% missed in 36 seconds). It was rebuilt with new data
and wording but the same design, because nothing in the planning made the check happen.

**Tricky** = type 2 in QB-source `tools/lod_analysis.json`: answered fast, missed often.
That pattern means students are tripped by the question, not by the skill. For every
tricky question, before its proposal:

1. **Look for the cause, in the question students actually see** (the scrape, the
   pictures, Learn). Check each of these and write down what you found:
   - a wrong choice a student can fairly defend, or a key that disagrees with the book;
   - a wrong answer that is not a common misconception with its own explanation (Hala
     2026-11-19: "each wrong answer need to be a common misconception with ee"); a slip,
     a trick or a different task is dropped, even if fewer than three choices are left;
   - a choice or step that tests a different skill from the objective (DIS 3e 3.5.5: a
     misplotted graph tests reading 11 table values, not the scale), or one the lesson
     never teaches (DIS 4e 3.4.8: "tick marks every 10 instead of 5");
   - two choices that look the same, or a figure whose values cannot be read exactly
     (measure it: the size of the difference as a share of the graph's height, the axis
     marks against the values);
   - a stem that asks for something other than what is graded, or hides a condition;
   - what fast students would pick (the most attractive wrong choice) and why.
2. **Measure, do not guess.** Give the evidence: counts, sizes, the book page, what
   Learn shows. The results give only the share missed, not which choice students
   picked; say so when the cause is a reading of the evidence, not proof.
3. **Propose the fix** in the proposal (check row 0), with the alternatives. Hala
   decides. A rebuild that keeps the design must say why the design is not the cause.
4. **Record it** after her decision:
   `python scripts/student_data.py record <writer folder> "<QB name>" --finding "..."
   --evidence "..." --decision "<her words>" --by Hala`.
   The gate's first step ("Student data") fails until every tricky question in the
   folder has a review with a finding, evidence and a person's decision.

A rebuild that fixes the design takes the `Objective LOD` (as for a held case); its own
results are rechecked after 100 students.

## The sign-off (author, 2026-11-01)

No question can be set to **Approved (needs sync)** until a person has signed off
every kind of part it has. The library page blocks that status until then, and
each row shows one badge per kind: **math** and **concept**, each ✓, "not signed"
or "redo". Why: the build script and the practice student both start from what
the builder chose, so a wrong setup or a wrong key passes both. Only a person
reading the question catches it.

| Part | Sign-off | Who, usually | What the person does |
|---|---|---|---|
| Free response, or multiple choice whose choices are numbers | **math** | Hala, in two moments (below): the method BEFORE any iteration is built, the check of one iteration after the build passes the automatic checks, before Elite review | moment 1: OKs the method card (formula, tail, degrees of freedom, rounding rule); moment 2: runs ONE iteration, the most extreme one, on the TI-84 (batch, screen kept) or by hand; one answer per computed part |
| Multiple choice whose choices are words (also words with numbers in them) | **concept** | Elite, in their review, for new questions (BEG4); for a REBUILD (BEG3, DBS2, DIS4) Hala does it, Elite does not review rebuilds (Hala 2026-11-19) | reads EVERY scenario (versions repeating a scenario with new numbers count once); confirms the keyed answer is right in each and no wrong choice can fairly be defended; sends how many scenarios were read |

**Two moments for math (author, 2026-11-01; overrules "right after the build").**

1. **Method, before the build.** Before writing any iteration row or the script
   that computes them, Claude shows a method card for each computed part: the
   book section or example it follows, the book FORMULA in math notation with
   one version's numbers substituted, the tail or region, degrees of freedom and
   the rounding the stem asks for. No TI keystrokes or driver codes. Claude waits
   for an explicit OK on the method; a change to the method after the OK needs a
   new OK. A wrong method caught here costs one message, not a rebuild of every
   version.
2. **One iteration, after the build.** Once the build passes the automatic
   checks, the most extreme iteration is checked on the TI-84 (the batch route
   below, the screen kept as evidence) or by hand. It is recorded with
   `--method-ok`, and the note gives the date of the method OK.

**What Claude does.**

- Asks for each sign-off in one short message naming the question (and, for math,
  suggesting the most extreme iteration). **Never shows the key or a worked
  answer for that iteration first**, and never supplies a hand answer or a
  concept judgement itself: a sign-off built on Claude's own work is not
  independent and does not count.
- Records it in QB-source:
  - math: `python3 tools/math_signoff.py add "<question json>" --iter N --hand 1=<answer> --hand 2=<answer> --by <name> --method-ok`
    (`--method-ok` only when the person said the method was checked). Each hand
    answer is compared with that iteration's key: a free-response part at its
    decimal places, a multiple-choice part at the decimals the correct choice shows.
  - concept: `python3 tools/math_signoff.py concept "<question json>" --scenarios-read N --by <name> --keys-ok`.
    The tool counts the scenarios; it counts only when every one was read.
  - `python3 tools/math_signoff.py check "<question json>"` shows what is needed.
- On NO MATCH: says which part and stops. It is either a hand slip or a wrong
  setup; find which with the person before changing anything, and never adjust a
  key to match a hand answer without finding the cause.
- Commits `math_signoff.json` with the question's other changes.
- **Elite's review counts as a sign-off (author, 2026-11-01; overrules the earlier
  "the note must say every scenario was read").** Elite's written process (email,
  2026-11-01) solves 3 to 4 versions of every question independently and compares
  the content with the textbook. So whenever Claude reads Elite's notes (the library's
  shared notes), each question Elite reviewed is recorded for math and concept with
  `math_signoff.py review "<json>" --by Elite --basis "..." --reviewed-file <the version
  at their last note>`:
  - a note that reports no math error counts as their check;
  - a note that reports a math error (a wrong key, value or setup) does NOT count:
    log it, fix it, and the fixed version needs a new check (Hala's TI-84 or hand check);
  - a key or wording change after their last note reads "redo" (checked against the
    version at the note's date in the repo history), as for any check.
  Elite cannot run the tool and nothing on the page marks it; only Claude records it.

**A rebuilt section ends with its TI-84 batch (author, 2026-11-01).** For a
rebuild, moment 2 is the TI-84 route below by default, run once per section: when
every question in the section is built and passes the automatic checks, Claude
writes the section's plan (`tools/ti_signoff/plan_<book>_<section>.py`, e.g.
`plan_beg3_9_2.py`), its review page and its "Math Sign-off TI-84 <book>
<section> part K (double-click me).bat" files (at most 22 pictures each), and
tells the author they are ready. The author confirms the methods on the review
page (already OK'd on the method cards, so this is a last look), empties the
Screen Capture window and runs each batch file. Claude imports the pictures,
checks each one by eye against the key and records every part with
`math_signoff.py add`. Questions rebuilt before this rule (BEG3 built before
2026-11-01) get the same section batches as a catch-up round.

**The TI-84 route for a whole chapter (author, 2026-11-01).** In place of a hand
calculation per question, a chapter's computed parts can be signed off with the TI
batch: QB-source `tools/ti_signoff/plan_chNN.py` links each part to the book's
method for that kind of problem (an Other Technologies TI screen already checked
against the book's answer, or the book's formula), writes the TI line with the
numbers of the most extreme version, and pre-checks it against the key. A review
page shows, part by part, the question, the linked book method, the book
FORMULA in math notation with this version's numbers substituted, and only then
the TI keys, written with ², ×, − as the calculator shows them, never driver
codes such as [sq] or ~ (author, 2026-11-01: the method is judged from the
formula, not from calculator keystrokes);
the person confirms each part is the same kind of problem as its book method
(this is the method check for questions built without a method card, that is,
before 2026-11-01; a question whose method card was OK'd needs only the batch). Only then does the person run the chapter's
"Math Sign-off TI-84" batch files (`ti_signoff_chNN_part*.csv` beside the TI
driver; pictures go to `ti_shots/signoff/chNN`, never to the book folders). Each
part is recorded with `math_signoff.py add`, the TI read-back as the answer,
`--by "<person> (method), TI-84 batch"` and the picture named in `--note`. A part
the person does not confirm is fixed and re-planned first. Do a full hand check on
a few questions per chapter as well: confirming a line someone else wrote is
easier to get wrong than writing it.

**Redo.** Each record holds a fingerprint. Math covers every data value, key,
formula and answer setting; concept covers all of that plus the wording of the
stem, the parts and the choices. Any later change to what it covers (a fix from
the review notes, or the version read back from QB) turns the badge to **redo**
and blocks approval again. A wording-only fix redoes the concept sign-off, not
the math one. A redo after a sync means the question in QB differs from the
checked file (see `hawkes-qb-sync`).

**Not covered.** Questions already Done before 2026-11-01 keep their status and
show the badges until someone signs them off.

## The practice student (author, 2026-10-25)

The validator checks format and house rules; it does not take the question. The
practice student does: for every version it reads every screen with that
version's words and numbers (stem, parts, Step-By-Step, hints, feedback,
solution) and, part by part,

- enters each **correct** answer the way each legitimate route produces it (the
  book's table method, TI-84 and the other tools, Excel's own rounding of the
  degrees of freedom, ...). Each one must be graded correct: fair grading comes
  first;
- enters each **known wrong** answer (a real misconception: z in place of t, the
  pooled formula where unequal variances are asked, means subtracted in reverse,
  ...). Each one must be graded wrong, ideally with its own feedback;
- checks the solution and the last Step-By-Step step land on an accepted answer,
  and the text: unfilled values, negative zero, repeated words, gendered wording
  ("his wife", a "he" or "she" with no named person), number agreement around a
  filled-in word ("the SAT scores is"), wording that fits the method ("mean
  difference" is paired-data wording), repeated or nearly repeated versions;
- checks every version asks for the **same work** (author, 2026-10-25): a student
  given 6 data values does less work than one given 8, so every version of one
  question must show the same number of data values (ERROR), and negatives,
  decimals and anything the topic measures (a mean that is a whole number in some
  versions only) must be the same in every version or explained (WARN). Versions
  that differ are regrouped into their own question by size, as the 3.2 drafts
  regrouped live cases 9 to 17 into 6-, 7- and 8-value questions, or their numbers
  are changed. A topic reports what makes a version more work in `load()`; the
  one-variable spread topic also checks the data table shows every value the
  answers are worked out from.

The grading comes from a **topic calculator** that works every answer out from
the version's raw inputs on its own, so a wrong formula in the question cannot
confirm itself. Each topic has its own calculator and its own checks (for the
two-sample interval: the F test for the stated variance assumption, the routes
for equal and unequal variances; for the coefficient of variation of two data
sets: the keyed set for "larger" or "smaller" spread, and ratio data, no value
below zero; for the empirical rule: the stated bell shape and whole numbers of
standard deviations, with the normal-table area as a wrong answer; for Chebyshev's
Theorem: k greater than 1, a symmetric interval and a question that asks for a minimum,
with the empirical rule, 1/k² and 1 - 1/k as wrong answers; for grouped data: the
midpoint route for the mean, variance and standard deviation, with the population
versions, a class limit for the midpoint and the root of a rounded variance as wrong
answers). A Set cell is never left
empty: the practice student reports an empty one as a gap the student sees. The data-shown check reads data tables and data lists (basic
tables) alike. A lesson whose topic has no calculator yet gets
one before its questions are called done: add a module under
`scripts/practice_student/topics/` (the interface is in `topics/__init__.py`)
and test it by planting mistakes (a wrong key in one version, a tolerance too
wide, a missing technology answer, a flipped assumption) and confirming each is
caught.

Every numeric topic already has a scrape-tested calculator in
`scripts/practice_student/scrape_check/` (author, 2026-10-25). Each one was run
against every live version of BEG3, DBS2 and DIS4 and reproduces the live keys,
including the table and by-hand routes the keys use. Start a lesson's topic module
from the matching one there. Its README lists the program codes per module, the
rounding routes found in the live keys (each one a value the rebuild must also
accept), and the live keys found wrong.

Run it from QB-source, naming each question's topic and input columns in
`tools/practice_student_specs.json`:

```
python3 <skill>/scripts/practice_student/practice_student.py \
    "BEG3/json writer/Chapter 9/Section 9.2/"*_writer.json \
    --spec tools/practice_student_specs.json
```

A question built by changing only the numbers of a few scenarios (for example, 1.1.PCN6:
9 scenarios in 50 versions) is kept as built (author, 2026-10-25); the report notes it.
One stray repeat among otherwise distinct scenarios is a slip and is replaced.

The report says, per question, how many answer screens the calculator checked;
any screen it did not check is listed and needs a person's check. It also enters
the value each technology card shows into that step's answer box, graded as Learn
grades it, so a card a student follows is never marked wrong (author, 2026-10-25).
Install
`english-words` (pip) for the name check; without it the check is rougher.

The grading model was confirmed in Learn on 2026-10-25 (9.2.PCN9 and PCN6 in
practice mode): the student's answer and the key are both rounded to the step's
decimal accuracy, half up and away from zero (-21.405 counts as -21.41, -21.415
does not), then compared within the tolerance. A decimal accuracy of 0 rounds to a
whole number (-31.4 is accepted for -31). QB's own preview cannot grade; to check a
new kind of answer, open the question in Learn (Go To Problem, "The live student walk") and answer it there.

**Then a separate read-through.** A computer cannot judge wording, the book's
voice or whether a scenario makes sense. Before a lesson is called done, a
reviewer who did not build the questions (a fresh agent given only the files and
this list) reads every version's text: wording and grammar, inclusive language,
wording that fits the method, assumptions the data support, repeated versions,
and the book's voice. Its findings are checked before anything is changed.

## Technology answers and tech blocks (author, 2026-10-24)

Whenever a step's answer comes from a function (a table read-off, a probability,
a critical value, a test statistic, an interval) or needs a tech block, use what
the team already settled before building anything:

1. **Look the function up on the Technology Answers page** in QB-source
   (`tools/tech_answer_guide.json`, published as `tech_answer_guide.html`). Follow
   its row: how the answer can vary by route (table, hand, each of the nine
   tools), how many answers the step accepts, the decimal places, the tolerance,
   and the note the Solution needs. The stem's rounding instruction still sets the
   decimal places. Compute every iteration with `hawkes-qb-tech-answers`.
2. **Start the block from the matching template** in
   `tools/tech_block_templates/` (listed in `tools/tech_block_templates.json`:
   the source question, the step, and what every slot means). The templates are
   blocks that shipped and passed review, with the question's own values swapped
   for labeled slots. Fill the slots for this question; keep the cards' wording.
3. **No row or no template that fits:** build it with `hawkes-qb-method-blocks`
   and `hawkes-qb-tech-answers`, and **flag it to Hala** ("no template for
   <function>"), so a new row and template can be added to the set.



- Opener: `You were asked to <task>.` stated once. For a single-step question with
  no centered data line, the opener is plain text, not wrapped in `<p>`.
- With a centered data line: opener + `<br />&nbsp;<div style="text-align:center">...</div>`
  then the divider `<br />\n<br />\n`, then the body.
- Body ends: `Therefore, the correct answer is: &ldquo;X&rdquo;.`
- General feedback (GEE) when every wrong choice has its own explanation: the same
  opener, then a short redirect such as "You may want to check your work and try
  again." Students never see it (a multiple-choice step does not trigger the GEE),
  so its wording is not a defect (author, 2026-10-25).
- Single-step questions: `questionHeader` is empty; the stem is in `<p>` in the step.
- Whole numbers less than 10 in prose (0 to 9) are plain text; 10 and above,
  decimals, values with units and equations go in the Expression Builder (author,
  2026-10-25).

## Logging: the tracker and the Question Changes page

All files are in QB-source.

- **Question Changes** (`tools/question_changes.json` → `python3 tools/build_question_changes.py`):
  one row per rebuilt question (`pcid`, `name`, `type`, `file`, `iter`, `what`,
  `status`, `changes`). Each change is `[area, what changed, why]`, with area one
  of Whole question, Stem, Data, Answers, Solution, Step-By-Step, Hint, Feedback,
  Settings. Quote the old and new wording. Shared questions say which other titles
  use them.
- **Changes are a summary, from the live question to the final QB question, with
  the reason** (author, 2026-10-25): at most one entry per area, describing the net
  difference between the scrape and the final JSON. Never log what a draft had, an
  interim fix, or a decision step by step; when the question changes again,
  REWRITE its entries so they still describe live versus final. A Draft row lists
  no changes.
- **Status** has two values only (author, 2026-10-25), never new wording:
  - `Draft` (not built yet)
  - `Built` (the rebuild is committed; it goes up with the lesson's bulk upload).
- **Tracker** (`tools/beg3_findings.json` → `python3 tools/build_tracker.py`): log
  a NEW issue found in a deployed question (fields: found, book, lesson, question,
  where, case, pcid, step, problem, severity, detail, fix, status, source). First
  check that it is not already logged. The tracker covers only questions live in
  the course; QB copies built to replace them are never part of it.
- **Audits** (`python3 tools/build_title_audit.py` after editing `beg3_audit.json`)
  when an objective changes; the DBS2 and DIS4 audits are rebuilt from BEG3's.

## Commit and push

- Work in a cloud copy of `Hawkes-Team-Sigma/QB-source` attached with push access.
  Commit to **main** (never a branch) with a short message naming the question,
  for example `BEG 3e 1.2.PCN7: rebuild from the scrape, modernize versions`.
- Before pushing, `git fetch origin main` and `git rebase origin/main`: GitHub
  adds a "Rebuild library + sync objectives + TOC [skip ci]" commit after each
  push, and another helper may have pushed.
- **One lesson per person at a time.** Everyone logs into the same Question
  Changes file; separate lessons keep the merges clean.
- Anyone who also works in a local folder clicks Fetch origin and Pull origin in
  GitHub Desktop before working there.

## File layout

- Questions: `<TITLE>/json writer/Chapter N/Section N.M/<NAME>_writer.json`
  (for example `BEG3/json writer/Chapter 1/Section 1.2/BEG_3e_1_2_PCN7_writer.json`).
  **A code-based rebuild is named by its PCN** ("BEG 3e 1.2.PCN7"); a QB question
  that was updated keeps its QB name ("BEG 3e 9.2.15"). The PCN is how the two are
  told apart in the same section folder, and it matters at deployment: a code-based
  rebuild is deployed as a NEW question, while an updated QB question is updated in
  place, keeping its ID. Until they are reviewed and accepted, both kinds are
  stored together in the same section folder in QB (author, 2026-10-24).
  A question from another book deployed in the lesson keeps its own name
  (`DIS_4e_2_2_21_writer.json`) in the same folder.
- Iteration tables: `<TITLE>/iteration tables/Chapter N/Section N.M/<NAME>_iterations.xlsx`.
- Each file carries the deployed problem case ID in `_problemCaseId`.

## Finishing a lesson

Three steps, in this order, after the last question is built (author, 2026-11-16, BEG3 8.5):
the tool check, the bulk upload, the live student walk. Each caught something the build,
the validator and the practice student had passed.

### 1. The tool check (before the upload)

The OT and Function Finder captures already prove each ROUTE (screenshots, the capture batch
files in `beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build`). Start from them;
never rebuild a capture rig for a route that has one, and run a capture batch file only for a
route that is missing. What the captures do not prove is every VERSION's numbers: the tool
check runs each card's own inputs, version by version, in the real tool and compares what the
tool shows with the card's Result and with the key. Scripts: `scripts/tool_check/` (README
there). Headless, no screen needed: Excel (COM, hidden), SPSS (its batch Python), R (the R
bundled with SPSS). Needs the browser pane visible: Desmos. Needs JMP open with no dialog
showing: JMP (automation). Minitab, Rguroo, TI-84 and the Hawkes tool need Hala's sign-in; use
the existing capture batch files for them.

Report per tool: values that match, values the tool shows with more or fewer digits than the
card (cosmetic, fix the card), and any value that rounds to a different answer (a real defect).
BEG3 8.5 found: SPSS's variance printed to 3 places (the card needed a decimals step: Pivot Table window > Cell Format tab > Decimals),
JMP's display rules, two Desmos last digits.

### 2. The bulk upload

Build one bulk upload file with `hawkes-qb-bulk-upload` and tell Hala the question count and
the difficulties. Objectives sync through the repo workflow; do not ask her to set them. The file holds EVERY rebuilt question in the lesson: the new
questions from code-based cases AND the rebuilt versions of QB questions that are
already live (author, 2026-11-06). The uploaded copies are tested first; once they
pass, they replace the live questions. The author knows the upload creates new
copies beside the live ones: do not warn about duplicates, do not suggest saving
the rebuilt live questions with the HQ Writer, and do not ask to save a question in
QB after it is built. Upload each file once.

### 3. The live student walk (after the upload; Go To Problem opens the questions)

**First, the QB Chapter Runner (Hala 2026-12-21).** Before walking by hand, run the runner in Hala's Learn tab
(Tampermonkey script `QB-source/tools/Hawkes_QB_Chapter_Runner_v0.4.user.js` or later; Hala runs it, or Claude
injects it in her tab). It walks every seed Learn serves for each question, matches each seed to its writer version,
grades every listed answer (100% correct, 0% wrong), reads each wrong answer's Explain Error, the Hint, Step By Step
and Solution, scans every screen for blanks and leftovers, and checks every tech block panel's text against the
writer file and its width at 640 px. Steps: Go To Problem > Any QB Question, pick the folder, Cancel; in the runner
panel choose the writer folder, type the section in "Only questions containing" (e.g. `8.2.`), Run. It downloads
`QB_run_<folder>_<date>.html`.
- Read every finding against the writer file before calling it a fault: the runner can be wrong (Ch8, 2026-12-21:
  all 809 findings of the first run were runner mistakes, fixed in 0.2-0.3). VERSION_NOT_SERVED on a question with
  many versions is Learn's seed draw (50 seeds, some versions repeat); VERSIONS_LOOK_SAME means two versions show
  the same screens and Solutions.
- Record the report in the gate's `live_walk.json` as `"runner": {"reports": [...], "explained": {...}}`; from
  2026-12-21 the "Learn walk after the upload" row passes only with it (formats in `scripts/content_gate/steps.py`).
- The walk by hand then does what the runner cannot judge: the look of every changed part against the book's form,
  clicking every tab (page jumps), speech, and the student read. It does not re-grade every version by hand.

**Open each question with Go To Problem (Hala 2026-12-20; checked live that day).** The uploaded folder does not
have to be assigned to a lesson, and Skip is not needed to reach a question:
1. In Hala's Learn tab (she signs in), open the Statistics course, All, any lesson, then Practice, Start or Continue.
2. Click **Go To Problem** (bottom bar, beside Skip) and select **Any QB Question**.
3. Type `HAWKESMASTERCONTENTSTAT` in Select Installation and **click the name in the list that drops down**; typing
   alone leaves the other boxes off. Then choose the instructor (Team Sigma), the folder ("BEG 4e New Chapter 8")
   and the question ("BEG 4e 8.3.TB21-22"), each after its list fills, and click OK.
4. The question opens at Step 1 with its QB name in the header: check the name before walking it.

What to know:
- Wrong answer, Explain Error, Try Again, Try Similar, Next step, Hint and Solution work as in an assigned lesson.
  Try Similar gives a new version of the same step. The window keeps its choices, so the next question in the folder
  needs only Select Question and OK; opening the same question again started it at Step 1 in another version.
- Go To Problem is off (grey) right after an answer is submitted: click Try Again or Next first.
- Skip leaves the question and returns to the lesson's own questions. The steps count in that practice's score, and
  skipped steps count as incorrect, so never judge grading from the counter: read the message after each answer.
- After a re-upload, still start a fresh practice before opening the changed question (not tested without it).
- Problem Case Dialog (case, part, seed) and Part ID Dialog are the other two choices; they were seen, not tested.
- No Go To Problem button: the "Enable Go To Problem" flag is off for the installation. Tell Hala (Cade turns it
  on), and walk the questions from an assigned lesson until it is back.

**One review, one fix batch, one check (Hala 2026-12-03, BINDING).** The comprehensive review (the multi-reviewer walk, with its student read) happens ONCE. All its findings are fixed in ONE batch. The live Learn walk after that batch is the ONE check: it confirms the fixes landed, every key is credited, Explain Error shows, both routes get full credit and nothing is blank on screen. **Every walk ALWAYS looks for display issues, most of all where the question changed (Hala 2026-12-05).** For each changed question, take a screenshot of every changed part (stem, tables, figures, choices, Hint, Explain Error, Solution) as Learn draws it and look at it before passing it. **Display means the LOOK, not only blanks:** every table, plot and figure on screen is compared with the form the book draws (a stem-and-leaf plot: leaves spaced and aligned left beside the stem line; a table: header row, alignment, caption) and with any written house form; a fix that changed a display is checked for how it now looks, not only for the defect it fixed. 9.1.TB5: the walk confirmed the leaves were spaced and passed centered leaves, which no stem-and-leaf plot has. It does NOT redo the student read. **After the check, propose (Hala 2026-12-05, BINDING; replaces "never a new fix round").** The whole flow: all agents walk; the merger checks and proposes; Hala approves; every approved fix is applied at once; the Learn walk checks the fixes; THEN any issue still open is checked and, if it needs a fix, proposed to Hala with the fix. The walk never ends with a bare log. Its report has two lists, each line with its fix and an offer to do it: (1) **failed checks**: a fix not on screen, a key not credited, an Explain Error missing, something blank, or a part or question the walk could not reach (with how to reach it); (2) **new issues that break a written rule** (after the rule check below). Only a new item a rule or past decision settles is logged, as SETTLED with that rule; the walk does not redo the student read or invent issues (TH9). 9.1 walk 2026-12-05: TB5's leaves still ran together, RD2's Part 2 Solution was not opened and CQ1_elite was not walked; all three were logged with no fix, which is wrong. **Before anything is logged, check it against the rules (Hala 2026-12-05, BINDING):** quote the written rule it breaks (hawkes-beg-authoring-rules, hawkes-qb-method-blocks, settled_rules.py), check DECIDED.md and the file's git history, the same check the merger runs. An item with no rule, or that a rule or past decision settles, is logged as SETTLED with that rule named, so no agent raises it again; only an item that breaks a written rule is a finding, and none is ever offered as a fix before this check. 8.1 walk 2: 11 items logged unchecked, 10 turned out settled (<var> letters, `\percent`, the approved `$` prefix, the R `qnorm` split, the new-tab link rule). Hala on TH9: "its supposed to be one comprehensive walk, a fix and one walk to make sure those issues are fixed not make up new issues". Brief the walk agent with this scope.

Walk every question in Learn as a student, independent of the build: never read the writer
JSON or the build script for an expected answer. For each question:

- Read the version from the page; work it from the page alone (R for technology, the book's
  table and its row rule for the table route; the book PDF for any other table).
- Type the correct answer: it must be marked correct.
- Where the table and technology can differ, find versions (Try Similar) where they do and type
  each route on its own version: both must get full credit; check once per question that the
  Correct Answer box shows the technology answer and the Solution gives both.
- On another version type one common mistake: it must be marked wrong, and Explain Error must
  show its own feedback (read the text). On two-route questions make the mistake from the table
  values too.
- Hints follow the hint level rule (hawkes-beg-authoring-rules, 'Hint and Step-By-Step levels', 2026-11-20): general form only, never this question's event rewritten or a result; read each rebuilt Hint against it.
- Open the Solution once per question type (data table, tech block, Therefore line), the Hint
  where there is one (the technology link opens in a new tab), and Copy Data on raw-data
  questions (one named column on the clipboard).
- Log every try in `Claude outputs/<BOOK>_<lesson>_live_test_<date>.md`: version, typed,
  Learn's verdict, the feedback text. Findings at the end, then the fixes made.

Pitfalls (BEG3 8.5):
- Read the page text raw. A cleanup that merges repeated words (the page says each math value
  twice for screen readers) turned "measured in inches" into "measured inches" and "Construct
  the" into "Constructhe": a typo report that was not real.
- The practice counter counts each question once; on a second correct try read the result
  message instead.
- Two answer boxes: click each box by its position; Tab does not always move between them.
- The app's built-in browser handles the clipboard differently from Chrome: a Copy Data
  leftover seen there did not happen in Chrome. Check a display oddity in Chrome before
  reporting it.
- Opening the Solution closes that version; use Try Similar for the next try.
