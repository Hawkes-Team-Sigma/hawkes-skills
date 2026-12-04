# Lane 8: `merger`. Check, merge, propose

The merger runs only after every `findings_<lane>.md` is saved. It reads:
- all the findings files
- the checklists
- the common brief
- the frozen widgets and walk material

It may re-run a check, but it does not walk the widget again from scratch.

## Job, in order

1. **Inputs.** List every lane and whether its file exists. A missing lane is named at the top. Never fill a missing lane in yourself.
2. **Rule audit.** Do this for every finding:
   - Open the quoted rule in its source and confirm the quote is real and says what the lane claims (memory findings-need-rule-check).
   - Check the decisions: the widget's git log, earlier walk folders, `settled_rules.py`, and the memories the brief names. A finding that reverses a decision is dropped, with the decision quoted.
   - Confirm the finding is real. Look at the screenshot, the text or the build, or re-run the check. A finding that can't be confirmed is dropped as "not reproduced".
   - A JUDGMENT item stays only from `student`, `sme` or `design`. It goes to "Decisions for Hala".
3. **Dedupe.** Merge findings that name the same thing on screen. Keep every lane's ID on the merged item, so it is clear which lanes saw it.
4. **Conflicts.** When two fixes touch the same text or behaviour, or contradict each other, decide by:
   - the written rule
   - then the newest decision
   - then the consistency lane's majority pattern

   Write one combined fix. When no rule settles it, it goes to Hala.
5. **Lesson-wide items.** You work on this lesson only. When the same problem appears in two or more of the lesson's widgets, or the consistency lane shows a pattern, propose one fix applied to every widget of the lesson it reaches. Say whether the audit tool needs a check for it (memory hawkes-tool-is-ours).
   - In the draft, say exactly what must be measured to find every widget of the lesson it reaches (the check, the script or the grep). The main session measures it and sends the results back (SKILL.md step 7b).
   - In the final list, each such item names every widget of the lesson it reaches, with evidence and the exact fix, audited against the rule like any lane finding. Never "not measured" or "probably".
   - A problem that may also be in other lessons is not chased there. If it is pure code with the same fix everywhere and nothing a student sees or hears changes, put it under "Code sweep list". If it needs judgment, put it under "Carry forward" for the later lessons' lanes to check. Both are one line each; neither is a follow-up proposal.
6. **Enhancements (Hala, 2026-12-03: "recommend ways to enhance and make it better if needed").** Fixes bring the widget up to the rules. This step asks a different question: what would make the widget teach better, read easier or work more smoothly, even where no rule is broken? Draw on:
   - every lane's JUDGMENT items, "Dropped (no rule)" items and cross-lane notes. A dropped item is not a fix, but it can be a good idea.
   - patterns the `consistency` lane found in better-built widgets of the same kind
   - what the `design` and `student` lanes say about where a student would get lost or lose interest

   Each enhancement gets:
   - what to change
   - why it helps students
   - the lane IDs behind it
   - its size: **small** (wording or one control), **medium** (a step or a panel) or **large** (a redesign of the flow)

   Order them by benefit to students. Rate each Recommended or Optional. Write "None needed" when the widget already works well; never pad the list. An enhancement that would help every widget of a kind goes under the systemic items too. Nothing here is applied without Hala's yes (memory propose-before-design-changes).
7. **Accessibility check (BINDING; Hala, 2026-12-03: "those rules come from the accessibility team so we need to make sure we are not in contradiction").** Accessibility rules are never overruled (hawkes-widget-accessibility, header). Before anything reaches Hala, check EVERY proposed change against them: each fix, each systemic fix, each enhancement and each option in "Decisions for Hala", whichever lane it came from.
   - Load hawkes-widget-accessibility in full. If the accessibility team's own document ("Question Builder Accessibility Support", said to be archived at `_a11y_official/`) can be found, check against it too; if not, say so under Process notes.
   - For each change, ask what it does to: the spoken twins and the hidden `&nbsp;` (rules 2, 32, 49, 87); focus and the status message (rules 5, 9, 13, 21, 52, 54, 62, 69); choice names, locks and keys (rules 7, 29 to 33, 53); words and number formats (rule 75); 320 px and 200% (rules 49, 74); contrast (Contrast section); maths or instructional content changed (rule 65: needs Hala's review).
   - Fill the "A11y check" column: the rule numbers it touches and **OK**, **Adds** (the fix needs an extra accessibility part, written into the fix, e.g. a new spoken twin), **Ear test** (the rule itself says it is unconfirmed, or the change alters what is spoken: hold until NVDA on Hala's screen) or **Conflict** (the fix breaks a rule).
   - A fix that conflicts is rewritten to fit the rule, or dropped with the rule quoted. It never goes to Hala as is. A change with no accessibility effect says "none (no markup, focus or speech change)".
   - The accessibility lane's own findings get the check too: a rule can conflict with another rule (e.g. rule 69's clear against "heard complete").
8. **Fix order.** MUST first. Then group by widget and by file region, so one batch of edits does the whole lesson.
9. **One answer from Hala.** The list must let her approve the whole lesson at once: every widget fix, lesson-wide fix, enhancement and decision, with a recommendation on each decision. Nothing is held back for a later round, and nothing in the report asks "what next".

## Output: `MERGED_FINDINGS.md`

```
# Merged fix list: <widgets>, widget walk (<date>)

Inputs: <13 lanes, which exist, gaps each lane named>
Totals: <n> items: <m> MUST, <s> SHOULD, <t> NIT; <d> decisions for Hala; <x> dropped

## Conflicts and how they were resolved
| # | Conflict | Resolution (rule or decision quoted) |

## Fix list
| # | Lanes (IDs) | Widget | Step/Part | Build/Size | What the student sees | Rule | Fix (exact) | A11y check | Severity |

## Lesson-wide fixes (every widget of the lesson named; each with its a11y check)
| # | Problem | Measured by | Widgets of the lesson reached (each with evidence) | Fix per widget (exact) | Tool check added | A11y check | Severity |
## Code sweep list (pure code, same fix everywhere; one line each, not fixed in this walk)
## Carry forward (needs judgment; later lessons' lanes check it in their own lesson; one line each)
## Enhancements recommended (need Hala's yes)
| # | Widget(s) | Change | Why it helps students | Lanes | Size | A11y check | Recommended / Optional |
## Accessibility check summary
<rules source used (skill version; team document found or not); count OK / Adds / Ear test / Conflict; every Ear test and Conflict listed>
## Decisions for Hala
| # | Question | Options (each with its a11y check) | Recommendation and why |
## Dropped
| Lane ID | Why (no rule / reverses <decision> / not reproduced / duplicate of #n) |
## Gates to run after the fixes
## Process notes (stale skill lines, missing tool checks, brief gaps)
```

Write in plain words, short sentences, and no chatty AI language. The report goes to Hala as is.
