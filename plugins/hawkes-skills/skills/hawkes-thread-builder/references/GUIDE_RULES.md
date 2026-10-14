# Thread guide rules — Instructor Guide and Student Thread Guide

_Settled on the TH7 review (Casey Luquet's notes and the author's rulings, 2026-10-02).
Reference build: `Threads/TH7/` (`BEG_4e_TH7_Instructor_Guide.docx`,
`BEG_4e_TH7_Student_Thread_Guide.docx`). Apply to every thread guide, new or revised._

## 1. The two guides and who reads them

| | Instructor Guide | Student Thread Guide |
|---|---|---|
| Reader | the instructor, deciding how to run the thread | the student, working the thread |
| Answers | yes, every step | never |
| Lesson map | yes | **no** |
| Discussion prompts | yes, at the end | no |
| Questions table | yes (Question \| Link) | no |
| QR code | no | yes, a dashed **placeholder** box beside Resources until the real QR exists |

Both guides are Word files (`.docx`). The author keeps them in Word.

## 2. Instructor Guide layout (clean, not crowded)

The author rejected the first layout as too crowded. Keep it easy to scan:

1. **Front matter:** the investigation (the scenario and the driving question), the
   measures table (what each variable records, where zero sits, level of measurement,
   the question it answers), the **verdict** (the thread's conclusion, stated once),
   the data, the lesson map (Lesson | Stage | Data | What students find; stage
   names from the 2026 GAISE College Report, §8).
2. **One lesson per page.** Each lesson heading starts a new page (page break before
   the heading, never an empty page-break paragraph, which leaves blank pages).
3. **Each lesson:** objective, difficulty, data, then each step with its **Answer** box
   (green) and its **Work** lines. Answer and "Watch for" boxes never split across a
   page.
4. **"Watch for" box (amber) only for a real misconception** that students commonly
   bring to that step. If there is none, leave the box out. A box that restates the
   answer, or invents a mistake, confuses the instructor.
5. **Questions table on its own page:** two columns, **Question | Link**. The Link
   column stays empty until the hosting location is settled. No GAISE column (the lesson map
   already carries the stage) and no status column.
6. **Resources** after the questions table, then the **closing task** and the
   **discussion prompts** at the end.

## 3. The Instructor Guide presents the thread as finished

No "Status" column, no "Proposed, not yet built", no "needs update" tags, no internal
production notes. Those belong in the tracker, not in a document an instructor reads.

## 4. Student Thread Guide

- Same lessons and step wording as the Instructor Guide, with answers, Work lines,
  "Watch for" boxes and discussion prompts removed.
- Overview: the investigation, the variables table, the data, one sentence on how the
  thread runs, and Resources with the dashed QR placeholder beside them.
- Each lesson header carries the "what you will do" line instead of the instructor's
  objective wording.
- The closing task appears without its answer.

## 5. Everything agrees with everything else

A student moves between the guide, the QB questions, the dataset workbook and any
linked interactive. Before calling a thread done, check that they agree on:

- **Numbers.** Every value in the guide matches the QB question and the workbook.
- **Step order and wording.** A guide step and its QB step ask the same thing in the
  same order. The guide words it as an open prompt with no option list, even when
  the QB step is multiple choice, and never folds the options into the sentence
  ("A, B, or C"), which is multiple choice in essay form (THREAD_AUTHORING_RULES
  rule 33). When a QB question is rebuilt, update the guide in the same pass, and
  the reverse.
- **Terms.** One name per variable everywhere (TH7: *delay minutes*, never "arrival
  delay minutes"; *published arrival time*, never "scheduled").
- **Resource titles.** A resource is listed under its actual title (TH7: the
  interactive is "What a True Zero Buys", not a longer working title), and its
  one-line description says what it really does.
- **Lesson numbers.** When lessons are added, removed or renumbered, update the lesson
  map, the questions table, the workbook's lesson map and tab titles, and the TOC.

## 6. Building and checking

- Thread guides: edit the source document, then rebuild; never hand-edit a generated `.docx`. (The general Threads Instructor Guide is always edited in place; SKILL.md *General guide update*.)
  **Exception (2026-10-13):** when a thread's `_build` content model is older than
  its guides (TH7: its model has 8 lessons, the guides 12), the `.docx` in the repo
  is the source. Edit it in place by cloning an existing block (a step paragraph,
  its Answer box, its Watch for box, a lesson-map row) and changing the text; never
  regenerate from the stale model, which would undo the later edits. Keep a copy of
  the file before each edit.
- A wording change to a guide is shown to the author first (THREAD_AUTHORING_RULES
  rule 28), and the matching QB step changes in the same pass (§5).
- After every rebuild: validate the `.docx`, render it to PDF and look at the pages
  (blank pages, split boxes, overflow), and compare its text with the previous build
  so only the intended lines changed.
- Save the guides with the thread's other files and read them back from the author's
  computer before reporting them done (see `PUBLISH_CHECKLIST.md`).

## 7. Two read-throughs before the thread is done (instructor read, student read)

Run both on the finished guides **and** the finished QB questions, after every
substantial revision. Each is done by a **separate reader that did not build the
thread** (a subagent with only the files and this section), so the work is not
grading itself. Each returns a findings list (file, lesson, step, issue, fix);
resolve every finding, then re-run until the list is empty.

**Instructor read** — read the Instructor Guide end to end as the instructor who
will run the thread:
- **Verdict:** stated once, in the front matter, and every lesson builds toward it;
  the closing task and the final decision reach the same conclusion in the same words.
- **Hook:** the investigation opens with a real question a reader cares about, and
  the payoff (what will be decided) is clear before Lesson 1.
- **Language:** clear, plain, unambiguous; one term per idea; no step can be read
  two ways.
- **Objectives:** each lesson's objective matches what its steps actually ask, and
  matches the QB question's objective.
- **No contradictions:** between lessons, between the guide and the questions, and
  between the guide and the workbook.
- **Statistically correct:** every method is appropriate, its conditions are met,
  every answer and every number recomputes from the data shown, and each "Watch for"
  describes a real misconception.

**Student read** — work the Student Thread Guide and every QB question as a
beginning statistics student, answering every step from the information given:
- Every step can be answered from what is on the page (or a clearly cited earlier
  result); nothing needs knowledge the lesson has not taught.
- The student's answers match the Instructor Guide's answers and the QB keys, at the
  rounding the step asks for.
- Every question is unambiguous; no option is right for a reason the solution does
  not give; no wrong option is defensible.
- Wording a student would stumble over is flagged with a plain rewrite.

TH7 (2026-10-02): the instructor read found contradictions between lessons and the
verdict; the student read found eight fixes, including a misleading "times as late"
phrasing and a missing total-lateness step. Both were applied before publishing.

## 8. GAISE stage labels in the guides (2026 GAISE College Report; TH7, 2026-10-13)

- **Lesson headings:** "Lesson x.y" followed by the lesson's main stage in capitals,
  from the thread's GAISE map: UNDERSTAND RESEARCH CONTEXT, DATA GATHERING, DATA
  INVESTIGATION, DATA ANALYSIS, COMMUNICATING RESULTS. Both guides.
- **Instructor Guide lesson map:** the Stage column holds the same stage names and
  is wide enough that no name breaks inside a word (TH7: Stage 1750 dxa, "What
  students find" 5910 dxa). In the "What students find" cells only variable names
  are italic.
- **Student Thread Guide overview:** the sentence on how the thread runs names the
  five stages without naming GAISE (students need the stages, not the report; anywhere
  GAISE is named, it is "the 2026 GAISE College Report") ("following the five stages of a statistical investigation
  (Understand Research Context, Data Gathering, Data Investigation, Data Analysis,
  Communicating Results)").
- After any step is inserted or removed, check every "Step n" reference in answers,
  Watch for boxes and discussion prompts (THREAD_AUTHORING_RULES rule 31), and the
  lesson's step count against the QB question.

## 9. A book interactive that shows the thread's answers (decided 2026-10-14, TH1)

Some book interactives use the thread's own data in a scenario (TH1: Explore 9.3
*Why Pair the Data?*, whose City temperatures scenario shows the paired differences,
their mean and standard deviation, and the paired interval that 9.3.TH1 asks for).
Such an interactive gives away answers, so it is the instructor's to time:

- **Instructor Guide only.** After the lesson's last step, add an amber box labelled
  **USING THE INTERACTIVE** (`ig_note` in the thread's guide content): what the
  interactive compares, which scenario uses the thread's data and which steps it
  answers, **when to use it**, and **how to use it**.
- **When to use it, the standard wording in every thread:** with all students after
  they submit the lesson's thread question, or in the class discussion that follows;
  with struggling learners while they work on the lesson, so they see the idea before
  they calculate. (Support for struggling learners is part of the inclusion work for
  GAISE recommendation 10.)
- **How to use it:** name the scenario students choose from the menu, what they will
  see, and that the other scenarios show the idea holds beyond the thread.
- **Not in the Student Thread Guide.** The student guide does not send students to an
  interactive that shows its answers; that would hand them the answers before they
  submit. An interactive that shows no thread answers may still be listed under
  Resources (section 5, Resource titles).

