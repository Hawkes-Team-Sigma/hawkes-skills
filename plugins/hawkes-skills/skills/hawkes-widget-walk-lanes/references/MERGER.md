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
5. **Systemic items.** When the same problem appears in two or more widgets, or the consistency lane shows a pattern, propose one fix applied to every widget it reaches. List them by name, and say whether the audit tool should get a check for it (memory hawkes-tool-is-ours).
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
7. **Fix order.** MUST first. Then group by widget and by file region, so one batch of edits does it all.

## Output: `MERGED_FINDINGS.md`

```
# Merged fix list: <widgets>, widget walk (<date>)

Inputs: <13 lanes, which exist, gaps each lane named>
Totals: <n> items: <m> MUST, <s> SHOULD, <t> NIT; <d> decisions for Hala; <x> dropped

## Conflicts and how they were resolved
| # | Conflict | Resolution (rule or decision quoted) |

## Fix list
| # | Lanes (IDs) | Widget | Step/Part | Build/Size | What the student sees | Rule | Fix (exact) | Severity |

## Systemic fixes (apply to every widget named)
## Enhancements recommended (need Hala's yes)
| # | Widget(s) | Change | Why it helps students | Lanes | Size | Recommended / Optional |
## Decisions for Hala
| # | Question | Options | Recommendation and why |
## Dropped
| Lane ID | Why (no rule / reverses <decision> / not reproduced / duplicate of #n) |
## Gates to run after the fixes
## Process notes (stale skill lines, missing tool checks, brief gaps)
```

Write in plain words, short sentences, and no chatty AI language. The report goes to Hala as is.
