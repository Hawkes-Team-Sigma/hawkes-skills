# Rguroo tech-block template drift (2026-12-14)

105 templates in tech_block_templates.json; 105 have a Rguroo card. Findings: C 2, D 3, E 4, R 29.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a Rguroo card (0)

- none

## B. Cards with no route recognised (0)

- none

## C. Template routes the Finder card does not teach (2)

- 3.3_quartiles_ot: teaches Art of Stat > Explore Quantitative Data, which no Finder card teaches
- 3.3_quartiles_iqr_ot: teaches Art of Stat > Explore Quantitative Data, which no Finder card teaches

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (3)

- 7.3_sample_proportion_outside: differs from a rebuild from its source (BEG 4e 7.3.TB12); chapter locked (audited): review, then rebuild with --unlock
- 3.1_weighted_mean_ot: differs from a rebuild from its source (ch03/Example_3.1.3a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.1_weighted_mean_ot
- 3.1_frequency_mean_ot: differs from a rebuild from its source (ch03/Example_3.1.3a_other_technologies_inline.html); run make_tech_block_templates.py --only 3.1_frequency_mean_ot

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (29)

- 9.2_pooled_summary_critical_value: its recipe no longer rebuilds from the source (BEG 3e 9.2.PCN1): 9.2_pooled_summary_critical_value: no label for variable reference @Variable.VAR[R]
- 9.2_pooled_summary_interval: its recipe no longer rebuilds from the source (BEG 3e 9.2.PCN1): 9.2_pooled_summary_interval: no label for column AP
- 7.3_sample_proportion_left: its recipe no longer rebuilds from the source (BEG 4e 7.3.TB7): 7.3_sample_proportion_left: no label for column AY
- 7.2_sample_mean_right: its recipe no longer rebuilds from the source (BEG 4e 7.2.TB32): 7.2_sample_mean_right: no label for column AF
- 7.2_sample_mean_left: its recipe no longer rebuilds from the source (BEG 4e 7.2.CQ5): 7.2_sample_mean_left: no label for column AF
- 7.2_sample_mean_between: its recipe no longer rebuilds from the source (BEG 4e 7.2.CQ3): 7.2_sample_mean_between: no label for column BB
- 7.3_sample_proportion_right: its recipe no longer rebuilds from the source (BEG 4e 7.3.TB10): 7.3_sample_proportion_right: no label for column AL
- 7.3_sample_proportion_between: its recipe no longer rebuilds from the source (BEG 4e 7.3.TB12): 7.3_sample_proportion_between: no label for column BE
- 9.2_pooled_raw_interval: its recipe no longer rebuilds from the source (BEG 4e 9.2.TH1): 9.2_pooled_raw_interval: pattern not found: 'replace <b>Confidence Level</b> with (?=<span style=\\"background:#fff3bf[^>]*>\\[confidence level, decimal\\])'
- 9.3_paired_interval: its recipe no longer rebuilds from the source (BEG 4e 9.3.TH1): 9.3_paired_interval: pattern not found: 'replace <b>Confidence Level</b> with (?=<span style=\\"background:#fff3bf[^>]*>\\[confidence level, decimal\\])'
- 11.3_paired_test_statistic: its recipe no longer rebuilds from the source (BEG 4e 11.3.TH1): 11.3_paired_test_statistic: text to replace not found: 'the 1990s averages'
- 5.1_expected_value_ot: its recipe no longer rebuilds from the source (BEG 4e 5.1.CQ2): 5.1_expected_value_ot: no label for column AD
- 5.2_binomial_equal_ot: its recipe no longer rebuilds from the source (BEG 4e 5.2.CQ10): 5.2_binomial_equal_ot: no label for column AI
- 5.2_binomial_cumulative_ot: its recipe no longer rebuilds from the source (ch05/Example_5.2.5_other_technologies_inline.html): 5.2_binomial_cumulative_ot: post_re pattern not found: Open the <b>Probability</b> menu and choose <b>Probability C
- 5.2_binomial_more_than_ot: its recipe no longer rebuilds from the source (BEG 4e 5.2.CQ7): 5.2_binomial_more_than_ot: no label for column S
- 5.2_binomial_at_least_ot: its recipe no longer rebuilds from the source (BEG 4e 5.2.CQ11): 5.2_binomial_at_least_ot: no label for column P
- 5.3_poisson_more_than_ot: its recipe no longer rebuilds from the source (ch05/Example_5.3.6_other_technologies_inline.html): 5.3_poisson_more_than_ot: post_re pattern not found: Open the <b>Probability</b> menu and choose <b>Probability C
- 5.4_hypergeometric_ot: its recipe no longer rebuilds from the source (BEG 4e 5.4.CQ7): 5.4_hypergeometric_ot: no label for column U
- 11.4_two_proportion_z_statistic: its recipe no longer rebuilds from the source (BEG 4e 11.4.TH10): 11.4_two_proportion_z_statistic: pattern not found: 'Highlight\\ <span\\ aria\\-hidden="true">\\&gt;p2</span><span\\ class="sr\\-only">greater\\ than\\ p\\ 2</s
- 10.7_association: its recipe no longer rebuilds from the source (BEG 4e 10.7.TH10): 10.7_association: pattern not found: 'choose\\ <b>1:\\[A\\]</b>'
- 10.7_association_statistic: its recipe no longer rebuilds from the source (BEG 4e 10.7.TH10): 10.7_association_statistic: pattern not found: 'choose\\ <b>1:\\[A\\]</b>'
- 9.5_f_critical_ff: its recipe no longer rebuilds from the source (F Critical Value): 9.5_f_critical_ff: post_re pattern not found: in\ <b>Probability</b>\.\ Read\ <b>Value</b>\.
- 6.2_area_one_z_ot: its recipe no longer rebuilds from the source (BEG 4e 6.2.RD1): 6.2_area_one_z_ot: no label for column W
- 6.2_area_between_z_ot: its recipe no longer rebuilds from the source (BEG 4e 6.2.CQ2): 6.2_area_between_z_ot: no label for column AF
- 6.3_area_right_of_x_ot: its recipe no longer rebuilds from the source (BEG 4e 6.3.CQ4): 6.3_area_right_of_x_ot: no label for column X
- 6.3_area_between_x_ot: its recipe no longer rebuilds from the source (BEG 4e 6.3.CQ3): 6.3_area_between_x_ot: no label for column AB
- 6.4_z_for_area_ot: its recipe no longer rebuilds from the source (BEG 4e 6.4.CQ6): 6.4_z_for_area_ot: no label for column AU
- 6.4_value_for_area_ot: its recipe no longer rebuilds from the source (BEG 4e 6.4.RD2): 6.4_value_for_area_ot: no label for column AB
- 6.5_normal_approximation_ot: its recipe no longer rebuilds from the source (BEG 4e 6.5.CQ2): 6.5_normal_approximation_ot: no label for column AB

## E. QB questions that differ from the template (advisory) (4)

- 8.3_t_interval_raw: BEG_4e_8_3_RD1 shares Mean Inference > One Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 8.3_t_interval_raw: BEG_4e_8_3_TH1 shares Mean Inference > One Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
- 4.5_combinations_ot: BEG_4e_4_5_TB58 shares Scientific Calculator (Desmos) but also teaches ! (advisory)
- 4.5_permutations_ot: BEG_4e_4_5_TB58 shares Scientific Calculator (Desmos) but also teaches ! (advisory)
