# Desmos tech-block template drift (2026-12-06)

83 templates in tech_block_templates.json; 83 have a Desmos card. Findings: C 4, D 4, E 5, R 1.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a Desmos card (0)

- none

## B. Cards with no route recognised (0)

- none

## C. Template routes the Finder card does not teach (4)

- 10.2_z_test_ff: teaches ztest; the Finder card (z-Test (mean, sigma known)) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: inference > z-test, Paste data (table)
- 10.3_t_test_ff: teaches ttest; the Finder card (t-Test (mean, sigma unknown)) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: inference > t-test, Paste data (table)
- 10.4_one_proportion_z_test_ff: teaches zproptest; the Finder card (One-Proportion z-Test) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: inference > z-test for proportions
- 10.7_association_ff: teaches Menu: Hypothesis Test; the Finder card (Chi-Square Test for Association) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: inference > chi-square test for independence, chisqtest

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (4)

- 10.2_z_test_ff: differs from a rebuild from its source (z-Test (mean, sigma known)); run make_tech_block_templates.py --only 10.2_z_test_ff
- 10.3_t_test_ff: differs from a rebuild from its source (t-Test (mean, sigma unknown)); run make_tech_block_templates.py --only 10.3_t_test_ff
- 10.4_one_proportion_z_test_ff: differs from a rebuild from its source (One-Proportion z-Test); run make_tech_block_templates.py --only 10.4_one_proportion_z_test_ff
- 10.7_association_ff: differs from a rebuild from its source (Chi-Square Test for Association); run make_tech_block_templates.py --only 10.7_association_ff

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (1)

- 8.3_t_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.3.4_other_technologies_inline.html): 8.3_t_interval_raw: pattern not found: 'At the console, type<br><span aria-hidden="true"><code>(<span style="background:#fff3bf[^>]*>\\[column name\\]</span>) &

## E. QB questions that differ from the template (advisory) (5)

- 9.2_pooled_summary_critical_value: BEG_4e_9_2_RD1 shares Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution but also teaches .inversecdf (advisory)
- 9.2_pooled_summary_interval: BEG_4e_9_2_RD1 shares Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution but also teaches .inversecdf (advisory)
- 8.1_min_sample_size_mean_ot: BEG_4e_8_1_TB5-8 shares .inversecdf but also teaches Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution (advisory)
- 9.2_welch_interval_ff: BEG_4e_9_2_RD1 shares Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution but also teaches .inversecdf (advisory)
- 9.2_pooled_interval_ot: BEG_4e_9_2_RD1 shares Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution but also teaches .inversecdf (advisory)
