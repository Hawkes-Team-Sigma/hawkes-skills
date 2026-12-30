# Rguroo tech-block template drift (2026-12-30)

113 templates in tech_block_templates.json; 113 have a Rguroo card. Findings: C 3, D 25, E 17, R 71.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a Rguroo card (0)

- none

## B. Cards with no route recognised (0)

- none

## C. Template routes the Finder card does not teach (3)

- 12.1_correlation_ff: teaches Linear Regression > Simple & Multiple Regression; the Finder card (Correlation Coefficient  r) teaches Scatterplot
- 12.1_r_squared_ff: teaches Linear Regression > Simple & Multiple Regression; the Finder card (Coefficient of Determination  r²) teaches Linear Regression > Simple Regression
- 12.2_regression_line_ff: teaches Linear Regression > Simple & Multiple Regression; the Finder card (Simple Linear Regression) teaches Linear Regression > Simple Regression

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (25)

- 7.3_sample_proportion_outside: differs from a rebuild from its source (ch07/Example_7.3.4_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 3.1_mean_median_mode_ot: differs from a rebuild from its source (ch03/Example_3.1.8a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.1_mean_median_mode_ot
- 8.2_t_probability_ff: differs from a rebuild from its source (t-Probability (cdf)); chapter locked (audited): review, then rebuild with --unlock
- 11.4_two_proportion_z_test_ff: differs from a rebuild from its source (Two-Proportion z-Test); run make_tech_block_templates.py --only 11.4_two_proportion_z_test_ff
- 10.5_chi_square_critical_ff: differs from a rebuild from its source (Chi-Square Critical Value); run make_tech_block_templates.py --only 10.5_chi_square_critical_ff
- 8.5_chi_square_critical: differs from a rebuild from its source (Chi-Square Critical Value); chapter locked (audited): review, then rebuild with --unlock
- 10.6_goodness_of_fit_ff: differs from a rebuild from its source (Chi-Square Test for Goodness of Fit); run make_tech_block_templates.py --only 10.6_goodness_of_fit_ff
- 11.2_welch_t_statistic: differs from a rebuild from its source (ch11/Example_11.2.1_other_technologies_inline.html); run make_tech_block_templates.py --only 11.2_welch_t_statistic
- 11.5_f_test_ff: differs from a rebuild from its source (Two-Sample F-Test (variances)); run make_tech_block_templates.py --only 11.5_f_test_ff
- 9.3_paired_interval_raw: differs from a rebuild from its source (ch09/Example_9.3.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.4_two_proportion_margin_of_error: differs from a rebuild from its source (ch09/Example_9.4.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.5_f_critical_values: differs from a rebuild from its source (ch09/Example_9.5.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.5_variance_ratio_estimate_raw: differs from a rebuild from its source (ch09/Example_9.5.1_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.5_variance_ratio_interval_ot: differs from a rebuild from its source (ch09/Example_9.5.2_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 9.5_sd_ratio_interval_ot: differs from a rebuild from its source (ch09/Example_9.5.3_other_technologies_inline.html); chapter locked (audited): review, then rebuild with --unlock
- 12.1_correlation_ff: differs from a rebuild from its source (Correlation Coefficient  r); run make_tech_block_templates.py --only 12.1_correlation_ff
- 12.1_r_squared_ff: differs from a rebuild from its source (Coefficient of Determination  r²); run make_tech_block_templates.py --only 12.1_r_squared_ff
- 12.2_regression_line_ff: differs from a rebuild from its source (Simple Linear Regression); run make_tech_block_templates.py --only 12.2_regression_line_ff
- 12.3_slope_interval_ff: differs from a rebuild from its source (Confidence Interval for Slope); run make_tech_block_templates.py --only 12.3_slope_interval_ff
- 12.3_slope_test_ff: differs from a rebuild from its source (Hypothesis Test for Slope); run make_tech_block_templates.py --only 12.3_slope_test_ff
- 12.3_prediction_interval_ff: differs from a rebuild from its source (Regression Prediction Intervals); run make_tech_block_templates.py --only 12.3_prediction_interval_ff
- 12.4_multiple_regression_ff: differs from a rebuild from its source (Multiple Regression); run make_tech_block_templates.py --only 12.4_multiple_regression_ff
- 3.2_sample_variance_two_lists_ot: differs from a rebuild from its source (ch03/Example_3.2.2_other_technologies_inline.html); run make_tech_block_templates.py --only 3.2_sample_variance_two_lists_ot
- 3.3_percentile_value_ot: differs from a rebuild from its source (ch03/Example_3.3.1_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_percentile_value_ot
- 3.3_percentile_rank_ot: differs from a rebuild from its source (ch03/Example_3.3.2_other_technologies_inline.html); run make_tech_block_templates.py --only 3.3_percentile_rank_ot

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (71)

- 3.2_sample_variance_ot: its recipe no longer rebuilds from the source (ch03/Example_3.2.2_other_technologies_inline.html): 3.2_sample_variance_ot: post_re pattern not found: Copy the values, click cell <b>A1</b>, and paste \(<b>Ctrl</
- 7.3_sample_proportion_left: its recipe no longer rebuilds from the source (ch07/Example_7.3.2_other_technologies_inline.html): 7.3_sample_proportion_left: no label for column AX
- 7.2_sample_mean_right: its recipe no longer rebuilds from the source (ch07/Example_7.2.2_other_technologies_inline.html): 7.2_sample_mean_right: no label for column AD
- 7.2_sample_mean_left: its recipe no longer rebuilds from the source (ch07/Example_7.2.1b_other_technologies_inline.html): 7.2_sample_mean_left: no label for column AF
- 7.2_sample_mean_between: its recipe no longer rebuilds from the source (ch07/Example_7.2.3_other_technologies_inline.html): 7.2_sample_mean_between: no label for column BB
- 7.3_sample_proportion_right: its recipe no longer rebuilds from the source (ch07/Example_7.3.1_other_technologies_inline.html): 7.3_sample_proportion_right: no label for column AK
- 7.3_sample_proportion_between: its recipe no longer rebuilds from the source (ch07/Example_7.3.3_other_technologies_inline.html): 7.3_sample_proportion_between: no label for column BA
- 8.2_critical_t: its recipe no longer rebuilds from the source (ch08/Example_8.2.6_other_technologies_inline.html): 8.2_critical_t: post_re pattern not found: Read\ <b>Value</b>\ beneath\ the\ options
- 8.3_t_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.3.4_other_technologies_inline.html): 8.3_t_interval_raw: pattern not found: 'At the console, type<br><span aria-hidden="true"><code>(<span style="background:#fff3bf[^>]*>\\[column name\\]</span>) &
- 8.4_proportion_interval: its recipe no longer rebuilds from the source (ch08/Example_8.4.4_other_technologies_inline.html): 8.4_proportion_interval: post_re pattern not found: replace <b>Confidence level</b> with (<span style="backgroun
- 8.5_sd_interval: its recipe no longer rebuilds from the source (ch08/Example_8.5.5_other_technologies_inline.html): 8.5_sd_interval: post_re pattern not found: replace the (?:<span class="qbx-math"[^>]*>)?0\.95(?:</span>
- 8.5_sd_interval_typed: its recipe no longer rebuilds from the source (ch08/Example_8.5.5_other_technologies_inline.html): 8.5_sd_interval_typed: post_re pattern not found: replace the (?:<span class="qbx-math"[^>]*>)?0\.95(?:</span>
- 8.5_sd_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.5.5_other_technologies_inline.html): 8.5_sd_interval_raw: post_re pattern not found: replace the (?:<span class="qbx-math"[^>]*>)?0\.95(?:</span>
- 8.5_variance_interval: its recipe no longer rebuilds from the source (ch08/Example_8.5.4_other_technologies_inline.html): 8.5_variance_interval: post_re pattern not found: replace the (?:<span class="qbx-math"[^>]*>)?0\.95(?:</span>
- 8.5_variance_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.5.4_other_technologies_inline.html): 8.5_variance_interval_raw: post_re pattern not found: replace the (?:<span class="qbx-math"[^>]*>)?0\.95(?:</span>
- 8.5_min_sample_sd: its recipe no longer rebuilds from the source (ch08/Example_8.5.6_other_technologies_inline.html): 8.5_min_sample_sd: post_re pattern not found: Type these lines in the Syntax Editor:<pre style="margin:\.4
- 8.5_min_sample_variance: its recipe no longer rebuilds from the source (ch08/Example_8.5.6_other_technologies_inline.html): 8.5_min_sample_variance: post_re pattern not found: (<div class="qbx-pan-tmss qbx-p-tmss-mt"><span class="qbx-ph
- 9.2_pooled_raw_interval: its recipe no longer rebuilds from the source (ch09/Example_9.2.1_other_technologies_inline.html): 9.2_pooled_raw_interval: pattern not found: 'replace <b>Confidence Level</b> with (?=<span style=\\"background:#fff3bf[^>]*>\\[confidence level, decimal\\])'
- 9.3_paired_interval: its recipe no longer rebuilds from the source (ch09/Example_9.3.3_other_technologies_inline.html): 9.3_paired_interval: pattern not found: 'replace <b>Confidence Level</b> with (?=<span style=\\"background:#fff3bf[^>]*>\\[confidence level, decimal\\])'
- 11.3_paired_test_statistic: its recipe no longer rebuilds from the source (BEG 4e 11.3.TH1): 11.3_paired_test_statistic: text to replace not found: 'the 1990s averages'
- 3.3_quartiles_ot: its recipe no longer rebuilds from the source (ch03/Example_3.3.4a_other_technologies_inline.html): 3.3_quartiles_ot: pattern not found: ' &middot; Method 2 \\(Numerical Summaries\\):.*?(?=</span><span class="sr-only">)'
- 3.3_quartiles_iqr_ot: its recipe no longer rebuilds from the source (ch03/Example_3.3.4a_other_technologies_inline.html): 3.3_quartiles_iqr_ot: pattern not found: ' &middot; Method 2 \\(Numerical Summaries\\):.*?(?=</span><span class="sr-only">)'
- 5.1_expected_value_ot: its recipe no longer rebuilds from the source (ch05/Example_5.1.3_other_technologies_inline.html): 5.1_expected_value_ot: no label for column AD
- 5.1_variance_sd_ot: its recipe no longer rebuilds from the source (ch05/Example_5.1.4_other_technologies_inline.html): 5.1_variance_sd_ot: math pattern not found: &sigma;&sup2; &asymp; <span\ style="background:\#fff3bf;border:1px\ dashed\ \#c9
- 5.1_variance_sd_two_dists_ot: its recipe no longer rebuilds from the source (ch05/Example_5.1.4_other_technologies_inline.html): 5.1_variance_sd_two_dists_ot: post_re pattern not found: <li>Paste the outcomes into <b>x values</b>
- 5.2_binomial_equal_ot: its recipe no longer rebuilds from the source (ch05/Example_5.2.2_other_technologies_inline.html): 5.2_binomial_equal_ot: no label for column AI
- 5.2_binomial_cumulative_ot: its recipe no longer rebuilds from the source (ch05/Example_5.2.5_other_technologies_inline.html): 5.2_binomial_cumulative_ot: post_re pattern not found: Open the <b>Probability</b> menu and choose <b>Probability C
- 5.2_binomial_more_than_ot: its recipe no longer rebuilds from the source (ch05/Example_5.2.6_other_technologies_inline.html): 5.2_binomial_more_than_ot: no label for column S
- 5.2_binomial_at_least_ot: its recipe no longer rebuilds from the source (ch05/Example_5.2.7_other_technologies_inline.html): 5.2_binomial_at_least_ot: no label for column P
- 5.3_poisson_more_than_ot: its recipe no longer rebuilds from the source (ch05/Example_5.3.6_other_technologies_inline.html): 5.3_poisson_more_than_ot: post_re pattern not found: Open the <b>Probability</b> menu and choose <b>Probability C
- 5.4_hypergeometric_ot: its recipe no longer rebuilds from the source (ch05/Example_5.4.2_other_technologies_inline.html): 5.4_hypergeometric_ot: no label for column U
- 8.1_z_interval_ot: its recipe no longer rebuilds from the source (ch08/Example_8.1.6_other_technologies_inline.html): 8.1_z_interval_ot: post_re pattern not found: replace <b>Confidence level</b> with (<span style="backgroun
- 8.1_min_sample_size_mean_ot: its recipe no longer rebuilds from the source (ch08/Example_8.1.8_other_technologies_inline.html): 8.1_min_sample_size_mean_ot: post_re pattern not found: <b>normaldist\(0,1\)\.inversecdf</b>
- 8.4_min_sample_size_proportion_ot: its recipe no longer rebuilds from the source (ch08/Example_8.4.5_other_technologies_inline.html): 8.4_min_sample_size_proportion_ot: post_re pattern not found: <b>normaldist\(0,1\)\.inversecdf</b>
- 9.2_welch_interval_ff: its recipe no longer rebuilds from the source (Two-Sample t-Interval (independent)): 9.2_welch_interval_ff: post_re pattern not found: <li>\&mdash;\&mdash;\ <b>Method\ 2:\ Sample\ data</b>\ \&mda
- 11.4_two_proportion_z_statistic: its recipe no longer rebuilds from the source (BEG 4e 11.4.TH10): 11.4_two_proportion_z_statistic: pattern not found: 'Highlight\\ <span\\ aria\\-hidden="true">\\&gt;p2</span><span\\ class="sr\\-only">greater\\ than\\ p\\ 2</s
- 10.7_association: its recipe no longer rebuilds from the source (BEG 4e 10.7.TH10): 10.7_association: pattern not found: 'choose\\ <b>1:\\[A\\]</b>'
- 10.7_association_statistic: its recipe no longer rebuilds from the source (BEG 4e 10.7.TH10): 10.7_association_statistic: pattern not found: 'choose\\ <b>1:\\[A\\]</b>'
- 10.7_association_ff: its recipe no longer rebuilds from the source (Chi-Square Test for Association): 10.7_association_ff: post_re pattern not found: <li>To\ see\ how\ much\ each\ cell\ adds\ to\ the\ test\ sta
- 11.2_welch_test_critical_value: its recipe no longer rebuilds from the source (ch08/Example_8.2.6_other_technologies_inline.html): 11.2_welch_test_critical_value: post_re pattern not found: Read\ <b>Value</b>\ beneath\ the\ options
- 9.5_f_critical_ff: its recipe no longer rebuilds from the source (F Critical Value): 9.5_f_critical_ff: post_re pattern not found: in\ <b>Probability</b>\.\ Read\ <b>Value</b>\.
- 9.1_critical_z_ot: its recipe no longer rebuilds from the source (ch06/Example_6.4.1_other_technologies_inline.html): 9.1_critical_z_ot: post_re pattern not found: (fill in|enter) (<b>(?:(?!</b>).)*</b>) 0 and (<b>(?:(?!</b>
- 9.1_margin_of_error_ot: its recipe no longer rebuilds from the source (ch09/Example_9.1.1_other_technologies_inline.html): 9.1_margin_of_error_ot: post_re pattern not found: type the Label (Population [12]), 
- 9.1_two_z_interval_ot: its recipe no longer rebuilds from the source (ch09/Example_9.1.3_other_technologies_inline.html): 9.1_two_z_interval_ot: post_re pattern not found: type the Label (Population [12]), 
- 9.2_welch_critical_t: its recipe no longer rebuilds from the source (ch08/Example_8.2.6_other_technologies_inline.html): 9.2_welch_critical_t: post_re pattern not found: Read\ <b>Value</b>\ beneath\ the\ options
- 9.2_welch_interval_ot: its recipe no longer rebuilds from the source (ch09/Example_9.2.2_other_technologies_inline.html): 9.2_welch_interval_ot: post_re pattern not found: type the Label (Population [12]), 
- 9.2_pooled_interval_ot: its recipe no longer rebuilds from the source (ch09/Example_9.2.3_other_technologies_inline.html): 9.2_pooled_interval_ot: post_re pattern not found: type the Label (Population [12]), 
- 9.3_paired_interval_ot: its recipe no longer rebuilds from the source (ch09/Example_9.3.3_other_technologies_inline.html): 9.3_paired_interval_ot: post_re pattern not found: Click the three-dot button beside the interval to read <b>Lo
- 9.4_two_proportion_interval_ot: its recipe no longer rebuilds from the source (ch09/Example_9.4.2_other_technologies_inline.html): 9.4_two_proportion_interval_ot: post_re pattern not found: (?:&minus;|<span aria-hidden="true">&minus;</span><span clas
- 9.5_f_critical_ot: its recipe no longer rebuilds from the source (ch09/Example_9.5.1_other_technologies_inline.html): 9.5_f_critical_ot: post_re pattern not found: (Choose <b>Lower Tail</b> and type (?:<span style="backgroun
- 12.1_correlation_r_squared: its recipe no longer rebuilds from the source (?): KeyError: 'op'
- 12.2_slope_two_refits: its recipe no longer rebuilds from the source (?): KeyError: 'op'
- 6.2_area_one_z_ot: its recipe no longer rebuilds from the source (ch06/Example_6.3.1_other_technologies_inline.html): 6.2_area_one_z_ot: no label for column W
- 6.2_area_between_z_ot: its recipe no longer rebuilds from the source (ch06/Example_6.3.3a_other_technologies_inline.html): 6.2_area_between_z_ot: no label for column AF
- 6.3_area_right_of_x_ot: its recipe no longer rebuilds from the source (ch06/Example_6.3.2_other_technologies_inline.html): 6.3_area_right_of_x_ot: no label for column X
- 6.3_area_between_x_ot: its recipe no longer rebuilds from the source (ch06/Example_6.3.3a_other_technologies_inline.html): 6.3_area_between_x_ot: no label for column AB
- 6.4_z_for_area_ot: its recipe no longer rebuilds from the source (ch06/Example_6.4.1_other_technologies_inline.html): 6.4_z_for_area_ot: no label for column AU
- 6.4_value_for_area_ot: its recipe no longer rebuilds from the source (ch06/Example_6.4.6_other_technologies_inline.html): 6.4_value_for_area_ot: no label for column AB
- 6.5_normal_approximation_ot: its recipe no longer rebuilds from the source (ch06/Example_6.5.3_other_technologies_inline.html): 6.5_normal_approximation_ot: no label for column AB
- 3.1_mean_median_ot: its recipe no longer rebuilds from the source (ch03/Example_3.1.8a_other_technologies_inline.html): 3.1_mean_median_ot: post_re pattern not found: Copy the values, click cell <b>A1</b>, and paste \(<b>Ctrl</
- 3.1_mean_median_typed_ot: its recipe no longer rebuilds from the source (ch03/Example_3.1.8a_other_technologies_inline.html): 3.1_mean_median_typed_ot: post_re pattern not found: (qbx-p-t3mt-xl">(?:(?!qbx-pan-).)*?pressing <b>Enter</b> aft
- 3.1_weighted_mean_ot: its recipe no longer rebuilds from the source (ch03/Example_3.1.3a_other_technologies_inline.html): 3.1_weighted_mean_ot: final_replace text not found: <li>Create a new, empty dataset (<b>Data <span aria-hidden="true">&rsaquo;</span
- 3.1_frequency_mean_ot: its recipe no longer rebuilds from the source (ch03/Example_3.1.3a_other_technologies_inline.html): 3.1_frequency_mean_ot: final_replace text not found: <li>Create a new, empty dataset (<b>Data <span aria-hidden="true">&rsaquo;</span
- 3.2_sample_sd_ot: its recipe no longer rebuilds from the source (ch03/Example_3.2.2_other_technologies_inline.html): 3.2_sample_sd_ot: post_re pattern not found: check <b>Variance</b>, <b>Continue</b>
- 3.2_sample_sd_two_lists_ot: its recipe no longer rebuilds from the source (ch03/Example_3.2.2_other_technologies_inline.html): 3.2_sample_sd_two_lists_ot: post_re pattern not found: check <b>Variance</b>, <b>Continue</b>
- 3.2_sample_cv_two_lists_ot: its recipe no longer rebuilds from the source (ch03/Example_3.2.2_other_technologies_inline.html): 3.2_sample_cv_two_lists_ot: post_re pattern not found: check <b>Variance</b>, <b>Continue</b>
- 3.2_population_sd_ot: its recipe no longer rebuilds from the source (ch03/Example_3.2.3_other_technologies_inline.html): 3.2_population_sd_ot: post_re pattern not found: Copy the values, click the first cell of the grid and paste 
- 3.2_population_sd_cv_ot: its recipe no longer rebuilds from the source (ch03/Example_3.2.3_other_technologies_inline.html): 3.2_population_sd_cv_ot: post_re pattern not found: (<div class="qbx-pan-t3cv qbx-p-t3cv-rg">(?:(?!<div class="q
- 3.2_population_variance: its recipe no longer rebuilds from the source (ch03/Example_3.2.3_other_technologies_inline.html): 3.2_population_variance: post_re pattern not found: Copy the values, click the first cell of the grid and paste 
- 3.3_percentile_value_file_ot: its recipe no longer rebuilds from the source (ch03/Example_3.3.1_other_technologies_inline.html): 3.3_percentile_value_file_ot: post_re pattern not found: (<div class="qbx-pan-t3pvf qbx-p-t3pvf-rg">(?:(?!<div class=
- 3.3_percentile_rank_file_ot: its recipe no longer rebuilds from the source (ch03/Example_3.3.2_other_technologies_inline.html): 3.3_percentile_rank_file_ot: post_re pattern not found: (<div class="qbx-pan-t3prf qbx-p-t3prf-rg">(?:(?!<div class=

## E. QB questions that differ from the template (advisory) (17)

- 8.3_t_interval_raw: BEG_4e_8_3_RD1 shares Mean Inference > One Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 8.3_t_interval_raw: BEG_4e_8_3_TH1 shares Mean Inference > One Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval: BEG_4e_9_3_RD1 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval: BEG_4e_9_3_TB10 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval: BEG_4e_9_3_TB17 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval_raw: BEG_4e_9_3_RD1 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval_raw: BEG_4e_9_3_TB10 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval_raw: BEG_4e_9_3_TB17 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval_ot: BEG_4e_9_3_RD1 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval_ot: BEG_4e_9_3_TB10 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.3_paired_interval_ot: BEG_4e_9_3_TB17 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 9.5_f_critical_ot: BEG_4e_9_5_RD2 shares Variance Inference > Two Population but also teaches Numerical Summaries (advisory)
- 9.5_variance_ratio_estimate_raw: BEG_4e_9_5_RD2 shares Variance Inference > Two Population but also teaches Numerical Summaries (advisory)
- 9.5_variance_ratio_interval_ot: BEG_4e_9_5_RD2 shares Variance Inference > Two Population but also teaches Numerical Summaries (advisory)
- 9.5_sd_ratio_interval_ot: BEG_4e_9_5_RD2 shares Variance Inference > Two Population but also teaches Numerical Summaries (advisory)
- 4.5_combinations_ot: BEG_4e_4_5_TB58 shares Scientific Calculator (Desmos) but also teaches ! (advisory)
- 4.5_permutations_ot: BEG_4e_4_5_TB58 shares Scientific Calculator (Desmos) but also teaches ! (advisory)
