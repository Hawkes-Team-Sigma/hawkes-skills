# SPSS quirks (hand-kept, evidence first)

Each fact names its evidence: a `tool_docs.py` key (IBM page quoted) or a capture record. Add a fact
only with its evidence; remove one the moment new evidence contradicts it.

## Menus

- **Compare Means and Proportions.** SPSS 32 on the capture machine shows Analyze > Compare Means and
  Proportions (captures; `spss_summary_t_test_ext` names the path). IBM's 32.0.0 pages still write
  "Analyze > Compare Means > ..." (`spss_independent_proportions`, `spss_oneway_anova`). Our steps follow
  the program, not the page: not a finding.
- **Graphs menu without Legacy Dialogs.** On the capture machine Graphs > Bar / Pie / Histogram / Line /
  Scatter/Dot sit directly on the Graphs menu (`spss_menu_legacy_dialogs`, a capture record). IBM files
  them under "Legacy Dialog Charts" (`spss_histogram`, `spss_bar_simple`).
- **Data > Define Date and Time.** IBM's Define Dates page writes "Data > Define date and time"
  (`spss_define_dates`); the cards write Define Date and Time.
- **Forecasting is an option.** Analyze > Forecasting > Create Traditional Models is the Time Series
  Modeler, in the Professional Edition / Forecasting option (`spss_forecasting_traditional`). The
  forecasting cards say the items are locked when the licence lacks it.
- **Create Dummy Variables is an IBM extension** (SPSSINC CREATE DUMMIES, `spss_dummy_variables`),
  installed with Essentials for Python; the README names no menu item.

## Output

- **Three decimals by default.** Output tables show 3 decimal places; Pivot Table window > Cell Format
  tab > Decimals shows more (`spss_cell_properties`, `spss_format_value`). Never write "SPSS reports N
  decimals" as a limit.
- **Wald H0 is the default** two-proportion test: "By default, the WALDH0 test statistic and associated
  probabilities are displayed." (`spss_proportions_waldh0_default`). Wald H0 uses variance estimates
  under H0, the pooled proportion (`spss_independent_proportions_tests`).
- **Several modes:** Frequencies prints the smallest with a footnote (`spss_frequencies_mode`).
- **Summary t test extension's Hartley F** is not the book's F test: sample sizes as df, right tail only
  (`spss_summary_t_hartley`). The 11.5 card keeps Compute Variable CDF.F / IDF.F.
- **Percentiles dialog** opens on HAVERAGE; AEMPIRICAL matches the book's locator method (guide row 3.3;
  `spss_percentiles` sources the dialog).

## Functions

- Distribution functions are typed in Transform > Compute Variable: CDF.* (`spss_cdf_functions`),
  IDF.* (`spss_idf_functions`), PDF.* (`spss_pdf_functions`), SIG.* (`spss_sig_chisq`), RV.*
  (`spss_rv_functions`). Factorials use RND(EXP(LNGAMMA(n+1))) (`spss_arithmetic_functions`).
- RV.UNIFORM draws with replacement, so a value can repeat (guide row 1.3; `spss_rv_functions`).
