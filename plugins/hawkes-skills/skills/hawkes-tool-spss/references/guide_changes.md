# SPSS instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_SPSS_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide (Hala
2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and updates"
section is SPSS's history only: "July 2026 | All | IBM SPSS Statistics 32.0.0.0: the version the steps
and screenshots in this guide were first made with.", then one row per SPSS change that made us change
steps, results or grading. Earlier SPSS entries, if any, are in `hawkes-ot-walk/references/guide_changes.md`
(the shared log for tools without an expert skill).

## 2026-12-30: 11 rows and one source link (Hala "Yes" to the before/after page)
- "Functions and differences by section": new 9.5 row Confidence Interval: Ratio of Two Variances. 8.1, 8.4, 8.5 Minimum
  Sample Size names a route for each of mean, proportion and standard deviation. 9.4 drops Compute Variable (no longer
  taught). 10.4, 10.6, 10.7, 11.2, 11.3, 11.4 and 11.6 name the critical-value function; 11.4 also names Weight Cases.
  12.3 slope row: the three-decimal-places note.
- Sources: Pareto Charts goes to the IBM SPSS Statistics 32 page quoted as `spss_pareto`.
- Audit fix the same day: the builder now reads "Graphs > Bar, keep Simple" and "Graphs > Line, keep Simple" (five false
  route changes). PDF reprinted; snapshot accepted.

## 2026-12-30: OT walk chapter 12 (Hala "Yes, all. All 75 fixes and my 3 recommendations", 2026-12-30)
- 12.1 row split in two: the correlation coefficient r is Analyze > Correlate > Bivariate; the coefficient of determination stays
  Regression > Linear, Model Summary. Same route as the panels and the Function Finder card.
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`).

## 2026-12-19: OT walk 3.3 rows (Hala "Yes" to the fix list, "Yes, publish 3.3" to the before/after page)
- 3.3 Descriptive Statistics: One Variable: Frequencies > Quartiles becomes Explore > Statistics > Percentiles, Method AEMPIRICAL, with when it can differ.
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`).

## 2026-12-19: OT walk 3.1 F51 (Hala "Yes, all as recommended")
- "Functions and differences by section" 2.3 Dot Plot: the difference cell adds "To mark the mean, median or mode on the
  plot, draw it with Graphs > Chart Builder." Reference lines never show on the Graphs > Scatter/Dot chart
  (SPSS 32.0.0.0, live 2026-12-19).
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`); audit after: see the 3.1 close.

## 2026-12-18: OT walk 8.5 F48 rows (Hala "Yes, all as recommended")
- "Functions and differences by section" 8.1, 8.4, 8.5 Minimum Sample Size: the difference cell adds "Standard
  deviation: File > New > Syntax; INPUT PROGRAM / LOOP builds n = 2 to 5000 and SIG.CHISQ finds the smallest n in the
  textbook's table (Example 8.5.6: 1337); for a small d, change 5000 to 100000." (findings_spss.md SP-13; F8 for the
  100000). Sources add IBM 32 "Tail probability functions".
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`); audit after: see the 8.5 close.

## 2026-12-18: Minimum Sample Size row, the proportion route (OT walk 8.4 T11, Hala "Yes, all as recommended")
- "Functions and differences by section" 8.1, 8.4, 8.5 Minimum Sample Size: the difference cell adds "Proportion:
  Analyze > Power Analysis > Proportions > One-Sample Binomial Test with Precision, Wald; gives the textbook formula's
  n." (live SPSS 32.0.0.0: Wald N 4121 for 8.4.5 and 382 for 8.4.6a; OT walk 8.4 findings_spss.md SP-1). Sources add
  IBM "Power Analysis of One-Sample Binomial Test". PDF reprinted with Edge headless (`--print-to-pdf
  --no-pdf-header-footer`). Audit after: see the 8.4 close.

## 2026-12-17: 8.3 row names the summary-statistics route (OT walk 8.3 T14, Hala "Yes, all as recommended")
- "Functions and differences by section" 8.3 t-Interval (mean, sigma unknown): the tool cell adds "(raw data); from summary
  statistics, syntax MATRIX DATA then ONEWAY /STATISTICS DESCRIPTIVES /CRITERIA CILEVEL /MATRIX = IN(*)"; the difference cell,
  empty before, says SPSS has no interval procedure that takes summary statistics, so the example enters them as a matrix for
  One-Way ANOVA (two copies of the group) and reads group 1. PDF reprinted. Audit after: the 8.3 advisory row is gone; the 8
  findings left are route changes from other walks, not accepted here.

## 2026-12-14: 5.4 difference cell, SPSS argument order (OT walk 5.4 I1, Hala "Yes, all as recommended")
- "Functions and differences by section" 5.4 Hypergeometric Probability: difference cell, empty before, now
  "The arguments go in SPSS's order (x, N, n, k), not the textbook's order." Same words as the OT 5.4.2-5.4.5
  SPSS step ("Complete the expression in SPSS's order (x, N, n, k) so it reads ..."). PDF reprinted.
- Audit after: 6 findings, all from before this edit (section 4 Pareto source, section 7 five chart routes
  changed by other walks); snapshot not accepted over them, logged in OT walk 5.4 NEW_FINDINGS (N7).

## 2026-12-14: 5.4 difference cell, SPSS argument order (OT walk 5.4 I1, Hala "Yes, all as recommended")
- "Functions and differences by section" 5.4 Hypergeometric Probability: difference cell, empty before, now
  "The arguments go in SPSS's order (x, N, n, k), not the textbook's order." Same words as the OT 5.4.2-5.4.5
  SPSS step ("Complete the expression in SPSS's order (x, N, n, k) so it reads ..."). PDF reprinted.
- Audit after: 6 findings, all from before this edit (section 4 Pareto source, section 7 five chart routes
  changed by other walks); snapshot not accepted over them, logged in OT walk 5.4 NEW_FINDINGS.

## 2026-12-06: rows for the three missing operations (Hala "Yes, all")
- "Functions and differences by section": new 8.2 row t-Probability (cdf) (Transform > Compute Variable,
  CDF.T); 10.5 card cell adds Chi-Square Left-/Right-Tailed Probability (cdf) and the tool cell adds
  SIG.CHISQ; 12.3 card cell adds Confidence Intervals for Slope & y-Intercept; 4.5, 4.6 cell adds
  Distinguishable Permutations (new Function Finder card the same day, on the 4.5.10 widget frames).
  PDF reprinted. Audit after: 0 findings; snapshot accepted.

## 2026-12-06: audit baseline (no edit)
- First `audit_spss_guide.py` run: three operations with an SPSS card have no row in "Functions and
  differences by section" (t-Probability (cdf), ch 8; Chi-Square Left-/Right-Tailed Probability (cdf),
  ch 10; Confidence Intervals for Slope & y-Intercept, ch 12). Sources: all 16 IBM links now quoted in
  tool_docs.py (two added the same day). Proposed to Hala with the SPSS expert findings; nothing
  applied. No snapshot yet: `--accept` after the first approved update.
