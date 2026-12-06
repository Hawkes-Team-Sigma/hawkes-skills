# Rguroo quirks (hand-kept, evidence first)

Each fact names its evidence: a `tool_docs.py` key (OT `_build`: a quoted Rguroo User's Guide page or a
capture record), a manifest release, or a test Hala approved. No fact goes here from memory.
Version now: Rguroo 3.6 (`tool_manifest.json` current.rg); the guide's start row is Rguroo 3.0 (July 2026).

| Fact | What it changes for us | Evidence |
|---|---|---|
| The User's Guide has **no variance chapter**, but the app has Analytics > Analysis > Variance Inference > One Population (dialog "One Population Standard Deviation") and > Two Population. A guide's silence is not proof of absence. | 8.5, 9.5, 10.5, 11.5 use these dialogs; their evidence is our captures, not a guide page. | `rguroo_guide_contents` (correction note), `rguroo_one_var`, `rguroo_two_var` |
| The guide's Line Graph (10.6) and Time Series Plot (10.10) sections are **empty** (read 2026-12-06). A Line Plot menu item has no source. | The line graph route with a source is Scatterplot with Line Graph superimposed. | `rguroo_numerical_plots`; RGUROO_ROUTES.md "no source: Line Plot" |
| In the Probability Calculator, Below is P(X &le; a) and Above is P(X &ge; a), inclusive for discrete distributions. | Discrete "greater than" answers use Above at x + 1, or Below and the complement. | `rguroo_probability_calculator` |
| The Probability Calculator takes named distributions only (no expression field), but its Mean and SD boxes evaluate a typed formula such as a square root. | 7.2/7.3 cards may type the standard error in the SD box; the guide does not say so: the captures prove it. | `rguroo_prob_calc`, `rguroo_formula_field` |
| Factorials, combinations and permutations come from the **embedded Desmos Scientific Calculator** (Applets-Calculators > Calculators (Desmos) > Scientific Calculator > func), not a native Rguroo function. | Counting cards follow the Desmos keypad (func > nCr, nPr, !). | `rguroo_applets`, `desmos_counting` |
| Numerical Summaries reports the mode and the population standard deviation and variance; Summary Statistic (Data > f(x) Functions) has no mode. | Mode and population values come from Numerical Summaries. | `rguroo_numerical_summaries`, `rguroo_summary_stat` |
| The Art of Stat Explore Quantitative Data applet has a Quartile Method box with an Exclusive Method that leaves the median out, as the textbook does; Rguroo's own Numerical Summaries includes it (Tukey's hinges). | 3.3 quartile panels give the applet as Method 1 (the textbook's answer). | `rguroo_aos_explore`; guide rows 3.3 |
| Paired intervals and tests start from a dataset: there is no summary-statistics route. | 9.3 and 11.3 enter the two columns first. | `rguroo_paired_needs_data` |
| Two-mean intervals run from summary statistics, with Equal / Unequal Variances in Assumptions; Unequal uses Welch's df with its decimals. | 9.2 and 11.2 answers can differ from the textbook's conservative df. | `rguroo_two_mean_ci`; guide rows 9.2, 11.2 |
| Tests print the critical value(s) in the report table with the p-value. | Rejection-region steps read the same report. | `rguroo_critical_region` |
| Linear regression: the guide's chapter 15 steps use the Prediction-Classification toolbox and say they also apply to Analytics > Linear Regression > Simple & Multiple Regression; chapter 14 is Linear Regression > Simple Regression (slope test, confidence intervals, predictions). | Both Analytics routes are documented. The Finder's 12.3 cards use Simple & Multiple Regression; the guide rows and QB use Simple Regression. | `rguroo_linear_regression`, `rguroo_simple_regression` |
| Rguroo asks for the sign-in again on every fresh page load. | One window per run, Hala signs in once in it; never a background Rguroo run. | memory rguroo-sign-in-per-run |
