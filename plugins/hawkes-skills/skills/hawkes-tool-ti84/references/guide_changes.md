# TI-84 instructor guide: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_TI-84_Instructor_Guide.html` (+ PDF),
newest first: date, commit, what changed, why, Hala's approval. This log never goes in the guide (Hala
2026-12-06: "production notes stays in the skill internal"). The guide's own "Changes and updates"
section is the TI-84's history only: "August 2026 | All | TI-SmartView CE for the TI-84 Plus Family
6.0.4: the version the steps and screenshots in this guide were first made with.", then one row per TI
change that made us change steps, results or grading. Earlier TI entries are in
`hawkes-ot-walk/references/guide_changes.md` (the shared log for tools without an expert skill).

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
