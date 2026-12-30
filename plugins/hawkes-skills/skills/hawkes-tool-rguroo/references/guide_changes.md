# Rguroo instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_Rguroo_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide (Hala
2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and updates"
section is Rguroo's history only: "July 2026 | All | Rguroo 3.0: the version the steps and screenshots
in this guide were first made with.", then one row per Rguroo change that made us change steps,
results or grading. Earlier Rguroo entries, if any, are in `hawkes-ot-walk/references/guide_changes.md`
(the shared log for tools without an expert skill).

## 2026-12-30: 11 rows (Hala "Yes" to the before/after page)
- "Functions and differences by section": new 9.5 row Confidence Interval: Ratio of Two Variances. 1.3 names Random
  Selection. 3.3 Descriptive Statistics and Box Plot start with Art of Stat, Exclusive Method. 6.2-6.5, 6.4, 7.2-7.3 and
  8.2 name the distribution. 11.6 names the critical value. 12.3 rows name Simple & Multiple Regression only, with the
  Details section that holds each interval. PDF reprinted; snapshot accepted.

## 2026-12-30: OT walk chapter 12 (Hala "Yes, all. All 75 fixes and my 3 recommendations", 2026-12-30)
- The link text "User's Guide" uses a straight apostrophe, as on the panels.
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`).

## 2026-12-19: OT walk 3.3 rows (Hala "Yes" to the fix list, "Yes, publish 3.3" to the before/after page)
- 3.3 Descriptive Statistics: One Variable: "can differ when n is odd"; the Art of Stat applet's Exclusive Method is named as the textbook's.
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`).

## 2026-12-19: OT walk 3.1 F51 (Hala "Yes, all as recommended")
- "Changes and updates" 5.1 Discrete Random Variable: the sentence ends at "with the probabilities as Frequency."
  The rest, "in place of Summary Statistic, which has no Frequency box", was false: Summary Statistic has a
  Frequency dropdown (Rguroo 3.6, read live 2026-12-19, RG-11).
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`); audit after: see the 3.1 close.

## 2026-12-18: OT walk 8.5 F48 rows (Hala "Yes, all as recommended")
- "Functions and differences by section" 8.1, 8.4, 8.5 Minimum Sample Size: Function adds "; Data > Transform with R
  code (pchisq) for a standard deviation".
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`); audit after: see the 8.5 close.

## 2026-12-15: Probability Calculator link split by section (OT walk 6.2 F24; Hala "Yes, all as recommended")
- Sources: "Rguroo User's Guide — Probability Calculator" becomes two links with anchors, "(continuous)"
  to #probability-distributions-continuous-normal-student-t-chi-square-f-and-more and "(discrete)" to
  #probability-distributions-discrete-binomial-poisson-hypergeometric-and-more. PDF reprinted (Edge headless).
  No "Changes and updates" row. No `--accept`: the audit's one route change (Discrete Random Variable) is
  from other work.

## 2026-12-12: 4.5, 4.6 route cell says double-click (OT walk 4.5 F2; Hala "Yes, all")
- "Functions and differences by section", 4.5, 4.6 Rguroo cell: "... > Scientific Calculator" ->
  "... > double-click Scientific Calculator" (live Rguroo 3.6: a single click only selects it).
- "Changes and updates": new row "December 2026 | 4.5, 4.6 | Rguroo 3.6: a single click on Scientific
  Calculator only selects it. The Factorial, Permutation, Combination, and Distinguishable Permutations
  steps say to double-click it." PDF reprinted (Edge headless). Audit after: 0 findings (snapshot not
  re-accepted; the main session accepts at commit). Commit: pending (main session).

## 2026-12-06: rows for the three missing operations (Hala "Yes, all")
- "Functions and differences by section": new 8.2 row t-Probability (cdf) (Probability Calculator >
  Continuous, Student t, Values ⇒ Probability); 10.5 card cell adds Chi-Square Left-/Right-Tailed
  Probability (cdf); 12.3 card cell adds Confidence Intervals for Slope & y-Intercept, and both 12.3
  tool cells name Simple Regression or Simple & Multiple Regression (QB uses the first, the Function
  Finder the second; both are in the User's Guide). 4.5, 4.6 cell adds Distinguishable Permutations
  (new Function Finder card the same day). PDF reprinted. Audit after: 0 findings; snapshot accepted.

## 2026-12-06: audit baseline (no edit)
- First `audit_rguroo_guide.py` run: three operations with a Rguroo card have no row in "Functions and
  differences by section" (t-Probability (cdf), ch 8; Chi-Square Left-/Right-Tailed Probability, ch 10;
  Confidence Intervals for Slope & y-Intercept, ch 12). Proposed to Hala with the Rguroo expert
  findings; nothing applied. No snapshot yet: `--accept` after the first approved update.
