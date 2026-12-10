# Known findings (raised; waiting for Hala's yes or applied)

A walk that meets one of these adds its template and questions here and does not raise it again.
Status: OPEN (raised, no yes yet), APPROVED (yes given, not applied), APPLIED (commit named).
Pilot pages: `QB-source/Claude outputs/TB_walk_5.3_poisson_cumulative_ot_2026-12-10/FINDINGS.md` (F1-F7),
`…/TB_walk_8.3_t_interval_raw_2026-12-10/FINDINGS.md` (P2-A to P2-E).

| Id | Finding | Reach when raised | Recommended fix | Status |
|---|---|---|---|---|
| F1 | Tool tabs cannot be reached by keyboard or screen reader: radios `display:none !important` (`solm_widget.py`, `tools/tb_ot.py`); NVDA reads the tool names as plain text, no "selected" | 105 of 105 templates | Radios hidden visually but focusable; focus ring on the pill; try on one live Learn question first | OPEN |
| F2 | Desmos (#2f9e44, 3.45:1) and JMP (#e36c0a, 3.27:1) header contrast | every template | #26803a and #b35409 | OPEN |
| F3 | Excel at default column width shows fewer digits than the panel (e.g. 0.268897 vs 0.268896678; 56.17535 vs 56.17534517) | up to 23 templates | Panel gives the default-width value, or adds the "double-click the column border" step (9.1 wording) | OPEN |
| F4 | TH4's Excel SLOT_HAND value matches no Excel display | 5.3.TH4 | With F3 | OPEN |
| F5 | Rguroo probability calculator: (a) Probability-Simulation toolbox step missing; (b) value updates only after Enter; (c) "Tick the unlabelled box" unticks a ticked box, giving P(X < x) = a distractor | (a)(b) 10 templates; (c) 3 | Toolbox step; "type the value and press Enter"; "Leave the box … ticked" | OPEN |
| F6 | JMP Distribution Calculator shows the old probability until the student leaves the Value box | 33 templates | "Value is [x], then press Tab" | OPEN |
| F7 | SPSS "widen Decimals" does not say to what | 32 templates | Per-question slot `sp_decimals` ("set Decimals to [sp_decimals]"), each question's own need | OPEN |
| P2-A | Copy Data does not paste the way the panels say: header row and label column (Year, Penguin) come along; SPSS silently wrong, Rguroo stuck (text columns), Desmos/Hawkes error, Minitab C1 = labels, JMP column name differs. Breaks the §4 Copy Data per-tool instructions | ~66 blocks, 16 templates (4 table shapes) | Each tool's data step names the column (slot `data_col`) and pastes as §4 says; Desmos/Hawkes type the values or copy one column (test in Learn whether one column can be copied) | OPEN |
| P2-B | TI-84: no step clears the list before entering data; old values stay (n = 12, wrong interval) | 40 templates | "If L1 already holds numbers, move up to the name L1, press CLEAR, then ENTER" (SmartView + guidebook check first) | OPEN |
| P2-C | Panel numbers not what the tool shows (Desmos three-dot 4 dp, Rguroo, SPSS, JMP reads the Summary Statistics value; JMP shares Excel/Hawkes columns) | 8.3.RD1, 8.3.TH1; check in every walk | Per-question values: SLOT_HAND to what the tool shows; JMP its own column | OPEN |
| P2-D | JMP step 1 shows "[column name]" again with a lone ";" | 8.3_t_interval_raw only | Remove from the template | OPEN |
| P2-E | Rguroo "Type … in μ = Mean of": the box refills with the variable name, typed text lands inside it | 4 templates (8.1_z_interval_ot, 8.3_t_interval_raw, 10.2_z_test_ff, 10.3_t_test_ff) | "Replace the text in μ = Mean of with …" | OPEN |
| L1 | Learn, not the block (logged only): every math expression is a Tab stop and NVDA says "clickable" | every block | Learn's MathJax explorer; not a template change | LOGGED |
| L2 | NVDA reads "95 percent sign" in the Excel result line of 8.3 | check reach at F1's page | Check with F1 | OPEN |
