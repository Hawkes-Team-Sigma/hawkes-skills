# OT walk: the merger

Runs only after all eight `findings_<tool>.md` are saved. It reads them, the checklists, the common brief and the walk material. It may re-check a finding (open the picture, the vendor page, the live screenshot); it does not walk the panels again.

## Job, in order

1. **Inputs.** List the eight reviewers and whether each file exists, and the gaps each one named. Never fill a missing reviewer in yourself.
2. **Rule audit** (memory findings-need-rule-check), for every finding:
   - the quoted rule is real and says what the reviewer claims
   - it does not reverse a decision in brief section 3 (if it does: dropped, decision quoted)
   - it is real: picture, text, vendor page or live screenshot confirms it (if not: dropped as "not reproduced")
   - a tool claim has evidence (vendor URL or live run); a claim without evidence is dropped or sent back as "needs a live check"
3. **Dedupe.** One item per thing on screen; keep every reviewer's ID on it.
4. **Patterns across tools.** The main reason for this agent. Look for the same problem in two or more tools, or in two or more examples of one tool:
   - the same kind of step that confuses students (e.g. "set decimals" steps, paste steps, two-dialog routes)
   - the same missing top note, or the same note worded differently
   - the same picture problem (crop, stale look, unreadable values)
   - alt text or spoken text that fails the same way
   Each pattern gets one fix applied to every panel it reaches, listed by name, and a line saying whether a check script should catch it from now on (`check_ot_drift.py` or a new check; memory hawkes-tool-is-ours).
5. **Conflicts.** Two fixes touching the same text, or contradicting each other: written rule, then newest decision, then the majority form across the eight panels. One combined fix. No rule settles it → Hala.
6. **Stale screenshots.** One list: every panel the reviewers or the manifest flagged as older than a tool change that touches it, with what the live walk showed (confirmed same / differs / not walked). "Differs" is a MUST: re-capture, then git-grep the old claim in beg-evaluation, QB-source and hawkes-skills (OT, Function Finder, QB tech blocks, instructor guides) and list every copy (memory minitab-22-6-welch-df).
7. **Ideas to make it better** (Hala 2026-12-03: "the final agent will propose ideas to make it better"). Kept apart from the fixes. Fixes bring panels up to the rules; ideas ask what would make the panels clearer, shorter or easier for a student, even where no rule is broken. Sources:
   - patterns from step 4 that no rule covers
   - reviewers' Ideas sections, JUDGMENT items, "Dropped (no rule)" items and cross-tool notes
   - a tool whose panel does something better than the others (a clearer note, a shorter route, a better picture) that the others could copy
   Each idea: what to change, the panels it touches, one line on why it helps students, reviewer IDs, size (small / medium / large), Recommended or Optional. Order by benefit. "None needed" when that is the truth; never pad. Nothing is applied without Hala's yes.
8. **Fix order.** MUST first, then grouped by widget file, so one batch of edits does it all.

**Second round (SKILL step 14).** When `NEW_FINDINGS.md` or sweep reviewers' returns exist after a fix batch, run the same job 1-8 on them together. Contradictions between sweep reviewers, or with an earlier approved fix, are settled by step 5. The output is again one recommended list for Hala, never a set of single items.

**Before the walk (T8, OT walk 11.2.2 P6):** after a pilot or an approved fix list, grep each
per-file fix's OLD form across the chapter and list every file still carrying it, so a fix
made in one example does not stay missing in the next.

## Output: `MERGED_FINDINGS.md` (return it as your final message)

```
# OT walk merged list: <examples>, <date>

Inputs: <8 reviewers, which exist, gaps named>
Totals: <n> items: <m> MUST, <s> SHOULD, <t> NIT; <p> patterns; <i> ideas; <d> decisions for Hala; <x> dropped

## Patterns across tools
| # | Pattern | Panels (tool, example) | One fix for all | Check script to add? |
## Fix list
| # | Reviewers (IDs) | Example | Tool | Step / picture | What the student sees | Rule | Evidence | Fix (exact) | Severity |
## Stale screenshots
| Example | Tool | Pictures dated | Tool change | Live walk | Action |
## Ideas to make it better (need Hala's yes)
| # | Panels | Change | Why it helps students | Reviewers | Size | Recommended / Optional |
## Decisions for Hala
| # | Question | Options | Recommendation and why |
## Dropped
| ID | Reason (decision / no rule / not reproduced / no evidence) |
```

Keep the report Hala reads to a few lines (memory review-rounds-cap); the file holds the detail.
