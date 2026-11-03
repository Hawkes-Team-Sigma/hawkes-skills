# The 55 functions -- catalog + copy-ready syntax

Source of truth: `BEG/BEG4/tools/BEG_Function_Finder.html` (the `DATA` array = 55
operations; the `STEPS` object = per-tool step-by-step instructions). This file is a
snapshot for quick reference -- if the Function Finder changes, re-extract.

**Slug** = the `#anchor` at the end of each tool's link (canonical = the TI anchor;
matches the `?op=<slug>` the method-blocks embed uses). **Only TI-84, Excel, Desmos,
and R ever carry copy-ready formula syntax** (`syn.ti/xl/ds/r`). Minitab, Rguroo,
SPSS, JMP, and Hawkes are menu-driven -- represent them by their menu path + STEPS,
not a formula. STEPS coverage per tool: Excel 53, Rguroo 53, Minitab 48, Desmos 46,
TI 42, R 36, JMP 28, SPSS 21, Hawkes 0.

## Full operation catalog

| # | Slug | Name | Topic / chapter.section |
|---|---|---|---|
| 1 | random-samples | Random Samples | Sampling -- 1.3 |
| 2 | qualitative-frequency-distribution | Qualitative Frequency Distribution | Frequency Dist. -- 2.1 |
| 3 | quantitative-frequency-distribution | Quantitative Frequency Distribution | Frequency Dist. -- 2.1 |
| 4 | bar-charts | Bar Charts | Graphs -- 2.2 |
| 5 | choropleth-map-county | Choropleth Map (County) | Graphs -- 2.3 |
| 6 | dot-plot | Dot Plot | Graphs -- 2.3 |
| 7 | histogram | Histogram | Graphs -- 2.3 |
| 8 | line-graph | Line Graph | Graphs -- 2.3 |
| 9 | pareto-charts | Pareto Chart | Graphs -- 2.2 |
| 10 | pie-chart | Pie Chart | Graphs -- 2.2 |
| 11 | stem-and-leaf-plot | Stem-and-Leaf Plot | Graphs -- 2.3 |
| 12 | one-variable | Descriptive Statistics: One Variable | Descriptive -- 3.1-3.3, 5.1 |
| 13 | box-plot | Box Plot | Graphs -- 3.3 |
| 14 | combination | Combination (nCr) | Counting -- 4.5, 4.6 |
| 15 | factorial | Factorial (n!) | Counting -- 4.5, 4.6 |
| 16 | permutation | Permutation (nPr) | Counting -- 4.5, 4.6 |
| 17 | binomial-probability-pdf | Binomial Probability P(X = x) | Binomial -- 5.2 |
| 18 | binomial-probability-cdf | Binomial Probability P(X <= x) | Binomial -- 5.2 |
| 19 | binomial-probability-distribution | Binomial Probability Distribution (table) | Binomial -- 5.2 |
| 20 | poisson-probability-pdf | Poisson Probability P(X = x) | Poisson -- 5.3 |
| 21 | poisson-probability-cdf | Poisson Probability P(X <= x) | Poisson -- 5.3 |
| 22 | poisson-probability-distribution | Poisson Probability Distribution (table) | Poisson -- 5.3 |
| 23 | hypergeometric-distribution | Hypergeometric Distribution | Hypergeometric -- 5.4 |
| 24 | normal-probability-cdf | Normal Probability (cdf) | Normal -- 6.2,6.3,6.5,7.2,7.3,11.1 |
| 25 | inverse-normal | Inverse Normal | Normal -- 6.4 |
| 26 | inverse-t | Inverse t (t critical value) | t-Dist -- 8.2 |
| 27 | z-interval | z-Interval (mean, sigma known) | Confidence Int. -- 8.1 |
| 28 | t-interval | t-Interval (mean, sigma unknown) | Confidence Int. -- 8.3 |
| 29 | proportion | Confidence Interval: Proportion | Confidence Int. -- 8.4 |
| 30 | standard-deviation | Confidence Interval: Standard Deviation | Confidence Int. -- 8.5 |
| 31 | variance | Confidence Interval: Variance | Confidence Int. -- 8.5 |
| 32 | two-sample-z-interval | Two-Sample z-Interval (means) | Two-sample CI -- 9.1 |
| 33 | two-sample-t-interval | Two-Sample t-Interval (independent) | Two-sample CI -- 9.2 |
| 34 | two-sample-t-interval-dep | Two-Sample t-Interval (paired) | Two-sample CI -- 9.3 |
| 35 | two-sample-proportions-z-interval | Two-Sample Proportions z-Interval | Two-sample CI -- 9.4 |
| 36 | z-test | z-Test (mean, sigma known) | Hypothesis Test -- 10.2 |
| 37 | t-test | t-Test (mean, sigma unknown) | Hypothesis Test -- 10.3 |
| 38 | one-proportion-z-test | One-Proportion z-Test | Hypothesis Test -- 10.4 |
| 39 | critical-value | Chi-Square Critical Value | Chi-square -- 10.5, 10.7 |
| 40 | left-tailed-probability-cdf | Chi-Square Left-Tailed Probability (cdf) | Chi-square -- 10.5 |
| 41 | right-tailed-probability-cdf | Chi-Square Right-Tailed Probability (cdf) | Chi-square -- 10.5 |
| 42 | test-for-goodness-of-fit | Chi-Square Test for Goodness of Fit | Chi-square -- 10.6 |
| 43 | test-for-association | Chi-Square Test for Association | Chi-square -- 10.7 |
| 44 | two-sample-z-test | Two-Sample z-Test (means) | Two-sample test -- 11.1 |
| 45 | two-sample-t-test | Two-Sample t-Test (independent) | Two-sample test -- 11.2 |
| 46 | two-sample-t-test-dep | Two-Sample t-Test (paired) | Two-sample test -- 11.3 |
| 47 | two-proportion-z-test | Two-Proportion z-Test | Two-sample test -- 11.4 |
| 48 | two-sample-f-test | Two-Sample F-Test (variances) | Two-sample test -- 11.5 |
| 49 | one-way | ANOVA (One-Way) | ANOVA -- 11.6 |
| 50 | scatterplot | Scatterplot | Regression -- 12.1 |
| 51 | correlation-coefficient | Correlation Coefficient r | Regression -- 12.1 |
| 52 | coefficient-of-determination | Coefficient of Determination r^2 | Regression -- 12.1 |
| 53 | simple-linear-regression | Simple Linear Regression | Regression -- 12.1-12.4 |
| 54 | confidence-intervals_slope_and_y-intercept | Confidence Intervals for Slope & y-Intercept | Regression -- 12.3 |
| 55 | cod-multiple-regression | Multiple Regression | Regression -- 12.4 |

## Copy-ready syntax (Excel / R / Desmos), verbatim from the Function Finder

Blank = no copy-ready formula (menu-path / STEPS only). Graph-only ops (1-3, 5, 6, 8-11,
27, 36, 44, 54) carry no formula in any tool.

| # | Name | Excel | R | Desmos |
|---|---|---|---|---|
| 4 | Bar Charts | -- | `barplot(table(x))` | -- |
| 7 | Histogram | -- | `hist(x)` | -- |
| 12 | Descriptive Stats: One Variable | `=AVERAGE / =MEDIAN / =STDEV.S / =VAR.S / =QUARTILE.EXC` | `mean(x); sd(x); median(x); quantile(x)` | `mean(L), median(L), stdev(L)` |
| 13 | Box Plot | -- | `boxplot(x)` | -- |
| 14 | Combination (nCr) | `=COMBIN(n, r)` | `choose(n, r)` | `nCr(n, r)` |
| 15 | Factorial (n!) | `=FACT(n)` | `factorial(n)` | `n!` |
| 16 | Permutation (nPr) | `=PERMUT(n, r)` | `factorial(n)/factorial(n-r)` | `nPr(n, r)` |
| 17 | Binomial P(X = x) | `=BINOM.DIST(x, n, p, FALSE)` | `dbinom(x, n, p)` | `binomialdist(n, p).pdf(x)` |
| 18 | Binomial P(X <= x) | `=BINOM.DIST(x, n, p, TRUE)` | `pbinom(x, n, p)` | `binomialdist(n, p).cdf(x)` |
| 19 | Binomial Distribution (table) | -- | `dbinom(0:n, n, p)` | -- |
| 20 | Poisson P(X = x) | `=POISSON.DIST(x, mean, FALSE)` | `dpois(x, lambda)` | `poissondist(mean).pdf(x)` |
| 21 | Poisson P(X <= x) | `=POISSON.DIST(x, mean, TRUE)` | `ppois(x, lambda)` | `poissondist(mean).cdf(x)` |
| 22 | Poisson Distribution (table) | -- | `dpois(0:k, lambda)` | -- |
| 23 | Hypergeometric | `=HYPGEOM.DIST(k, n, K, N, FALSE)` | `dhyper(k, K, N-K, n)` | `nCr(K,k)*nCr(N-K,n-k)/nCr(N,n)` |
| 24 | Normal Probability (cdf) | `=NORM.DIST(x, mean, SD, TRUE)` | `pnorm(x, mean, sd)` | `normaldist(mean, SD).cdf(lower, upper)` |
| 25 | Inverse Normal | `=NORM.INV(area, mean, SD)` | `qnorm(area, mean, sd)` | `normaldist(mean, SD).inversecdf(area)` |
| 26 | Inverse t | `=T.INV.2T(1-C, df)` | `qt(area, df)` | `tdist(df).inversecdf(area)` |
| 28 | t-Interval (1-sample) | -- | `t.test(x)$conf.int` | -- |
| 29 | CI: Proportion | `=CONFIDENCE.NORM(alpha, SQRT(p*(1-p)), n)` | `prop.test(x, n)$conf.int` | -- |
| 30 | CI: Standard Deviation | `=SQRT((n-1)*s^2/CHISQ.INV.RT(alpha/2, n-1))` | `sqrt((length(x)-1)*var(x)/qchisq(c(1-alpha/2, alpha/2), df=length(x)-1))` | -- |
| 31 | CI: Variance | `=(n-1)*s^2/CHISQ.INV.RT(alpha/2, n-1)` | `(length(x)-1)*var(x)/qchisq(c(1-alpha/2, alpha/2), df=length(x)-1)` | -- |
| 32 | Two-Sample z-Interval | `=NORM.S.INV(1-alpha/2)*SQRT(sigma1^2/n1+sigma2^2/n2)` | -- | -- |
| 33 | Two-Sample t-Interval (indep) | `=T.INV.2T(alpha, df)*SQRT(s1^2/n1+s2^2/n2)` | `t.test(x, y)$conf.int` | -- |
| 34 | Two-Sample t-Interval (paired) | `=CONFIDENCE.T(alpha, STDEV.S(diff_range), n)` | `t.test(x, y, paired=TRUE, conf.level=0.95)$conf.int` | -- |
| 35 | Two-Sample Proportions z-Interval | -- | `(p1-p2)+c(-1,1)*qnorm(1-alpha/2)*sqrt(p1*(1-p1)/n1+p2*(1-p2)/n2)` | -- |
| 37 | t-Test (1-sample) | -- | `t.test(x, mu = m)` | -- |
| 38 | One-Proportion z-Test | -- | `prop.test(x, n, p, correct=FALSE)` | -- |
| 39 | Chi-Square Critical Value | `=CHISQ.INV.RT(area, df)` | `qchisq(1-area, df)` | `chisqdist(df).inversecdf(area)` |
| 40 | Chi-Square Left-Tail (cdf) | `=CHISQ.DIST(x, df, TRUE)` | `pchisq(x, df)` | `chisqdist(df).cdf(x)` |
| 41 | Chi-Square Right-Tail (cdf) | `=CHISQ.DIST.RT(x, df)` | `pchisq(x, df, lower.tail=FALSE)` | `1 - chisqdist(df).cdf(x)` |
| 42 | Chi-Square Goodness of Fit | `=CHISQ.TEST(observed, expected)` | `chisq.test(obs, p=probs)` | -- |
| 43 | Chi-Square Association | `=CHISQ.TEST(observed, expected)` | `chisq.test(tbl, correct=FALSE)` | -- |
| 45 | Two-Sample t-Test (indep) | -- | `t.test(x, y)` | -- |
| 46 | Two-Sample t-Test (paired) | -- | `t.test(x, y, paired=TRUE)` | -- |
| 47 | Two-Proportion z-Test | -- | `prop.test(c(x1,x2), c(n1,n2), correct=FALSE)` | -- |
| 48 | Two-Sample F-Test | -- | `var.test(x, y)` | -- |
| 49 | ANOVA (One-Way) | -- | `summary(aov(y ~ group))` | -- |
| 50 | Scatterplot | -- | `plot(x, y)` | -- |
| 51 | Correlation Coefficient r | `=CORREL(x, y)` | `cor(x, y)` | `y_1 ~ m x_1 + b` |
| 52 | Coefficient of Determination r^2 | `=RSQ(y, x)` | `summary(lm(y ~ x))$r.squared` | -- |
| 53 | Simple Linear Regression | `=SLOPE(y, x), =INTERCEPT(y, x)` | `lm(y ~ x)` | `y_1 ~ m x_1 + b` |
| 55 | Multiple Regression | -- | `lm(y ~ x1 + x2)` | -- |

Notes: Desmos chi-square is `chisqdist(df)` (NOT `chisquaredist`). Ops 51 & 52 share
the TI anchor `correlation-coefficient` in the raw file; the Excel-side anchor for r^2
is `coefficient-of-determination` (used as the slug above).
