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
- **"<.001" does not respond to Decimals** (one-sample proportions table, seen live in SPSS 32 on 2026-12-28, OT walk
  chapter 10): double-click the value to read it. Ordinary p-values do show more digits when Decimals is raised.
- **Wald H0 is the default** two-proportion test: "By default, the WALDH0 test statistic and associated
  probabilities are displayed." (`spss_proportions_waldh0_default`). Wald H0 uses variance estimates
  under H0, the pooled proportion (`spss_independent_proportions_tests`).
- **Several modes:** Frequencies prints the smallest with a footnote (`spss_frequencies_mode`).
- **Summary t test extension's Hartley F** is not the book's F test: sample sizes as df, right tail only
  (`spss_summary_t_hartley`). The 11.5 card keeps Compute Variable CDF.F / IDF.F.
- **Percentiles dialog** opens on HAVERAGE; AEMPIRICAL matches the book's locator method (guide row 3.3;
  `spss_percentiles` sources the dialog).

- **A dot plot drawn right after typing the data can use categories.** The first Graphs > Scatter/Dot run drew the
  ages in data order, evenly spaced; the second run drew a numeric axis. The likely cause (inferred) is Measure
  still Unknown. With Measure set to Scale first, Chart Builder drew a numeric axis on its first run
  (OT walk 3.1 Phase B, 2026-12-19, `phaseB/RESULTS_spss.md`).
- **Default dot-plot binning stacks near values.** 77, 78, 79, 80, 80 stood in one column of five. Chart Editor:
  double-click a dot > Properties > Binning > Custom > Interval width 1 (same source).
- **X Axis reference lines never show on the Graphs > Scatter/Dot chart** (output heading XGraph): only their labels
  appear. On the Chart Builder chart (GGraph) they draw at once (`spss_reference_line`; same source).

## Data Editor and Compute Variable

Evidence for all four: live SPSS 32, by hand, OT walk 4.5 Phase B (2026-12-12), recorded in
`QB-source/Claude outputs/OT_walk_4.5_2026-12-12/LIVE_RESULTS.md` (picture
`live/spss/spss_after_fix_4.5.8_and_12600.jpg`).

- **A new numeric variable is F8.2** (Width 8, Decimals 2): a typed 1 shows `1.00`, and Compute
  Variable's `RND(EXP(LNGAMMA(7+1)))` shows `5040.00`. A card's Result quotes the value as shown
  ("7! = 5040.00", OT walk 4.5 D3).
- **A small value shows `.00` at F8.2** (1/362880; the cell bar holds `.00000275573192`). A card that
  needs the digits has a step: in Variable View set **Width** first (10), then **Decimals** (8).
- **Width before Decimals.** Decimals 8 while Width is 8 is refused: "The number of decimal places is
  too large for the field width." Width 10, then Decimals 8, is accepted and shows `.00000276`. Seen again in OT walk 8.5 (live 2026-12-18): the 8.5.4 / 8.5.5
  endpoint refused Decimals 8 at Width 8; Decimals 6 is accepted and shows `.017511` / `.030169`, so the
  cards set 6 (SP-1).
- **The Variable View Decimals cell is a spin box; select its value before typing.** Clicking the cell
  and typing 5 gave "52" (the 2 stayed); select its value, type 5, then press Enter (OT walk 5.2 SP-10,
  live: `QB-source/Claude outputs/OT_walk_5.2_2026-12-14/phaseB/spss/spss_live.md`). A card that sets
  Decimals says "click the **Decimals** cell for `p`, select its value, type 5 and press Enter".
- **Compute Variable keeps its last entry.** The dialog reopens with the previous Target Variable and
  Numeric Expression filled in (the live check replaced them with select-all and typing). Cards that
  reopen it say "if the boxes are not empty, click **Reset**" (ch09-ch11 form; ch04 since OT walk 4.5 D2).

Capture drivers set no format a step does not name; `spss_shots_capture.py` writes every FORMATS it
sets (or "no FORMATS") to `_build/capture_audit/spss_<date>.jsonl` (OT walk 4.5 F7, F15, I4).

## Functions

- Distribution functions are typed in Transform > Compute Variable: CDF.* (`spss_cdf_functions`),
  IDF.* (`spss_idf_functions`), PDF.* (`spss_pdf_functions`), SIG.* (`spss_sig_chisq`), RV.*
  (`spss_rv_functions`). Factorials use RND(EXP(LNGAMMA(n+1))) (`spss_arithmetic_functions`).
- RV.UNIFORM draws with replacement, so a value can repeat (guide row 1.3; `spss_rv_functions`).
- **Explore > Statistics > Percentiles, Method AEMPIRICAL** gives the textbook's quartiles in the Averaged Empirical row (OT
  walk 3.3, 2026-12-19: 65, 70.5, 78 for 3.3.4a). It can differ from the approximation method when n is 1 more than a multiple of 4.
