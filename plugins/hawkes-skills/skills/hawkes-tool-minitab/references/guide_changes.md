# Minitab instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_Minitab_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide (Hala
2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and updates"
section is Minitab's history only: the version the steps and screenshots were first made with
(Minitab 22.5, July 2026), then one row per release that made us change steps, results or grading.
Entries before 2026-12-06 moved here from `hawkes-ot-walk/references/guide_changes.md`.

## 2026-12-19: OT walk 3.3 rows (Hala "Yes" to the fix list, "Yes, publish 3.3" to the before/after page)
- 3.3 Descriptive Statistics: One Variable and 3.3 Percentile: "C1[row] in the Calculator gives the textbook's value." added to Difference.
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`).

## 2026-12-18: OT walk 8.5 F48 rows (Hala "Yes, all as recommended")
- "Functions and differences by section" 8.5 Minimum Sample Size (D2 = yes): Function "Calc > Calculator with
  IGAMMA (Method 1); Stat > Power and Sample Size > Sample Size for Estimation (Method 2)"; Difference "Method 1 gives
  the textbook table's n (Example 8.5.6: 1337); Sample Size for Estimation uses a different method and gives a larger
  n (1455)." (MT-J1 / MT-4; live IGAMMA ig_worksheet.png).
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`); audit after: see the 8.5 close.

## 2026-12-06: rows for the seven new Finder cards
- Hala: "Yes, all" (Minitab finish-up package). New rows in "Functions and differences by section":
  2.1 Qualitative Frequency Distribution (Stat > Tables > Tally Individual Variables; Percent is the
  relative frequency as a percent, `minitab_tally_statistics`), 2.1 Quantitative Frequency
  Distribution (Data > Recode > To Text; Tally; Lower endpoint only, `minitab_recode_ranges_example`),
  4.5 Distinguishable Permutations (Calculator: FACTORIAL), 12.1 Correlation Coefficient r;
  Coefficient of Determination r² (Correlation; Fit Regression Model; R-sq is a percent,
  `minitab_reg_model_summary`), 12.3 Confidence Interval for Slope; Hypothesis Test for Slope (Fit
  Regression Model; Expanded tables for the CI, `minitab_reg_results`). Same pass in the Finder: Inverse t
  web Method 2 moved to Inverse Cumulative Distribution Function (the desktop Calc > Probability
  Distributions > t form was wrong for the web app, capture `binom_cdf_s1_menu.png`); Sign Test and
  Wilcoxon differences now by Calc > Calculator instead of the LET command. No Choropleth row: Minitab
  has no map (`minitab_graphs_list`). No "Changes and updates" row (our production edit). PDF
  reprinted; audit 0 findings; snapshot accepted. Live check the same day (Hala "Capture run now"): every card's steps and numbers matched the web app, no text change (`minitab_finishup_probe`).

## 2026-12-06: first audit fix list (7 fixes)
- Hala: "Yes, apply all" (fix list from `audit_minitab_guide.py`, 7 findings). "Functions and
  differences by section": new rows 3.3 Box Plot (Graph > Boxplot; Graph > Graph Builder; raw data
  only, `minitab_boxplot_raw`), 8.2 t-Probability (cdf) (Probability Distribution Plot), 10.5
  Chi-Square Left/Right-Tailed Probability (Cumulative Distribution Function), 10.5, 10.7 Chi-Square
  Critical Value (Inverse Cumulative Distribution Function), 11.5 F-Probability (cdf), 12.3
  Confidence Intervals for Slope & y-Intercept (Fit Regression Model, Expanded tables); 2.2, 2.3
  Pareto cell "Stat > Quality Tools > Pareto Chart" -> "Graph > Graph Builder: Pareto Chart" (what
  FF and OT teach). Each row's route and note from its Finder card's web steps. A quartile note on
  Box Plot left out: Minitab's quartile method is sourced for Display Descriptive Statistics only.
  No "Changes and updates" row (our production edit). PDF reprinted; audit 0 findings; snapshot
  accepted.

## 2026-12-06: start rows = version current at the first screenshots
- Hala: "well its not hard to know", "the screenshot has date and the releases has dates too". Minitab
  unchanged by this pass (22.5 July 2026, 22.6 October 2026); first Minitab screenshots 2026-07-04.

## 2026-12-06: Minitab guide rows = 22.5 start + 22.6 update
- Hala: "for minitab the initial one was before 22.6 and after 22.5 we changes the df for welch's",
  "so all screenshot were made before", "then we changed the welche's OT, FF and QB after 22.6 release".
- Rows (newest first): "October 2026 | 9.2, 11.2 | Minitab 22.6 keeps the decimals of Welch's degrees
  of freedom in 2-Sample t with variances not pooled. Steps and results updated; versions before 22.6
  drop the decimals, so results can differ slightly." and "July 2026 | All | Minitab 22.5: the version
  the steps and screenshots in this guide were first made with." July 2026 = first Minitab captures
  (beg-evaluation 1a2c2a884, 2026-07-04); 22.6.0 released 2026-10-21 (tool_manifest). PDF regenerated.

## 2026-12-06: Changes and updates section added
- Hala: "do the same for the other tools' guides" (after the Excel guide's version row). Section before
  Sources, in Contents; intro "Minitab updates and changes in Hawkes support that affect results, steps
  or grading, newest first." PDF regenerated.
