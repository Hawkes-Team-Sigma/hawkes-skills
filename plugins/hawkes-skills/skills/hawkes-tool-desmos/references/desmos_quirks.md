# Desmos quirks (hand-kept, evidence first)

Each fact names its evidence: a `tool_docs.py` key (OT `_build`, quoted help.desmos.com article or a
live-check record), a manifest release, or a test Hala approved. No fact goes here from memory.
Desmos has no public version number: a change is dated by the What's New article or a live check.

| Fact | What it changes for us | Evidence |
|---|---|---|
| The help article names the distribution button "Add Distribution"; the live calculator's inference window shows **Probability Distribution** (checked 2026-12-06). | Steps keep "+ > inference > Probability Distribution > Create Distribution"; do not "correct" them to the help article. | `desmos_live_inference_menu`, `desmos_distribution_menu` |
| Panels use Desmos's own menus (Probability Distribution, the inference tests, Export Diagram), never a typed formula the menu can do (Hala 2026-12-03). The inference menu writes `ttest(...)`, `ztest(...)`, `zproptest(...)`, `chisqtest(...)`, `chisqgof(...)` to the expression list, so typing one is the same test. | A typed test function may follow the menu steps as a shortcut ("To enter the expression directly, type ..."), never replace them. The route list lists every place that types one ("Typed inference functions"). | `desmos_typed_inference`; memory desmos-menu-functions-only |
| Desmos has no F distribution. | F critical values, F probabilities and the F-test use the Hawkes F template (desmos.com/calculator/5whlbposov) built on an integral. Its notes keep the old "Type ... in a" wording: settled, leave it (memory desmos-template-notes-left). | `desmos_no_f`, `desmos_integrals` |
| `.cdf(x)` is P(X <= x) and `.inversecdf(p)` the value with that area to the left, the same as Left in the Cumulative Probability section. | Right-tail and two-tail answers come from Right, Outer or 1 - .cdf; the card says which. | `desmos_cdf`, `desmos_inversecdf`, `desmos_regions` |
| For a discrete distribution the **Right** region of Cumulative Probability is inclusive: it reads P(X &ge; bound) (live 2026-12-14, bundle 6abb92c4); the help article does not say. | P(X &ge; x) is Right at x; P(X &gt; x) is Right at x + 1, with no 1 minus complement. | OT walk 5.2 live: `QB-source/Claude outputs/OT_walk_5.2_2026-12-14/walk/5.2.6/ds/live/shots/5.2.6_b_full.png`, `5.2.7_b_full.png`; `desmos_regions` |
| `.pdf(x)` returns the height of the PDF or PMF: for a discrete distribution that is P(X = x). | Binomial and Poisson P(X = x) cards use `.pdf`. | `desmos_pdf` |
| `quartile` uses the Moore and McCabe method (the median is left out of both halves for odd n). | Matches the textbook's quartiles; `quantile` does not, so the percentile cards use the locator method with `sort` and `ceil`. | `desmos_boxplot`, `desmos_quantile_method` |
| `stdev` is the sample standard deviation, `stdevp` the population one. | 3.1/3.2 cards and the guide row name both. | `desmos_functions` |
| The t-test has no equal-variances choice: two samples always use Welch's df, decimals kept. | 9.2 and 11.2: Desmos's df is not the textbook's conservative df; a pooled t uses t-test > Export Diagram and `tdist(18)` (memory desmos-menu-functions-only). | `desmos_inference_ttest`; guide rows 9.2, 11.2 |
| `length(L)` and `abs(x)` work, though Supported Functions lists only `count(L)` and `|x|`. | Cards may keep `length`; `count` is the documented name. | `desmos_live_length_abs` |
| A linear regression (`y_1 ~ m x_1 + b`) shows both **R²** and **r** under Statistics (live check 2026-12-06), although the Regressions article speaks of r for linear and R² for other models. | The r² and r cards read their value under Statistics; for a linear fit R² = r². | `desmos_live_r2`, `desmos_regressions` |
| Pasting copied spreadsheet columns into an empty expression line makes a table (headers do not transfer). | Copy Data blocks for Desmos paste into an empty line. | `desmos_paste_table` |
| Desmos needs no sign-in for anything we teach; a saved template opens with Save Copy only for its owner's edits. | Never ask for a Desmos sign-in (Hala 2026-12-04). | memory desmos-template-notes-left |
