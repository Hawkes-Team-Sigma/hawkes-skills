# Hawkes QB House Rules for Statistics Questions (content)

**Approved 10 November 2026.** All 40 rules were approved in the team review. Rules A5, A8, A10 and C10 were revised during the review; their revised wording is the approved version. The date in brackets is the date of the ruling each rule comes from.

These rules cover what a question says and which answers it accepts. Platform and markup rules (Expression Builder, accessibility markup, spacing, QB settings) are not in this list.

When two rules disagree, the newer dated ruling wins. If it is still unclear, ask Sigma before building.

---

## A. Data and conditions

**A1. The conditions hold for every iteration.** [2026-09-18]

Before the numbers are final, check the section’s condition against every row of the iteration table, not only the first one. Use the threshold for that section:

| Question type | Condition |
|---|---|
| Normal approximation to the binomial (6.5) | np ≥ 10 and n(1 − p) ≥ 10 |
| Sample mean (7.2 and later) | the population is normal, or n ≥ 30 |
| Sample proportion (7.3), CI for a proportion (8.4), test for a proportion (10.4) | np ≥ 10 and n(1 − p) ≥ 10 |
| Two proportions (9.4) | all four: n₁p₁, n₁(1 − p₁), n₂p₂, n₂(1 − p₂) are each ≥ 10 |
| Chi-square goodness of fit (10.6) and test for association (10.7) | random sample; frequency counts, not percentages; every **expected** frequency ≥ 5 |

For a section not in this table, ask for its condition before choosing numbers.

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

**A9. No invented sources.** [2026-11-08]

Never make up a viral post, tweet or quote. A claim in a scenario comes from a real, cited source; a scenario character who makes a decision is fine.

**A10. Varied names and roles.** [2026-11-08; revised 2026-11-10]

Use names that represent a wide range of countries of origin and ethnicities, and do not reuse the same few names across questions.

Show men and women outside traditional gender roles: for example, a woman who is the CEO, or a man making lunch for his children.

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

No technology instructions are needed; the only technology content is this note, added when the table (or hand) answer and technology can differ. It goes last in the Solution, after the “Therefore” line. It never names a tool and never gives a tool’s value. Use the approved wording:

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

A rule, formula or definition is stated in the book’s own words and notation, never paraphrased. Write in the book’s voice: no idioms, slang or chatty phrasing.

**C2. Solution order.** [2026-10-09, 2026-11-09]

The rule or definition first, then why it applies, then the formula centred, then the given values in one sentence, then “Substituting the known values:” with one aligned calculation that ends on the value, then the “Therefore” line. Short paragraphs, one idea each.

**C3. What Solutions do not do.** [2026-09-10, 2026-10-14, 2026-11-09]

Solutions do not recompute values the stem already gives, repeat the setup, walk through every wrong option, bring in outside facts, or add a “Thus, …” sentence that repeats the “Therefore” line.

**C4. The closing line.** [2026-09-28, 2026-10-14]

- Multiple choice: `Therefore, the correct answer is: "<option text>".` (colon after *is*, the option quoted exactly).
- Free response: name the quantity, no quotes, no “correct answer”: `Therefore, the class width is 3.7.`

**C5. Earlier parts.** [2026-09-25, 2026-10-07]

A later part names the quantity it is about (never “this”), refers to “Part 1” with a capital P, and the Solution states the earlier value before using it: “From Part 1, P(E or F) = 0.45.”

**C6. Comparisons are shown as an inequality.** [2026-10-06, 2026-10-09]

For example, 0.71 > 0.50, with the symbol that matches the wording (“at least” is ≥).

**C7. The Hint is specific to this question and gives nothing away.** [2026-09-16, 2026-09-25]

It names the method or formula in general form. The Solution follows the same steps as the Hint and derives the answer; it never starts from the answer and checks it.

**C8. General error explanation (free response).** [Elite 2026-11-10; 2026-10-16]

For a part that is one calculation with one formula: the definition, the formula on its own centred line, what each variable is in this question, then “You may want to check your work and try again.” Do not mix this with a “You may have made a mistake in one of the following:” list. For other free-response parts, the list names mistakes a student might make, not the correct steps.

**C9. General error explanation (multiple choice).** [2026-10-25]

A short redirect, since each wrong choice has its own explanation.

**C10. Wrong-choice explanations.** [2026-09-16, 2026-10-25; revised 2026-11-10]

Start with “Remember that …” (or a close form) and end with “You may want to check your work and try again.” They never point at another choice.

Exception: when the wrong answer is a correct step of the right method and the student has only not finished, the explanation says so and names the missing step. For example: “You’re on the right track! Don’t forget to write the answer as a percentage instead of a decimal.” or “You’re almost there; don’t forget to round to 2 decimal places.” Use this only when the answer is a correct step of the right method.

**C11. Words to avoid.** [2026-09-24, 2026-10-15, 2026-10-24]

“rather” (say “not”); “sit”/“sits” for where something lies; all-caps or bold for emphasis; table, figure or example numbers (“Table 8.1.1”), because they change by edition. Describe the resource instead (“the table of critical z-values”).

**C12. Chapter 10.6 wording.** [2026-11-08]

Say a category “adds the most to χ²”. Do not use the word “term” (not approved by the author yet); use “contribution” only where a technology labels it that way.

---

## D. Choices, giveaways and iterations

**D1. Balanced choices.** [standing rule]

All choices are about the same length; the correct answer is never the longest or most detailed. Every distractor is a plausible misconception a student could hold.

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

**D5. Discrete vs continuous.** [5.1.CQ1 review]

Discrete means a count with gaps between the possible values, not “whole numbers only”.

**D6. Tables.** [2026-10-15, 2026-11-08]

A data table that students would paste into a tool has a Copy Data button (in the stem only). A table of summary statistics or solution steps is a basic table with no Copy Data. A column computed from a formula shows the formula as its heading, for example (O − E)²/E.

**D7. Iterations.** [2026-10-25]

At least 8 to 10 iterations. The iteration table holds only what changes (a word, a phrase or a number); text that is the same in every version stays in the question.

**D8. Section fit.** [2026-10-08, 2026-11-08]

A question belongs to the lesson whose objectives and exercises it matches. In BEG4, content the learn-screen widgets teach is in scope even when BEG3 did not cover it (for example, per-category contributions in 10.6).
