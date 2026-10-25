# Scrape check: a calculator for every numeric topic

Each module works every answer out from a version's own inputs and grades it against
the live key, for every version of every problem case in the code-based scrapes
(BEG3, DBS2, DIS4). A key the calculator cannot reproduce by any legitimate route is
either a gap in the calculator or a mistake in the live question; the ones found so
far are listed below. Built and run 2026-10-25.

When a lesson's questions are rebuilt, the practice student's topic module starts
from the matching module here (`../topics/` holds the practice-student interface).

## Run it

```
python3 build_extract.py "<Question data>/Code-based scrapes" compact_scrapes.jsonl
HAWKES_SCRAPES=compact_scrapes.jsonl python3 run_all.py          # every module, writes RESULTS.md
HAWKES_SCRAPES=compact_scrapes.jsonl python3 harness.py discrete # one module
```

Each run writes `report_<module>.json` (per problem case: status counts and the first
mismatches). `peek.py MODULE STATUS [EXE]` prints versions of one status with their
text; `dp_show.py EXE PCN [BOOK]` prints a whole case.

## Statuses

| Status | Meaning |
|---|---|
| match | the technology answer gives the live key |
| table-only | the key is the table or by-hand value (a rounded intermediate, a table read-off); technology differs in the last place |
| live-rounding | the key rounded the wrong way: a final 5 rounded down, or rounded twice |
| off-by-one | one unit off in the last place, no route found |
| mismatch | no route reproduces the key |
| skip | not a numeric part (true/false, wording, graph) |
| unparsed | the inputs could not be read |

## Modules

| Module | Programs | Runner |
|---|---|---|
| test_mean1 | HYPMEANZ, HYPMEANT, HYPMEANP | harness.py |
| test_prop1 | HYPPROPZ, HYPPROPP | harness.py |
| test_two_mean | HYPTLARG, HYPTSMAL | harness.py |
| test_two_prop | HYPTPROP | harness.py |
| test_paired | HTDEPEND | harness.py |
| test_var1 | HYPVAR | harness.py |
| test_var2 | HYPTVAR | harness.py |
| test_fund | FUNDHYP (word rules only) | harness.py |
| samp | SAMPMEAN, SAMPPROP | harness.py |
| normal | NORMDIST, READNORM, INTRONORM | harness.py |
| discrete | BINDIST, POSDIST, HYPDIST | harness.py |
| crit | FINDZ, FINDT | harness.py |
| ci_one | ESTMNSML, ESTMEAN, ESTPROP, ESTVAR, ESTPRO | harness.py |
| ci_two | CMSMALL, CMLARGE, CMPROP, CMDEPEND, CMVAR | harness.py |
| chisq | CHIAS, CHIGO | tabgrade.py |
| anova | ANOVA, ANOVAREG | tabgrade.py |
| regress | FITMODEL, REGANAL, MULTREG, SCPLOT, INDIREG | tabgrade.py |
| describe | MEASURE, MEASDISP, MEASREL, APPLYSTD, FREQDIST, DRNDVAR | own (dp_core) |
| prob | CHANCE, ADDCOUNT, CLSPROB, PROBRUL2, PROBRULE, PROBITY, COUNTING, PERMUT, COMBIN, APPROX | own (dp_core) |
| control | MEANS, MEANR, RCHARTS, PCHARTS, CCHARTS | own |

Shared code: harness.py (input-role fit for word problems), tabgrade.py (table
questions), dp_core.py (data-set questions), twotest.py (test grading), cilib.py
(critical values and interval grading), rounding_routes.py (counts which rounding
route explains each regression key).

Not covered: graph programs (GRHIST, READGR, GRDISPLAY, CONGRAPH, ANALYZGR) and
concept programs (START, STSTUDY, LEVMENT, RTSTUDY, CONSAMP, AQB_COL).

## Routes the live keys use (a rebuild must accept these as well as technology)

- **Normal areas:** z rounded to 2 places, the area read from the z-table to 4 places.
  Used by most sampling-distribution, normal, one-sample test and APPROX keys.
- **t, chi-square and F:** critical values from the tables, t to 3 places. For df above 30 the chi-square table only has rows 40, 50, 60…
- **Discrete sums:** each P(X = k) rounded to 4 places, then added or taken from 1 (Poisson keys).
- **Two-sample tests:**
  - pooled standard deviation rounded to 3 places;
  - unequal-variance t with df = smaller n − 1;
  - paired mean and standard deviation of the differences rounded first;
  - two proportions with each p-hat and the weighted estimate rounded to 3 places.
- **Intervals:**
  - p-hat or the standard error rounded first;
  - the margin rounded before it is added to the point estimate;
  - sqrt(1/n1 + 1/n2) rounded to 6 places.
- **Chi-square:** expected counts rounded to one place before the statistic.
- **Regression:**
  - sums rounded before the slope;
  - the intercept built from the rounded slope;
  - predictions from the rounded coefficients.
- **Control charts:**
  - center line, R-bar or p-bar rounded first;
  - D3 and D4 to 2 places;
  - c-chart z values from a table (see below).
- **Expected value games:** a "play N times" total is N × the rounded expected value.
- **Quartiles:** the book's method, not Excel's QUARTILE.INC.

## Live keys found wrong

A key the calculator cannot reproduce is not yet a wrong grade: the code-based grader
may accept a band that includes the correct answer. The BEG3 keys below were tested
live on 2026-10-25 (one correct answer each, plus a clearly wrong control per lesson,
all refused). The correct answer was accepted everywhere except BEG3 11.4 (HYPTPROP)
case 7, seed 942877120, where 0.0000 is marked wrong. Everywhere else the problem is the
Correct Answer and solution the page shows, not the grading. The DBS2 rows are not
tested yet.

| Book, program, case | Versions | What is wrong |
|---|---|---|
| DBS2 HYPMEANP 55, 57 | 8 | decision or conclusion says reject / sufficient evidence; the two-tailed test is not significant |
| BEG3 HYPMEANZ 61 | 1 | statistic exactly 1.875 keyed 1.87 |
| BEG3 HYPTPROP 7 (= DBS2 HYPTPROP 12) | 3 | two-tailed p-value for z of 7 to 10 keyed 0.0002, 0.0032, 0.0001 (should be 0.0000) |
| BEG3 BINDIST (several) | 11 | key rounded twice (0.120849… keyed 0.1209, should be 0.1208) |
| BEG3 BINDIST 25 | 2 | keyed 0.0986 and 0.0522; correct 0.0981 and 0.0514 |
| BEG3 SAMPMEAN 2, 18; SAMPPROP 25, 26 | 4 | keys match no route |
| BEG3 SAMPMEAN | 6 | z ending in 5 at the third place rounded down before the table read |
| BEG3 CCHARTS 11, 12 | 101 | limits use slightly wrong z values (1.8814 for 6%, exact 1.8808; 1.8114 for 7%); 4 more 8% keys match no route |
| BEG3 PCHARTS 9 | 3 | z keyed 1.65 for 10% (1.6449 rounds to 1.64) |
| FITMODEL 10 (all three books) | 1 each | slope exactly 0.5775 keyed 0.577; the intercept built on it |
| BEG3 MULTREG 3, 4, 5 | 3 | a final 5 rounded down (6.6825 keyed 6.682) |
| FITMODEL, REGANAL | 14 | a final 5 rounded down |
| BEG3 REGANAL 4, 5, 7, 10 | 11 | one unit off in the 3rd decimal |
| BEG3 APPLYSTD 31, 32 | 95 | grouped-data variance keyed as the rounded standard deviation squared (79.2 = 8.9²; correct 78.8) |
| BEG3 CHANCE 14 | 1 | expected value keyed −$1.95 (correct −$1.94), total −$1,156.35 (correct −$1,153.36) |
| BEG3 CMLARGE 2 | 12 | 6-place point estimate cut off, not rounded (0.762237, correct 0.762238) |
| BEG3 CMVAR 5, 8; CMPROP 6 | 4 | key rounded twice (8.316150 keyed 8.3162) |
| ESTMNSML 6, 8 | several | s rounded twice (4.4447 keyed 4.45) |
| ESTMEAN 7, 9, 10, 11, 19 | about 26 | margin one unit off in the last place |
| BEG3 CMSMALL 4; CMVAR 5, 7 | 3 | keys match no route |
| HYPVAR | 4 | statistic one unit off in the 3rd decimal |

## Decisions (author, 2026-10-25)

- **Normal approximation to the binomial:** the requirement is np ≥ 10 and n(1 − p) ≥ 10. With
  that rule every APPROX key is right (BEG3 APPROX 8, np = 9.72, is correctly "No").
- **Percentile of a data value:** all three books (BEG3 3.3, DBS2 4.3, DIS4 4.3) define it as the
  number of data values less than or equal to the value, over n, times 100 (BEG3 rounds to a
  whole number). The live keys (DBS2 MEASREL 30, BEG3 MEASREL 28) follow it.
- **Sample size for s or s² within a percent of σ or σ² (ESTVAR 9):** the key is the value in
  BEG3 Tables 8.5.1 and 8.5.2. Technology is the Hawkes Tool's Minimum Sample Size page (and
  the formula route in the other tools): the smallest n for which P(χ² > (n − 1)(1 + d)²),
  with n − 1 degrees of freedom, is at most (1 − c)/2. It gives every table value except s
  within 1% at 99%, where it gives 33,219 and the table 33,220 (P = 0.0049999 at 33,219).
