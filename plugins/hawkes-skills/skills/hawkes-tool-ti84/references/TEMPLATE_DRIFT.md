# TI-84 tech-block template drift (2026-12-06)

83 templates in tech_block_templates.json; 76 have a TI-84 card. Findings: A 7, B 1, D 57, R 1.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a TI-84 card (7)

- 2.1_frequency_distribution_ff: no TI-84 card (a block has all nine tools or none)
- 9.5_f_critical_ff: no TI-84 card (a block has all nine tools or none)
- 9.5_f_critical_ot: no TI-84 card (a block has all nine tools or none)
- 9.5_variance_ratio_interval_ot: no TI-84 card (a block has all nine tools or none)
- 9.5_sd_ratio_interval_ot: no TI-84 card (a block has all nine tools or none)
- 12.3_prediction_interval_ff: no TI-84 card (a block has all nine tools or none)
- 12.4_multiple_regression_ff: no TI-84 card (a block has all nine tools or none)

## B. Cards with no route recognised (1)

- 12.3_slope_test_ff: no TI-84 route recognised in the card

## C. Template routes the Finder card does not teach (0)

- none

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (57)

- 3.2_sample_variance_ot: differs from a rebuild from its source (ch03/Example_3.2.2_other_technologies_inline.html); run make_tech_block_templates.py --only 3.2_sample_variance_ot
- 7.3_sample_proportion_left: differs from a rebuild from its source (BEG 4e 7.3.TB7); chapter locked (audited): review, then rebuild with --unlock
- 7.2_sample_mean_right: differs from a rebuild from its source (BEG 4e 7.2.TB32); chapter locked (audited): review, then rebuild with --unlock
- 7.2_sample_mean_left: differs from a rebuild from its source (BEG 4e 7.2.CQ5); chapter locked (audited): review, then rebuild with --unlock
- 7.2_sample_mean_between: differs from a rebuild from its source (BEG 4e 7.2.CQ3); chapter locked (audited): review, then rebuild with --unlock
- 7.3_sample_proportion_right: differs from a rebuild from its source (BEG 4e 7.3.TB10); chapter locked (audited): review, then rebuild with --unlock
- 7.3_sample_proportion_between: differs from a rebuild from its source (BEG 4e 7.3.TB12); chapter locked (audited): review, then rebuild with --unlock
- 8.2_critical_t: differs from a rebuild from its source (ch08/Example_8.2.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.3_critical_t: differs from a rebuild from its source (ch08/Example_8.2.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.4_proportion_interval: differs from a rebuild from its source (ch08/Example_8.4.4_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 3.1_mean_median_mode_ot: differs from a rebuild from its source (ch03/Example_3.1.8a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.1_mean_median_mode_ot
- 3.3_quartiles_ot: differs from a rebuild from its source (ch03/Example_3.3.4a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_quartiles_ot
- 5.1_variance_sd_ot: differs from a rebuild from its source (ch05/Example_5.1.4_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 5.2_binomial_equal_ot: differs from a rebuild from its source (BEG 4e 5.2.CQ10); chapter locked (audited): review, then rebuild with --unlock
- 5.2_binomial_cumulative_ot: differs from a rebuild from its source (ch05/Example_5.2.5_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 5.2_binomial_more_than_ot: differs from a rebuild from its source (BEG 4e 5.2.CQ7); chapter locked (audited): review, then rebuild with --unlock
- 5.2_binomial_at_least_ot: differs from a rebuild from its source (BEG 4e 5.2.CQ11); chapter locked (audited): review, then rebuild with --unlock
- 5.3_poisson_more_than_ot: differs from a rebuild from its source (ch05/Example_5.3.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 5.4_hypergeometric_ot: differs from a rebuild from its source (BEG 4e 5.4.CQ7); chapter locked (audited): review, then rebuild with --unlock
- 8.1_z_interval_ot: differs from a rebuild from its source (ch08/Example_8.1.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.1_min_sample_size_mean_ot: differs from a rebuild from its source (ch08/Example_8.1.8_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.4_min_sample_size_proportion_ot: differs from a rebuild from its source (ch08/Example_8.4.5_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.2_t_probability_ff: differs from a rebuild from its source (t-Probability (cdf)); chapter locked (audited): review, then rebuild with --unlock
- 9.2_welch_interval_ff: differs from a rebuild from its source (Two-Sample t-Interval (independent)); chapter locked (audited): review, then rebuild with --unlock
- 9.4_two_proportion_interval_ff: differs from a rebuild from its source (Two-Sample Proportions z-Interval); chapter locked (audited): review, then rebuild with --unlock
- 10.2_z_test_ff: differs from a rebuild from its source (z-Test (mean, sigma known)); run make_tech_block_templates.py --only 10.2_z_test_ff
- 11.1_two_sample_z_test_ff: differs from a rebuild from its source (Two-Sample z-Test (means)); run make_tech_block_templates.py --only 11.1_two_sample_z_test_ff
- 10.3_t_test_ff: differs from a rebuild from its source (t-Test (mean, sigma unknown)); run make_tech_block_templates.py --only 10.3_t_test_ff
- 10.4_one_proportion_z_test_ff: differs from a rebuild from its source (One-Proportion z-Test); run make_tech_block_templates.py --only 10.4_one_proportion_z_test_ff
- 11.4_two_proportion_z_test_ff: differs from a rebuild from its source (Two-Proportion z-Test); run make_tech_block_templates.py --only 11.4_two_proportion_z_test_ff
- 10.5_chi_square_right_tail_ff: differs from a rebuild from its source (Chi-Square Right-Tailed Probability (cdf)); run make_tech_block_templates.py --only 10.5_chi_square_right_tail_ff
- 10.6_goodness_of_fit_ff: differs from a rebuild from its source (Chi-Square Test for Goodness of Fit); run make_tech_block_templates.py --only 10.6_goodness_of_fit_ff
- 10.7_association_ff: differs from a rebuild from its source (Chi-Square Test for Association); run make_tech_block_templates.py --only 10.7_association_ff
- 11.2_two_sample_t_test_ff: differs from a rebuild from its source (Two-Sample t-Test (independent)); run make_tech_block_templates.py --only 11.2_two_sample_t_test_ff
- 11.5_f_test_ff: differs from a rebuild from its source (Two-Sample F-Test (variances)); run make_tech_block_templates.py --only 11.5_f_test_ff
- 9.1_critical_z_ot: differs from a rebuild from its source (ch06/Example_6.4.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.1_margin_of_error_ot: differs from a rebuild from its source (ch09/Example_9.1.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.1_two_z_interval_ot: differs from a rebuild from its source (ch09/Example_9.1.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.2_welch_interval_ot: differs from a rebuild from its source (ch09/Example_9.2.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.2_pooled_interval_ot: differs from a rebuild from its source (ch09/Example_9.2.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.3_paired_interval_ot: differs from a rebuild from its source (ch09/Example_9.3.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.4_two_proportion_interval_ot: differs from a rebuild from its source (ch09/Example_9.4.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 11.6_anova_ff: differs from a rebuild from its source (ANOVA (One-Way)); run make_tech_block_templates.py --only 11.6_anova_ff
- 12.1_correlation_ff: differs from a rebuild from its source (Correlation Coefficient  r); run make_tech_block_templates.py --only 12.1_correlation_ff
- 12.1_r_squared_ff: differs from a rebuild from its source (Coefficient of Determination  r²); run make_tech_block_templates.py --only 12.1_r_squared_ff
- 6.2_area_between_z_ot: differs from a rebuild from its source (BEG 4e 6.2.CQ2); run make_tech_block_templates.py --only 6.2_area_between_z_ot
- 6.3_area_right_of_x_ot: differs from a rebuild from its source (BEG 4e 6.3.CQ4); run make_tech_block_templates.py --only 6.3_area_right_of_x_ot
- 6.4_z_for_area_ot: differs from a rebuild from its source (BEG 4e 6.4.CQ6); run make_tech_block_templates.py --only 6.4_z_for_area_ot
- 6.4_value_for_area_ot: differs from a rebuild from its source (BEG 4e 6.4.RD2); run make_tech_block_templates.py --only 6.4_value_for_area_ot
- 6.5_normal_approximation_ot: differs from a rebuild from its source (BEG 4e 6.5.CQ2); run make_tech_block_templates.py --only 6.5_normal_approximation_ot
- 3.1_mean_median_ot: differs from a rebuild from its source (ch03/Example_3.1.8a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.1_mean_median_ot
- 3.2_sample_sd_ot: differs from a rebuild from its source (ch03/Example_3.2.2_other_technologies_inline.html); run make_tech_block_templates.py --only 3.2_sample_sd_ot
- 3.3_percentile_value_ot: differs from a rebuild from its source (ch03/Example_3.3.1_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_percentile_value_ot
- 3.3_percentile_rank_ot: differs from a rebuild from its source (ch03/Example_3.3.2_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_percentile_rank_ot
- 4.5_combinations_ot: differs from a rebuild from its source (ch04/Example_4.5.7_other_technologies_inline.html); run make_tech_block_templates.py --only 4.5_combinations_ot
- 4.5_permutations_ot: differs from a rebuild from its source (ch04/Example_4.5.6_other_technologies_inline.html); run make_tech_block_templates.py --only 4.5_permutations_ot
- 4.5_factorial_ot: differs from a rebuild from its source (ch04/Example_4.5.4a_other_technologies_inline.html); run make_tech_block_templates.py --only 4.5_factorial_ot

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (1)

- 8.3_t_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.3.4_other_technologies_inline.html): 8.3_t_interval_raw: pattern not found: 'At the console, type<br><span aria-hidden="true"><code>(<span style="background:#fff3bf[^>]*>\\[column name\\]</span>) &

## E. QB questions that differ from the template (advisory) (0)

- none
