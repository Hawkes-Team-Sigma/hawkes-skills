# Excel quirks (hand-kept; every line names its evidence)

Add a quirk only with its evidence: a `tool_docs.py` key (Microsoft or other quoted source) or an
approved capture or test (file and date). With no evidence, it does not go here.

| Quirk | What it means for a route | Evidence |
|---|---|---|
| Excel 365 only | No Excel 2021-or-older forms, notes or tests | Hala 2026-12-05 (memory excel-365-only) |
| QUARTILE.EXC and QUARTILE.INC both interpolate; "exclusive" names the percentile range, not excluding the median | Neither gives the textbook's exclude-the-median quartiles; say so wherever Excel quartiles appear | `excel_quartile_exc` |
| The Box and Whisker chart's "Exclusive median" and "Inclusive median" options are QUARTILE.EXC and QUARTILE.INC | Excel's box is an interpolated box, not the textbook's box | `excel_boxplot_quartile_calc`, `excel_boxplot_raw_data` |
| The Histogram chart type bins raw data itself; it does not take a frequency column | A grouped table is charted as a column chart with the gap closed | `excel_histogram_bins` |
| Z.TEST needs the raw data and returns a one-tailed P-value | With summary statistics, type the book's z formula instead | `excel_z_test` |
| ToolPak t-Test: Two-Sample Assuming Unequal Variances shows df rounded (19 for 18.8852 in 9.2.1) | Keep the Be aware! note on df | `excel_toolpak` (9.2.1 capture) |
| T.INV.2T with Welch's df truncates the df (16 for 16.9878 in 9.2.2) → Welch panels use BETA.INV (11.2.1 D1, ch09 XL-3); 9.2.3 (pooled, integer df) and the one-sample uses (8.2.4–8.2.6, 10.3.4) keep T.INV.2T | Method 1 df note | `excel_t_inv_2t` |
| MODE and MODE.MULT return #N/A when nothing repeats; MODE.MULT/MODE.SNGL are the current functions. MODE.MULT lists every mode, and every value when all of them tie (2, 2, 3, 3, 4, 4, 5, 5 gives 2, 3, 4, 5) | A no-mode data set in which every value ties does not give #N/A: say what the list means | `excel_mode`, `excel_mode_mult`; 3.1.6 District 4 live, OT walk 3.1 |
| MODE.MULT spills downward | Leave room below the formula cell | hawkes-tech-capture-excel captures (`rstep=4`) |
| TEXTJOIN takes a range as text1 and ignore_empty=TRUE skips empty cells | The stem-and-leaf route depends on both | `excel_textjoin` |
| TAKE is a Microsoft 365 function | Approved 1.3.3 top note stays ("TAKE needs Excel 2024 or later, or Microsoft 365") | `excel_take`, Hala's F8 approval on 1.3.3 |
| The ToolPak Descriptive Statistics summary has no quartiles and gives sample values only | Quartiles come from QUARTILE.EXC/INC; population SD from STDEV.P | FF "Descriptive Statistics: One Variable" card (needs a `tool_docs` key: open); `excel_shots/ex_3_2_3_toolpak.png` shows the sample values (OT walk 3.2) |
| On a chart with several series, Chart Design > Change Chart Type > Combo resets every series to column or line. Right-clicking a POINT of one series > Change Series Chart Type keeps the others as Scatter | Steps that mix points and lines right-click a point of the series | OT walk 3.1 Phase B, 2026-12-19: `phaseB/RESULTS_excel_screen.md`, item 4 |
| A chart made from two columns without headers names its series Series1 in the legend | A step renames it, or the legend is left off | OT walk 3.1 Phase B, 2026-12-19: `phaseB/RESULTS_excel_screen.md`, item 4 |
| ToolPak Descriptive Statistics opens with New Worksheet Ply chosen, not Output Range, and keeps the last entries while Excel stays open | Output Range is its own step; a captured dialog starts from a fresh Excel | OT walk 3.1 Phase B, 2026-12-19: `phaseB/RESULTS_excel_screen.md`, item 2 |
| QUARTILE.EXC equals the textbook's quartiles when n is odd; with an even n it can differ | Odd n: QUARTILE.EXC. Even n: MEDIAN of each half of the sorted data (3.3.4a: EXC 64.5 and 78.25, textbook 65 and 78) | `excel_shots/ex_3_3_3`, `ex_3_3_4a`, OT walk 3.3 2026-12-19 |
