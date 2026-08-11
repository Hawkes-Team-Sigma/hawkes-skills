# Where the 9 technologies produce DIFFERENT numbers

Most of the 55 functions agree to full float precision across all nine tools -- the
only "difference" is notation. This file lists the operations where the tools use
genuinely different **methods / definitions**, so the same inputs give different
answers. These are the ones that need a widened tolerance or a dual correct answer.
Everything not listed here can use a single technology answer with the half-ULP
tolerance (see `TOLERANCE_DECIMALS.md`).

Always confirm with `scripts/tech_answers.py` on the actual inputs -- the split can be
zero on some data and large on others.

---

## 1. Percentile / quartile -- op 12 `one-variable`, feeds op 13 box-plot. HIGH IMPACT.

Same data, three different Q1/Q3 (hence different IQR, fences, whiskers):

| Method | Tools | Definition |
|---|---|---|
| Inclusive / H&F type 7 (linear) | Excel `.INC`, R `quantile()` default, Desmos, Rguroo, NumPy `linear` | interpolate at (n-1)p |
| Exclusive / H&F type 6 (n+1) | Excel `QUARTILE.EXC`, Minitab default, SPSS HAVERAGE, JMP | interpolate at (n+1)p |

> **JMP is type 6, not type 7** (corrected 2026-08-10). JMP's *Statistical Details for
> Quantiles* defines the rank as `r = (n + 1)p / 100`, then interpolates on the
> fractional part — the (n+1) weighting, i.e. type 6. This table listed JMP under
> type 7 until 2026-08-10; any question whose accepted-answer set was built off the
> old row may carry a wrong JMP value.
> Source: https://www.jmp.com/support/help/en/19.0/jmp/statistical-details-for-quantiles.shtml
| Textbook median-of-halves (Tukey / Moore & McCabe) | TI-84 `1-Var Stats`, Hawkes by-hand | median of the lower/upper half, excluding the overall median when n is odd |

The Function Finder deliberately hands Excel users `=QUARTILE.EXC`. The TI / textbook
rule is what a student computes by hand and what TI reports. For a Q1/Q3/IQR question,
decide which the item expects; if both the technology (linear/EXC) and the by-hand
(median-of-halves) values are legitimate, that is a **dual-CA** case.

`tech_answers.py percentile --data ... --p 25` returns all three and plans the answer.

## 2. Two-sample independent t -- degrees of freedom. ops 33 & 45 (11.2). HIGH IMPACT.

Three df conventions -> different critical t -> different CI width, test statistic
region, and p-value:

| df method | Value | Tools | When |
|---|---|---|---|
| Welch-Satterthwaite | `(s1^2/n1+s2^2/n2)^2 / [ (s1^2/n1)^2/(n1-1) + (s2^2/n2)^2/(n2-1) ]` (non-integer) | R, Minitab, JMP, SPSS, Rguroo, Excel steps, Hawkes | technology default (unequal variances) |
| Conservative | `min(n1-1, n2-1)` | TI-84, textbook by-hand | the by-hand rule |
| Pooled | `n1+n2-2` | Excel/Minitab when equal variances assumed | a DIFFERENT procedure |

**This is the canonical dual-CA case Hala flagged.** For an unequal-variances item the
two accepted answers are Welch (technology) and conservative (by-hand), both credit
100. Pooled is NOT a third correct answer unless the item assumes equal variances --
then it is the only correct procedure. Everything downstream of df (critical t, margin
of error, CI endpoints, the test statistic's tail) inherits the split, so if the
question asks for the CI or p-value rather than df itself, still plan for two answers.

`tech_answers.py two-sample-t-df --n1 .. --s1 .. --n2 .. --s2 ..`

## 3. Table read-off vs full-precision technology -- ops 17-24 (binomial, Poisson, normal). COMMON.

Technology returns the full-precision probability; the printed BEG tables are rounded
to ~4 dp, so a table read-off can differ from technology by up to `0.0001`. Same tool
family agrees; the split is table-vs-technology.

- Store the **technology** value (rounded half-up).
- Set `Tolerance: "0.0001"` so the table read-off is also accepted. **Not** a dual-CA
  -- one answer, one widened tolerance.
- Classic bug: binomial `P(X>2)`, n=6, p=0.5 = `0.65625`. Table -> `0.6562`;
  technology -> `0.6563`. Store `0.6563`, Tolerance `0.0001`.

`tech_answers.py binomial-upper --n 6 --p 0.5 --x 2` (also `binomial-cdf/equal/atleast`,
`normal-cdf`).

## 4. Sample vs population standard deviation / variance -- op 12, inputs to 30/31.

Differ by a factor of sqrt(n/(n-1)). All tools DEFAULT to the sample (n-1) form
(`STDEV.S`, R `sd`, Desmos `stdev`, TI `Sx`), but every platform also exposes the
population form (`STDEV.P`, Desmos `stdevp`, TI `sigma-x`). Keep the question on one
definition and do not accept the other by accident. `tech_answers.py stdev --data ...`
returns both so you can see the gap.

## 5. r-squared route -- op 52 `coefficient-of-determination`.

Excel `=RSQ` and R `summary(lm)$r.squared` compute r^2 directly; squaring `CORREL`/`cor`
or reading TI `r^2` gives the same value **for simple linear regression only**. For
multiple regression (op 55) "square the correlation" is invalid. Minor, but note it if
an item mixes simple and multiple regression.

---

### No numeric divergence (single technology answer is safe)

Counting (14-16), hypergeometric (23), inverse-normal (25), inverse-t (26),
chi-square cdf/critical (39-41), and the normal/t/chi-square lookups all agree across
TI/Excel/Desmos/R to full precision -- notation only. Use one technology answer with
the half-ULP tolerance; the only widening needed is the table band (#3) when a table
read-off is a legitimate route.
