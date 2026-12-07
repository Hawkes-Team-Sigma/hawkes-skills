# R tech-block template drift (2026-12-06)

83 templates in tech_block_templates.json; 83 have a R card. Findings: B 2, C 1, D 42, E 1, R 1.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a R card (0)

- none

## B. Cards with no route recognised (2)

- 7.2_sample_mean_between: no R route recognised in the card
- 12.3_prediction_interval_ff: no R route recognised in the card

## C. Template routes the Finder card does not teach (1)

- 11.1_two_sample_z_test_ff: teaches mean, pnorm, sd, z.test; the Finder card (Two-Sample z-Test (means)) teaches BSDA::z.test, BSDA::zsum.test, qnorm

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (42)

- 7.3_sample_proportion_left: differs from a rebuild from its source (BEG 4e 7.3.TB7); chapter locked (audited): review, then rebuild with --unlock
- 7.2_sample_mean_right: differs from a rebuild from its source (BEG 4e 7.2.TB32); chapter locked (audited): review, then rebuild with --unlock
- 7.2_sample_mean_left: differs from a rebuild from its source (BEG 4e 7.2.CQ5); chapter locked (audited): review, then rebuild with --unlock
- 7.2_sample_mean_between: differs from a rebuild from its source (BEG 4e 7.2.CQ3); chapter locked (audited): review, then rebuild with --unlock
- 7.3_sample_proportion_right: differs from a rebuild from its source (BEG 4e 7.3.TB10); chapter locked (audited): review, then rebuild with --unlock
- 7.3_sample_proportion_between: differs from a rebuild from its source (BEG 4e 7.3.TB12); chapter locked (audited): review, then rebuild with --unlock
- 8.4_proportion_interval: differs from a rebuild from its source (ch08/Example_8.4.4_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.5_sd_interval: differs from a rebuild from its source (ch08/Example_8.5.5_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.5_variance_interval: differs from a rebuild from its source (ch08/Example_8.5.4_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.5_min_sample_sd: differs from a rebuild from its source (ch08/Example_8.5.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.3_paired_interval: differs from a rebuild from its source (BEG 4e 9.3.TH1); chapter locked (audited): review, then rebuild with --unlock
- 8.1_z_interval_ot: differs from a rebuild from its source (ch08/Example_8.1.6_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.1_min_sample_size_mean_ot: differs from a rebuild from its source (ch08/Example_8.1.8_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.4_min_sample_size_proportion_ot: differs from a rebuild from its source (ch08/Example_8.4.5_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 8.2_t_probability_ff: differs from a rebuild from its source (t-Probability (cdf)); chapter locked (audited): review, then rebuild with --unlock
- 2.1_frequency_distribution_ff: differs from a rebuild from its source (Quantitative Frequency Distribution); run make_tech_block_templates.py --only 2.1_frequency_distribution_ff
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
- 9.5_f_critical_ff: differs from a rebuild from its source (F Critical Value); chapter locked (audited): review, then rebuild with --unlock
- 9.1_margin_of_error_ot: differs from a rebuild from its source (ch09/Example_9.1.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.1_two_z_interval_ot: differs from a rebuild from its source (ch09/Example_9.1.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.2_welch_interval_ot: differs from a rebuild from its source (ch09/Example_9.2.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.4_two_proportion_interval_ot: differs from a rebuild from its source (ch09/Example_9.4.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.5_f_critical_ot: differs from a rebuild from its source (ch09/Example_9.5.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 11.6_anova_ff: differs from a rebuild from its source (ANOVA (One-Way)); run make_tech_block_templates.py --only 11.6_anova_ff
- 6.2_area_between_z_ot: differs from a rebuild from its source (BEG 4e 6.2.CQ2); run make_tech_block_templates.py --only 6.2_area_between_z_ot
- 6.3_area_right_of_x_ot: differs from a rebuild from its source (BEG 4e 6.3.CQ4); run make_tech_block_templates.py --only 6.3_area_right_of_x_ot
- 6.4_z_for_area_ot: differs from a rebuild from its source (BEG 4e 6.4.CQ6); run make_tech_block_templates.py --only 6.4_z_for_area_ot
- 6.4_value_for_area_ot: differs from a rebuild from its source (BEG 4e 6.4.RD2); run make_tech_block_templates.py --only 6.4_value_for_area_ot
- 6.5_normal_approximation_ot: differs from a rebuild from its source (BEG 4e 6.5.CQ2); run make_tech_block_templates.py --only 6.5_normal_approximation_ot
- 3.3_percentile_value_ot: differs from a rebuild from its source (ch03/Example_3.3.1_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_percentile_value_ot
- 3.3_percentile_rank_ot: differs from a rebuild from its source (ch03/Example_3.3.2_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_percentile_rank_ot

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (1)

- 8.3_t_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.3.4_other_technologies_inline.html): 8.3_t_interval_raw: pattern not found: 'At the console, type<br><span aria-hidden="true"><code>(<span style="background:#fff3bf[^>]*>\\[column name\\]</span>) &

## E. QB questions that differ from the template (advisory) (1)

- 3.2_sample_sd_ot: BEG_4e_3_2_TH6 shares sd but also teaches mean (advisory)
