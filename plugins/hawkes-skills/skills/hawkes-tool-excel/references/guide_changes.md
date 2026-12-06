# Excel instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_Excel_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide
(Hala 2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and
updates" section lists the Excel version the steps were first made with, then one row per Excel
release that made us change steps, results or grading (model: Minitab 22.5 -> 22.6).


## 2026-12-06: start rows keep today's version (decision)
- Hala chose "Keep current version": the Excel guide's start row stays "December 2026 | All |
  <version on record>". Their first screenshots (from June 2026) mostly have no recorded version, so
  no older version is named. No guide edit.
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
