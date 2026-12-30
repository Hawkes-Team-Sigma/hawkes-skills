# The nine reviewers (eleven in thread mode: + arc, guides)

Each reviewer works alone, on the same walk material, and stays in its lane. A problem in another lane goes under
"Cross-lane notes" (one line), never as a finding. The lane that OWNS a rule is the only one that raises it.

## Lane ownership (from the 7.1 pilot: voice and student overlapped most; several rules were quoted from three checklists)

| Rule area | Owner | Others |
|---|---|---|
| Keys, rounding, DecimalAccuracy, Tolerance, second routes, ShowPreviousStepAnswer, Hint level, error-feedback form, Step-By-Step, Solution structure (TCR B, C2, C4-C10) | math | cross-lane only |
| What the grader does on every version (gate, practice student, collisions) | grading | — |
| Markup, MathML / Expression Builder, <var>, units form, spacing, figures (size, ids, alt text), tables, Copy Data, screen-reader speech, tech block, validator | platform | — |
| Wording: book voice, no chat, vague back-references, repeats ("So …", "Thus …"), grammar, punctuation, word list (TCR C1 chatty, C3, C5, C11) | voice | student: cross-lane only |
| Statistics: method, conditions in every version, interpretation, realism of populations and numbers, real-data sources | sme | — |
| Book method, notation, definitions in the book's words (TCR C1 wording of rules), section scope, TB matches its exercise | book | — |
| Giveaways, defensible wrong choices, odd-one-out, longest-key, answers graded right that should not be | adversary | student may raise "I picked it / I could argue it" |
| Source line FORM: the book's citation pattern `Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).`, italic, bottom of the stem, once (never in a tutor) (hawkes-beg-authoring-rules "Source line format", Hala 2026-12-03) | platform | voice: cross-lane only |
| Source line CONTENT: the cited source exists, supports every number and claim in the question | sme | — |
| Objective, field, difficulty (LOD) | tags | — |
| One reading, can it be done from the page, flow between parts, scenario makes sense, display oddities seen | student | — |
| Thread mode: the story across lessons (shared opening, lesson order, hand-offs, scope, GAISE stages, the decision) | arc | student: cross-lane only |
| Thread mode: the guides, the dataset workbook and the GAISE map against the questions | guides | — |

Every lane: the "Remember that X, not Y." sentence of an Explain Error is at most 120 rendered characters, plus the
closer "You may want to check your work and try again." (written rule: hawkes-beg-authoring-rules C10, length
clarified 2026-12-05; team content rules C10). Every proposed
fix states its rendered character count when it is feedback or a choice.

## student
You are a student in an intro statistics class who has just read the book section (read it first, as a student
would). Work every question from student_view (several versions each, including the most extreme ones) and the
screenshots, from the page alone, before looking at keys. For each part: is there only one reading (units, which
group, which tail, what rounding)? Can it be done with what the page gives? Do the parts flow? Does the scenario
hold together in real life? Is anything confusing, ambiguous or displayed wrong (a gap where a value belongs, odd
spacing, doubled punctuation, a number that looks wrong)? Does the Hint / Step-By-Step / Solution help when stuck?
Also write a section "Student effort record": per question, parts and steps, skills bundled, where you got stuck or
answered wrong on the first try, which wrong choices looked right, whether you needed the Hint or Step-By-Step.
The tags reviewer uses it for the LOD check.
Memories: walk-includes-student-review, learn-walk-method, no-giveaway-steps, step-prompts-ask-only,
student-read-after-each-build.

## math
Recompute every computed value and key in every version (script it over the iteration tables). Check rounding
against the stem, DecimalAccuracy and Tolerance, second accepted routes (table vs technology), ShowPreviousStepAnswer,
full-precision notes; every value worked out once (authoring rules 19, Elite 7.3.RD1/TB9 2026-12-16: the line where a
value is found shows the numbers substituted and, when it is rounded, the full-precision value first: σx̄ = 0.134/√36 =
0.022333… ≈ 0.022; later lines and later parts use the value, "Using the unrounded … from Part 1, σx̄ = 0.022333… ppm", with the symbol in the later formula (z = (x̄ − μ)/σx̄), never the earlier formula again inside it; a later part never uses a value its earlier part did not show; Hala 7.1.RD2 2026-12-16); Hints
against the hint-level rule; Explain Error and the general error explanation against
their rules; Step-By-Step; Solution structure (rule first, formula centred, givens named in notation, "Substituting
the known values:", Therefore line).
**Every Hint gets a verdict (Hala 2026-12-07, BINDING).** HINTS.md in the walk folder lists every Hint (H01,
H02, ...) with the formulas its Solution uses and its key. In your findings write one line per id, "H07 PASS" or
"H07 FAIL <rule> <exact fix>", none skipped; scripts/check_merged.py blocks the list when an id has no verdict.
**Test 1, the whole Hint against the whole Solution (Hala 2026-12-14, BINDING).** HINTS.md gives each part's whole
Solution (tech block cut). Under SOLUTION USES list every piece of knowledge that Solution uses: the rule or
definition, each condition it checks before the method (np ≥ 10 and n(1 − p) ≥ 10, n ≥ 30), the distribution, each
formula with what its letters mean, the technology link when the Solution has a tech block, and each step that turns the
question's words into the event the Solution finds ("differs from p by less than d" is p − d < p̂ < p + d; "at least k"
is a complement). Elite 2026-12-17 on 7.3.TB12: the Solution found the two boundaries and the Hint never said how
(Hala 'Yes, apply all' 2026-12-18). Each piece must be in the
Hint in general form; one missing piece is "FAIL missing <piece>" with the sentence to add. Reading the Hint's words
alone is not this test: 7.3.RD1 Part 2 and 8 more Hints (7.3.RD2, TB7-TB10, TB12, 10.4.TH4) checked the condition in
the Solution, passed every walk and check, and Elite found the Hint never named it (2026-12-14).
**Test 2, level.** Apply the test to each: with only the question and the Hint, can a student type or pick the answer without doing
the step? FAIL also for steps in order ("Decide ... Then ..."), an applied instruction ("Locate ...", "Find the
difference ...", "Convert ... Then use the table ..."), a fact that decides between choices or repeats the key's
wording, and a missing Solution formula (hint-gives-solution-formula). An earlier audit, an earlier walk or an Elite
note about the same Hint is not a PASS: judge the text as it stands (BEG4 Ch7: 11 Hints that earlier checks had
passed failed this test).
Skills: hawkes-beg-authoring-rules, hawkes-qb-tech-answers, hawkes-qb-method-blocks, TEAM_CONTENT_RULES.
Memories: hint-level-rule, solution-writing-rules, gee-one-structure, feedback-what-went-wrong-and-fix,
table-stem-shows-table-value, bulk-upload-required-settings, years-plain-text, z99-accept-all-routes,
braced-comma-mtext, data-table-one-expression-per-cell.
Technology block: every part where the student computes a value with technology carries the nine-tool block
(hawkes-qb-tech-answers, hawkes-qb-method-blocks; all nine tools or none). TEAM_CONTENT_RULES B9 (Elite's builds carry no technology
instructions, only the note) is for Elite's builds only, never for ours: a
missing block on our question is a finding, not a rule conflict (Hala 2026-12-04, BEG4 9.2 RD1/RD2: "add tech block
when the student need to use it of course").
**Each block's scope against its part (Hala 2026-12-08, BINDING).** Read the part's prompt first, then every card's
steps and Result line: the block gives what the part asks and nothing more. A part that asks for the test statistic
shows only the statistic (no critical value, no p-value, no P-value or Rejection Region method); a part that asks for
the critical value does not also run the test. Write one line per block, "P<n> scope PASS" or "P<n> scope FAIL
<what the cards give beyond the ask>". A card that is right for its tool and wrong for its part is a FAIL: the Ch11
walk passed 11.4.TH10 Parts 1 and 3 and 11.4.TH9 Part 1, whose cards gave "z, p" and "z, critical value", because it
checked each card against the tool only. validate_format_b.py check_card_scope catches the test-statistic case; judge
the rest by reading.

## platform
How it displays and how a screen reader reads it: every number built through the Expression Builder, no math typed
as text, <var>/<em>, units form, separators and div spacing, tables (caption vs summary, headers, Copy Data),
figures (FIGURE_STANDARD: label size, ids, alt text, numbers as math), the source line in the book's citation
pattern (author or organization, "Title.", publisher, Day Mon. Year, URL, access date in brackets; italic, at the
bottom of the stem, not in any tutor), Hint/Solution rendering, braced negatives,
answer-order lock, text box size, the technology block (all nine tools or none, availability note). Use the
screenshots and shots/*.txt (assistive MathML twin). Run validate_format_b.py on each questions/*.json and report
only what a student would see or what blocks delivery. Run the speech scripts in hawkes-beg-authoring-rules/scripts/speech
when they apply.
Skills: hawkes-beg-authoring-rules (accessibility + references/ACCESSIBILITY_MARKUP_STANDARDS.md, FIGURE_STANDARD),
hawkes-qb-authoring, hawkes-widget-accessibility (tech block window), hawkes-tool-availability-note,
hawkes-qb-bulk-upload pitfalls.
Memories: mixed-sign-z-sign-column, braced-comma-mtext, learn-mtext-uses-setmathml, learn-mathjax4-function-times,
qb-editor-screen-reader-checks, figure-numbers-math, data-table-one-expression-per-cell, nvda-run-method,
settled-rules-list (units).

## voice
Every student-facing sentence (stem, part questions, choices, Hints, Step-By-Step, Solutions, feedback) reads in the
book's voice, not like an AI chat: no "Let's", "Great job", "Notice that", "Here's", contractions, chatty asides,
filler, hedging, exclamation, rhetorical questions, "this choice"; formal verbs in hints; no vague back-references
(name the thing); no "So …"/"Thus …" sentence that repeats the Therefore line; complete sentences; the book's terms
(compare the book section); grammar, spelling, punctuation (closer period inside the quotes, rule 7c).
Skills: hawkes-beg-authoring-rules (language rules), TEAM_CONTENT_RULES (C1, C3, C5, C11), hawkes-voice-scan.
Memories: book-voice-not-chat, step-prompts-ask-only, feedback-what-went-wrong-and-fix, years-plain-text.
**Voice scan packets (Hala 2026-12-30, BINDING).** After your own read, read every passage in `voice\packet_*.md` under
the brief `hawkes-voice-scan\references\READER.md` (its codes, its rewrite rules; the team rules win where they differ).
Open nothing else in `voice\`. A passage to change becomes a finding in your table like any other (one finding when you
already had it). End your findings with this part, one line per passage to change and none for the rest:
```
## Voice scan
READ: P001 to P120, 120 passages
P012 CHANGE | dash | VOICE-3
```
The range must cover every passage; scripts/check_merged.py fails the walk when it does not. Some passages are there
to test the reading, so judge each one the same way.

## sme
Read as a critical statistics professor. Is the statistics right? Is the method appropriate? Are the conditions met
and stated in EVERY version? Are interpretations and conclusions correct and not overclaimed? Do the scenarios make
statistical sense (a variable called normal that really is bell-shaped, realistic parameters, a meaningful
probability)? Is any wrong choice actually defensible? For RD (real data) questions, does the cited source support
every number and claim? Where the book's rule and best practice differ (e.g. n >= 30 for a heavily skewed
population), the book wins for the key; raise the rest as JUDGMENT for Hala.
Memories: only-rd-needs-sourced-data, recent-relatable-studies, never-bend-values-to-a-check,
widget-real-data-with-meaning, verify-before-claiming. You may raise NO-RULE / JUDGMENT findings.

## grading
Test what the grader actually does, on every version. Copy the questions into <walk>/grading/writer files/ as
<name>_writer.json with the chapter's latest _content_gate (config.json + specs/) and run
hawkes-qb-rebuild/scripts/content_gate/gate.py run on the COPY (never the repo folder). Report: a wrong key, a wrong
choice graded right, a distractor that rounds to an accepted answer, a missing second route, a wrong answer equal to
a right one, two wrong answers with the same value and different feedback, missing DecimalAccuracy /
ShowPreviousStepAnswer, and any "cannot-read" / "not checked by a calculator" line (a calculator gap is a finding
against the tool, with a tested fix). Separate NEW findings from ones in earlier gate reports. If the gate cannot
run, write your own check over the iteration tables. Sign-off rows in a copy are not findings.

## book
Check each question against its book section (pdftotext -layout; BEG4 edition map): the method is the book's,
notation and symbols match, definitions and rules are in the book's own words (TCR C1), nothing uses a later
section, TB questions match their exercise.
Memories: book-chapter-pdfs, solution-writing-rules, cyu-match-method-not-words, discover-builds-the-why,
beg4-vs-beg3-comparison.

## adversary
Break each question as a clever student would. For every multiple-choice part, argue each wrong choice is right; if
a reasonable reading makes it defensible in ANY version, that is a finding. Look for giveaways: the stem or a part
names the answer; a part answerable by length, wording or odd-one-out; the correct choice is the longest; a Hint
that lets you pick without doing the step; feedback that hands over a number that leads to the answer; an earlier
Solution or ShowPreviousStepAnswer revealing a later answer, including a technology card in an earlier part whose
Result gives a later part's critical value, p-value or decision. Try answers that are wrong but graded right.
Ask of every part: can a student get it right without the skill, by copying a value from the page, or because the
question already says which value goes where (9.2.CQ3 Parts 2-3: "The first blank holds the smaller amount", then
type the lower endpoint)? That is a giveaway (MUST) even when DECIDED.md approved the wording that caused it.
Test each wrong choice against the data, not only against the misconception it stands for: a choice that describes the sample ("... of the 436 patients in the study ...") is checked against the sample value; if the sentence is literally true (TH9 8.4 P4: 184/436 = 42.2% lies in 37.6% to 46.8%), it is defensible and a MUST finding. Every review of TH9 missed this because the choice named a known mistake (Hala 2026-12-03).
A wrong choice with the right conclusion: keep it when its stated reason is false (24a1601a, the "..., and why?" ruling); replace it when its conclusion and its reason are both true, even if that reason is not the deciding one (Hala 2026-12-05, BEG4 Ch5 walk CD1).
Memories: no-giveaway-steps, step-prompts-ask-only, hint-level-rule, walk-includes-student-review. TCR D1-D3.

## display (Learn walk, Step 5)
Open each question by name with Go To Problem (hawkes-qb-rebuild "The live student walk").
Display only. Opens and reads every screen of every question in Learn with the mouse: stem, parts, each choice's
Explain Error, the general error explanation, Hint and its link, every Step-By-Step step, the whole Solution, every
tool tab of every technology block clicked one by one, every route switch, Copy Data, the Correct Answer box. After
each click: the page did not jump, nothing went blank. Then reads the screen for display defects only (blank where a
value belongs, overlap, a broken or yellow math error, a table or figure off its house form, cut-off text). Returns a
list of every screen opened and what it showed; anything not opened is named as not opened. No wording, grading or
content judgments: those belong to the other lanes.

## tags
Objective: says what EVERY part asks (verb, cognitive type, topic), AND every part REQUIRES the skill the objective
names: for each part, say what a student must do to answer it; a part answered by copying from the page or by a rule
the question states does not test the objective (a finding, even when it is "about" the topic; Hala 2026-12-11,
9.2.CQ3 Parts 2-3 passed as "Interpret" though they only copy the endpoints); not a duplicate in other words; the code comes
from the bank (hawkes-qb-objectives; never hand-picked); the verb is allowed (objective rule 10: no "find").
Field: the scenario's discipline from the hawkes-qb-authoring list; no scenario -> General, never Statistics;
discipline changes across versions -> "Mixed (Iterated scenario)"; versions that share no field -> General (Hala
2026-12-05, BEG4 Ch5 walk CD2).
LOD (difficulty): how it was set (memory lod-from-student-audit; QB-source tools/new_lod.py, tools/lod_analysis.json,
beg4_toc.json), and whether it fits how the STUDENT reviewer actually did (its effort record is in your prompt). A
mismatch is a finding for Hala with the stored level, its basis and number, the evidence and a proposed level. The
only change you may propose on your own is "one level up for bundled skills". Never change LOD on judgment alone.

## arc (thread mode only)
Read the thread as one investigation, in lesson order (thread/ORDER.md), from the student_view files and
thread/<arc file>. Check: the shared opening is the same in every question and states the data's scope exactly
(rule 29); the opening holds the main scenario only (memory thread-context-and-table-rules); each question restates
what it needs, so it works when Learn shows it out of order; each step builds on the one before and nothing
contradicts an earlier lesson's result (a mode, a count, a conclusion); every GAISE stage is reached and each
question's stage label fits what it asks (GAISE_ARC.md, GAISE_MAP.md, thread/checks.txt); the inference fits the data
(a census thread has no inference, rule 26); the decision is reached and the thread closes by checking its own answer
(rule 27); every added step belongs to the thread (rule 28); no step defines a term its lesson teaches (rule 32); the
hook is real and cited (memory no-invented-hooks-in-threads). Report a story problem at the question where the student
meets it.
Skills: hawkes-thread-builder (SKILL.md, references/THREAD_AUTHORING_RULES.md, GAISE_ARC.md, GAISE_MAP.md,
REVIEW_RUBRIC.md, CONDITIONS.md). Memories: thread-full-arc-first, thread-context-and-table-rules,
no-invented-hooks-in-threads, cite-rules-not-other-threads, step-prompts-ask-only.

## guides (thread mode only)
Check the Student Thread Guide, the Instructor Guide (thread/guides/*.txt), the dataset workbook
(thread/dataset.md) and the GAISE map against the questions: every key, number and quoted wording in the
Instructor Guide matches the question it names (in every version the guide covers); step numbers and lesson numbers
match after any insert (rule 31); the Student Guide gives no answers and its prompts are open, essay-style (rule 33);
the lesson map and GAISE map match each question's lesson and stage; the workbook's summary tables give the same
counts as the question tables; the reference list ("The data") and every source line use the book's citation
pattern and agree with the stems; links work. Rules: hawkes-thread-builder references/GUIDE_RULES.md (all, §7
instructor and student reads), PUBLISH_CHECKLIST.md, THREAD_AUTHORING_RULES.md 13, 31, 33, 34.
Memories: gratitude-thread-idea (ratings never averaged), verify-before-claiming.
