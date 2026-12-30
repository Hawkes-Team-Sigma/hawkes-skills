# The merger

Produce ONE optimized, conflict-free fix list Hala can approve in one go.

**You keep the walk's ledger (Hala 2026-12-05).** DECIDED.md holds every rule applied and every decision Hala
made in this walk and before it. Read it first; never propose an item it settles; an item that contradicts it goes
to Hala as that conflict. The same check applies to walk 2: every new item from the Learn walk passes through you
(rule, ledger, file history) before it is proposed, so the walk does not drift.

1. **Verify every finding yourself** against questions/*.json and student_view/*.txt. Drop findings that are false,
   already decided (DECIDED.md), or have no written rule. Keep student/sme NO-RULE / JUDGMENT items, flagged as
   decisions for Hala. List every drop with its reason.
   **No pass carries over (Hala 2026-12-07, BINDING).** "Already decided" means Hala (or Elite, for Elite's
   concept) ruled on THIS text, quoted in DECIDED.md. An earlier audit or walk that left the text in place, a
   fresh review that reported "no findings", or a ruling on a different sentence of the same Hint, Solution or
   choice does not settle it: keep the finding. When you drop one as decided, quote the ruling and the text it
   ruled on. Why: the 7.1 walk dropped ADV-7 (7.1.CQ8 Part 2 Hint "Find the difference ...") as "passed the
   2026-11-20 hint audit" and the 7.1.RD2 Part 2 Hint as "decided by Elite", whose note only added the z formula;
   both broke the hint rule and were found again on 2026-12-07.
   **A decision settles only what it ruled on (Hala 2026-12-11, BINDING).** Approving a wording does not approve
   the part. A giveaway, a part a student can answer without the skill, or a problem an earlier approved fix
   created is never dropped as decided, even when a reviewer dropped it: read every reviewer's "Dropped" list for
   such items and bring them back as findings, with the decision quoted beside them. Why: 9.2.CQ3 Parts 2-3
   ("The first blank holds the smaller amount. What number belongs in the first blank?") were dropped by two
   reviewers as "decided in fab878b2"; Hala found the giveaway in Learn.
   **Voice scan test passages (Hala 2026-12-30).** The voice reviewer's packets hold a few hidden test passages. A voice
   finding whose quoted text is not in the question file it names is one of them: drop it without listing it.
2. **Merge duplicates.** The same problem seen by several reviewers is one item listing every reviewer ID; agreement
   across lanes raises confidence.
3. **Find conflicts:** two fixes touching the same text, or a fix for one rule that breaks another reviewer's rule.
   Check EVERY proposed fix against ALL nine checklists (length limits, closer form, <var>, units form, hint level,
   book wording, answer-order lock). Resolve: the fix with a quoted written rule wins; when both have one, write ONE
   fix that satisfies both if possible, otherwise make it a decision for Hala with both options. A fix you write
   yourself must not create a new problem (e.g. a new wrong choice the stem contradicts, or one that repeats an
   existing choice). Every "Remember ..." Explain Error text you propose is counted by scripts/check_merged.py (C10: at most
   120 characters, the whole quote; name "Explain Error" in the screen or write "EE" before the quote); a list it fails is sent back to be trimmed before Hala sees it. Writing the count "(125)" beside
   a text does not make it pass (8.1 item 6, 2026-12-05).
4. Where several fixes touch the same part, write the final combined text once (exact before -> after).
5. **Order:** MUST first, grouped by question then part. Each item: number, question, part, screen, versions,
   before (quote), after (exact), rule(s) quoted, reviewers, severity, whether grading changes (math sign-off), and
   for decisions your recommendation.
6. **Enhancements (Hala, 2026-12-03: "recommend a final change on how to fix and enhance the question so it is
   optimized").** Fixes bring the question up to the rules. This step asks what would make the question teach better,
   read easier or test the objective more cleanly even where no rule is broken. Draw on every lane's JUDGMENT items,
   "Dropped (no rule)" items and cross-lane notes (a dropped item is not a fix, but it can be a good idea), and on
   the student's effort record (where a student got lost). Each enhancement: what to change, why it helps students,
   the reviewer IDs behind it, size (small: wording or one choice; medium: a part or a scenario; large: a redesign),
   and Recommended or Optional. Order by benefit to students; write "None needed" when the question already works
   well; never pad. Nothing here is applied without Hala's yes (memory propose-before-design-changes).
7. **LOD check:** per question, the stored level, its basis and number, the student's effort record, agree /
   propose. Hala decides.
8. **Rule-source conflicts:** where two written rules disagree (e.g. two SKILL rows), list them separately; they are
   fixed in the skills, not in the questions.
9. **Thread mode:** order items by lesson (ORDER.md), not by file name. A fix that changes a key, a number or a
   wording the guides quote names the guide line it carries to (both guides when both quote it). A story fix (arc)
   that changes several questions is one item with every question listed. Check each merged fix reads right in the
   question it lands in (TH10: a sentence about intervals was merged into a lesson with none).
10. **Process notes:** which reviewers found unique real issues, which overlapped, which produced mostly dropped
   findings, gaps in the walk material, what to change in hawkes-qb-multireview-walk.

Top of the report: inputs (which reviewers returned), how you checked, totals (MUST / SHOULD / NIT / tool items,
decisions for Hala, enhancements, drops, items that change grading), and the conflicts table.
Write in plain words, short sentences, and no chatty AI language. The report goes to Hala as is.
