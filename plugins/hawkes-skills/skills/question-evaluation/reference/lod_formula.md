# LOD - Level of Difficulty (Base Formula Reference)

Source of truth for the **LOD (based on agent)** column = Cognitive LOD.
Scale 0-2: 0 = Easy, 1 = Medium, 2 = Hard.

> **This deployment uses the BASE FORMULA ONLY.** No p-value or time-on-question
> data is supplied, so the data-informed adjustment (Appendix B) is always 0 and
> `Final LOD = Base LOD`. **Do NOT apply any floor rule.** Score strictly from the
> components below.

## Base Score formula
```
Base Score = 0.20*C + 0.20*S* + 0.30*M* + 0.10*D + 0.10*R + 0.10*Q + K
Range: 0.00 - 2.40
(Revised after calibration: M* weight raised 0.20->0.30, D lowered 0.20->0.10; thresholds lowered.)
```
| Base Score range | Base LOD | Label |
|---|---|---|
| 0.00 - 0.55 | 0 | Easy |
| 0.56 - 1.25 | 1 | Medium |
| 1.26 - 2.40 | 2 | Hard |

`Final LOD = Base LOD` (data adjustment = 0).

## Components

### C - Objective-Aligned Cognitive Demand (weight 20%)
Score the **highest-level** cognitive action required anywhere in the item (most
demanding step, not the most common). Use approved verbs from the Objectives Framework.
| Cognitive tier | Example verbs | C |
|---|---|---|
| Understanding | Identify, Describe, Explain, Interpret, Distinguish, Classify | 0 |
| Application | Apply, Calculate, Compute, Construct, Perform, Estimate | 1 |
| Reasoning | Analyze, Compare, Determine, Evaluate, Justify, Combine, Conclude, Defend | 2 |

### S* - Scaffolding-Adjusted Steps (weight 20%)
Raw step score, then a scaffolding discount.
| Steps required | Raw S |
|---|---|
| One step | 0 |
| Two steps | 1 |
| Three or more steps | 2 |

Scaffolding discount: `S* = raw_S * 0.5` **if BOTH are true**:
1. All or nearly all steps use multiple-choice answer type (guided selection), AND
2. Fewer than 2 steps require free-response computation or written justification.

Otherwise `S* = raw_S`. (Example: 10-step HT, steps 1-9 MCQ + step 10 FR conclusion ->
raw S = 2, S* = 1.0. A 3-step item with computed FR at each step -> S* = 2.)

### M* - Unique-Term Computation Load (weight 20%)
Count the number of **distinct computation categories** required, each counted once
regardless of how many steps or instances use it (this prevents long scaffolded items
from inflating M by repeating one computation). Map the count to a score:
| Distinct categories present | M |
|---|---|
| 0-1 | 0 |
| 2-3 | 1 |
| 4+ (or an extended multi-operation calculation) | 2 |

**Computation categories** (extended to cover descriptive, frequency-table, and
inferential statistics). Each named measure is its own category:
- *Center:* mean / weighted mean; median; mode
- *Spread:* range; variance / standard deviation; coefficient of variation
- *Position:* percentile / quartile / IQR / five-number summary; z-score / standardization
- *Distribution rules:* empirical rule; Chebyshev's Theorem
- *Frequency table:* class limits/boundaries/width/midpoint (structure); relative
  frequency; cumulative frequency; frequency count or grouped-data estimate
- *Proportion:* percent-of-total / circle-graph or bar-graph computation
- *Inference:* test statistic / p-value; confidence interval; expected value /
  probability distribution; sum of squares / mean squares / F; regression coefficient /
  prediction; degrees of freedom; critical value lookup

Notes: computing the SAME measure several times (e.g., a z-score for two people, or a
percentage in every step) is ONE category. Computing several DIFFERENT measures (e.g.,
mean + median + mode, or variance + range) counts each separately. Trivial reads
(extracting a value already shown) are not computations.

### D - Conditions or Assumptions (weight 20%)
| Constraints / validity checks | D |
|---|---|
| None | 0 |
| One condition | 1 |
| Multiple checks or compound structural decisions | 2 |

### R - Representation Changes (weight 10%)
| | R |
|---|---|
| Single representation, OR reading a table as a data source | 0 |
| Genuine translation between words/symbols/tables/graphs/equations | 2 |
(Extracting counts from a table is NOT a representation change.)

### Q - Distractor Quality (weight 10%, MCQ only; FR = 0)
| | Q |
|---|---|
| Obvious/easily eliminated distractors, or free-response item | 0 |
| Plausible distractors based on misconceptions or near-correct procedures | 2 |

### K - Conclude / Interpret Bonus (+0.30, added to Base Score)
`K = 0.30` when the item's highest-level task is a genuine evidence-based conclusion or
interpretation; else `K = 0`. Qualifying language: "draw a conclusion and interpret the
decision", "is there sufficient evidence to...", "reject or fail to reject the null",
"interpret the confidence interval in context", "is the model a good fit? explain",
"evaluate the practical significance", "based on the p-value, what can we conclude?".
K is not a double-count with C: C = type of thinking, K = whether it culminates in an
interpretive judgment about evidence.

## LOD (based on tags and data) = Instructional / Topical LOD
A separate 0/1/2 judgment of how difficult students will find the item **in practice**,
driven by topic/chapter perceived difficulty (NOT the structural formula). With no
source tags or performance data available, judge from `chapter_context.md`:
- Lean **0** for foundational chapters (Ch.1-2) and single-concept recall.
- Lean **1** for standard application chapters (Ch.3-7).
- Lean **2** for inference-heavy chapters (Ch.10-12) and multi-condition workflows.
Report both LOD columns; divergence between them is instructional information, not error.
