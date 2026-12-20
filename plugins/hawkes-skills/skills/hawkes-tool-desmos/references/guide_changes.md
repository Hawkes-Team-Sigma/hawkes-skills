# Desmos instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_Desmos_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide (Hala
2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and updates"
section is Desmos's history only: "June 2026 | All | Desmos Graphing Calculator (web), as of June 2026:
the version the steps and screenshots in this guide were first made with.", then one row per Desmos
change that made us change steps, results or grading. Earlier Desmos entries, if any, are in
`hawkes-ot-walk/references/guide_changes.md` (the shared log for tools without an expert skill).

## 2026-12-19: OT walk 3.3 rows (Hala "Yes" to the fix list, "Yes, publish 3.3" to the before/after page)
- 3.3 Percentile: "No percentile function" was wrong (Desmos has quantile); now "quantile does not use the textbook's method".
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`).

## 2026-12-18: OT walk 8.5 F48 rows (Hala "Yes, all as recommended")
- "Functions and differences by section" 8.1, 8.4, 8.5 Minimum Sample Size: Function adds "; chisqdist(n-1).cdf, a list
  filter and min for a standard deviation".
- 8.5 Confidence Interval: Variance; Standard Deviation: Difference "Table values are rounded; the last digit can
  differ." becomes "Table values are rounded, and the table has no row for some df (Example 8.5.4 uses df = 70 for
  df = 74), so the interval can differ from the book's." (F9). The menu name already reads "chi-squared
  distribution" as DS-3 asks; unchanged.
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`); audit after: see the 8.5 close.

## 2026-12-06: function rows (Hala "Yes, all")
- "Functions and differences by section": new 2.1 row Qualitative Frequency Distribution (count(L[L=c])
  for c=[1...k], categories coded 1 to k); 4.5, 4.6 adds Distinguishable Permutations and
  n!/(n1!n2!...); 10.5 adds Chi-Square Left-/Right-Tailed Probability (cdf) and Cumulative Probability
  (Left or Right); 12.3 adds Confidence Intervals for Slope & y-Intercept and ttest(b). PDF reprinted.
  Same batch: Function Finder r-squared card rewritten, Sources line on all Desmos cards, new Desmos
  cards Distinguishable Permutations and Qualitative Frequency Distribution. Audit 0 findings;
  snapshot accepted. No "Changes and updates" row: our own edit, not a Desmos change.

## 2026-12-06: audit baseline (no edit)
- First `audit_desmos_guide.py` run: two operations with a Desmos card have no row in "Functions and
  differences by section" (Chi-Square Left-/Right-Tailed Probability, ch 10; Confidence Intervals for
  Slope & y-Intercept, ch 12). Proposed to Hala with the Desmos expert findings; nothing applied. No
  snapshot yet: `--accept` after the first approved update.
