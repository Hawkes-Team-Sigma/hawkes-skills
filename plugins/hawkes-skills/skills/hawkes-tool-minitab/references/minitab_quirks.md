# Minitab quirks (hand-kept, evidence first)

Each fact names its evidence: a `tool_docs.py` key (OT `_build`, quoted Minitab Support page or
capture record), a manifest release, or a test Hala approved. No fact goes here from memory.

| Fact | What it changes for us | Evidence |
|---|---|---|
| Minitab Web App and desktop 22.6 or later keep the decimals of Welch's df in 2-Sample t (variances not pooled); desktop before 22.6 truncated them. | 9.2 and 11.2 results: Minitab's df (18.89, 16.99) is not the textbook's conservative df; QB accepts both routes. | `minitab_2sample_t_df`; manifest release mt 22.6.0, 2026-10-21; live check 2026-12-01 (memory minitab-22-6-welch-df) |
| The web Calc > Probability Distributions menu lists Cumulative Distribution Function, Inverse Cumulative Distribution Function and Probability Density Function; the documentation describes the desktop menu (Calc > Probability Distributions > Normal, Binomial ... with the choice as a radio button inside). | Web steps name the three function items, never the distribution. `build_minitab_routes.py` lists any web step that uses the desktop form ("Web steps that use the desktop menu form"). | `minitab_web_normal_dialog` (capture driver selects each item by exact name); `minitab_pdf`, `minitab_cdf`, `minitab_icdf` |
| Display Descriptive Statistics interpolates quartiles between order statistics. | 3.3 quartiles, IQR and fences can differ from the textbook's locator method; both are graded. | `minitab_descriptives_formulas` |
| Minitab has no two-sample z dialog. The route is the TwoZTest.mac macro from Minitab's Macro Library, run as a script in the web app; summary statistics are entered by listing each mean n times (Make Patterned Data > Arbitrary Set of Numbers). | 9.1 and 11.1 steps need the macro download. | `minitab_twoztest_macro`, `minitab_web_run_script`, `minitab_patterned_arbitrary` |
| Sample Size for Estimation sizes a proportion from an exact interval and a standard deviation from an interval around a planning value. | 8.4 and 8.5 minimum sample size: a different method from the textbook's; those panels carry a note. | `minitab_ss_methods` |
| Boxplot takes raw data only (no summarized-values form). | 3.3 box plots from a five-number summary have no Minitab boxplot route. | `minitab_boxplot_raw` |
| The LET session command (typed in View > Command Line/History) has no Minitab Support page we could find (searched 2026-12-06). | FF Sign Test and Wilcoxon Signed-Rank Test (DIS only) compute differences with `Let C3=C1-C2`; the route stays a gap until sourced or replaced by Calc > Calculator. | none yet |
