# Conditions & limitations by technique (Rule 11 — check BEFORE design)

Turn Rule 11 into a lookup: before designing a question, confirm the chosen
procedure's conditions are met by the thread's data. If they aren't, the section
is the wrong fit — change it at the design gate, not in review.

## Choosing the test (do this first)
- **Paired vs independent?** Are the two sets of numbers linked unit-by-unit
  (same city/person, before/after, matched)? Paired → use differences (d̄, s_d).
  Not linked → independent two-sample.
- **σ known or unknown?** Known (rare; e.g. published historical SD) → z.
  Unknown (usual) → t.
- **One- or two-tailed?** Comes from the claim, not the data.

## One mean — CI / t-test (§8.1 z, §8.2 t, §10.2/10.3)
Random sample; observations independent; population approx. normal **or** n ≥ 30
(CLT). σ known → z; σ unknown → t with df = n−1.

## Two means — independent (§9.1 z, §9.2 t, §11.1/11.2)
Two **independent** random samples; each population normal **or** each n ≥ 30;
σ's unknown → two-sample t (Welch df differs from the by-hand pooled/So df — see
`hawkes-qb-tech-answers` for the 11.2 dual-answer rule).

## Two means — paired / dependent (§9.3 CI, §11.3 test)
**Dependent** design (same or matched units); the **differences** are a random
sample and are normal **or** n ≥ 30; analyze d̄ and s_d, df = n−1. Pairing is the
whole point — do not treat as independent.

## Proportions (§8.4, §10.4, §11.4)
Random sample; independence; n ≤ 5% of population; successes and failures each
≥ 10 (np̂ ≥ 10, n(1−p̂) ≥ 10).

## Variances — χ² and F (§8.5, §9.5, §10.5, §11.5)
Population(s) **normal** — these tests are sensitive to non-normality; note it.

## Discrete models
- **Binomial (§5.2):** fixed n trials, two outcomes, constant p, independent trials.
- **Normal approx. to binomial (§6.5):** np ≥ 5 and n(1−p) ≥ 5 (or ≥ 10); apply the continuity correction.
- **CLT (§7.x):** means → n ≥ 30 (or normal population); proportions → np ≥ 10, nq ≥ 10.

## Regression / correlation (§12.x)
Linearity; independent observations; residuals normal with equal variance
(homoscedastic); no high-influence outliers driving the fit.
