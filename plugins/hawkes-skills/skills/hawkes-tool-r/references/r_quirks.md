# R quirks (hand-kept, evidence first)

Each fact names its evidence: a `tool_docs.py` key (OT `_build`, quoted R help page, R manual or
CRAN page), a manifest release, or a test Hala approved. No fact goes here from memory.

| Fact | What it changes for us | Evidence |
|---|---|---|
| R is case sensitive: `SQRT` is not `sqrt`, `T.test` is not `t.test`. A capitalised function name stops with "could not find function". | Every typed R line is checked letter for letter. Excel habits (SQRT, SUM) are the usual slip: BEG4 TH5 (`BEG_4e_11_2_TH5.json`) typed `SQRT(...)`, fixed to `sqrt` 2026-12-06 (Hala "Yes, all four"). | `r_case_sensitive` |
| `sd()` and `var()` use the denominator n - 1 (sample statistics). | Matches the textbook's sample standard deviation; a population standard deviation needs a typed formula. | `r_sd`, `r_help_cor` (var) |
| `quantile()` uses type 7 by default; type 6 is the one Minitab and SPSS use. | Quartiles, IQR and percentiles from `quantile()` can differ from Minitab and SPSS on the same data (5 OT panels, 3 QB files, 2 FF cards use it): check the `type` a card uses against the answer it is graded on. | `r_quantile_types` |
| `fivenum()` returns Tukey's hinges, not the `quantile()` quartiles. | A five-number summary from `fivenum()` can differ from `summary()` / `quantile()` on the same data. | `r_fivenum_tukey` |
| `t.test()` with two samples uses Welch's df (decimals kept) unless `var.equal = TRUE`, which pools the variances. | 9.2 and 11.2: R's df is Welch's df, not the textbook's conservative df; QB accepts both routes (memory beg4-df-terms-conservative-welch). | `r_t_test` |
| `prop.test()` applies Yates' continuity correction by default (`correct = TRUE`). | A card that matches the textbook's one- or two-proportion z test must set `correct = FALSE`; without it the statistic and p-value differ. | `r_prop_test`, `r_prop_test_usage` |
| `pchisq()` and the other `p` functions give the area to the left by default; `lower.tail = FALSE` gives the area to the right. | Right-tailed chi-square, F and t probabilities need `lower.tail = FALSE` (or 1 minus the left area). | `r_pchisq_lower_tail`, `r_qf`, `r_pnorm`, `r_qt` |
| `mode()` is the storage mode of an object, not the statistical mode. | No card, panel or QB file uses `mode()` (none in the route list); a most-frequent value comes from a `table()` count. | `r_mode_is_storage`, `r_help_table` |
| BSDA (`zsum.test`, `tsum.test`, `z.test`) is a contributed package: it is installed once with `install.packages("BSDA")` and loaded with `library(BSDA)` (or called as `BSDA::zsum.test`). Version 1.2.2, published 2023-09-18. | A card that uses BSDA needs the install and load step. Posit Cloud has no vendor page on package installs: check it live. | `r_install_packages`, `r_bsda_cran`, `r_bsda_zsum`, `r_bsda_tsum`, `r_double_colon` |
| `runs.test()` is not in base R: it is in the contributed randtests and tseries packages. | Runs Test card names the package it uses. | `r_help_runs_randtests`, `r_help_runs_tseries` |
| `favstats()` is documented under the topic `fav_stats` (mosaic). | The route list maps `favstats` to mosaic/fav_stats. | `r_help_favstats` |
| `BSDA::tsum.test()` with one sample prints "Warning message: ... argument 'var.equal' ignored for one-sample test." on every call: the default `var.equal = FALSE` fires it in the one-sample branch. The interval and test are unchanged. | One-sample `tsum.test` steps say R prints the warning and that it does not change the interval (test): OT 8.3.3, 10.3.2-10.3.4, Finder t-Test and t-Interval (OT walk 8.3 R-2). Never add `var.equal = TRUE` (BSDA: only for the two-sample tests). | `r_bsda_tsum_src`; live OT walk 8.3 `phaseB/r/w08_tsum.console.txt` (R 4.6.2, BSDA 1.2.2, 2026-12-17) |
