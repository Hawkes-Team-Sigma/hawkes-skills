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
   - check 15: one tool's panels in a chapter (and in chapters with the same functions) that do the same job differently (data step, top note, route); the fix is the majority or newest approved form, applied to every outlier by name
   Each pattern gets one fix applied to every panel it reaches, listed by name, and a line saying whether a check script should catch it from now on (`check_ot_drift.py` or a new check; memory hawkes-tool-is-ours).
5. **Conflicts.** Two fixes touching the same text, or contradicting each other: written rule, then newest decision, then the majority form across the eight panels. One combined fix. No rule settles it → Hala.
6. **Stale screenshots.** One list: every panel the reviewers or the manifest flagged as older than a tool change that touches it, with what the live walk showed (confirmed same / differs / not walked). "Differs" is a MUST: re-capture, then git-grep the old claim in beg-evaluation, QB-source and hawkes-skills (OT, Function Finder, QB tech blocks, instructor guides) and list every copy (memory minitab-22-6-welch-df).
7. **Ideas to make it better** (Hala 2026-12-03: "the final agent will propose ideas to make it better"). Kept apart from the fixes. Fixes bring panels up to the rules; ideas ask what would make the panels clearer, shorter or easier for a student, even where no rule is broken. Sources:
   - patterns from step 4 that no rule covers
   - reviewers' Ideas sections, JUDGMENT items, "Dropped (no rule)" items and cross-tool notes
   - a tool whose panel does something better than the others (a clearer note, a shorter route, a better picture) that the others could copy
   Each idea: what to change, the panels it touches, one line on why it helps students, reviewer IDs, size (small / medium / large), Recommended or Optional. Order by benefit. "None needed" when that is the truth; never pad. Nothing is applied without Hala's yes.
8. **Fix order.** MUST first, then grouped by widget file, so one batch of edits does it all.

9. **Reach before the final list (SKILL step 11b).** The draft says exactly what must be measured for each pattern: the grep, the check or the headless live run. For a finding that changes an Excel route, the measurement is `excel_impact.py <route>` (hawkes-tool-excel); for a Minitab dialog, menu path or Calculator function it is `minitab_impact.py <route or dialog>` (hawkes-tool-minitab); for an R function or package it is `r_impact.py <function>` (hawkes-tool-r); for a Desmos menu, function or template it is `desmos_impact.py <route>` (hawkes-tool-desmos); for a Rguroo dialog or distribution it is `rguroo_impact.py <route>` (hawkes-tool-rguroo); for an SPSS menu path, Compute Variable function or syntax command it is `spss_impact.py <route>` (hawkes-tool-spss); for a TI-84 command on a Finder card it is `ti84_impact.py <command>` (hawkes-tool-ti84). Each marks each panel walked, not walked or changed since its walk. The main session measures across every OT panel and copy and sends the lists back. In the final list, every pattern names each panel it reaches, with that panel's evidence and its exact fix, audited against the rule like any finding. Never "not measured", "probably" or "the others may". These items are part of this walk's one batch, not follow-ups. Hits in QB copies (tech-block templates, writer JSONs, thread questions), Learn or GT book text are NOT in the batch: list them in a separate "Logged for QB" section (where, what the student sees, evidence, proposed fix), with no decision asked of Hala in this walk (SKILL "OT only; everything else is logged", Hala 2026-12-05). When the reach is too large for one batch, propose the split as a decision for Hala; never split on your own.
10. **Earlier walks' logged items.** When the brief carries a previous walk's `NEW_FINDINGS.md`, audit each line like any finding and fold it into this walk's one list.
11. **One answer from Hala.** The list must let her approve the whole walk at once: every fix, pattern, idea and decision, with a recommendation on each decision. Nothing is held back for a later round, and nothing in the report asks "what next".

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
