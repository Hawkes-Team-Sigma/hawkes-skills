# TI-84 tech-block template drift (2026-12-06)

83 templates in tech_block_templates.json; 82 have a TI-84 card. Findings: A 1, B 2, C 1, D 4, R 1.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a TI-84 card (1)

- 2.1_frequency_distribution_ff: no TI-84 card (a block has all nine tools or none)

## B. Cards with no route recognised (2)

- 9.5_f_critical_ot: no TI-84 route recognised in the card
- 12.3_slope_test_ff: no TI-84 route recognised in the card

## C. Template routes the Finder card does not teach (1)

- 9.5_f_critical_ff: teaches DISTR 0:Fcdf(; the Finder card (F Critical Value) teaches nothing recognised

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (4)

- 10.2_z_test_ff: differs from a rebuild from its source (z-Test (mean, sigma known)); run make_tech_block_templates.py --only 10.2_z_test_ff
- 10.3_t_test_ff: differs from a rebuild from its source (t-Test (mean, sigma unknown)); run make_tech_block_templates.py --only 10.3_t_test_ff
- 10.4_one_proportion_z_test_ff: differs from a rebuild from its source (One-Proportion z-Test); run make_tech_block_templates.py --only 10.4_one_proportion_z_test_ff
- 10.7_association_ff: differs from a rebuild from its source (Chi-Square Test for Association); run make_tech_block_templates.py --only 10.7_association_ff

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (1)

- 8.3_t_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.3.4_other_technologies_inline.html): 8.3_t_interval_raw: pattern not found: 'At the console, type<br><span aria-hidden="true"><code>(<span style="background:#fff3bf[^>]*>\\[column name\\]</span>) &

## E. QB questions that differ from the template (advisory) (0)

- none
