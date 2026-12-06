# Instructor guides: production log (internal)

Every edit to `beg-evaluation/stat-tools/instructor-guides/BEG4_<Tool>_Instructor_Guide.html` (+ PDF)
for Desmos, Hawkes, JMP, Minitab, R, Rguroo, SPSS and TI-84, newest first: date, commit, what
changed, why, Hala's approval. Excel has its own log in `hawkes-tool-excel/references/guide_changes.md`;
a tool's entries move to its expert skill when one exists. This log never goes in a guide (Hala
2026-12-06: "production notes stays in the skill internal"). A guide's own "Changes and updates"
section is the tool's history: the version the steps were first made with, then one row per
release that made us change steps, results or grading (TOOL_WATCH layer 2 step 6).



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

## 2026-12-06: Minitab guide rows = 22.5 start + 22.6 update
- Hala: "for minitab the initial one was before 22.6 and after 22.5 we changes the df for welch's",
  "so all screenshot were made before", "then we changed the welche's OT, FF and QB after 22.6 release".
- Rows (newest first): "October 2026 | 9.2, 11.2 | Minitab 22.6 keeps the decimals of Welch's degrees
  of freedom in 2-Sample t with variances not pooled. Steps and results updated; versions before 22.6
  drop the decimals, so results can differ slightly." and "July 2026 | All | Minitab 22.5: the version
  the steps and screenshots in this guide were first made with." July 2026 = first Minitab captures
  (beg-evaluation 1a2c2a884, 2026-07-04); 22.6.0 released 2026-10-21 (tool_manifest). PDF regenerated.
- Rule from this: the section keeps the tool's history (start version, then each release that changed
  what we teach) before and after the guide's release; only our production notes stay out.

## 2026-12-06: Changes and updates section with the version row (all 8 guides)
- Hala: "do the same for the other tools' guides" (after the Excel guide's version row).
- Section before Sources, in Contents; intro "<Tool> updates and changes in Hawkes support that
  affect results, steps or grading, newest first." (Hawkes: "Hawkes Statistics Calculator updates
  that affect results, steps or grading, newest first."); one row "December 2026 | All | <version>:
  the version the steps and results in this guide are written for."
- Versions from OT `_build/tool_manifest.json` current (checked 2026-12-06): Desmos Graphing
  Calculator (web), as of December 2026; Hawkes Statistics Calculator, as of December 2026; JMP
  Student Edition 19.1.5; Minitab Web App, as of December 2026 (Minitab 22.6 or later, as the
  guide's Requirements say); R 4.6.2 with the BSDA package 1.2.2 (R live walk 2026-12-03); Rguroo
  3.6; IBM SPSS Statistics 32.0.0.0; TI-SmartView CE for the TI-84 Plus Family 6.0.4.688 (the
  emulator our TI screens come from; the calculator OS version is not recorded).
- PDFs regenerated.
