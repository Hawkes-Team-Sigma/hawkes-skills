---
name: hawkes-explore-walk
description: Multi-agent walk of Hawkes Explore the Concept (Interactive) widgets of every type (Discover, Play, Practice, Think Statistically, Calculate). Thirteen independent lanes each walk the widget against their own rules (student clarity and book method, display, one thing per step, SME statistics and answers, no chatty AI language, consistency with same-type widgets, accessibility with screen reader, keyboard and mouse, book match, math engine, adversary, learning design, data and source line, build health), then one merger checks every finding against its rule, dedupes and proposes one fix list. Use for "walk the Explore for 7.2", "review Interactive 10.5", "multi-agent Explore review", "check these Explores before GT", "Explore walk chapter 11". For Check Your Understanding widgets use hawkes-cyu-walk.
---

# Explore walk (multi-agent)

**Load first:**
1. `hawkes-widget-walk-lanes`: the process, the lanes in `references/LANES.md`, the merger in `references/MERGER.md`, and the brief template
2. `hawkes-interactive-html`, especially "The five types", "The student walk-through after every build" items 1 to 19, and "Widget types and figures"
3. `hawkes-widget-accessibility`

This skill adds what is specific to Explore widgets. Pass each lane's add-on below in that lane's prompt.

## Scope and types

**The unit is one lesson (Hala 2026-12-03: "run the widgets of one lesson at a time since they are basically using the same functions and methods").** A walk takes every CYU and every Explore of one lesson (section) together, run as ONE walk with one merger and one fix list: load both hawkes-cyu-walk and hawkes-explore-walk and give each lane both add-ons, the CYU add-on for the CYUs and the Explore add-on for the Explores. Lessons go one at a time. BEG4 chapter order (Hala 2026-12-12): 4, 5, 6 (walked), 3 (3.3a, 3.3b and Explore 3.3 Round Up walked; the rest not), 2 (walked), 7, 1, 8, 9, 11, 10, 12; lessons inside a chapter in book order. A chapter marked walked is passed over unless the tracker shows a widget in it as Walk again. Before starting, check `beg-evaluation/tools/widget_walks.json` (or the tracker's Walked / Walk again marks) and walk every widget of the chapter not shown as Walked. Each agent does its own check on that lesson only (Hala 2026-12-03: "each agent must focus only in its lesson"). A problem that may be in other lessons goes to the code sweep list or `CARRY_FORWARD.md` (hawkes-widget-walk-lanes, "Two kinds of work").

Record each Explore's type in the brief. The type tag is the `hx-type` label, and `widget_kinds.py` lists every Explore by type.

| Type | Goal box | Ending | Model |
|---|---|---|---|
| Discover | one-sentence Objective plus numbered questions | What you found | `Interactive_5.3_Exploring_Poisson_Probabilities.html` |
| Play | How to Play, with a "Goal:" line | score and trophy | `Interactive_3.1_Mean_vs_Median_Showdown.html`, `Interactive_3.3_Outlier_Showdown.html`, `Interactive_4.2_Addition_Rule_Arena.html` |
| Practice | one-sentence Objective plus numbered steps | the finished problem | `Interactive_4.6_From_Counting_to_Probability.html` |
| Think Statistically | Instructions, with a "Goal:" line, and a Scenario menu | What you found, Try another scenario | `Interactive_2.2_Matching_Graphs_to_Questions_Qualitative_Data.html`, `Interactive_2.4_Spot_the_Misleading_Graph.html` |
| Calculate | How to Use This Tool, steps only | none (no checked questions) | `Interactive_3.2_Coefficient_of_Variation_Comparing_Spread_Fairly.html`, `Interactive_6.2_Find_Area_Under_the_Standard_Normal_Curve.html` |

A game is Play, never Practice (memory widget-planning-kind-first).

## Consistency reference set

Give the `consistency` lane:
- the model or models for the widget's type
- every Explore of the same type in the same chapter and the chapter before

The distribution calculators (normal area, inverse normal, t) share one layout. Model: 6.2 Normal Area (skill "Calculate").

## Lane add-ons for Explore widgets

**student:**
- Walk every step in order, then use "Explore on your own" or free play, then "Try another scenario" for each scenario in the menu.
- Walk-through items 1 to 3:
  - The Objective names what the student finds out and ties it to the scenario's question.
  - The numbered questions match the steps.
  - What you found answers the Objective and the scenario's question first.

**display:**
- Canvases and SVG curves at every width.
- The phone layout repeats a watched value under its control (item 18).
- Animations finish without overlap.
- The type tag is a square-cornered label, not a pill.

**load (the main lane for Explores):**
- List each step's screen.
- Anything the step doesn't use is a finding: a panel, a column, a readout or a result (items 5 and 17; memory discover-builds-the-why "One thing at a time").
- The instruction says what to set and what to watch (item 4).
- A question never names a number not yet shown (item 6).
- Calculate: How to Use has steps only, no goal sentence.

**sme:**
- Every number on screen and in feedback follows the book's route. Show the table value beside a z rounded to two places (item 7).
- "=" when exact, "≈" only when rounded (item 19).
- Statements stay inside what the data show (item 9).
- With fixed real data, the table route and technology give the same rounded answer in every scenario (item 13).
- Typed numeric steps are checked to the decimals the step asks for, with feedback for each common wrong value (memory discover-builds-the-why "Typed over choices").

**voice:**
- Book conclusion wording (item 10).
- No idioms ("sit on", "drives", "a little").
- Verdict words: "Correct." for a right answer, "Not quite." for a wrong one, as in the CYUs; never "Not a match." (lesson 2.2 walk H9, Hala 2026-12-04).

**consistency:**
- The same goal box heading for the type, with the Show/Hide collapse every type's goal box has.
- Shared frame parts (goal box, scenario box, tabs, end button, source line) compared across every Explore type of this chapter and the chapter before, not only the widget's own type.
- The same frame order: banner and tag, goal box, scenario, middle, ending, Datum's send-off, end button, data sources (skill "One frame for every type").
- The same end button for the type.
- The same Scenario menu behaviour.
- The same typed-step checking.

**a11y:**
- The heading ends with "Activity type: <type>."
- Sliders work with the arrow keys and announce their value.
- Canvases have a description that states the question, not the answer.
- Run, Reset and Draw are announced once.
- Game score and round changes are announced without interrupting feedback.

**book:**
- The Explore's one idea is the idea the section teaches.
- When the widget sets something up differently from the book, the scenario says so and says what the book does (item 14).
- Notation that reads backwards is explained where it first appears (item 15).

**math:**
- Run the slider and input ends, zero, and boundary values.
- Simulations: check the long-run behaviour matches theory, using a fixed seed or many runs.
- Typed-step tolerance.

**adversary:**
- Drag sliders fast.
- Run or Draw repeatedly.
- Reset in the middle of an animation.
- Switch scenarios in the middle of a step.
- Answer a step before running the action it asks about.
- In Play, score points without understanding (guessing patterns, a repeated round).
- Retake a part with one fixed setting and a fixed answer: it must take its setting from a small pool (hawkes-interactive-html, Question integrity 8, third bullet).

**design:**
- The type fits the goal (skill "The five types").
- The goal uses the type's verb (the goal-sentence table).
- Every step builds the idea from the example's method. No rule is offered as a choice. No look-up question whose answer sits in a readout (memory discover-builds-the-why).
- Nothing answers a question before it is asked, including the figure (item 17).
- An added step is named in the goal (skill "An added step changes the goal too").
- A part with one fixed setting and a fixed answer (no Try another) takes its setting from a small pool in a fixed order that alternates the answers (hawkes-interactive-html, Question integrity 8, third bullet).

**data:**
- Scenario menus list real situations named by the situation, not the result.
- Each scenario says who is asking and what decision it informs (item 12).
- Real data carry one short source line: agency, linked title, year; no typed URL, access date or variable list (LANES.md, lane 13; Hala 2026-12-07).

**build:**
- The file name after `Interactive_X.Y_` equals the title word for word (memory widget-file-name-matches-title).
- No technology commands in readouts (memory no-tech-steps-in-widgets).
- The test hook is present when the widget generates values.

## Output

Run folder: `QB-source/Claude outputs/<BOOK>_Explore_<ids>_walk_<date>/`. It holds:
- the 13 `findings_<lane>.md` files
- the 13 `checklist_<lane>.md` files
- `MERGED_FINDINGS.md`

Measure the reach of every lesson-wide item across the lesson's widgets before the report (`hawkes-widget-walk-lanes` step 7b). Report to Hala once, as step 8 describes, with one list she can approve in one answer. Fix nothing before her yes; then fix every approved item of the lesson in one batch (step 9).
