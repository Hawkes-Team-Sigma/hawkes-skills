# Hawkes QB House Rules and Section Requirements for Statistics Questions

Part 1 is the content house rules. Part 2 is the assumptions and requirements by section.

# Part 1. House Rules (content)

**Approved 10 November 2026.** All 40 rules were approved in the team review, and A11 was added the same day. Rules A5, A8, A10 and C10 were revised during the review; their revised wording is the approved version. A1 was revised after the review to match Part 2 (which proportion each size check uses), and C1 and C10 were clarified. The date in brackets is the date of the ruling each rule comes from.

These rules cover what a question says and which answers it accepts. Platform and markup rules (Expression Builder, accessibility markup, spacing, QB settings) are not in this list.

When two rules disagree, the newer dated ruling wins. If it is still unclear, ask Sigma before building.

---

## A. Data and conditions

**A1. The conditions hold for every iteration.** [2026-09-18; revised 2026-11-10]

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

**A2. Chi-square uses the book’s flat rule.** [2026-09-18]

Every expected frequency is at least 5. Do not use the “no more than 20% below 5” rule from other textbooks.

**A3. A live question that fails a condition is flagged, not re-numbered.** [2026-09-18]

Report the question, the iteration and the numbers (for example “np = 6.14; np first reaches 10 at n = 121”) and wait for a decision.

**A4. Normal model of a quantity that cannot be negative.** [2026-10-17]

The standard deviation is at most one third of the mean, in every iteration.

**A5. Coefficient of variation needs ratio data.** [2026-10-25; revised 2026-11-10]

The data must be ratio data: every data set is a named ratio variable (prices, counts, weights, times). Never temperatures in °F or °C, years, IQ or SAT/ACT scores, ratings, pH, or data that can be negative. The mean must not be close to zero.

**A6. Empirical rule and Chebyshev’s Theorem.** [2026-10-25]

- Empirical rule: the stem says the data are bell-shaped (or approximately normal); values are exactly 1, 2 or 3 standard deviations from the mean; the Solution says “approximately”.
- Chebyshev: k > 1, and the question asks for a minimum (“at least”), never an exact or approximate percentage.

**A7. Real data is verified and cited.** [2026-11-09]

Values match the cited source exactly. The source line is one short line, data source only, at the bottom of the stem, and it is not repeated in the tutor. Use random-sample data that meets the test’s conditions (for example, GSS 2024 uses the main sample only, not the oversample).

**A8. Neutral treatment of sensitive topics.** [2026-11-09; revised 2026-11-10]

Data about politics, drugs or health is allowed when the data are real and cited and the question takes no position on the issue. For example: a chi-square test of party affiliation (Republican, Democrat, Independent) against gender in a town; the proportion of high school students who say a peer has offered them drugs; the proportion of people who have received a vaccine or had a heart attack. These are real-life topics students see data about in the news.

Do not introduce religion as a topic.

> **Clarified by Hala, 2026-11-11:** only real-data (RD) questions need real, sourced data. Every other question may use invented data, on these topics too, as long as the values are realistic and the question takes no position. Invented data in a non-RD question is not a break of A7 or A8.

**A9. No invented sources.** [2026-11-08]

Never make up a viral post, tweet or quote. A claim in a scenario comes from a real, cited source; a scenario character who makes a decision is fine.

**A10. Varied names and roles.** [2026-11-08; revised 2026-11-10]

Use names that represent a wide range of countries of origin and ethnicities, and do not reuse the same few names across questions.

Show men and women outside traditional gender roles: for example, a woman who is the CEO, or a man making lunch for his children.

**A11. ANOVA: equal spread across groups.** [2026-11-10]

In a one-way ANOVA question (11.6), the largest sample standard deviation is at most twice the smallest, in every iteration. This is our rule; the book only assumes equal variances.

---

## B. Accepted answers, technology and the table

**B1. 99% critical z (0.005 in each tail).** [2026-11-06]

- BEG4 and every BEG3 rebuild: **2.576 only**, in every stem, answer, Solution and feedback.
- DBS and DIS books print 2.575.
- BEG3 and DIS4 test banks (until phase 2): a typed answer accepts **2.575, 2.576 and technology’s exact value (2.5758…)**. 2.57 and 2.58 stay wrong.

**B2. The stem’s rounding instruction sets the decimal places.** [2026-10-05, 2026-09-10]

It outranks everything else. Use “Round your answer to N decimal places.”; use “Round up your answer to …” when the Solution rounds up (for example, a class width or a sample size).

**B3. No rounding instruction on a multiple-choice step.** [2026-08-21]

**B4. Tolerance is 0.** [Technology Answers guide; 2026-11-05]

When two routes round to different answers, add the second route as a second accepted answer at 100% credit. Never widen the tolerance band: it also accepts the values next to the answer, where distractors are. The decimal accuracy matches the stem’s rounding.

**B5. The answer shown as correct is the technology value, rounded half up.** [Technology Answers guide; Elite 2026-09-25]

A table or hand answer that differs is accepted at 100% credit but is not shown as correct.

**B6. Check every route in every iteration.** [Technology Answers guide]

Compute the table, hand and technology answers for each iteration. No distractor may round to an accepted answer in any iteration.

**B7. Choose iterations so the routes agree where possible.** [Technology Answers guide]

For example, pick degrees of freedom that are rows of the t table. When the numbers are fixed (real data), keep them and add the table value as a second accepted answer.

**B8. The “Therefore” line.** [Technology Answers guide]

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

**B10. A step has a Hint or a Step-By-Step, never both.** [2026-10-24]

---

## C. Writing the Solution, Hint and feedback

**C1. Use the book’s wording.** [Elite 2026-11-02; 2026-11-08]

A rule, formula or definition is stated in the book’s own words and notation, never paraphrased. Write in the book’s voice: no idioms, slang or chatty phrasing. Exception: the encouraging feedback C10 allows for a correct but unfinished step (“You’re on the right track! …”).

**C2. Solution order.** [2026-10-09, 2026-11-09]

The rule or definition first, then why it applies, then the formula centred, then the given values in one sentence, then “Substituting the known values:” with one aligned calculation that ends on the value, then the “Therefore” line. Short paragraphs, one idea each.

**C3. What Solutions do not do.** [2026-09-10, 2026-10-14, 2026-11-09]

Solutions do not recompute values the stem already gives, repeat the setup, walk through every wrong option, bring in outside facts, or add a “Thus, …” sentence that repeats the “Therefore” line.

*Clarified 2026-12-05 (Hala, 9.2 walk):* a select-all step is the exception. Its Solution takes each choice in turn before concluding (rule select-all-one-gee), because every choice is a separate true-or-false decision.

**C4. The closing line.** [2026-09-28, 2026-10-14]

- Multiple choice: `Therefore, the correct answer is: "<option text>".` (colon after *is*, the option quoted exactly).
- Free response: name the quantity, no quotes, no “correct answer”: `Therefore, the class width is 3.7.`

**C5. Earlier parts.** [2026-09-25, 2026-10-07]

A later part names the quantity it is about (never “this”), refers to “Part 1” with a capital P, and the Solution states the earlier value before using it: “From Part 1, P(E or F) = 0.45.”

**C6. Comparisons are shown as an inequality.** [2026-10-06, 2026-10-09]

For example, 0.71 > 0.50, with the symbol that matches the wording (“at least” is ≥).

**C7. The Hint teaches in general form; it never applies the idea to this question.** [2026-09-16, 2026-09-25; rewritten 2026-11-20]

The tutor header already restates what was asked, so the Hint body names the idea in a few words, gives the formula in general form (letters only) with what each letter means, and the technology link when the Solution has a technology block (existing house rule: link in the Hint, block in the Solution). It never rewrites this question's event (P(X < 4) = P(X ≤ 3)), never puts this question's numbers into a formula, never states a result ("is e raised to the negative mean"), never lists the steps in order, and never says which way a comparison comes out. A decision step's Hint names the comparison with the cutoff the question states. The Step-By-Step applies the idea to this question, with the student doing each part; the Solution gives the finished work. Test: with only the question and the Hint, a student cannot type or pick the answer without doing the step. Sources: VanLehn (2006), The Behavior of Tutoring Systems, IJAIED 16(3), ‘How to hint the next step’ (point, teach, bottom-out); Shute (2008), Focus on Formative Feedback, Review of Educational Research 78(1), Table 1 p. 160 and Table 3 p. 179. Approved before/after examples: hawkes-beg-authoring-rules SKILL.md, ‘Hint and Step-By-Step levels’. The Solution follows the same steps and derives the answer; it never starts from the answer and checks it.

**C8. General error explanation (free response).** [Elite 2026-11-10; 2026-10-16]

For a part that is one calculation with one formula: the definition, the formula on its own centred line, what each variable is in this question, then “You may want to check your work and try again.” Do not mix this with a “You may have made a mistake in one of the following:” list. For other free-response parts, the list names mistakes a student might make, not the correct steps.

**C9. General error explanation (multiple choice).** [2026-10-25]

A short redirect, since each wrong choice has its own explanation.

**C10. Wrong-choice explanations.** [2026-09-16, 2026-10-25; revised 2026-11-10]

Start with “Remember that …” (or a close form) and end with “You may want to check your work and try again.” They never point at another choice.

*Clarified 2026-12-05 (Hala, 9.2 walk):* the “Remember that …” sentence is at most 120 rendered characters (the closer is not counted). It names what went wrong and points to the fix: “Remember that X, not Y.”

*Clarified 2026-12-05 (Hala, finish walk 7.2/9.2):* the 120 counts everything before the closer, not only the first sentence, so the explanation is that one sentence. A second sentence (a caution, a hint at the scenario) makes it fail the validator (C10 is an ERROR) even when each sentence is short.

Exception: when the wrong answer is a correct step of the right method and the student has only not finished, the explanation says so and names the missing step. For example: “You’re on the right track! Don’t forget to write the answer as a percentage instead of a decimal.” or “You’re almost there; don’t forget to round to 2 decimal places.” Use this only when the answer is a correct step of the right method.

When possible, add this common error as its own wrong answer: the value a student gets by forgetting the last step (the decimal when a percentage is asked, the unrounded value, the value before the final subtraction), with this feedback. This applies to free-response steps as well as multiple choice.

**C11. Words to avoid.** [2026-09-24, 2026-10-15, 2026-10-24]

“rather” (say “not”); “sit”/“sits” for where something lies; all-caps or bold for emphasis; table, figure or example numbers (“Table 8.1.1”), because they change by edition. Describe the resource instead (“the table of critical z-values”).

**C12. Chapter 10.6 wording.** [2026-11-08]

Say a category “adds the most to χ²”. Do not use the word “term” (not approved by the author yet); use “contribution” only where a technology labels it that way.

---

## D. Choices, giveaways and iterations

**D1. Balanced choices.** [standing rule]

All choices are about the same length; the correct answer is never the longest or most detailed. Every distractor is a plausible misconception a student could hold.

*Clarified 2026-12-05 (Hala, 9.2 walk):* "never the longest" is measured as the validator's D1 check: the correct option is never **clearly** the longest, meaning 30% and 15 characters longer than the next longest choice, in half the versions or more. A correct option that is only a few characters longer is not a finding.

**D2. Choices must be distinguishable.** [2026-10-06]

Distractor values that land too close to the correct value (for example, 0.31 against 0.33) read as duplicates; use versions where they differ by 0.04 or more.

**D3. No giveaways.** [2026-09-02, 2026-11-08]

- The stem and setup never name the answer.
- No step that only asks the student to read the largest value from a table.
- The correct answer never depends on a fact the stem does not give.
- A fact one step needs goes in that step, not the shared stem.
- A figure in the stem never shows the value the student must find; a figure labelled with a derived value goes at the step that derives it.

**D4. Conceptual (critique) items.** [6.1.CQ8 review]

One misconception per item, a realistic setup, and a stem that does not assume an error exists (“Is there an error in …? If so, which statement best explains it?”).

**D5. Discrete vs continuous.** [5.1.CQ1 review; book wording added 2026-12-21, BEG4 1.2 walk]

Discrete means a count with gaps between the possible values, not “whole numbers only”. For data classification (BEG4 1.2) the book’s definitions are the wording: discrete data “can take on only particular values and are usually counts”, continuous data “can take on any value in a given interval and are usually measurements”; quantitative data are one or the other, and only qualitative data are “neither” (section 1.2 below).

**D6. Tables.** [2026-10-15, 2026-11-08]

A data table that students would paste into a tool has a Copy Data button (in the stem only). A table of summary statistics or solution steps is a basic table with no Copy Data. A column computed from a formula shows the formula as its heading, for example (O − E)²/E.

**D7. Iterations.** [2026-10-25]

At least 8 to 10 iterations. The iteration table holds only what changes (a word, a phrase or a number); text that is the same in every version stays in the question.

**D8. Section fit.** [2026-10-08, 2026-11-08]

A question belongs to the lesson whose objectives and exercises it matches. In BEG4, content the learn-screen widgets teach is in scope even when BEG3 did not cover it (for example, per-category contributions in 10.6).

---

# Part 2. Assumptions and Requirements by Section

From *Assumptions and Requirements by Section* (Casey, 10 November 2026). Each entry names a section, the method it teaches, and the conditions a student must check before using it. The conditions were worked out from the section titles and standard introductory-statistics practice, not copied from the book’s text, so they are not a source of book wording (see C1). Thresholds were confirmed on 10 November 2026.

**Approved 10 November 2026:** 58 of 61 entries. The three entries marked **Verify** (4.4, 12.1, 12.4) are not approved yet; check them against the book before relying on them. Chapter review rows with nothing new are left out.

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
- use the book’s definitions (BEG4 1.2): continuous data are “quantitative data that can take on any value in a given interval and are usually measurements”; discrete data are “quantitative data that can take on only particular values and are usually counts”. Discrete is not “whole numbers only” (D5)
- quantitative data are either continuous or discrete (book: “If quantitative data are not continuous, then they are considered to be discrete”); “neither” is the answer for qualitative data only (book: “Qualitative data are neither discrete nor continuous”). Never offer “neither” as right for a quantitative variable, and never say qualitative data are discrete or continuous (Hala 2026-12-21, BEG4 1.2 walk)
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
- use the pooled method when the population variances, although unknown, can reasonably be assumed equal (the only difference between the two populations is the factor compared); otherwise, or when unsure, use the unpooled method (clarified 2026-12-05, finish walk SME: the book pools when the variances are unknown but can be assumed equal)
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

# Open item

The differences between Part 1 and Part 2 were settled on 10 November 2026 (A1, 3.2, 6.3, 6.4, 1.2, C1, and the new rule A11). One item is left:

- **12.4, multicollinearity:** “no severe multicollinearity” is imposed by us, not the book. It is not a House rule yet; decide when the 12.4 entry is verified.
