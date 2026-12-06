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
| T.INV.2T with Welch's df truncates the df (16 for 16.9878 in 9.2.2) | Method 1 df note | `excel_t_inv_2t` |
| MODE returns #N/A when nothing repeats; MODE.MULT/MODE.SNGL are the current functions. The MODE.MULT page itself is **not yet read** | No claim about MODE.MULT's multimodal output until its page is quoted | `excel_mode` |
| MODE.MULT spills downward | Leave room below the formula cell | hawkes-tech-capture-excel captures (`rstep=4`) |
| TEXTJOIN takes a range as text1 and ignore_empty=TRUE skips empty cells | The stem-and-leaf route depends on both | `excel_textjoin` |
| TAKE is a Microsoft 365 function | Approved 1.3.3 top note stays ("TAKE needs Excel 2024 or later, or Microsoft 365") | `excel_take`, Hala's F8 approval on 1.3.3 |
| The ToolPak Descriptive Statistics summary has no quartiles and gives sample values only | Quartiles come from QUARTILE.EXC/INC; population SD from STDEV.P | FF "Descriptive Statistics: One Variable" card (needs a `tool_docs` key: open) |
