---
name: hawkes-cyu-walk
description: Multi-agent walk of Hawkes Check Your Understanding (CYU) widgets. Thirteen independent lanes each walk the CYU against their own rules (student clarity and book method, display, screen load, SME answers in every version, no chatty AI language, consistency with other CYUs, accessibility with screen reader, keyboard and mouse, book match, math engine, adversary, learning design, data and source line, build health), then one merger checks every finding against its rule, dedupes and proposes one fix list. Use for "walk the CYUs for 7.1", "review CYU 6.2b", "multi-agent CYU review", "check these CYUs before GT", "CYU walk chapter 9". For Explore the Concept widgets use hawkes-explore-walk.
---

# CYU walk (multi-agent)

**Load first:**
1. `hawkes-widget-walk-lanes`: the process, the lanes in `references/LANES.md`, the merger in `references/MERGER.md`, and the brief template
2. `hawkes-interactive-html`
3. `hawkes-widget-accessibility`

This skill adds what is specific to CYUs. Pass each lane's add-on below in that lane's prompt.

## Scope and kinds

**The unit is one lesson (Hala 2026-12-03: "run the widgets of one lesson at a time since they are basically using the same functions and methods").** A walk takes every CYU and every Explore of one lesson (section) together, run as ONE walk with one merger and one fix list: load both hawkes-cyu-walk and hawkes-explore-walk and give each lane both add-ons, the CYU add-on for the CYUs and the Explore add-on for the Explores. Lessons go one at a time. BEG4 chapter order (Hala 2026-12-12): 4, 5, 6 (walked), 3 (3.3a, 3.3b and Explore 3.3 Round Up walked; the rest not), 2 (walked), 7, 1, 8, 9, 11, 10, 12; lessons inside a chapter in book order. A chapter marked walked is passed over unless the tracker shows a widget in it as Walk again. Before starting, check `beg-evaluation/tools/widget_walks.json` (or the tracker's Walked / Walk again marks) and walk every widget of the chapter not shown as Walked. Each agent does its own check on that lesson only (Hala 2026-12-03: "each agent must focus only in its lesson"). A problem that may be in other lessons goes to the code sweep list or `CARRY_FORWARD.md` (hawkes-widget-walk-lanes, "Two kinds of work").

Run the kind helper and record each CYU's kind in the brief:
```powershell
python "<hawkes-widget-walk-lanes>\scripts\widget_kinds.py"
```
The kinds are:
- **single, MC** / **single, typed**
- **multi-part drill**: each part practises the same skill in another form. It has `New values for Part x`.
- **multi-part linked**: a later part uses an earlier answer through a "From part a: ..." line. It has no New values.
- **mixed**: MC and typed parts in one CYU.

The helper reads the markup. When it and the CYU disagree, the CYU wins. Note it under process notes.

## Consistency reference set

Give the `consistency` lane:
- every CYU of the same kind in the same chapter and the chapter before
- these models:

| Kind | Models |
|---|---|
| multi-part drill | `CYU_6.2b_Standard_Normal_Area.html`, `CYU_6.5a_Continuity_Correction.html` (both predate some rulings; the skill section "Multi-part CYUs" wins where they differ) |
| multi-part linked | `CYU_6.2a_Converting_to_Standard_Normal.html` |
| hypothesis-test CYUs | `CYU_10.2a` to `CYU_10.7a` (flexible height model, memory cyu-card-height-460) |
| single MC | the same-chapter single MC CYUs |

## Lane add-ons for CYUs

**student:**
- Do every part twice: once wrong first, once right first.
- For linked CYUs, check the "From part a" line reads as part of the question.
- The setup line holds the setup only. No question and no hint (skill "Setup line").
- The question and scenario come in the order the question needs (beg4-widget-simplify A-CYU 3).

**display:**
- No `min-height` floor; the card fits each page, with no blank space below the feedback (memory cyu-card-height-460; the 460 px in its name is retired).
- Datum and the caption sit beside the tabs on wide screens (the widgets break at about 560 px) and drop cleanly at about 380 px, with every tab showing its check.
- Choice blocks use the house CSS word for word.
- The lock icon and the checks are legible.

**load:**
- Each part shows only its question, its answer control and its feedback. Nothing from a later part shows early.
- The completion note appears once, inside the last feedback box (accessibility rule 64; beg-evaluation 04386f7cf), not below it.

**sme:**
- Use `walk/<cyu>/builds.json` and the math harness. Every version's key is right.
- Each distractor is a named misconception, wrong in every build.
- The answer position is even.
- A typed answer's tolerance accepts the book's table route and technology, and no distractor value.
- Wrong-answer feedback names the mistake and stops. It never gives the value or the deciding fact (skill "Question integrity" 3; memory hint-level-rule).
- Conditions hold in every build, with the book's own thresholds for the section: np and n(1-p), n of 30 or more, or a normal population.

**voice:**
- Feedback verdict words are the house words ("Correct." / "Not quite."). Flag anything else.
- Datum's "Great job!" end caption is a house rule. Don't flag it.

**consistency:**
- Tabs and their names ("Part c, locked" / "answered correctly").
- Next part, New values for Part x (drill only) and Reset on the last part.
- No "Try this part again".
- The completion note text for the kind.
- Datum on CYUs with three or more tabs only: royal blue, one reward from the list, rewards rotated by book order, caption form.
- The Technology Instructions button, where the CYU has one.
- Typed-answer checking.

**a11y:**
- Focus lands on the feedback after a pick.
- The feedback ends with "All N parts answered." only once.
- Unlock messages: "Part c is now unlocked. 3 parts remain."
- Reset focuses Part a without a double read.
- Locked tabs are announced.
- New values is announced.
- The Technology Instructions window opens, traps focus and returns focus on close.

**book:**
- The CYU tests the example's skill with the example's method and terms (memory cyu-match-method-not-words).
- The part order puts the general method before any shortcut (skill "Order of parts").

**math:**
- At least 2,000 builds per CYU.
- Use `probe(v)` when present: typing each distractor's value shows its own feedback.
- A retake can't be answered from memory (skill "Question integrity" 8).

**adversary:**
- Click locked tabs.
- Use New values right after a correct answer, then go back to that tab.
- Reset on the last part during feedback.
- Type the earlier part's value into a later part.
- Show answer, then try to get the check.

**design:**
- The CYU assesses the objective of the example it follows.
- Multi-part order and the linked or drill choice suit the skill.
- No part gives away another.

**data:**
- A real-world scenario appears only when the example uses one (skill "Setup line").
- Real data carry one short source line: agency, linked title, year; no typed URL, access date or variable list (LANES.md, lane 13; Hala 2026-12-07).

**build:**
- The test hook `__hwTest` or `__cyuTest` is last in the script.
- The CYU file name is kept. The CYU title is not the file name rule (memory widget-file-name-matches-title).

## Output

Run folder: `QB-source/Claude outputs/<BOOK>_CYU_<ids>_walk_<date>/`. It holds:
- the 13 `findings_<lane>.md` files
- the 13 `checklist_<lane>.md` files
- `MERGED_FINDINGS.md`

Measure the reach of every lesson-wide item across the lesson's widgets before the report (`hawkes-widget-walk-lanes` step 7b). Report to Hala once, as step 8 describes, with one list she can approve in one answer. Fix nothing before her yes; then fix every approved item of the lesson in one batch (step 9).
