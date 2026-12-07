# Rguroo tech-block template drift (2026-12-07)

85 templates in tech_block_templates.json; 85 have a Rguroo card. Findings: C 1, D 4, E 1, R 1.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a Rguroo card (0)

- none

## B. Cards with no route recognised (0)

- none

## C. Template routes the Finder card does not teach (1)

- 3.3_quartiles_ot: teaches Art of Stat > Explore Quantitative Data, which no Finder card teaches

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (4)

- 10.2_z_test_ff: differs from a rebuild from its source (z-Test (mean, sigma known)); run make_tech_block_templates.py --only 10.2_z_test_ff
- 10.3_t_test_ff: differs from a rebuild from its source (t-Test (mean, sigma unknown)); run make_tech_block_templates.py --only 10.3_t_test_ff
- 10.4_one_proportion_z_test_ff: differs from a rebuild from its source (One-Proportion z-Test); run make_tech_block_templates.py --only 10.4_one_proportion_z_test_ff
- 10.7_association_ff: differs from a rebuild from its source (Chi-Square Test for Association); run make_tech_block_templates.py --only 10.7_association_ff

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (1)

- 8.3_t_interval_raw: its recipe no longer rebuilds from the source (ch08/Example_8.3.4_other_technologies_inline.html): 8.3_t_interval_raw: pattern not found: 'At the console, type<br><span aria-hidden="true"><code>(<span style="background:#fff3bf[^>]*>\\[column name\\]</span>) &

## E. QB questions that differ from the template (advisory) (1)

- 11.2_two_sample_t_test_ff: BEG_4e_11_2_TH5 shares Mean Inference > One & Two Population but also teaches Continuous: Student t, Probability => Values (inverse), Probability Calculator > Continuous (advisory)
