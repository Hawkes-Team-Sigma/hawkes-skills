# Excel instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_Excel_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide
(Hala 2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and
updates" section lists the Excel version the steps were first made with, then one row per Excel
release that made us change steps, results or grading (model: Minitab 22.5 -> 22.6).



## 2026-12-18: OT walk 8.5 F48 rows (Hala "Yes, all as recommended")
- "Functions and differences by section" 8.1, 8.4, 8.5 Minimum Sample Size: Function "NORM.S.INV, ROUNDUP, LET" becomes
  "NORM.S.INV, ROUNDUP; LET, SEQUENCE, FILTER, CHISQ.DIST.RT and MIN for a standard deviation".
- 8.5 Confidence Interval: Variance; Standard Deviation: Difference "Table values are rounded; the last digit can
  differ." becomes "Table values are rounded, and the table has no row for some df (Example 8.5.4 uses df = 70 for
  df = 74), so the interval can differ from the book's." (F9).
  PDF reprinted with Edge headless (`--print-to-pdf --no-pdf-header-footer`); audit after: see the 8.5 close.

## 2026-12-06: every Requirements row Microsoft 365 only
- Most functions (was Excel 2016 or later), TAKE (Excel 2024), TEXTJOIN (Excel 2019 or later) ->
  "Microsoft 365 or Excel for the web"; 1.3 row drops "Method 2 needs Excel 2024 or later, or
  Microsoft 365." (Hala "Yes, all rows"). PDF regenerated. Older-version notes still in the Finder,
  Excel_Instructions and OT 1.3.3, 2.3.3-2.3.5 (not this edit).

## 2026-12-06: LET row says Microsoft 365 only
- Requirements table, LET (8.5): "Excel 2021 or later, Microsoft 365 or Excel for the web" ->
  "Microsoft 365 or Excel for the web" (Hawkes uses Excel 365 only; Hala "Yes, remove them"). The
  same sentence left the Finder's 8.5 minimum-n card, Excel_Instructions, OT 8.5.6, the template and
  the capture .bat. The other rows (2016, 2019, 2024) are unchanged. PDF regenerated.

## 2026-12-06: start rows = version current at the first screenshots
- Hala: "well its not hard to know", "the screenshot has date and the releases has dates too" (replaces
  the "Keep current version" choice). First screenshots = first commit adding `<tool>_shots` in OT
  `_build`: Excel 2026-06-26, Desmos 06-30, R 07-02, Minitab 07-04, Rguroo 07-06, SPSS 07-14,
  JMP 08-04, TI 08-11, Hawkes 08-19. Versions from the vendors' release histories on those dates:
  Excel Version 2606 (Build 16.0.20131.20090, released 2026-06-25, learn.microsoft.com update history);
  R 4.6.1 (2026-06-24, r-announce) + BSDA 1.2.2 (2023-09-18, CRAN); Rguroo 3.0 (posted 2025-08-18,
  rguroo.com/release-notes; next 3.6 on 2026-10-22); SPSS 32.0.0.0 (IBM pages dated 2026-04-23);
  JMP 19.1 (19.1.4 bulletin 2026-07-21, 19.1.5 date unknown, so "19.1"); TI-SmartView CE 6.0.4
  (TI "Last Update 06/30/2026"); Desmos and Hawkes have no public versions: "as of <month>".
- Later releases with no known change to our steps get no row (Excel 2607-2611, R 4.6.2, Rguroo 3.6,
  JMP 19.2.x). Minitab unchanged (22.5 July 2026, 22.6 October 2026). PDFs regenerated.

## 2026-12-06: version row
- First Changes and updates row: "December 2026 | All | Microsoft 365 Excel, Version 2611 (Build
  16.0.20625.20174): the version the steps and results in this guide are written for." Hala: "the
  first row would be the edition that is used to make all those functions", "the initial edition or
  version and the date". Version from tool_manifest.json current (logged 2026-12-01). PDF regenerated.

## 2026-12-06: Changes and updates entries removed
- The two entries (our production notes) came out; the section stays, with the intro line
  "Excel updates and changes in Hawkes support that affect results, steps or grading, newest
  first." and no entries. Entries are instructor-facing changes only (model: Minitab 22.6,
  October 2026, Welch df decimals). PDF regenerated. Hala: "production notes stays in the skill
  internal", "we still need the update section", "this is instructor guide not internal planning".

## 2026-12-06: audit fixes (beg-evaluation aba4b2fa4)
- Approval: Hala 2026-12-06 "Yes, as recommended" (audit `QB-source/Claude outputs/excel_expert_pilot/GUIDE_AUDIT_2026-12-06.md`, 14 findings).
- Functions and differences by section: added 3.3 Box Plot (Box &amp; Whisker; Exclusive/Inclusive
  median = QUARTILE.EXC/INC, textbook's approximation method; source excel_boxplot_quartile_calc),
  4.5 Distinguishable Permutations (MULTINOMIAL), 8.2 t-Probability (T.DIST), 10.5/10.7
  Chi-Square Critical Value (CHISQ.INV.RT, CHISQ.INV; table values rounded), 11.5 F-Probability
  (F.DIST), 12.1 Scatterplot, 12.3 slope interval and test (ToolPak Regression); 3.1 names ToolPak
  Descriptive Statistics.
- Sources: T.TEST and F.TEST links removed (Excel still has both; no OT panel, Finder card, guide
  row or BEG4 QB question uses them). "Use the Analysis ToolPak" link = tool_docs excel_toolpak
  page (same page, checked 2026-12-06). "Load the Analysis ToolPak" quoted as excel_toolpak_load.
- After: audit 0 findings; snapshot accepted.
