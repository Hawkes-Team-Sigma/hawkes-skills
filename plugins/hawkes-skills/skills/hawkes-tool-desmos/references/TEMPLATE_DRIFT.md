# Desmos tech-block template drift (2026-12-06)

83 templates in tech_block_templates.json; 80 have a Desmos card. Findings: A 3, B 1, C 8, D 37, E 5, R 23.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a Desmos card (3)

- 11.5_f_test_ff: no Desmos card (a block has all nine tools or none)
- 9.5_f_critical_ff: no Desmos card (a block has all nine tools or none)
- 11.6_anova_ff: no Desmos card (a block has all nine tools or none)

## B. Cards with no route recognised (1)

- 12.1_r_squared_ff: no Desmos route recognised in the card

## C. Template routes the Finder card does not teach (8)

- 10.2_z_test_ff: teaches ztest; the Finder card (z-Test (mean, sigma known)) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: inference > z-test, Paste data (table)
- 11.1_two_sample_z_test_ff: teaches ztest; the Finder card (Two-Sample z-Test (means)) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: inference > z-test
- 10.3_t_test_ff: teaches ttest; the Finder card (t-Test (mean, sigma unknown)) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: inference > t-test, Paste data (table)
- 10.4_one_proportion_z_test_ff: teaches zproptest; the Finder card (One-Proportion z-Test) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: inference > z-test for proportions
- 11.4_two_proportion_z_test_ff: teaches zproptest; the Finder card (Two-Proportion z-Test) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: inference > z-test for proportions
- 10.6_goodness_of_fit_ff: teaches Menu: Hypothesis Test; the Finder card (Chi-Square Test for Goodness of Fit) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: inference > chi-square goodness of fit test, chisqgof
- 10.7_association_ff: teaches Menu: Hypothesis Test; the Finder card (Chi-Square Test for Association) teaches Menu: Cumulative Probability, Menu: Export Diagram, Menu: Export to the expression list, Menu: inference > chi-square test for independence, chisqtest
- 11.2_two_sample_t_test_ff: teaches ttest; the Finder card (Two-Sample t-Test (independent)) teaches Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Export Diagram, Menu: Export to the expression list, Menu: Hypothesis Test, Menu: Probability Distribution, Menu: inference > t-test, mean, stdev

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (37)

- 8.2_critical_t: differs from a rebuild from its source (ch08/Example_8.2.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.3_critical_t: differs from a rebuild from its source (ch08/Example_8.2.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.4_proportion_interval: differs from a rebuild from its source (ch08/Example_8.4.4_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.5_min_sample_sd: differs from a rebuild from its source (ch08/Example_8.5.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 3.1_mean_median_mode_ot: differs from a rebuild from its source (ch03/Example_3.1.8a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.1_mean_median_mode_ot
- 3.3_quartiles_ot: differs from a rebuild from its source (ch03/Example_3.3.4a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_quartiles_ot
- 5.1_variance_sd_ot: differs from a rebuild from its source (ch05/Example_5.1.4_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 5.4_hypergeometric_ot: differs from a rebuild from its source (BEG 4e 5.4.CQ7); chapter locked (audited): review, then rebuild with --unlock
- 8.1_z_interval_ot: differs from a rebuild from its source (ch08/Example_8.1.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.1_min_sample_size_mean_ot: differs from a rebuild from its source (ch08/Example_8.1.8_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.4_min_sample_size_proportion_ot: differs from a rebuild from its source (ch08/Example_8.4.5_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.2_welch_interval_ff: differs from a rebuild from its source (Two-Sample t-Interval (independent)); chapter locked (audited): review, then rebuild with --unlock
- 9.4_two_proportion_interval_ff: differs from a rebuild from its source (Two-Sample Proportions z-Interval); chapter locked (audited): review, then rebuild with --unlock
- 10.2_z_test_ff: differs from a rebuild from its source (z-Test (mean, sigma known)); run make_tech_block_templates.py --only 10.2_z_test_ff
- 11.1_two_sample_z_test_ff: differs from a rebuild from its source (Two-Sample z-Test (means)); run make_tech_block_templates.py --only 11.1_two_sample_z_test_ff
- 10.3_t_test_ff: differs from a rebuild from its source (t-Test (mean, sigma unknown)); run make_tech_block_templates.py --only 10.3_t_test_ff
- 10.4_one_proportion_z_test_ff: differs from a rebuild from its source (One-Proportion z-Test); run make_tech_block_templates.py --only 10.4_one_proportion_z_test_ff
- 11.4_two_proportion_z_test_ff: differs from a rebuild from its source (Two-Proportion z-Test); run make_tech_block_templates.py --only 11.4_two_proportion_z_test_ff
- 10.5_chi_square_critical_ff: differs from a rebuild from its source (Chi-Square Critical Value); run make_tech_block_templates.py --only 10.5_chi_square_critical_ff
- 10.6_goodness_of_fit_ff: differs from a rebuild from its source (Chi-Square Test for Goodness of Fit); run make_tech_block_templates.py --only 10.6_goodness_of_fit_ff
- 10.7_association_ff: differs from a rebuild from its source (Chi-Square Test for Association); run make_tech_block_templates.py --only 10.7_association_ff
- 11.2_two_sample_t_test_ff: differs from a rebuild from its source (Two-Sample t-Test (independent)); run make_tech_block_templates.py --only 11.2_two_sample_t_test_ff
- 9.1_critical_z_ot: differs from a rebuild from its source (ch06/Example_6.4.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.1_margin_of_error_ot: differs from a rebuild from its source (ch09/Example_9.1.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.2_welch_interval_ot: differs from a rebuild from its source (ch09/Example_9.2.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.2_pooled_interval_ot: differs from a rebuild from its source (ch09/Example_9.2.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.3_paired_interval_ot: differs from a rebuild from its source (ch09/Example_9.3.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.4_two_proportion_interval_ot: differs from a rebuild from its source (ch09/Example_9.4.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.5_f_critical_ot: differs from a rebuild from its source (ch09/Example_9.5.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.5_variance_ratio_interval_ot: differs from a rebuild from its source (ch09/Example_9.5.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.5_sd_ratio_interval_ot: differs from a rebuild from its source (ch09/Example_9.5.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 12.1_r_squared_ff: differs from a rebuild from its source (Coefficient of Determination  r²); run make_tech_block_templates.py --only 12.1_r_squared_ff
- 12.4_multiple_regression_ff: differs from a rebuild from its source (Multiple Regression); run make_tech_block_templates.py --only 12.4_multiple_regression_ff
- 3.1_mean_median_ot: differs from a rebuild from its source (ch03/Example_3.1.8a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.1_mean_median_ot
- 3.2_sample_sd_ot: differs from a rebuild from its source (ch03/Example_3.2.2_other_technologies_inline.html); run make_tech_block_templates.py --only 3.2_sample_sd_ot
- 3.3_percentile_value_ot: differs from a rebuild from its source (ch03/Example_3.3.1_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_percentile_value_ot
- 3.3_percentile_rank_ot: differs from a rebuild from its source (ch03/Example_3.3.2_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_percentile_rank_ot

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (23)

- 3.2_sample_variance_ot: its recipe no longer rebuilds from the source (ch03/Example_3.2.2_other_technologies_inline.html): IndexError: list index out of range
- 7.3_sample_proportion_left: its recipe no longer rebuilds from the source (BEG 4e 7.3.TB7): 7.3_sample_proportion_left: no label for column R
- 7.2_sample_mean_right: its recipe no longer rebuilds from the source (BEG 4e 7.2.TB32): 7.2_sample_mean_right: no label for column M
- 7.2_sample_mean_left: its recipe no longer rebuilds from the source (BEG 4e 7.2.CQ5): 7.2_sample_mean_left: no label for column U
- 7.2_sample_mean_between: its recipe no longer rebuilds from the source (BEG 4e 7.2.CQ3): 7.2_sample_mean_between: no label for column Q
- 7.3_sample_proportion_right: its recipe no longer rebuilds from the source (BEG 4e 7.3.TB10): 7.3_sample_proportion_right: no label for column O
- 7.3_sample_proportion_between: its recipe no longer rebuilds from the source (BEG 4e 7.3.TB12): 7.3_sample_proportion_between: no label for column R
- 7.3_sample_proportion_outside: its recipe no longer rebuilds from the source (BEG 4e 7.3.TB12): 7.3_sample_proportion_outside: widget tb12b not found
- 8.3_t_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.3.4_other_technologies_inline.html): 8.3_t_interval_raw: pattern not found: 'At the console, type<br><span aria-hidden="true"><code>(<span style="background:#fff3bf[^>]*>\\[column name\\]</span>) &
- 8.5_sd_interval: its recipe no longer rebuilds from the source (ch08/Example_8.5.5_other_technologies_inline.html): 8.5_sd_interval: pattern not found: '<li>Click <b>OK</b>, then read the interval under'
- 8.5_variance_interval: its recipe no longer rebuilds from the source (ch08/Example_8.5.4_other_technologies_inline.html): 8.5_variance_interval: pattern not found: '<li>Click <b>OK</b>, then read the interval under'
- 11.3_paired_test_statistic: its recipe no longer rebuilds from the source (BEG 4e 11.3.TH1): 11.3_paired_test_statistic: pattern not found: '</var>,,'
- 5.2_binomial_cumulative_ot: its recipe no longer rebuilds from the source (ch05/Example_5.2.5_other_technologies_inline.html): 5.2_binomial_cumulative_ot: pattern not found: '<b>(<span aria-hidden="true">P\\(X [^<]*<span style="background:#fff3bf[^"]*">\\[[^\\]]*\\]</span>\\)</span><spa
- 5.2_binomial_more_than_ot: its recipe no longer rebuilds from the source (BEG 4e 5.2.CQ7): 5.2_binomial_more_than_ot: no label for column J
- 5.2_binomial_at_least_ot: its recipe no longer rebuilds from the source (BEG 4e 5.2.CQ11): 5.2_binomial_at_least_ot: no label for column I
- 5.3_poisson_more_than_ot: its recipe no longer rebuilds from the source (ch05/Example_5.3.6_other_technologies_inline.html): 5.3_poisson_more_than_ot: pattern not found: '<b>(<span aria-hidden="true">P\\(X [^<]*<span style="background:#fff3bf[^"]*">\\[[^\\]]*\\]</span>\\)</span><span 
- 9.1_two_z_interval_ot: its recipe no longer rebuilds from the source (ch09/Example_9.1.3_other_technologies_inline.html): Example_9.1.3_other_technologies_inline.html: no note after the Result line in the hk card
- 6.2_area_one_z_ot: its recipe no longer rebuilds from the source (BEG 4e 6.2.RD1): 6.2_area_one_z_ot: no label for column AG
- 6.2_area_between_z_ot: its recipe no longer rebuilds from the source (BEG 4e 6.2.CQ2): 6.2_area_between_z_ot: no label for column X
- 6.3_area_right_of_x_ot: its recipe no longer rebuilds from the source (BEG 4e 6.3.CQ4): 6.3_area_right_of_x_ot: no label for column Q
- 6.4_z_for_area_ot: its recipe no longer rebuilds from the source (BEG 4e 6.4.CQ4): 6.4_z_for_area_ot: widget cq4solm not found
- 6.4_value_for_area_ot: its recipe no longer rebuilds from the source (BEG 4e 6.4.RD2): 6.4_value_for_area_ot: no label for column Q
- 6.5_normal_approximation_ot: its recipe no longer rebuilds from the source (BEG 4e 6.5.CQ2): 6.5_normal_approximation_ot: no label for column T

## E. QB questions that differ from the template (advisory) (5)

- 9.2_pooled_summary_critical_value: BEG_4e_9_2_RD1 shares Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution but also teaches .inversecdf (advisory)
- 9.2_pooled_summary_interval: BEG_4e_9_2_RD1 shares Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution but also teaches .inversecdf (advisory)
- 8.1_min_sample_size_mean_ot: BEG_4e_8_1_TB5-8 shares .inversecdf but also teaches Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution (advisory)
- 9.2_welch_interval_ff: BEG_4e_9_2_RD1 shares Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution but also teaches .inversecdf (advisory)
- 9.2_pooled_interval_ot: BEG_4e_9_2_RD1 shares Menu: Cumulative Probability, Menu: Cumulative Probability > Bounds, Menu: Probability Distribution but also teaches .inversecdf (advisory)
