# TI-84 Plus CE quirks (hand-kept, evidence first)

Each fact names its evidence: a `tool_docs.py` key (quoted TI page or capture record) or an approved
capture. Add a fact only with its evidence.

## No inverse chi-square, F or q function
The inverse functions are invBinom(, invNorm( and invT( only (`ti_ref_inverse_functions`; live DISTR
menu, ti_shots/ff/ch11/ff11_e_ti_distr_p1_ti.png and _p2_ti.png). Chi-square and F critical values come
from the tables; the cards and the guide say so. The P-value Method works on the calculator (χ²cdf(,
Fcdf(, `ti_ref_chi2cdf`, `ti_ref_f_functions`). Intervals for a variance or standard deviation need the
table values too (no TESTS item, `ti_ref_stat_menus`).

## No hypergeometric, percentile or nonparametric command
Appendix A lists no hypergeometric command (H page: Histogram, Horiz, Horizontal only,
`ti_ref_h_commands`); the Hypergeometric card uses nCr. No entry in Appendix A is a percentile function:
the percentile cards use SortA( and the book's locator. STAT TESTS has items 1 to H only
(`ti_ref_stat_menus`): no nonparametric test, no two-way ANOVA, no multiple regression.

## Plot types: bar chart = histogram type; pie and side-by-side = CellSheet; no stacked or stem-and-leaf
STAT PLOT types are Scatter, xyLine, Histogram, ModBoxplot, Boxplot and NormProbPlot (`ti_ref_plot`,
Appendix A P and type entries). A bar chart is the Histogram type with the category numbers in L1 and the
counts as Freq (Bar Charts card screenshot: the histogram icon highlighted); the bars are numbered, not named.
A Freq list may hold decimals, so a relative frequency histogram takes the relative frequencies as Freq
(`ti_capture_ch02_charts`: TRACE n=.1666667). The route rule (Hala 2026-12-07): STAT PLOT first, because it
is on every TI-83/84 Plus; the CellSheet app only where STAT PLOT cannot draw the chart. CellSheet Charts >
7:Pie draws the pie chart and 5:Bar (up to three named series) the side-by-side bar chart
(`ti_apps_guide_cellsheet_pie`, `ti_apps_guide_cellsheet_bar`); CellSheet is preloaded on the TI-84 Plus CE
and Silver Edition and a download for the rest (`ti_kb_11307_silver_apps`, `ti_cellsheet_download`).
CellSheet's Bar has no stacked option and neither STAT PLOT nor CellSheet draws a stem-and-leaf plot: no TI
steps for those (a note only).

## Last-digit differences
Measured on the approved book screens (`ti_capture_last_digits`): normalcdf(1.25,2.31) shows 0.0952057887
(exact 0.0952056966), so normalcdf( can differ from the seventh decimal place; invNorm(0.7357)
0.6301445679 (exact 0.6301445720) and 1-poissoncdf(30,35) 0.1573834736 (exact 0.1573834744) differ in
the ninth or tenth digit. No TI page states the method, but an approved test does: normalcdf( uses the
approximation Abramowitz & Stegun 26.2.17, which reproduces every digit of 34 SmartView screens
(`ti_capture_normalcdf_model`; Hala 2026-11-18, hawkes-qb-tech-answers rule 7), so "normalcdf( uses an
approximation" is supported. 2-SampZInt shows each endpoint in at most six characters (memory ti84-last-digit, BEG3
9.1 sign-off).

## Welch df keeps its decimals
2-SampTInt / 2-SampTTest with Pooled: No use Welch's df and show its decimals: df 16.988 on ex_9_2_2
(`ti_capture_welch_df`). The pooled argument is in `ti_ref_2samp_t`.

## Quartiles
1-Var Stats quartiles match the book's approximation method on Examples 3.3.4a/b (`ti_capture_quartiles`).

## LinReg(a+bx) and LinReg(ax+b)
STAT CALC 8 is LinReg(a+bx) (lower-case x, `ti_ref_linreg`); the Finder cards use it. The book screens
use 4:LinReg(ax+b) (the capture driver's `[LinReg]`). Both fit the same line; r and r² show only after
CATALOG DiagnosticOn (`ti_ref_diagnosticon`).

## 2-SampFTest takes standard deviations
The Stats form asks for Sx1, n1, Sx2, n2 (`ti_ref_2samp_f`): type the square root of a variance.

## χ²-Test uses matrices
Observed [A] and Expected [B] (`ti_ref_chi2_test`); the test stores the expected counts in [B].

## Font glyphs in the Reference Guide
The eGuide sets χ, F, the negative sign, x̄, 2nd and VARS in TI's own font: they read as c, Ü/Û, L, v,
y and = in the page text. Quotes in tool_docs.py write them as the calculator shows them.

## The List Editor keeps old values: clear the list first
Typing over a list that already holds values replaces only the rows typed; the rest stay (8.3 walk
2026-12-10: 10 values over 11 left the 11th, TInterval n = 12). TI's route (support solution 34614,
"Clearing the Values in a List", last updated 7/20/2023; archived at web.archive.org 2025-08-22): in the
List Editor press up until the list name is highlighted, press CLEAR, then ENTER. Tested on SmartView CE
2026-12-11: L1 empties, the cursor goes to L1(1), the other lists stay. Every QB card that types data in
STAT › Edit says it (P2-B, Hala 2026-12-11): "If L1 already holds numbers, move up to the name L1, press
CLEAR, then ENTER" (two lists: "If L1 or L2 already holds numbers, clear it: move up to its name, press
CLEAR, then ENTER"). STO→ into a list replaces the whole list, so that route needs no clearing.
