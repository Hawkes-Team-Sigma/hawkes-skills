# TI-84 instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_TI-84_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide (Hala
2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and updates"
section is the TI-84's history only: "August 2026 | All | TI-SmartView CE for the TI-84 Plus Family
6.0.4: the version the steps and screenshots in this guide were first made with.", then one row per TI
change that made us change steps, results or grading. Earlier TI entries are in
`hawkes-ot-walk/references/guide_changes.md` (the shared log for tools without an expert skill).

## 2026-12-07: Ch2 chart routes (Hala "Yes, apply all")
- 2.2 row: cards Pie Chart; Bar Charts; Pareto Chart; Side-by-Side Bar Chart. Tool cell adds "CellSheet app
  (Charts > Pie, Bar) for the pie chart and the side-by-side bar chart"; difference cell: bars numbered 1 to k,
  STAT PLOT draws no pie or two-series bar chart (CellSheet), no stacked bar chart (`ti_ref_plot`,
  `ti_apps_guide_cellsheet_bar`, `ti_apps_guide_cellsheet_pie`).
- 2.3 row: "STAT PLOT (histogram type; xyLine type for the line graph)"; difference cell adds the relative
  frequencies as Freq (`ti_capture_ch02_charts`) and no stem-and-leaf plot (`ti_ref_plot`).
- Requirements: new row "Pie chart and side-by-side bar chart (2.2)": CellSheet preloaded on the TI-84 Plus CE and
  Silver Edition, a free download for other TI-83/84 Plus (`ti_kb_11307_silver_apps`, `ti_cellsheet_download`).
- Changes and updates: first update row, "December 2026 | 2.2, 2.3 | Technology Instructions: new TI-84 steps and
  screens ..." (our support changed the steps).
- Sources: Getting Started guide, Applications guide (CellSheet Charts), KB 11312, KB 11307, CellSheet download.
- Same batch, outside the guide: Finder TI cards (Bar Charts, Pareto, Histogram in three methods, Line Graph, new
  Side-by-Side Bar Chart; beg-evaluation 07b5ecb3d), captures ti_ch02_charts.csv (18 pictures). Routes builder: CellSheet
  route added, Pie/Side-by-Side out of ABSENT, reads ti_ch*_charts*.csv. PDF reprinted; --accept.

## 2026-12-06: TI-84 expert fixes 6, 7, 8, 10 (Hala "Yes, all 10 TI fixes")
- 10.5 row: adds the Chi-Square Critical Value card ("; chi-square table" in the tool cell).
- 2.2 row: "STAT PLOT (histogram type, counts as Freq)"; difference cell "The TI-84 has no bar-chart
  plot type; the histogram type draws the bars." (`ti_ref_plot`).
- 12.1 and 12.1 to 12.4 rows: LinReg(a+bx) (`ti_ref_linreg`).
- Sources: all 14 Reference Guide pages the rows rely on (A, B, C, D, F, I, L, N, P, S, T, V, Z, symbols).
- Same batch, outside the guide: Finder cards (LinRegTTest card for Hypothesis Test for Slope from
  ex_12_3_4 s1/s2; histogram icon on Bar Charts and Pareto Chart; LinReg(a+bx) on three cards; Sources on
  60 TI cards), TH6 12.1/12.2 writer files + th6_qb_tech.py, templates rebuilt. Fix 5 (Distinguishable
  Permutations card) built from the approved ex_4_5_10 screen + the MATH PROB menu screen, no new
  capture (beg-evaluation 49f4ee135); guide row 4.5, 4.6 now names
  Distinguishable Permutations (Hala 'Yes, add it' 2026-12-06); PDF reprinted, --accept. PDF regenerated; audit 0 findings, --accept.

## 2026-12-06: correction to the baseline (no edit)
- "normalcdf( uses an approximation" (6.2) IS supported: the 2026-11-18 tool check (34 SmartView
  screens, A&S 26.2.17 reproduces every digit; Hala's rule 7 in hawkes-qb-tech-answers), now quoted as
  `ti_capture_normalcdf_model` in tool_docs.py. The proposed fix 9 (drop the phrase) is withdrawn; the
  row may cite the formula.

## 2026-12-06: audit baseline (no edit)
- First `audit_ti84_guide.py` run: one operation with a TI card has no row in "Functions and differences
  by section" (Chi-Square Critical Value, ch 10). Sources: the 3 TI links are quoted in tool_docs.py.
  Claim check against sources: "STAT PLOT (bar chart)" (2.2) names a plot type the TI-84 does not have
  (`ti_ref_plot`); "LinReg(a+bX)" (12.1, two rows) is LinReg(a+bx) on the calculator (`ti_ref_linreg`);
  "normalcdf( uses an approximation" (6.2) has no TI source (the seventh-decimal part is backed by
  `ti_capture_last_digits`). Proposed to Hala with the TI-84 expert findings; nothing applied. No
  snapshot yet: `--accept` after the first approved update.

- 2026-12-06: Row 2.1 added (Qualitative and Quantitative Frequency Distribution: STAT PLOT histogram, WINDOW Xmin/Xscl, TRACE n; Finder cards beg-evaluation e2bbaf581, captures ccb70ff4f). Sources: TI-84 Plus C Silver Edition Guidebook ch. 12 (ti_guide_histogram_xscl, ti_guide_trace_histogram). Hala 'Yes, add both'. PDF reprinted, --accept.

- 2026-12-07: Evidence gate (gate_ti84_guide.py) and references/guide_evidence.json: 35 entries, every
  difference cell and every TI-84 cell that names no route, each with a TI quote, a capture or a book page
  (Hala 'Yes, approve all'). Rows changed: 1.3 TI-84 cell names randIntNoRep( (G1, the card teaches both);
  5.3 "last two displayed digits" (capture ex_5_3_6); 6.4 rewritten: invNorm( is off by up to 0.000000004,
  the eighth digit of 6.4.1 changes by a carry, TI publishes no method, and it is NOT the inverse of A&S
  26.2.17 (ti_capture_invnorm; the old "tenth digit" was wrong; wording approved by Hala); 11.2 and 12.3
  add the invT( critical-value sentence (G1). Kept after evidence: "No percentile function" (TI's full LIST
  MATH and STAT CALC menus and the guidebook index). New sources: TI-84 Plus C guidebook keys
  ti_guide_randintnorep, _stat_vars, _boxplot, _distr_menu, _pooled, _list_math_menu. Open: the 3.2 z-score
  cell has no evidence until a TI capture of the home-screen arithmetic (the gate fails on it until then).

- 2026-12-07: 3.2 z-score cell backed by Hala's SmartView screen ff03_ti_zscore_ti.png and the full TI menus (no z-score function). Gate: PASS, 0 failures.
