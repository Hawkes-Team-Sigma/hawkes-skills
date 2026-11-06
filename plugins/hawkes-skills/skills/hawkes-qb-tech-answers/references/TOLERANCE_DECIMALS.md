# Tolerance, decimal places, and dual-CA policy

The FR step accepts a student answer `a` when `|a - stored| <= Tolerance`, after both
are read at `DecimalAccuracy` places. Both live on the **step** `metadata` as
**strings** and apply to every answer in the step. Writer defaults (if you omit them)
are `Tolerance:"0"`, `DecimalAccuracy:"6"` -- those REJECT valid technology answers, so
always set them on a calculation question.

## Decimal places -- pick 2 to 4

Never more than 4 without a specific reason. Fewer digits = less collision risk and
less student-typing friction, but must still separate the answer from every distractor.

| Answer kind | DecimalAccuracy |
|---|---|
| Probability / area / proportion / r / r^2 (magnitude <= ~1.5) | **4** |
| Test statistic, critical value (single/double digit) | **3** (2 if that still separates distractors) |
| Margin of error, standard error, CI endpoint | **the decimal places of the given statistics** -- see "Confidence-interval questions" in SKILL.md (author, 2026-10-16; overrules the former 3 here) |
| Degrees of freedom, large counts, sums of squares (>= 100) | **2** |

The engine's `recommend_dp()` applies exactly this. Override only to break a collision
(go up) or to match a textbook's stated precision.

## The stem's rounding instruction OVERRIDES the table  (QB editors, 2026-08-05)

When the question tells the student how to round — *"Round your answer to two decimal
places, if necessary."* — that number **is** `DecimalAccuracy`. It is a promise to the
student, not a suggestion, and it outranks the table above and `recommend_dp()`.

> Stem says two decimal places → `metadata.DecimalAccuracy = "2"`.
> Stem says four → `"4"`. No instruction → fall back to the table.

Grading at a different precision than the stem asked for is the worst kind of defect:
the student follows the instruction exactly and is still marked wrong. Set the
`Tolerance` to `0` when every route agrees at the stated precision (one full unit
only when a table read-off and technology can differ in the last place), then re-run the distractor-collision check — dropping precision widens the
band, so a separation that held at 4 dp may fail at 2.

If the stated precision genuinely cannot separate the correct answer from a
distractor, change the **distractors** or the scenario numbers. Do not quietly grade
at a precision the student was never told about.

`validate_format_b.py` reads the rounding instruction out of the step's statement and
reports a mismatch against `metadata.DecimalAccuracy` as an ERROR.

## The precision comes first -- and for some quantities it is not a constant

`references/QUANTITY_DEFAULTS.md` sets the precision by quantity before any of this
applies. One consequence matters here: for a mean, median, standard deviation, variance,
range or standard error the book's own rule is *one more decimal place than the largest
number of decimal places given in the data* -- which changes with the data, and an
iterated question changes its data every iteration. A single `DecimalAccuracy` written on
the step is wrong for any iteration whose data carries a different number of decimals, so
those steps need the precision computed per iteration, the same way the answer is.

## The tolerance ladder

Set the SMALLEST tolerance that accepts every legitimate route, then confirm it clears
every distractor. In order of how wide you need to go:

| Situation | Tolerance | Why |
|---|---|---|
| All nine tools + hand agree exactly (rounds to one value) | **`0`** — the decimal accuracy already absorbs rounding (half a ULP retired 2026-09-25, SKILL.md) | only boundary rounding to absorb; this is the 6.2.28 setting |
| Table read-off is a legitimate route (binomial/Poisson/normal) | **`0.0001`** at 4 dp | table vs full-precision technology differ by up to 1 ULP |
| Technologies agree but you display fewer dp than their spread | `0` at the chosen dp | rounding only |
| Hand / table lands on a DIFFERENT displayed value | do NOT widen -- use **dual-CA** (below) | a tolerance wide enough to bridge would swallow distractors |

Rule of thumb the engine encodes: if every reachable value rounds to within ~1 ULP,
use ONE answer with a widened tolerance; if they are farther apart, use dual-CA.

## The collision rule (hard gate)

The tolerance band around the correct answer must never reach a distractor -- for
**every iteration**. Formally: for each distractor `d`, `|d - stored| > Tolerance`.
The engine keeps the band below half the distance to the nearest distractor whenever
it can. If it cannot (a distractor sits inside the tolerance you need), you must:

1. raise `DecimalAccuracy` (separates near values), or
2. move the distractor farther from the correct answer, or
3. reject that iteration.

Never ship a tolerance that accepts a distractor -- a generous tolerance that also
marks a wrong answer correct is worse than a strict one.

## Dual-CA -- two 100% answers

When a by-hand / table method and technology land on genuinely different displayed
values (Welch df 23.68 vs conservative 11; Q1 = 16 vs 15), give the step **two**
correct answers, both `credit: 100`, so either route earns full marks:

```json
"answerType": "freeResponse",
"frPattern": "multipleAnswers",
"answers": [
  { "value": "23.68", "isCorrect": true, "credit": 100 },
  { "value": "11",    "isCorrect": false, "credit": 100 }
],
"metadata": { "DecimalAccuracy": "2", "Tolerance": "0" }
```

- Use `frPattern: "multipleAnswers"` (N answers, each its own credit) -- NOT
  `multipleTextBoxes` (that is one answer with several boxes, for a lower/upper pair).
- The step-level Tolerance still applies to BOTH answers; keep it at `0` unless a
  route itself needs the table band. Re-run the collision check with both answers
  present.
- Add the method-difference note, LAST in the Solution (SKILL.md, "The method-difference
  note", author 2026-09-30): "Note: The table and technology may give slightly different
  answers because technology finds the degrees of freedom with a different formula than
  the textbook. Both answers are accepted." It names no tool; the Welch and conservative
  values are shown where each is worked.
- Only add the second answer when both routes are legitimate for THIS item. A pooled-df
  value is a different procedure, not a co-valid answer to an unequal-variances item.

## Storing the answer value

- Store the **technology full-precision value, rounded HALF-UP** to DecimalAccuracy.
  Not the table value. (`round_half_up` in the engine; Python's default banker's
  rounding gives the wrong last digit on exact halves like `0.65625`.)
- For an iterated question, bake per-iteration answers in a variable column and run the
  collision check on every iteration; use ONE step-level Tolerance that clears them all.

- **Write the stored value to the stem's places, trailing zeros included**
  (Elite, 5.2.CQ6, 2026-11-06). "Round your answer to two decimal places"
  stores `10.00`, `16.80`, `2.90` in the variable column, every distractor too,
  with or without "if necessary". The grade does not change (DecimalAccuracy
  does the rounding); what the student and reviewer see does. NOTE:
  `check_answer_decimals_stored`.

## What the engine hands you

`tech_answers.py ... ` (or `plan`) prints a `plan` block you transcribe directly:

```
"decimal_accuracy": 4,
"tolerance": "0.0001",
"dual_correct_answer": false,
"answers": [ { "value": 0.6563, "credit": 100, "covers": [0.6562, 0.6563] } ],
"step_metadata": { "DecimalAccuracy": "4", "Tolerance": "0.0001" },
"collision_free": true
```

`step_metadata` -> the FR step's `metadata`. `answers[].value` -> the answer `value`(s).
`dual_correct_answer: true` -> emit both answers at credit 100. `collision_free: false`
-> fix before shipping.

---

## What is ENFORCED, and what is still on you  (added 2026-08-27)

Until this date none of the above was checked by anything. The registry tracked
33 rules and not one mentioned Tolerance; `validate_format_b.py` contained the
word once, in a comment; and `tech_answers.py` — which computes the right number
— has no `json.load()` at all, so it never sees a question file. BEG 4e 6.3.TB5
therefore shipped `Tolerance "0.0005"` on two four-decimal steps and passed the
validator, the ratchet and the pre-commit hook.

`hawkes-beg-authoring-rules/scripts/tolerance_check.py` now runs inside
`validate_format_b.py` on every question. It checks the parts that are derivable
from the file alone:

| Rule id | Level | What it catches |
|---|---|---|
| `tolerance-missing` | NOTE | `Tolerance` absent — set it explicitly (`"0"` is the default rung) |
| `tolerance-redundant` | NOTE | above 0 but below one unit (the retired half-unit rung) — adds nothing; set `"0"` or, if a table route differs, one unit |
| `tolerance-ladder` | WARN | wider than one unit. `0.0005` at 4 dp accepts an answer rounded to 3 |
| `tolerance-collision` | ERROR | a distractor sits inside the accepted band, in any iteration |
| `tolerance-answer-drift` | WARN | a correct answer's own `tolerance` disagrees with the step's |
| `answer-not-technology` | ERROR | the stored answer is the table value where round-half-up of the full-precision column says otherwise |
| `full-precision-rejected` | ERROR | the un-rounded number a technology card prints falls outside the band it is graded by |

Run it on its own over a chapter or the whole book:

```bash
python3 tolerance_check.py --quiet "QB-source/BEG4/json writer"
```

**Correction (tested in Learn, 2026-10-25):** on a step with `DecimalAccuracy "0"`
and `Tolerance "0"`, Learn accepted -31.4 for a key of -31 and 30.66 for 31, so "0"
does round to whole numbers there (BEG 3e 9.2.PCN6). The paragraph below predates
that test; the checker still skips these steps.

**`DecimalAccuracy "0"` is a SENTINEL, not "round to whole numbers."** 27 steps
carry it alongside tolerances of `0`, `0.0001` and `0.5` — three settings that
cannot all mean zero decimals. The checker skips `dp <= 0` for exactly that
reason; a first pass that did not reported all ten of the `0.0001` ones as
"tighter than half of 0.5", which was the check being wrong, not the questions.

### What it still CANNOT check

Whether the table read-off and the technology value actually diverge. That needs
to know what the question computes, and it stays the job of `tech_answers.py`
and Step 0 of this skill. The consequence is that a tolerance can be *on the
ladder* and still be the wrong rung — 6.3.TB5 Step 3 needs `0.0001` rather than
`0` because subtracting two rounded table areas drifts one unit in the
fourth decimal in 3 of its 10 iterations, and nothing in the file says so.
**Compute it; do not infer it from the tolerance that is already there.**

### The first sweep, 2026-08-27

1057 files: **47 errors, 301 warnings across 216 files.** Two findings worth
naming, because both let a wrong answer score full marks:

- **BEG3 Chapter 10 — 124 FR steps at `DecimalAccuracy "3"` with
  `Tolerance "0.05"`**, one authoring decision carried across a whole chapter.
  In `BEG_3e_10_5_PCN11_SD` the correct test statistic is `0.031` and the
  distractors are `0.006` and `0.033`; a band of ±0.05 accepts every one of
  them, so the question cannot be answered wrongly.
- **BEG 4e 4.4.DIS2 — `DecimalAccuracy "4"` with `Tolerance "0.003"`**, 30× the
  one-place band. In iteration 14 the correct answer and distractor `DBS577[J]`
  are 0.0015 apart, so the distractor scores 100.

A further 18 steps in BEG4 Chapters 4 and 5 carry the same `0.0005`-at-4-dp
setting Elite flagged on 6.3.TB5.
