# TI-84 tech-block template drift (2026-12-07)

90 templates in tech_block_templates.json; 90 have a TI-84 card. Findings: B 1, C 1, E 1.

A template fix goes in its source too (question, OT panel or Finder card, and the recipe in tech_block_templates.json), so QB-source/tools/make_tech_block_templates.py rebuilds the same card. Drift goes to Hala as a fix list first; nothing here edits a template.

## A. Templates without a TI-84 card (0)

- none

## B. Cards with no route recognised (1)

- 9.5_f_critical_ot: no TI-84 route recognised in the card

## C. Template routes the Finder card does not teach (1)

- 9.5_f_critical_ff: teaches DISTR 0:Fcdf(; the Finder card (F Critical Value) teaches nothing recognised

## D. Cards that differ from a rebuild from their source (the source changed after the template, or the template was edited by hand) (0)

- none

## R. Templates whose recipe no longer rebuilds (the whole template, every tool) (0)

- none

## E. QB questions that differ from the template (advisory) (1)

- 8.3_t_interval_raw: BEG_4e_8_3_RD1 shares STAT TESTS 8:TInterval but also teaches DISTR 4:invT( (advisory)
