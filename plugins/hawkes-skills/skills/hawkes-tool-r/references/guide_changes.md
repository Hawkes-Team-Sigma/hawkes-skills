# R instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_R_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide (Hala
2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and updates"
section is R's history only: the version the steps and screenshots were first made with
("July 2026 | All | R 4.6.1 with the BSDA package 1.2.2 ..."), then one row per R or package release
that made us change steps, results or grading. Earlier R entries, if any, are in
`hawkes-ot-walk/references/guide_changes.md` (the shared log for tools without an expert skill).

## 2026-12-19: OT walk 3.3 rows (Hala "Yes" to the fix list, "Yes, publish 3.3" to the before/after page)
- 3.3 Descriptive Statistics: One Variable: function cell now quantile(x, type = 2), IQR(x, type = 2), summary(), fivenum(); Difference says type = 2 is
  the textbook's percentile method, when it can differ, and that type = 7 is the default. Three Sources links moved from R-devel to the release refman.
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`).

## 2026-12-18: OT walk 8.5 F48 rows (Hala "Yes, all as recommended")
- 8.5 Confidence Interval: Variance; Standard Deviation: Difference "Table values are rounded; the last digit can
  differ." becomes "Table values are rounded, and the table has no row for some df (Example 8.5.4 uses df = 70 for
  df = 74), so the interval can differ from the book's." (F9).
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`); audit after: see the 8.5 close.

## 2026-12-15: Sources link pinned to the release refman (OT walk 6.2 F23; Hala "Yes, all as recommended")
- Sources: the Normal distribution link moves from the R-devel page (stat.ethz.ch/R-manual/R-devel) to the
  release refman (search.r-project.org/R/refmans/stats/html/Normal.html), the `r_norm_defaults` key. Same
  page text, a version students use. PDF reprinted (Edge headless). No "Changes and updates" row: our own
  edit, not an R release. No `--accept`: the audit's one route change (Pareto Chart) is from other work.

## 2026-12-12: Changes and updates row for R 4.6.2 (OT walk 4.5 F34 reach; Hala "Yes, all")
- New row "December 2026 | 4.5, 4.6 | R 4.6.2: the counting results are the same as in R 4.6.1, and the
  screenshots for these sections show R 4.6.2." It goes live with the F34 ch04 R retake (capture run).
  PDF reprinted (Edge headless). Audit after: 0 findings. Commit: pending (main session).

## 2026-12-06: rows for Chi-Square probability, Slope & y-Intercept, Distinguishable Permutations
- Hala: "Yes, all four" (R expert findings). "Functions and differences by section": 10.5 card cell adds
  Chi-Square Left-Tailed Probability (cdf); Chi-Square Right-Tailed Probability (cdf), differences cell
  adds "pchisq() gives the area to the left; lower.tail = FALSE gives the area to the right."
  (`r_pchisq_lower_tail`); 12.3 card cell adds Confidence Intervals for Slope & y-Intercept; 4.5, 4.6 card
  cell adds Distinguishable Permutations (the new Finder R card, same batch). Sources: added
  Chisquare: The (non-central) Chi-Squared Distribution, the page behind the new 10.5 sentence. PDF
  reprinted (Edge headless). No "Changes and updates" row: our own edit, not an R release.

## 2026-12-06: audit baseline (no edit)
- First `audit_r_guide.py` run: two operations with an R card have no row in "Functions and
  differences by section" (Chi-Square Left-/Right-Tailed Probability, pchisq, ch 10; Confidence
  Intervals for Slope & y-Intercept, confint, ch 12). Proposed to Hala with the R expert findings;
  nothing applied. No snapshot yet: `--accept` after the first approved update.
