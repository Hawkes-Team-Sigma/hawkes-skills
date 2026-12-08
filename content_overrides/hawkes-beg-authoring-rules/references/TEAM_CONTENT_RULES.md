# Hawkes QB House Rules and Section Requirements for Statistics Questions

Part 1 is the content house rules. Part 2 is the assumptions and requirements by section.

# Part 1. House Rules (content)


These rules cover what a question says and which answers it accepts. Platform and markup rules (Expression Builder, accessibility markup, spacing, QB settings) are not in this list.

When two rules seem to disagree, or a case is not covered, ask the Sigma team before building.

---

## A. Data and conditions

**A1. The conditions hold for every iteration.**

Before the numbers are final, check the section’s condition against every row of the iteration table, not only the first one. Use the threshold for that section:

| Question type | Condition |
|---|---|
| Normal approximation to the binomial (6.5) | np ≥ 10 and n(1 − p) ≥ 10 |
| Sample mean (7.2 and later) | the population is normal, or n ≥ 30 |
| Sample proportion (7.3) | np ≥ 10 and n(1 − p) ≥ 10 |
| CI for a proportion (8.4) | np̂ ≥ 10 and n(1 − p̂) ≥ 10, using the sample proportion p̂ |
| Test for a proportion (10.4) | np₀ ≥ 10 and n(1 − p₀) ≥ 10, using the hypothesized proportion p₀, not p̂ |
| CI for two proportions (9.4) | all four: n₁p₁, n₁(1 − p₁), n₂p₂, n₂(1 − p₂) are each ≥ 10 |
| Test for two proportions (11.4) | all four with the pooled proportion p̄: n₁p̄, n₁(1 − p̄), n₂p̄, n₂(1 − p̄) are each ≥ 10 |
| Chi-square goodness of fit (10.6) and test for association (10.7) | random sample; frequency counts, not percentages; every **expected** frequency ≥ 5 |

Every other section’s conditions, including the 5% guideline for sampling without replacement and the strict normality of the variance sections (8.5, 9.5, 10.5, 11.5), are in Part 2. For a section in neither place, ask for its condition before choosing numbers.

**A2. Chi-square uses the book’s flat rule.**

Every expected frequency is at least 5. Do not use the “no more than 20% below 5” rule from other textbooks.

**A3. A live question that fails a condition is flagged, not re-numbered.**

Report the question, the iteration and the numbers (for example “np = 6.14; np first reaches 10 at n = 121”) and wait for a decision.

**A4. Normal model of a quantity that cannot be negative.**

The standard deviation is at most one third of the mean, in every iteration.

**A5. Coefficient of variation needs ratio data.**

The data must be ratio data: every data set is a named ratio variable (prices, counts, weights, times). Never temperatures in °F or °C, years, IQ or SAT/ACT scores, ratings, pH, or data that can be negative. The mean must not be close to zero.

**A6. Empirical rule and Chebyshev’s Theorem.**

- Empirical rule: the stem says the data are bell-shaped (or approximately normal); values are exactly 1, 2 or 3 standard deviations from the mean; the Solution says “approximately”.
- Chebyshev: k > 1, and the question asks for a minimum (“at least”), never an exact or approximate percentage.

**A7. Real data is verified and cited.**

Values match the cited source exactly. The source line sits at the bottom of the stem, follows the book's citation pattern, and is not repeated in the tutor: `Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).` With no person as author, the organization takes the author's place; dates as the book writes them (`17 Sep. 2018`), the access date in brackets (`(28 Jan. 2019)`). Use random-sample data that meets the test’s conditions (for example, GSS 2024 uses the main sample only, not the oversample).

**A8. Neutral treatment of sensitive topics.**

Data about politics, drugs or health is allowed when the data are real and cited and the question takes no position on the issue. For example: a chi-square test of party affiliation (Republican, Democrat, Independent) against gender in a town; the proportion of high school students who say a peer has offered them drugs; the proportion of people who have received a vaccine or had a heart attack. These are real-life topics students see data about in the news.

Do not introduce religion as a topic.

> Only real-data (RD) questions need real, sourced data. Every other question may use invented data, on these topics too, as long as the values are realistic and the question takes no position. Invented data in a non-RD question is not a break of A7 or A8.

**A9. No invented sources.**

Never make up a viral post, tweet or quote. A claim in a scenario comes from a real, cited source; a scenario character who makes a decision is fine.

**A10. Varied names and roles.**

Use names that represent a wide range of countries of origin and ethnicities, and do not reuse the same few names across questions.

Show men and women outside traditional gender roles: for example, a woman who is the CEO, or a man making lunch for his children.

**A11. ANOVA: equal spread across groups.**

In a one-way ANOVA question (11.6), the largest sample standard deviation is at most twice the smallest, in every iteration. This is our rule; the book only assumes equal variances.

---

## B. Accepted answers, technology and the table

**B1. 99% critical z (0.005 in each tail).**

- BEG4 and every BEG3 rebuild: **2.576 only**, in every stem, answer, Solution and feedback.
- DBS and DIS books print 2.575.
- BEG3 and DIS4 test banks (until phase 2): a typed answer accepts **2.575, 2.576 and technology’s exact value (2.5758…)**. 2.57 and 2.58 stay wrong.

**B2. The stem’s rounding instruction sets the decimal places.**

It outranks everything else. Use “Round your answer to N decimal places.”; use “Round up your answer to …” when the Solution rounds up (for example, a class width or a sample size).

**B3. No rounding instruction on a multiple-choice step.**

**B4. Tolerance is 0.**

When two routes round to different answers, add the second route as a second accepted answer at 100% credit. Never widen the tolerance band: it also accepts the values next to the answer, where distractors are. The decimal accuracy matches the stem’s rounding.

**B5. The answer shown as correct is the technology value, rounded half up.**

A table or hand answer that differs is accepted at 100% credit but is not shown as correct.

**B6. Check every route in every iteration.**

Compute the table, hand and technology answers for each iteration. No distractor may round to an accepted answer in any iteration.

**B7. Choose iterations so the routes agree where possible.**

For example, pick degrees of freedom that are rows of the t table. When the numbers are fixed (real data), keep them and add the table value as a second accepted answer.

**B8. The “Therefore” line.**

With two accepted answers, it gives both and says which is more accurate (technology). With one accepted answer, it gives that one.

**B9. The note about the table and technology difference.**

Elite’s builds carry no technology instructions: there the only technology content is this note, added when the table (or hand) answer and technology can differ. Questions we build carry the nine-tool technology block wherever the student computes a value with technology (Hala, 2026-12-04). In that block each tool’s card shows the value exactly as that tool displays it, never rounded to the answer’s decimal places; the rounded answer is in the “Therefore” line (Hala, 2026-12-08, on Elite’s 7.2.RD1 note). In both, the note goes last in the Solution, after the “Therefore” line, and the note itself never names a tool or gives a tool’s value. Use the approved wording:

| Case | Note |
|---|---|
| Same answer, table | Note: Technology may show more decimal places than the table, but both give the same answer when rounded. |
| Same answer, formula | Note: Technology may show more decimal places than the formula, but both give the same answer when rounded. |
| z rounded to two places | Note: The table and technology may give slightly different answers because the table uses z-scores rounded to two decimal places. Both answers are accepted. |
| Table areas subtracted | Note: The table and technology may give slightly different answers because the areas in the table are already rounded before they are subtracted. Both answers are accepted. |
| Subtracted from 1 | Note: The table and technology may give slightly different answers because the table value is already rounded before it is subtracted from 1. Both answers are accepted. |
| Table probabilities added | Note: The table and technology may give slightly different answers because the probabilities in the table are already rounded before they are added. Both answers are accepted. |
| Degrees of freedom not in table | Note: The table and technology may give slightly different answers because the table does not list every number of degrees of freedom. Both answers are accepted. |
| Critical value shown to four places | Note: The table and technology may give slightly different answers because some technologies show the critical value with only four decimal places. Both answers are accepted. |
| Welch degrees of freedom | Note: The table and technology may give slightly different answers because technology finds the degrees of freedom with a different formula than the textbook. Both answers are accepted. |
| Welch, three answers | Note: The hand calculation and technology may give slightly different answers because technology finds the degrees of freedom with a different formula than the textbook, and some technologies drop the decimal places of the degrees of freedom. All of these answers are accepted. |
| Confidence interval by hand | Note: The hand calculation and technology may give slightly different answers because technology keeps all of its decimal places. The more decimal places you keep in the intermediate steps, the closer your hand answer will be to the technology answer. Both answers are accepted. |
| Percentiles | Note: The textbook’s method and technology may give different answers because technologies use different methods to find percentiles. All of these answers are accepted. |
| Tools round endpoints differently | Note: Answers found with different technologies may differ slightly because some technologies round the endpoints to a different number of decimal places. All of these answers are accepted. |

**B10. A step has a Hint or a Step-By-Step, never both.**

---

## C. Writing the Solution, Hint and feedback

**C1. Use the book’s wording.**

A rule, formula or definition is stated in the book’s own words and notation, never paraphrased. Write in the book’s voice: no idioms, slang or chatty phrasing. Exception: the encouraging feedback C10 allows for a correct but unfinished step (“You’re on the right track! …”).

**C2. Solution order.**

The rule or definition first, then why it applies, then the formula centred, then the given values in one sentence, then “Substituting the known values:” with one aligned calculation that ends on the value, then the “Therefore” line. Short paragraphs, one idea each.

**C3. What Solutions do not do.**

Solutions do not recompute values the stem already gives, repeat the setup, walk through every wrong option, bring in outside facts, or add a “Thus, …” sentence that repeats the “Therefore” line.

**C4. The closing line.**

- Multiple choice: `Therefore, the correct answer is: "<option text>".` (colon after *is*, the option quoted exactly).
- Free response: name the quantity, no quotes, no “correct answer”: `Therefore, the class width is 3.7.`

**C5. Earlier parts.**

A later part names the quantity it is about (never “this”), refers to “Part 1” with a capital P, and the Solution states the earlier value before using it: “From Part 1, P(E or F) = 0.45.”

**C6. Comparisons are shown as an inequality.**

For example, 0.71 > 0.50, with the symbol that matches the wording (“at least” is ≥).

**C7. The Hint teaches in general form; it never applies the idea to this question.**

The tutor header already restates what was asked, so the Hint body names the idea in a few words, gives the formula in general form (letters only) with what each letter means, and the technology link when the Solution has a technology block (existing house rule: link in the Hint, block in the Solution). It never rewrites this question's event (P(X < 4) = P(X ≤ 3)), never puts this question's numbers into a formula, never states a result ("is e raised to the negative mean"), never lists the steps in order, and never says which way a comparison comes out. A decision step's Hint names the comparison with the cutoff the question states. The Step-By-Step applies the idea to this question, with the student doing each part; the Solution gives the finished work. Test: with only the question and the Hint, a student cannot type or pick the answer without doing the step. Sources: VanLehn (2006), The Behavior of Tutoring Systems, IJAIED 16(3), ‘How to hint the next step’ (point, teach, bottom-out); Shute (2008), Focus on Formative Feedback, Review of Educational Research 78(1), Table 1 p. 160 and Table 3 p. 179. An example is in SKILL.md, under **Hint.** The Solution follows the same steps and derives the answer; it never starts from the answer and checks it.

**C8. General error explanation (free response).**

For a part that is one calculation with one formula: the definition, the formula on its own centred line, what each variable is in this question, then “You may want to check your work and try again.” Do not mix this with a “You may have made a mistake in one of the following:” list. For other free-response parts, the list names mistakes a student might make, not the correct steps.

**C9. General error explanation (multiple choice).**

A short redirect, since each wrong choice has its own explanation.

**C10. Wrong-choice explanations.**

Start with “Remember that …” (or a close form) and end with “You may want to check your work and try again.” They never point at another choice.

Exception: when the wrong answer is a correct step of the right method and the student has only not finished, the explanation says so and names the missing step. For example: “You’re on the right track! Don’t forget to write the answer as a percentage instead of a decimal.” or “You’re almost there; don’t forget to round to 2 decimal places.” Use this only when the answer is a correct step of the right method.

When possible, add this common error as its own wrong answer: the value a student gets by forgetting the last step (the decimal when a percentage is asked, the unrounded value, the value before the final subtraction), with this feedback. This applies to free-response steps as well as multiple choice.

**C11. Words to avoid.**

“rather” (say “not”); “sit”/“sits” for where something lies; all-caps or bold for emphasis; table, figure or example numbers (“Table 8.1.1”), because they change by edition. Describe the resource instead (“the table of critical z-values”).

**C12. Chapter 10.6 wording.**

Say a category “adds the most to χ²”. Do not use the word “term” (not approved by the author yet); use “contribution” only where a technology labels it that way.

---

## D. Choices, giveaways and iterations

**D1. Balanced choices.**

All choices are about the same length; the correct answer is never the longest or most detailed. Every distractor is a plausible misconception a student could hold.

**D2. Choices must be distinguishable.**

Distractor values that land too close to the correct value (for example, 0.31 against 0.33) read as duplicates; use versions where they differ by 0.04 or more.

**D3. No giveaways.**

- The stem and setup never name the answer.
- No step that only asks the student to read the largest value from a table.
- The correct answer never depends on a fact the stem does not give.
- A fact one step needs goes in that step, not the shared stem.
- A figure in the stem never shows the value the student must find; a figure labelled with a derived value goes at the step that derives it.

**D4. Conceptual (critique) items.**

One misconception per item, a realistic setup, and a stem that does not assume an error exists (“Is there an error in …? If so, which statement best explains it?”).

**D5. Discrete vs continuous.**

Discrete means a count with gaps between the possible values, not “whole numbers only”.

**D6. Tables.**

A data table that students would paste into a tool has a Copy Data button (in the stem only). A table of summary statistics or solution steps is a basic table with no Copy Data. A column computed from a formula shows the formula as its heading, for example (O − E)²/E.

**D7. Iterations.**

At least 8 to 10 iterations. The iteration table holds only what changes (a word, a phrase or a number); text that is the same in every version stays in the question.

**D8. Section fit.**

A question belongs to the lesson whose objectives and exercises it matches. In BEG4, content the learn-screen widgets teach is in scope even when BEG3 did not cover it (for example, per-category contributions in 10.6).

---

# Part 2. Assumptions and Requirements by Section

Each entry names a section, the method it teaches, and the conditions a student must check before using it. The conditions were worked out from the section titles and standard introductory-statistics practice, not copied from the book’s text, so they are not a source of book wording (see C1).

The three entries marked **Verify** (4.4, 12.1, 12.4) are not approved yet; check them against the book before relying on them. Chapter review rows with nothing new are left out.

## Chapter 1: Introduction to Statistics

Chapter 1 sets the design conditions that every later inference depends on: a result generalizes only as far as the sampling method allows, and supports cause only if treatments were randomly assigned.

### 1.1 Getting Started

*Population, sample, parameter, statistic*

- The sample must come from the population it is meant to describe
- a statistic estimates a parameter only for that population
- results do not extend to groups that were not sampled

### 1.2 Data Classification

*Qualitative vs quantitative, discrete vs continuous, nominal, ordinal, interval, ratio*

- Classify by what the variable means, not how it is coded (ZIP codes and jersey numbers are labels)
- discrete data are a count with gaps between the possible values, not “whole numbers only”; continuous data are a measurement that can fall anywhere in a range (D5)
- ordinal data order but do not give meaningful differences
- interval data have differences but no true zero
- ratio data need a true zero for ratios to make sense
- the level decides which summaries and graphs are valid

### 1.3 The Process of a Statistical Study

*Simple random, stratified, cluster, systematic and convenience sampling; observational studies vs experiments*

- Random selection is required to generalize to a population
- random assignment is required to claim cause
- stratified sampling needs non-overlapping strata that cover the population, with a random sample from each
- cluster sampling uses randomly chosen clusters and includes every member of each
- systematic sampling needs a random starting point and a list with no periodic pattern
- convenience and voluntary-response samples cannot support generalizing
- an experiment needs a control or comparison group, randomization, replication, and blinding where bias is possible
- confounding variables must be controlled or acknowledged

### 1.4 How to Critique a Published Study

*Checklist for judging a study*

- Who sponsored and conducted it
- how the sample was chosen and how large it is
- response rate and nonresponse
- question wording and order
- whether association is being read as causation
- whether confounding variables are possible
- whether graphs and summaries are misleading
- whether the conclusion goes beyond the population sampled

## Chapter 2: Graphical Descriptions of Data

Chapter 2 has no hypothesis tests, but each display has conditions on the type of data and on how it is built.

### 2.1 Frequency Distributions

*Classes, frequencies, relative and cumulative frequencies*

- Data must be quantitative (or categorical, for a category table)
- classes must not overlap and must cover every value
- classes should have equal width
- the number of classes is a judgment, generally between 5 and 20
- relative frequencies sum to 1 (or 100%)
- cumulative frequency ends at n

### 2.2 Graphical Displays of Data

*Histogram, frequency polygon, ogive, stem-and-leaf plot, dotplot, bar graph, pie chart, time series graph, scatter plot*

- Pick the display by data type: histograms and stem-and-leaf plots for quantitative data, bar and pie graphs for categorical data, time series graphs for data in time order, scatter plots for two quantitative variables
- histogram bars touch and use equal class widths
- pie charts need parts that sum to a whole
- axes must start at a sensible value and use consistent scales
- labels and titles must say what is shown

### 2.3 Analyzing Graphs

*Shape, center and spread; misleading graphs*

- Read shape (symmetric, skewed, uniform, bimodal) only from a graph that suits the data
- check for truncated axes, uneven scales, and area or 3-D effects that distort
- compare graphs on the same scale
- outliers must be noticed and reported, not hidden

## Chapter 3: Numerical Descriptions of Data

Chapter 3 conditions are about data type, shape, outliers, and whether the data are a sample or a whole population.

### 3.1 Measures of Center

*Mean, median, mode, weighted mean, midrange*

- Mean needs quantitative data and is pulled by skew and outliers
- median needs data that can be ordered and resists outliers
- mode is the only center for nominal data
- weighted mean needs weights that are known and non-negative
- use the median when data are skewed or have outliers
- use sample notation (x̄) for samples and population notation (μ) for populations

### 3.2 Measures of Dispersion

*Range, variance, standard deviation, coefficient of variation, Empirical Rule, Chebyshev’s Theorem*

- Quantitative data only
- sample formulas divide by n − 1 and population formulas by N
- standard deviation is not resistant to outliers
- the Empirical Rule (68-95-99.7) requires a roughly bell-shaped, symmetric distribution, and the values asked about are exactly 1, 2 or 3 standard deviations from the mean
- Chebyshev’s Theorem works for any shape but needs k > 1, and it gives a minimum, so the question asks for “at least”
- the coefficient of variation compares spread across data with different units or means; the data must be ratio data and the mean must not be close to zero

### 3.3 Measures of Relative Position

*z-scores, percentiles, quartiles, five-number summary, boxplots, outlier fences*

- z-scores need a known mean and standard deviation and are most interpretable for roughly normal data
- percentiles and quartiles need data sorted in order
- values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR are flagged as potential outliers
- a boxplot needs quantitative data
- comparing z-scores across groups needs each group’s own mean and standard deviation

## Chapter 4: Probability, Randomness, and Uncertainty

Chapter 4 requirements are the conditions that make each rule valid: whether events overlap, whether one outcome changes another, and whether order or replacement matters.

### 4.1 Introduction to Probability

*Classical, empirical and subjective probability; complement rule*

- Classical probability needs equally likely outcomes and a complete sample space
- empirical probability needs many repeated trials under the same conditions
- every probability is between 0 and 1
- probabilities of all outcomes in the sample space sum to 1
- P(not A) = 1 − P(A)

### 4.2 Addition Rules for Probability

*P(A or B)*

- The simple rule P(A) + P(B) needs mutually exclusive events
- otherwise subtract P(A and B)
- decide whether “or” is inclusive
- events with no overlap in the sample space are mutually exclusive, which is different from independent

### 4.3 Multiplication Rules for Probability

*P(A and B), conditional probability*

- The simple rule P(A) × P(B) needs independent events
- for dependent events use P(A) × P(B given A)
- drawing without replacement makes draws dependent
- drawing with replacement keeps them independent
- P(B given A) needs P(A) > 0
- independence must be checked or stated, not assumed

### 4.4 Combinations and Permutations (Verify, not yet approved)

*Counting arrangements and selections*

- Permutations are used when order matters and combinations when it does not
- both need distinct items chosen without repetition (verify whether the book treats repeats)
- r must satisfy 0 ≤ r ≤ n
- factorials need whole numbers

### 4.5 Combining Probability and Counting Techniques

*Probability as favorable outcomes over total outcomes using counting*

- Outcomes in the numerator and denominator must be counted the same way (both ordered or both unordered)
- all outcomes must be equally likely
- selection must be random
- with or without replacement must be stated and matched by the counting method

## Chapter 5: Discrete Probability Distributions

Each named distribution has a short checklist of conditions. Students should confirm every item before choosing the distribution.

### 5.1 Discrete Random Variables

*Probability distribution, mean (expected value), variance, standard deviation*

- The variable takes countable values
- every P(x) is between 0 and 1
- the P(x) values sum to 1
- the listed outcomes are mutually exclusive and cover all possibilities

### 5.2 Binomial Distribution

*P(X = x), mean np, standard deviation √np(1 − p)*

- A fixed number of trials n
- each trial has exactly two outcomes (success or failure)
- trials are independent
- the probability of success p is the same on every trial
- X counts the successes
- when sampling without replacement, the independence condition is met approximately only if the sample is small relative to the population (the 5% guideline: the sample is at most 5% of the population)

### 5.3 Poisson Distribution

*P(X = x) for counts in an interval*

- X counts occurrences in a fixed interval of time, area or space
- occurrences are independent
- the average rate λ is constant for intervals of the same size
- two events cannot occur at exactly the same instant
- the interval in the question must match the interval for λ (rescale λ if not)

### 5.4 Hypergeometric Distribution

*P(X = x) for samples drawn without replacement*

- A finite population of size N with exactly two types of items
- a fixed sample size n drawn without replacement
- the probability of success changes with each draw, so draws are dependent
- X counts the successes in the sample

### Ch. 5 Review

*Choosing between the three distributions*

- Binomial for independent trials with constant p
- hypergeometric for sampling without replacement from a small population
- Poisson for counts over an interval with no fixed number of trials

## Chapter 6: Normal Probability Distributions

The normal model is only as good as the data’s shape. Section 6.5 carries the chapter’s size thresholds.

### 6.1 Introduction to the Normal Distribution

*Properties of the normal curve*

- The variable is continuous
- the distribution is symmetric and bell-shaped with mean = median = mode
- total area under the curve is 1
- the curve is described by μ and σ (σ > 0)
- the Empirical Rule applies only to normal or near-normal data

### 6.2 The Standard Normal Distribution

*z-scores, areas from the standard normal table*

- The variable must be normally distributed (or the z-score reading is not an area)
- μ and σ must be known
- the table gives cumulative area to the left of z
- area at a single point is 0

### 6.3 Finding Probability Using a Normal Distribution

*P(X < a), P(X > a), P(a < X < b)*

- The variable is approximately normal with known μ and σ
- convert to z first or use technology
- P(X ≤ a) = P(X < a) because the variable is continuous
- the answer is an area, so it lies between 0 and 1
- for a quantity that cannot be negative, the standard deviation is at most one third of the mean (A4)

### 6.4 Finding Values of a Normally Distributed Random Variable

*Inverse normal: x from a given area or percentile*

- The variable is approximately normal with known μ and σ
- the given area must be a cumulative area to the left (convert right-tail areas first)
- x = μ + zσ
- for a quantity that cannot be negative, the standard deviation is at most one third of the mean (A4)

### 6.5 Approximating a Binomial Distribution Using a Normal Distribution

*Normal approximation with continuity correction*

- The original setting must satisfy the binomial conditions (fixed n, two outcomes, independent trials, constant p)
- np ≥ 10 and n(1 − p) ≥ 10
- use μ = np and σ = √np(1 − p)
- apply the continuity correction of 0.5 when moving from a discrete to a continuous variable
- use the correct adjustment direction for ≤, <, ≥, > and =

## Chapter 7: The Central Limit Theorem

The Central Limit Theorem conditions in this chapter are the ones every later interval and test borrows.

### 7.1 Sampling Distributions and the Central Limit Theorem

*Sampling distribution of a statistic; CLT statement*

- Samples are simple random samples
- samples are independent of one another and of the same size n
- the sampling distribution describes all possible samples of that size, not a single sample
- the CLT needs a large enough n or a normal population

### 7.2 Central Limit Theorem with Means

*Sampling distribution of x̄: mean μ, standard error σ/√n*

- Random sample with independent observations
- if the population is normal, the sampling distribution of x̄ is normal for any n
- if the population is not normal, n ≥ 30 is the large-sample guideline and heavily skewed populations may need more
- σ must be known for this z-based form
- when sampling without replacement from a finite population, n should be at most 5% of N

### 7.3 Central Limit Theorem with Proportions

*Sampling distribution of p̂: mean p, standard error √(p(1 − p)/n)*

- Random sample with independent observations
- np ≥ 10 and n(1 − p) ≥ 10
- n at most 5% of N when sampling without replacement
- the individual trials are two-outcome (success or failure)

## Chapter 8: Confidence Intervals

Every one-sample interval needs a random sample and independent observations. The rows add the distribution and size conditions that differ by parameter.

### 8.1 Estimating Population Means (σ Known)

*z interval for μ; margin of error; sample size for a given margin of error*

- Simple random sample
- independent observations
- σ known
- population normal or n ≥ 30
- the sample size formula needs a value for σ and a rounded-up whole number
- the confidence level is the long-run share of intervals that capture μ, not the probability for one interval

### 8.2 Student’s t-Distribution

*Properties of t; degrees of freedom; reading the t table*

- Used when σ is unknown
- df = n − 1
- the t curve is symmetric and bell-shaped with mean 0 and heavier tails than z
- it approaches the standard normal curve as df grows
- it assumes the population is approximately normal (or n is large)

### 8.3 Estimating Population Means (σ Unknown)

*t interval for μ*

- Simple random sample
- independent observations
- σ unknown, so use s
- population approximately normal or n ≥ 30
- for small n, check the data for strong skew and outliers (graph first)
- do not use the t interval for a small sample with outliers

### 8.4 Estimating Population Proportions

*z interval for p*

- Simple random sample
- independent observations
- the sample must contain at least 10 successes and 10 failures, that is n·p̂ ≥ 10 and n(1 − p̂) ≥ 10 (computed with p̂, since p is unknown)
- n at most 5% of N when sampling without replacement
- the sample size formula uses p̂ from a prior study or 0.5 when none exists
- round the sample size up

### 8.5 Estimating Population Variances

*Chi-square interval for σ² and σ*

- Simple random sample
- the population must be normally distributed, and this condition is strict: the interval is not rescued by a large n
- df = n − 1
- the chi-square curve is right-skewed and non-negative, so the two critical values are not symmetric
- take the square root of both ends for an interval for σ

### Ch. 8 Review

*Choosing among z, t, proportion and variance intervals*

- Decide by the parameter and whether σ is known
- confirm the matching condition before computing

## Chapter 9: Confidence Intervals for Two Samples

The first decision is design: independent samples or dependent (paired) samples. Every row also keeps the Chapter 8 conditions, applied to each sample.

### 9.1 Comparing Two Population Means (σ Known, Independent Samples)

*z interval for μ₁ − μ₂*

- Two simple random samples
- the samples are independent of each other, with no matching or pairing
- σ₁ and σ₂ both known
- each population normal, or both n₁ and n₂ ≥ 30

### 9.2 Comparing Two Population Means (σ Unknown, Independent Samples)

*t interval for μ₁ − μ₂*

- Two simple random samples
- the samples are independent
- σ₁ and σ₂ unknown
- each population approximately normal, or both n ≥ 30
- for small samples, graph each sample for skew and outliers
- use the pooled method (which needs σ₁ = σ₂) when the variances are known to be equal, and the unpooled method when they are unknown or cannot be called equal
- for the unpooled degrees of freedom, accept both the rule of thumb (the smaller of n₁ − 1 and n₂ − 1) and Satterthwaite’s approximation

### 9.3 Comparing Two Population Means (σ Unknown, Dependent Samples)

*t interval for the mean difference μ_d (paired data)*

- Each observation in one sample is naturally matched to one in the other (same subject twice, or matched pairs)
- the sample of pairs is a simple random sample
- the differences d are approximately normal, or the number of pairs is at least 30
- analysis is done on the differences, with df = n − 1 and n the number of pairs
- the two samples must have the same size
- pairing is a design fact, not a choice made after seeing the data

### 9.4 Comparing Two Population Proportions

*z interval for p₁ − p₂*

- Two simple random samples
- independent samples
- each sample has at least 10 successes and 10 failures
- each sample is at most 5% of its population
- outcomes are two-category

### 9.5 Comparing Two Population Variances

*F interval for σ₁²/σ₂²*

- Two simple random samples
- independent samples
- both populations normally distributed, and this condition is strict because F procedures are sensitive to non-normality
- F is right-skewed and non-negative, with df₁ = n₁ − 1 and df₂ = n₂ − 1
- put the larger sample variance in the numerator (s₁² ≥ s₂²), a convention that simplifies the interval endpoints
- df₁ belongs to the numerator sample

### Ch. 9 Review

*Choosing the correct two-sample interval*

- Decide independent vs dependent first, then the parameter (mean, proportion, variance) and whether σ is known

## Chapter 10: Hypothesis Testing

One-sample tests mirror the Chapter 8 interval conditions, with one difference students often miss: a test of a proportion checks the size threshold with the hypothesized value p₀, not the sample proportion.

### 10.1 Fundamentals of Hypothesis Testing

*Null and alternative hypotheses, significance level, p-value, Type I and II errors*

- The hypotheses are about population parameters, never statistics
- the null contains the equal sign and the alternative is <, > or ≠ according to the research question
- α is chosen before looking at the data
- the tail direction comes from the question, not from the data
- the sample must be random or the test result does not generalize
- the conclusion is to reject or fail to reject H₀, never to accept it
- statistical significance is not practical importance

### 10.2 Hypothesis Testing for Population Means (σ Known)

*z test for μ*

- Simple random sample
- independent observations
- σ known
- population normal or n ≥ 30

### 10.3 Hypothesis Testing for Population Means (σ Unknown)

*t test for μ*

- Simple random sample
- independent observations
- σ unknown, so use s with df = n − 1
- population approximately normal or n ≥ 30
- for small n, graph the data first and check for strong skew and outliers

### 10.4 Hypothesis Testing for Population Proportions

*z test for p*

- Simple random sample
- independent observations
- np₀ ≥ 10 and n(1 − p₀) ≥ 10, computed with the hypothesized proportion p₀ and not p̂
- n at most 5% of N when sampling without replacement
- each outcome is one of two categories

### 10.5 Hypothesis Testing for Population Variances

*Chi-square test for σ²*

- Simple random sample
- the population must be normally distributed, and a large n does not fix a non-normal population
- df = n − 1
- the chi-square curve is right-skewed, so two-tailed tests use two different critical values

### 10.6 Chi-Square Test for Goodness of Fit

*Does one categorical variable follow a stated distribution?*

- One categorical variable
- random sample
- observations independent
- categories are mutually exclusive and cover all outcomes
- data are counts, not percentages
- the hypothesized proportions sum to 1
- every expected frequency is at least 5
- df = k − 1, where k is the number of categories
- the test is right-tailed

### 10.7 Chi-Square Test for Association

*Are two categorical variables related?*

- Two categorical variables from one random sample
- each observation falls in exactly one cell
- observations independent
- data are counts, not percentages
- every expected frequency is at least 5
- df = (rows − 1)(columns − 1)
- the test is right-tailed
- a significant result shows association, not cause
- the null states the variables are independent

### Ch. 10 Review

*Choosing the correct one-sample test*

- Decide by the parameter, then by whether σ is known, then check the matching condition

## Chapter 11: Hypothesis Testing (Two or More Populations)

The design question (independent or dependent samples) comes first again. A two-proportion test checks its size threshold with the pooled proportion, which is a different check from the Chapter 9 interval.

### 11.1 Two Population Means (σ Known)

*z test for μ₁ − μ₂*

- Two simple random samples
- independent samples with no pairing
- σ₁ and σ₂ known
- each population normal, or both n ≥ 30

### 11.2 Two Population Means (σ Unknown)

*Two-sample t test*

- Two simple random samples
- independent samples
- σ₁ and σ₂ unknown
- each population approximately normal, or both n ≥ 30
- for small samples, graph each for skew and outliers
- use the pooled method (which needs equal variances) when the variances are known to be equal, and the unpooled method when they are unknown or cannot be called equal
- for the unpooled degrees of freedom, accept both the rule of thumb (the smaller of n₁ − 1 and n₂ − 1) and Satterthwaite’s approximation

### 11.3 Two Population Means (σ Unknown, Dependent Samples)

*Paired t test on the differences*

- Observations are naturally paired (same subject measured twice, or matched pairs)
- the sample of pairs is random
- differences are approximately normal, or the number of pairs is at least 30
- df = n − 1 with n the number of pairs
- both samples have the same size
- the null is a statement about the mean difference μ_d

### 11.4 Two Population Proportions

*z test for p₁ − p₂*

- Two simple random samples
- independent samples
- under H₀ the proportions are equal, so use the pooled proportion p̄ to check n₁p̄, n₁(1 − p̄), n₂p̄ and n₂(1 − p̄), each at least 10
- each sample at most 5% of its population
- two-category outcomes

### 11.5 Two Population Variances

*F test for σ₁² vs σ₂²*

- Two simple random samples
- independent samples
- both populations normally distributed, a strict condition because the F test is sensitive to non-normality
- F is right-skewed and non-negative
- df₁ = n₁ − 1 and df₂ = n₂ − 1
- for a two-tailed test, the larger variance is not required to go in the numerator (unlike 9.5), so follow the order in the hypotheses and use the reciprocal rule for any lower critical value

### 11.6 ANOVA (Analysis of Variance)

*One-way ANOVA, F test for three or more means*

- Three or more independent groups
- a quantitative response and one categorical factor
- random samples or random assignment
- independent observations within and between groups
- each population approximately normal (the test tolerates mild departures, especially with equal group sizes)
- equal population variances (the book assumes this, especially with equal group sizes; House rule A11: in our questions the largest sample standard deviation is no more than twice the smallest)
- H₀ says all means are equal and Hₐ says at least one differs
- the test is right-tailed with df = k − 1 and N − k
- a significant result does not say which means differ
- ANOVA is not repeated pairwise t tests

### Ch. 11 Review

*Choosing the correct multi-sample test*

- Decide independent vs dependent, then the parameter, then whether σ is known
- use ANOVA only for three or more means

## Chapter 12: Regression, Inference, and Model Building

Regression inference rests on four conditions about the residuals: linearity, independence, normality and equal variance. Students check them with a scatter plot and a residual plot before trusting any p-value.

### 12.1 Scatter Plots and Correlation (Verify, not yet approved)

*Scatter plot, correlation coefficient r*

- Two quantitative variables measured on the same individuals
- the scatter plot must show a roughly straight-line pattern, because r measures only linear association
- r is strongly affected by outliers, so look at the plot first
- r lies between −1 and 1 and does not depend on which variable is x
- correlation does not show cause, and lurking variables may explain it
- testing whether r is significant needs a random sample and, in many books, a roughly bivariate normal population (verify)

### 12.2 Linear Regression

*Least-squares line, slope, intercept, r², prediction*

- A linear pattern in the scatter plot
- identify the explanatory variable (x) and the response variable (y) before computing
- predict only within the range of the observed x values, never beyond it
- outliers and influential points can change the line substantially
- interpret the slope and intercept in context, noting that the intercept may have no meaning when x = 0 is outside the data
- r² is the share of variation in y explained by the line
- predict only when the correlation is significant, as the book requires

### 12.3 Regression Analysis

*Inference on the slope, confidence and prediction intervals, residual analysis*

- Random sample
- the relationship between x and y is linear (check the scatter plot and a residual plot with no curve)
- the residuals are independent (no pattern over time or order)
- the residuals are approximately normal (check a histogram or normal plot)
- the residuals have constant spread across all x (no funnel shape)
- the slope test uses a t distribution with df = n − 2
- a confidence interval estimates the mean response, a prediction interval estimates one new value and is wider

### 12.4 Multiple Regression (Verify, not yet approved)

*Model with two or more explanatory variables, adjusted R², F test, t tests on coefficients*

- All the simple-regression conditions, checked with residual plots against the fitted values and each predictor
- the response is quantitative and the predictors are quantitative or properly coded indicator variables
- no severe multicollinearity, meaning the predictors are not strongly correlated with each other (the book does not mention this; we impose it as an assumption in our questions)
- the sample is large enough compared with the number of predictors (verify any rule of thumb)
- the overall F test has H₀ that all slopes are zero, and the t tests assess each slope with the others held constant
- df = n − k − 1 for k predictors
- use adjusted R² to compare models with different numbers of predictors
- predict only inside the combined range of the predictors

### Ch. 12 Review

*Choosing and checking a model*

- Check the plots and the conditions first
- then interpret the coefficients, the p-values and the fit

## Cross-cutting conditions

### Recurring conditions

*Eight conditions that account for most of the rows*

- Random sample or random assignment: 1.3, 4.5, and every inference section in Chapters 7 to 12
- independent observations (and n small relative to N without replacement): 5.2, 7.2, 7.3, 8.1 to 8.4, 9.1 to 9.4, 10.2 to 10.7, 11.1 to 11.4
- normal population, or a large enough sample: 6.2 to 6.4, 7.2, 8.1, 8.3, 9.1 to 9.3, 10.2, 10.3, 11.1 to 11.3, 11.6
- strict normality that a large sample does not fix: 8.5, 9.5, 10.5, 11.5
- success and failure counts of at least 10: 6.5, 7.3, 8.4, 9.4, 10.4 (with p₀), 11.4 (with pooled p̄)
- expected counts of at least 5: 10.6, 10.7
- independent vs dependent samples decided by design: 9.1 to 9.3, 11.1 to 11.3
- residual conditions (linear, independent, normal, equal spread): 12.3, 12.4

---

# Part 3. Difficulty (LOD) by objective

A new question takes the level of its objective: Low under 17.2% of answers missed, Medium 17.2% to under 31.7%, High 31.7% or more. A new objective with no code takes the level of its subtopic (the first part of the code of the closest objective). Set `"difficulty"` to the level.

## Objectives

| ObjectiveID | Level | % missed |
|---|---|---|
| CM-10-A-01 | Low | 4.9 |
| CM-10-A-02 | High | 48.4 |
| CM-10-A-03 | Low | 15.3 |
| CM-10-A-04 | Medium | 25.2 |
| CM-10-A-05 | High | 54.4 |
| CM-10-U-01 | Medium | 19.2 |
| CM-20-A-01 | Medium | 18.7 |
| CM-20-A-02 | Medium | 24.6 |
| CM-20-A-03 | Medium | 23.7 |
| CM-20-A-04 | High | 39 |
| CM-20-A-05 | Medium | 29.8 |
| CM-20-A-06 | Medium | 26.6 |
| CM-20-A-09 | Medium | 29.6 |
| CM-20-A-10 | Medium | 26.8 |
| CM-20-A-11 | High | 33.3 |
| CM-20-A-12 | Medium | 29.3 |
| CM-20-A-13 | High | 33.9 |
| CM-20-A-14 | Medium | 23.2 |
| CM-20-U-01 | High | 32.9 |
| CM-20-U-02 | High | 33.9 |
| CM-20-U-03 | Medium | 29.2 |
| CM-20-U-04 | Medium | 18.9 |
| CM-20-U-06 | Medium | 23.4 |
| CM-20-U-07 | Medium | 25.6 |
| CM-20-U-08 | Low | 16.1 |
| CM-20-U-09 | Medium | 24.5 |
| CM-30-A-01 | Medium | 24.9 |
| CM-30-A-02 | Medium | 31.5 |
| CM-30-A-03 | Medium | 29.4 |
| CM-30-A-04 | High | 42.8 |
| CM-30-A-06 | Medium | 28.8 |
| CM-30-U-01 | High | 42.1 |
| CM-30-U-02 | Medium | 30.1 |
| CM-30-U-03 | High | 37.3 |
| CM-40-A-01 | Low | 10.2 |
| CM-40-A-02 | Low | 15.2 |
| CM-40-A-03 | Low | 13.4 |
| CM-40-A-05 | Medium | 21.2 |
| CM-40-A-06 | Medium | 26.4 |
| CM-40-U-01 | Medium | 22.7 |
| CM-40-U-02 | Medium | 29.8 |
| CM-40-U-05 | Medium | 24.1 |
| CM-40-U-06 | High | 43.3 |
| CM-50-A-01 | High | 48 |
| CM-50-A-03 | High | 37 |
| CM-50-U-01 | High | 55.9 |
| CM-50-U-04 | Low | 6.3 |
| CM-50-U-05 | High | 35.8 |
| CM-50-U-06 | Medium | 26.8 |
| CM-60-A-01 | Medium | 27.2 |
| CM-60-A-02 | Medium | 28.1 |
| CM-60-A-03 | Low | 15.7 |
| CM-60-R-01 | Medium | 19.3 |
| CM-60-R-02 | Medium | 25.7 |
| CM-60-U-02 | High | 37.4 |
| CM-60-U-03 | High | 36 |
| CM-60-U-07 | Medium | 26.9 |
| CM-70-A-01 | High | 62.5 |
| CM-70-R-01 | High | 33.1 |
| CM-70-R-02 | Medium | 24.2 |
| CM-70-R-04 | Medium | 26.6 |
| CM-70-R-05 | High | 32.7 |
| CM-70-U-01 | Medium | 31.4 |
| CM-80-A-01 | High | 37.8 |
| CM-80-A-02 | High | 61.8 |
| CM-80-A-03 | High | 40.6 |
| CM-80-A-04 | High | 46.7 |
| CM-80-R-01 | High | 38.8 |
| CM-90-A-01 | High | 37.2 |
| CM-95-A-01 | High | 35.7 |
| CP-10-R-01 | Medium | 25.2 |
| CP-10-R-02 | Medium | 18.8 |
| CP-10-R-03 | Low | 11.2 |
| CP-10-U-01 | Medium | 23.5 |
| CP-10-U-03 | High | 37.6 |
| CP-10-U-04 | Medium | 21.1 |
| CP-10-U-05 | Medium | 22.4 |
| CP-10-U-06 | Medium | 19.2 |
| CP-10-U-07 | High | 53.6 |
| CP-20-A-01 | Low | 8.3 |
| CP-20-A-02 | Low | 13.9 |
| CP-20-A-03 | Medium | 21.2 |
| CP-20-U-01 | Low | 13.8 |
| CP-20-U-02 | High | 32.8 |
| CP-20-U-03 | Low | 5.3 |
| CP-20-U-04 | Low | 13.4 |
| CP-30-A-01 | Medium | 21.7 |
| CP-30-A-02 | Low | 16.1 |
| CP-30-A-03 | Low | 16.3 |
| CP-30-A-04 | Medium | 20.4 |
| CP-30-A-05 | Medium | 20.4 |
| CP-30-A-06 | Medium | 19.3 |
| CP-30-R-01 | Medium | 22.6 |
| CP-30-U-01 | High | 36 |
| CP-40-R-01 | Medium | 23.9 |
| CP-40-R-02 | Medium | 25.4 |
| CP-40-U-01 | Low | 8.8 |
| CP-40-U-02 | High | 41.3 |
| CP-50-A-01 | High | 36.6 |
| CP-50-R-01 | Medium | 19.7 |
| CP-50-R-02 | High | 31.9 |
| CP-50-U-01 | Medium | 22.6 |
| CP-50-U-02 | High | 31.9 |
| CP-60-A-01 | Low | 9.5 |
| CP-60-A-02 | Low | 11.7 |
| CP-60-A-03 | Low | 6.5 |
| CR-10-A-01 | Low | 9.3 |
| CR-10-R-01 | Medium | 17.3 |
| CR-10-U-01 | High | 34.9 |
| CR-20-A-01 | Medium | 22.9 |
| CR-20-A-02 | Medium | 26.6 |
| CR-20-R-01 | Medium | 24.3 |
| CR-20-R-02 | Low | 17 |
| CR-20-U-01 | High | 40 |
| CR-20-U-02 | Low | 14.3 |
| CR-20-U-05 | Medium | 17.7 |
| CR-30-A-01 | Medium | 24.4 |
| CR-30-A-02 | High | 35.5 |
| CR-30-A-03 | Medium | 29.3 |
| CR-30-A-04 | High | 35 |
| CR-30-R-09 | High | 37.4 |
| CR-30-U-01 | Medium | 23.4 |
| CR-30-U-02 | Medium | 24.4 |
| CR-30-U-08 | High | 32.3 |
| CR-40-A-01 | High | 45.2 |
| CR-40-A-02 | High | 39.7 |
| CR-40-A-03 | Medium | 22.6 |
| CR-40-A-04 | High | 55.2 |
| CR-40-A-05 | High | 47.1 |
| CR-40-R-01 | High | 32.4 |
| CR-40-R-04 | Medium | 26.6 |
| CR-40-U-01 | High | 53 |
| CR-50-A-01 | Low | 12.7 |
| CR-50-A-04 | Medium | 26.8 |
| CR-50-A-05 | Medium | 21.8 |
| CR-50-A-07 | High | 38.2 |
| CR-50-A-08 | High | 60.1 |
| CR-50-R-01 | High | 36.3 |
| CR-50-R-02 | Low | 13.1 |
| CR-50-R-04 | Medium | 21.2 |
| CR-50-R-05 | High | 32.1 |
| CR-50-R-06 | High | 43 |
| CR-50-R-07 | High | 51.3 |
| CR-50-R-08 | Medium | 23.7 |
| CR-50-R-09 | High | 35 |
| CR-50-U-01 | Low | 10.4 |
| CR-50-U-06 | High | 33.9 |
| CR-60-R-01 | High | 32.4 |
| CR-60-R-02 | High | 40.2 |
| CR-60-U-03 | Medium | 29.1 |
| CR-70-R-02 | High | 38.1 |
| CR-70-U-01 | High | 36.2 |
| CR-70-U-02 | Medium | 23.2 |
| CR-80-A-01 | Medium | 29.3 |
| DP-10-U-01 | Medium | 22.4 |
| DP-10-U-02 | Low | 11.5 |
| DP-10-U-03 | High | 36.8 |
| DP-20-R-01 | High | 39 |
| DP-20-R-02 | High | 56.4 |
| DP-20-U-01 | Medium | 24.6 |
| DP-30-A-01 | Medium | 22.5 |
| DP-30-A-02 | Medium | 25.4 |
| DP-30-A-03 | Medium | 31.2 |
| DP-30-A-04 | Medium | 29.1 |
| DP-30-R-01 | Medium | 30.4 |
| DP-30-R-02 | High | 45.3 |
| DP-30-U-01 | Medium | 21.4 |
| DP-30-U-02 | High | 36.9 |
| DP-30-U-03 | Low | 15.2 |
| DP-40-A-01 | Medium | 27 |
| DP-40-A-02 | Low | 8.1 |
| DP-40-A-03 | Medium | 18.7 |
| DP-40-A-04 | Low | 7.8 |
| DP-40-A-05 | High | 36.7 |
| DP-40-R-01 | High | 32.7 |
| DP-40-R-02 | Low | 9.8 |
| DP-40-U-01 | High | 35.2 |
| DP-40-U-02 | Low | 12 |
| DP-40-U-03 | Low | 16 |
| DP-40-U-04 | Medium | 19.3 |
| DP-40-U-05 | Medium | 25.7 |
| DP-50-R-01 | Low | 8 |
| DP-50-R-02 | Low | 14.5 |
| DP-50-R-03 | Medium | 25.4 |
| DP-50-U-01 | Medium | 24.4 |
| DP-60-A-01 | Medium | 27.2 |
| DP-60-A-02 | High | 33.8 |
| DP-60-A-03 | High | 44.1 |
| DP-60-U-01 | Medium | 25.2 |
| DP-70-A-01 | Low | 12 |
| DP-70-A-02 | Medium | 17.7 |
| DS-10-U-01 | Low | 16.4 |
| DS-10-U-02 | Medium | 21.3 |
| DS-10-U-03 | Medium | 20.1 |
| DS-10-U-04 | Low | 11.1 |
| DS-10-U-05 | High | 31.9 |
| DS-10-U-16 | Low | 15.8 |
| DS-10-U-18 | Low | 10.2 |
| DS-10-U-19 | Low | 11.6 |
| DS-20-R-01 | Low | 10.8 |
| DS-20-U-01 | Low | 5.7 |
| DS-20-U-03 | Medium | 23.3 |
| DS-20-U-06 | Low | 16.9 |
| DS-20-U-07 | Low | 14.6 |
| DS-30-R-02 | Medium | 18.9 |
| DS-30-R-13 | High | 33 |
| DS-30-U-01 | Medium | 20.3 |
| DS-30-U-02 | Low | 15.2 |
| DS-30-U-03 | High | 32.9 |
| DS-30-U-04 | Medium | 18.6 |
| DS-30-U-05 | Medium | 18.6 |
| DS-30-U-06 | Medium | 24 |
| DS-30-U-14 | Medium | 18.1 |
| DS-40-A-01 | Low | 14.7 |
| DS-40-U-09 | Medium | 28.3 |
| DS-40-U-10 | Medium | 20.1 |
| DS-40-U-11 | Medium | 20.9 |
| DS-40-U-12 | Low | 11.8 |
| DS-50-U-01 | High | 33.6 |
| DS-50-U-02 | Medium | 21.6 |
| DS-50-U-03 | Medium | 28.8 |
| DS-50-U-09 | Medium | 25.4 |
| DS-50-U-10 | Low | 15.8 |
| DS-60-U-01 | Medium | 26.5 |
| EP-10-U-01 | Low | 14 |
| EP-10-U-02 | Low | 10.7 |
| EP-10-U-03 | Medium | 24.9 |
| EP-10-U-10 | Low | 9.5 |
| EP-10-U-11 | Low | 3.9 |
| EP-20-A-01 | High | 36.8 |
| EP-20-A-02 | High | 33.7 |
| EP-20-A-03 | High | 40.8 |
| EP-20-A-04 | High | 50.7 |
| EP-20-A-05 | High | 78.5 |
| EP-20-A-06 | High | 44.7 |
| EP-20-A-07 | High | 38 |
| EP-20-A-08 | High | 61.2 |
| EP-30-A-01 | Low | 14.8 |
| EP-30-U-01 | Low | 10.3 |
| EP-30-U-02 | Low | 15.9 |
| EP-30-U-03 | Low | 8.4 |
| EP-40-A-01 | Low | 8.5 |
| EP-40-A-02 | Medium | 17.3 |
| EP-40-A-03 | Low | 10.2 |
| EP-40-A-04 | Medium | 18.1 |
| EP-40-A-05 | Medium | 26.2 |
| EP-40-A-06 | Low | 16.3 |
| EP-40-A-07 | Medium | 28 |
| EP-40-R-01 | Low | 16.5 |
| EP-40-R-02 | High | 37.8 |
| EP-40-R-06 | Medium | 27.2 |
| EP-40-U-01 | Medium | 24.4 |
| EP-40-U-02 | Medium | 25.2 |
| EP-40-U-03 | Low | 9.2 |
| EP-50-A-01 | Medium | 20.5 |
| EP-50-A-02 | Low | 16.2 |
| EP-50-R-01 | Medium | 19.5 |
| GD-10-A-01 | Low | 11.9 |
| GD-10-A-02 | Low | 6.7 |
| GD-10-A-03 | Medium | 24.4 |
| GD-10-A-04 | Medium | 24.5 |
| GD-10-U-01 | Low | 13.5 |
| GD-10-U-02 | Medium | 26.9 |
| GD-10-U-03 | Low | 14.7 |
| GD-10-U-04 | Medium | 26.6 |
| GD-10-U-05 | Medium | 25.4 |
| GD-20-A-01 | Medium | 19.8 |
| GD-20-A-02 | Medium | 27.1 |
| GD-20-A-03 | High | 32.9 |
| GD-20-A-04 | Low | 11.7 |
| GD-20-A-05 | Low | 15.5 |
| GD-20-A-06 | Low | 12.1 |
| GD-20-A-07 | High | 33.1 |
| GD-20-A-08 | Medium | 27.4 |
| GD-20-A-09 | Medium | 26 |
| GD-20-A-10 | Low | 9 |
| GD-20-U-01 | Medium | 23.2 |
| GD-30-A-01 | Low | 13.9 |
| GD-30-A-02 | Medium | 25.8 |
| GD-30-A-03 | Medium | 21.6 |
| GD-30-A-04 | Medium | 20.1 |
| GD-30-R-01 | High | 38 |
| GD-30-U-01 | High | 43 |
| GD-30-U-02 | Medium | 28.3 |
| GD-30-U-03 | Low | 6.5 |
| GD-30-U-04 | Medium | 23.6 |
| GD-30-U-05 | Low | 13.2 |
| GD-50-U-01 | Low | 14.3 |
| GD-60-U-01 | High | 39.2 |
| GD-70-R-02 | High | 42.9 |
| GD-70-U-01 | Low | 13.7 |
| HT-10-A-01 | High | 43.7 |
| HT-10-A-02 | High | 40.1 |
| HT-10-A-03 | High | 65.2 |
| HT-10-R-01 | Medium | 27.1 |
| HT-10-U-01 | Medium | 28.7 |
| HT-10-U-02 | Low | 17 |
| HT-10-U-03 | Medium | 25.7 |
| HT-10-U-04 | Low | 14.1 |
| HT-10-U-05 | High | 43.1 |
| HT-10-U-06 | Medium | 30.3 |
| HT-20-A-01 | Medium | 22.3 |
| HT-20-A-02 | Medium | 25 |
| HT-20-A-03 | Medium | 27.2 |
| HT-20-A-04 | Medium | 25 |
| HT-20-A-05 | Medium | 24 |
| HT-20-A-06 | Medium | 29.1 |
| HT-20-A-07 | Medium | 26.2 |
| HT-20-A-08 | High | 35.7 |
| HT-20-R-01 | Medium | 30.4 |
| HT-20-R-02 | Medium | 19.4 |
| HT-20-U-01 | High | 44.5 |
| HT-20-U-04 | High | 40.8 |
| HT-20-U-05 | High | 90.8 |
| HT-20-U-06 | Medium | 19.1 |
| HT-20-U-11 | Medium | 18.9 |
| HT-20-U-12 | Medium | 29.5 |
| HT-50-A-01 | Low | 17 |
| HT-50-A-02 | Medium | 26 |
| HT-50-A-03 | Medium | 21.2 |
| HT-50-A-04 | Medium | 29.7 |
| HT-50-U-01 | Low | 15.1 |
| HT-50-U-02 | Medium | 23.1 |
| HT-50-U-03 | Medium | 24.8 |
| HT-50-U-04 | Medium | 23.1 |
| HT-50-U-05 | Medium | 24.9 |
| HT-50-U-06 | High | 36 |
| HT-50-U-07 | Medium | 18.1 |
| HT-60-A-01 | High | 35.4 |
| HT-60-A-02 | Medium | 18.9 |
| HT-60-A-03 | Medium | 27.7 |
| HT-60-U-01 | High | 34.9 |
| HT-60-U-02 | High | 35.4 |
| HT-60-U-03 | High | 35.8 |
| HT-60-U-04 | Medium | 29 |
| HT-70-U-01 | Medium | 23.9 |
| HT-70-U-02 | Medium | 23.4 |
| HT-80-U-01 | Medium | 19.5 |
| HT-80-U-02 | Medium | 27.7 |
| ND-10-A-01 | Medium | 21 |
| ND-10-A-02 | Medium | 18.6 |
| ND-10-A-03 | High | 41.4 |
| ND-10-A-04 | High | 38.6 |
| ND-10-A-05 | Medium | 25.4 |
| ND-10-A-06 | High | 50.5 |
| ND-10-R-01 | High | 39.2 |
| ND-10-U-01 | High | 46.6 |
| ND-10-U-02 | High | 37.5 |
| ND-10-U-03 | High | 32.8 |
| ND-20-A-01 | Low | 17.1 |
| ND-20-A-02 | High | 33.1 |
| ND-20-A-06 | Medium | 24.4 |
| ND-20-R-01 | Medium | 19.1 |
| ND-20-R-02 | Medium | 27.9 |
| ND-20-R-03 | Medium | 29.4 |
| ND-20-R-04 | High | 35.6 |
| ND-20-R-05 | Medium | 27.8 |
| ND-20-U-01 | Medium | 17.3 |
| ND-20-U-12 | Low | 4.3 |
| ND-30-A-01 | Medium | 20 |
| ND-30-A-02 | High | 42.5 |
| ND-30-A-03 | High | 43.1 |
| ND-30-A-04 | Low | 8.8 |
| ND-30-A-05 | Low | 14.8 |
| ND-30-A-06 | High | 47.6 |
| ND-30-R-01 | Medium | 20.9 |
| ND-30-R-05 | Medium | 25.7 |
| ND-30-U-01 | Medium | 18.3 |
| ND-30-U-02 | Low | 6.8 |
| ND-30-U-04 | Low | 16 |
| ND-30-U-05 | Low | 6.7 |
| ND-40-A-01 | Medium | 26.5 |
| ND-40-A-02 | Medium | 23.2 |
| ND-40-A-03 | Low | 16.6 |
| ND-40-A-04 | Low | 10.7 |
| ND-60-R-01 | Medium | 20.2 |
| ND-60-U-01 | Medium | 22.2 |
| ND-70-A-01 | Medium | 30.3 |
| ND-70-A-02 | Medium | 22.7 |
| ND-70-A-03 | High | 36.3 |
| ND-70-A-04 | Medium | 22.1 |
| ND-70-R-01 | Medium | 25.8 |
| ND-70-U-01 | Medium | 30.4 |
| ND-70-U-02 | Low | 12.4 |
| ND-80-A-01 | High | 39.4 |
| ND-90-A-01 | High | 37.9 |
| ND-90-A-02 | High | 41.2 |
| NP-10-R-01 | High | 43.2 |
| NP-20-R-01 | High | 43.1 |
| NP-30-R-01 | High | 54.6 |
| NP-40-R-01 | High | 33.4 |
| NP-50-R-01 | High | 54.5 |
| NP-60-R-01 | Medium | 31 |
| PR-10-A-01 | Medium | 18.9 |
| PR-10-A-02 | Medium | 22.6 |
| PR-10-A-03 | Low | 10.1 |
| PR-10-A-04 | Medium | 24.4 |
| PR-10-R-01 | Medium | 18.9 |
| PR-10-U-01 | Medium | 20.5 |
| PR-20-A-01 | Medium | 19.8 |
| PR-20-A-02 | Medium | 31.2 |
| PR-20-A-03 | High | 36 |
| PR-20-A-04 | Low | 12.7 |
| PR-20-A-05 | Medium | 29.1 |
| PR-20-A-06 | Low | 14.9 |
| PR-20-A-07 | Medium | 20.5 |
| PR-20-R-01 | Medium | 19.2 |
| PR-20-R-02 | Low | 12.5 |
| PR-20-U-01 | Low | 6.7 |
| PR-30-A-01 | Medium | 25.9 |
| PR-30-A-02 | Medium | 21 |
| PR-35-A-01 | Medium | 20.7 |
| PR-40-A-01 | Medium | 24.6 |
| PR-40-A-03 | Medium | 22.9 |
| PR-40-A-04 | Low | 14.6 |
| PR-40-A-05 | Low | 15.9 |
| PR-40-U-01 | Low | 6.3 |
| PR-50-A-01 | Low | 11.8 |
| PR-50-A-02 | Medium | 26.2 |
| PR-50-A-03 | Medium | 19 |
| PR-50-A-04 | High | 34.9 |
| PR-50-A-05 | Low | 9.8 |
| PR-50-A-06 | Low | 12 |
| PR-50-A-07 | Low | 9.6 |
| PR-50-A-08 | Medium | 30.7 |
| PR-50-U-01 | Medium | 26.5 |
| PR-50-U-02 | High | 36.9 |
| PR-55-A-01 | Medium | 22.4 |
| PR-55-A-02 | Low | 15.2 |
| PR-55-A-03 | Medium | 27.1 |
| PR-55-A-04 | High | 60 |
| PR-55-R-01 | Medium | 31.5 |
| SD-10-A-01 | Low | 10.4 |
| SD-10-A-02 | Low | 10.2 |
| SD-10-A-03 | Medium | 31.6 |
| SD-10-A-04 | Medium | 18.6 |
| SD-10-U-01 | Medium | 23.5 |
| SD-10-U-02 | Low | 9.6 |
| SD-20-R-02 | High | 35.1 |
| SD-20-R-03 | Medium | 21.7 |
| SD-20-R-04 | Low | 9.6 |
| SD-30-A-01 | Medium | 25.8 |
| SD-30-R-01 | High | 39.5 |
| SD-30-U-01 | Low | 17.1 |
| SD-30-U-02 | Medium | 26.3 |
| SD-40-A-01 | Medium | 18.7 |
| SD-40-A-02 | Medium | 19 |
| SD-40-A-03 | Low | 8.9 |
| SP-10-A-01 | Medium | 26.7 |
| SP-10-R-01 | Medium | 28.1 |
| SP-10-U-01 | Low | 11.5 |
| SP-10-U-02 | Low | 12.5 |
| SP-10-U-03 | Low | 12 |
| SP-10-U-04 | Low | 7.3 |
| SP-10-U-05 | Low | 9 |
| SP-20-U-01 | Medium | 20 |
| SP-30-A-01 | Medium | 23.9 |
| SP-30-U-01 | Medium | 17.8 |
| SP-30-U-02 | Medium | 25.9 |
| SP-40-U-01 | Medium | 22.7 |
| TS-10-U-01 | Medium | 24.4 |
| TS-10-U-02 | Medium | 26.2 |
| TS-10-U-03 | Medium | 29.3 |
| TS-20-A-01 | Medium | 27.3 |
| TS-20-A-02 | Medium | 17.5 |
| TS-20-A-03 | Medium | 24.9 |
| TS-20-U-01 | Medium | 31 |
| TS-30-A-01 | Medium | 28.1 |
| TS-30-A-02 | High | 57.8 |
| TS-30-U-01 | High | 33.8 |
| TS-40-A-01 | High | 60.5 |
| TS-40-A-02 | High | 51.2 |
| TS-40-R-01 | High | 62.6 |
| TS-40-U-01 | High | 38.7 |
| TS-50-A-01 | High | 72.4 |
| TS-50-A-02 | High | 66.9 |
| TS-50-A-03 | High | 62.7 |
| TS-50-U-01 | High | 45.5 |

## Subtopics

| Subtopic | Level | % missed |
|---|---|---|
| CM-10 | Medium | 22.8 |
| CM-20 | Medium | 25.6 |
| CM-30 | Medium | 30.2 |
| CM-40 | Medium | 23.7 |
| CM-50 | High | 35.3 |
| CM-60 | Medium | 29 |
| CM-70 | High | 35.1 |
| CM-80 | High | 44.4 |
| CM-90 | High | 37.2 |
| CM-95 | High | 35.7 |
| CP-10 | Medium | 27.9 |
| CP-20 | Low | 16.9 |
| CP-30 | Medium | 19.3 |
| CP-40 | Medium | 24.8 |
| CP-50 | Medium | 27.5 |
| CP-60 | Low | 9.3 |
| CR-10 | Medium | 22.9 |
| CR-20 | Medium | 22.9 |
| CR-30 | Medium | 26.2 |
| CR-40 | High | 38.5 |
| CR-50 | Medium | 29.9 |
| CR-60 | High | 33.9 |
| CR-70 | High | 33.4 |
| CR-80 | Medium | 29.3 |
| DP-10 | Medium | 26 |
| DP-20 | High | 39.6 |
| DP-30 | Medium | 26.8 |
| DP-40 | Medium | 30.8 |
| DP-50 | Medium | 23.6 |
| DP-60 | Medium | 27.9 |
| DP-70 | Low | 13.1 |
| DS-10 | Medium | 17.8 |
| DS-20 | Low | 15.1 |
| DS-30 | Medium | 22.7 |
| DS-40 | Medium | 21.8 |
| DS-50 | Medium | 27.8 |
| DS-60 | Medium | 26.5 |
| EP-10 | Low | 11.6 |
| EP-20 | High | 48.1 |
| EP-30 | Low | 14.3 |
| EP-40 | Medium | 21.6 |
| EP-50 | Medium | 18.4 |
| GD-10 | Medium | 18.4 |
| GD-20 | Medium | 21.8 |
| GD-30 | Medium | 21.8 |
| GD-50 | Low | 14.3 |
| GD-60 | High | 39.2 |
| GD-70 | Medium | 23.4 |
| HT-10 | Medium | 29.4 |
| HT-20 | Medium | 25.1 |
| HT-50 | Medium | 22.1 |
| HT-60 | High | 32.4 |
| HT-70 | Medium | 23.8 |
| HT-80 | Medium | 23.7 |
| ND-10 | Medium | 27.3 |
| ND-20 | Medium | 21.7 |
| ND-30 | Medium | 23.5 |
| ND-40 | Medium | 23.4 |
| ND-60 | Medium | 21.2 |
| ND-70 | Medium | 28.2 |
| ND-80 | High | 39.4 |
| ND-90 | High | 39.3 |
| NP-10 | High | 43.2 |
| NP-20 | High | 43.1 |
| NP-30 | High | 54.6 |
| NP-40 | High | 33.4 |
| NP-50 | High | 54.5 |
| NP-60 | Medium | 31 |
| PR-10 | Low | 16.6 |
| PR-20 | Medium | 20.5 |
| PR-30 | Medium | 22.5 |
| PR-35 | Medium | 20.7 |
| PR-40 | Medium | 18.6 |
| PR-50 | Medium | 21.7 |
| PR-55 | Medium | 30.2 |
| SD-10 | Low | 16.3 |
| SD-20 | Medium | 21.9 |
| SD-30 | Medium | 26 |
| SD-40 | Low | 16.8 |
| SP-10 | Medium | 18.1 |
| SP-20 | Medium | 20 |
| SP-30 | Medium | 22.4 |
| SP-40 | Medium | 22.7 |
| TS-10 | Medium | 27.4 |
| TS-20 | Medium | 23.2 |
| TS-30 | High | 44.4 |
| TS-40 | High | 56.3 |
| TS-50 | High | 64 |
