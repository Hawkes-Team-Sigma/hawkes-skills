# Server Field Reference — allowed values and validation

Source: Hawkes engineering's *Bulk Upload Field Reference: Multiple Choice and
Free Response* (received 2026-08-12). Their source of truth is
`Hawkes.Api.QuestionBuilder.Models` + `QuestionBuilder.Web/constants.js`.

**What this file is for.** `FORMAT_B_SCHEMA.md` documents what the *writer*
reads — reverse-engineered from the userscript. This file documents what the
*server* accepts — the allowed values, the defaults, and the exact rejection
messages. The two are complementary: Format B is what you author, this is what
it has to become. Where they disagree, FORMAT_B_SCHEMA.md wins for authoring
(it describes the code path our JSON actually travels) and this file wins for
"is this value legal."

Their document describes **Format C** (the PascalCase server payload) wrapped in
an array. We do not author Format C by hand — the writer builds it. Read this
file when you need to know whether a value is allowed, not to change how you
write JSON.

---

## 1. Text box pixel dimensions — the numbers we were missing

The editor derives the size it **displays** from each TextBox's preview
dimensions, so `TextBoxSize` alone is not enough (see FORMAT_B_SCHEMA.md §8).
The writer had only `Small` measured. All three are now known:

| `metadata.TextBoxSize` | `PreviewHeightPx` | `PreviewWidthPx` |
|---|---|---|
| Small | 30 | 100 |
| Medium | 60 | 200 |
| Large | 90 | 300 |

`Small = 100 × 30` matches the value the writer measured independently from a
saved QB model dump, which is good evidence the other two rows are right.

> **Fixed in writer v2.11.45.** Through v2.11.44, `TEXTBOX_SIZE_DIMS` held only
> `Small`; Medium and Large fell back to the incoming dims, so an authored
> `Medium` or `Large` saved the right step-level `TextBoxSize` but rendered at
> whatever size the box had before. v2.11.45 adds both rows. **On v2.11.44 or
> older, set Medium/Large by hand in the editor after loading.**

---

## 2. Question-level allowed values

| Field | Allowed |
|---|---|
| `Name` | 1–140 characters; letters, numbers, spaces, common punctuation |
| `Difficulty` | `Low`, `Medium`, `High` (the writer also accepts `0/1/2`) |
| `Steps` | at least 1 |

### Tags

`"Tags": [ { "Tag": 1 } ]` — `1` = TestOnly is the **only** defined tag today.

- Each tag may appear once. A repeat is rejected: `Tag 1 (TestOnly) is used more than once. Each tag must be unique.`
- Any other number, **including `0`**, is rejected: `Tag <n> is not a defined tag type.` So an entry sent as `{}` fails.
- A `null` entry (`"Tags": [ null ]`) is rejected.

### Details

An **object keyed by the detail name**, not an array:

```json
"Details": { "Accessible": { "Key": "Accessible", "Value": "true", "VerifiedBy": "Your name" } }
```

- `Accessible` is the only key the client reads today, and the spelling is
  exact — different casing is neither read nor validated.
- `Value` must be `"true"` or `"false"` (any casing) when non-empty; anything
  else is rejected: `Accessible Value must be "true" or "false".` Empty means
  "not set". `"Accessible": null` is rejected.
- `Key` / `Value` / `VerifiedBy` are each max 255 characters, inclusive.
- `LastEditDateUtc` is database-managed; a supplied value is discarded.

**Use this.** We verify accessibility on every question against
`ACCESSIBILITY_MARKUP_STANDARDS.md` and then record it nowhere the platform can
see. `Details.Accessible` is the slot for it.

---

## 3. `EvaluateAs` — editor screen name → JSON value

Never omit `EvaluateAs`. A missing value fails at save with an unclear error.

| Screen name | JSON value |
|---|---|
| Expression | `CompareExpression` |
| Equation | `CheckUserEquation` |
| Exact Input Only | `CompareText` |
| Factors | `CompareFactors` |
| Inequality | `CheckUserInequality` |
| Interval | `CompareCompoundIntervals` |
| Ordered Pairs | `CompareSetOfPairsValidation` |
| Set of Values | `CompareSetOfValues` |

Rule: `Evaluation: "Text"` → `CompareText`. `Evaluation: "Math"` → any of the
other seven.

---

## 4. Step metadata — allowed ranges

Every metadata value is a **string**, including numbers and booleans.

| Key | Allowed | Applies to |
|---|---|---|
| `Evaluation` | `Text`, `Math` | FR only |
| `EvaluateAs` | §3 above — **never omit** | FR only |
| `AnswersPerLine` | `"1"`–`"4"`, not more than the number of boxes/choices | MC + FR |
| `DecimalAccuracy` | `"0"`–`"6"` | MC + FR |
| `Tolerance` | `"0"`–`"1000"`, decimal | MC + FR |
| `CaseSensitive` | `"true"` / `"false"` | FR, Text only |
| `RequireUnsimplifiedCheck` | `"true"` / `"false"` | FR, Math only |
| `CheckAdditionalUnsimplifiedForms` | `"true"` / `"false"` | FR, Math only |
| `CheckUnsimplifiedCoefficientInFraction` | `"true"` / `"false"` | FR, Math only |
| `ShuffleSetOfValues` | `"true"` / `"false"` | FR — Interval / Set of Values / Ordered Pairs only |
| `ShowPreviousStepAnswer` | `"true"` / `"false"` | FR |

`AnswersPerLine` capped at 4 is worth knowing — we set `MCAnswersPerLine` and
`FRAnswersPerLine` freely and have never hit it, but a 5-across layout is not
available.

**Not in their reference but real:** `Separator`, `MCAnswersPerLine`,
`FRAnswersPerLine`, `AnswerOrder`, `TextBoxSize`. We set all five (Separator on
51 questions). Treat FORMAT_B_SCHEMA.md §13 as authoritative for these.

---

## 5. `ExpressionServerOptions`

All switches are `true`/`false` and default `false`, except:

| Key | Allowed | Default |
|---|---|---|
| `UseTrignometricUnits` | `Radians`, `Degrees` | `Radians` |

Note the spelling — `Trignometric`, not `Trigonometric`. It is misspelled in the
model.

---

## 6. `FreeResponseTextBoxOptions` — defaults

Omit the whole block to accept every default; supply only what you change.

**Toggles**

| Key | Default | Key | Default |
|---|---|---|---|
| `RecognizeFunctions` | `true` | `RadicalsAllowed` | `true` |
| `VerticalScrollbar` | `true` | `ChildAcceptsParentValidCharacters` | `false` |
| `HorizontalScrollbar` | `true` | `ValidCharactersAllowedOnlyOnce` | `false` |
| `ExponentsAllowed` | `true` | `Disabled` | `false` |
| `FractionsAllowed` | `true` | | |

**Numbers**

| Key | Default | Key | Default |
|---|---|---|---|
| `BaseLength` | 115 | `ParenthesisMaximumObjects` | 20 |
| `FractionLength` | 50 | `ParenthesisMaximumNested` | 20 |
| `ExponentLength` | 50 | `LogBaseLength` | 50 |
| `RadicandLength` | 50 | `MaximumExponentLevel` | 3 |
| `RadicalIndexLength` | 3 | `MaximumFractionLevel` | 3 |
| `ExponentMaximumObjects` | 10 | `MaximumRootLevel` | 3 |
| `FractionMaximumObjects` | 10 | `RadicalMaximumObjects` | 15 |

### Allowed `Symbols` values

Each `Valid*Characters` group (`ValidBaseCharacters`, `ValidExponentCharacters`,
…) takes a `Characters` string plus a `Symbols` **array** — the only multi-select
field in the whole schema. Each group defaults to the standard set for its
position; supply one only to override it.

- **Brackets / structures:** `QPBrac`, `QSBrac`, `QPSBrac`, `QSPBrac`, `QCBrac`, `QABrac`, `QMod`, `QGrInt`, `QDashed`, `QMag`
- **Functions:** `QLn`, `QLog`, `QSin`, `QCos`, `QTan`, `QCsc`, `QSec`, `QCot`, `QSinP`, `QCosP`, `QTanP`, `QSecP`, `QCscP`, `QCotP`
- **Symbols:** `SymPlus`, `SymMinus`, `SymPlusOrMinus`, `SymLessThan`, `SymLessThanOrEqualTo`, `SymGreaterThan`, `SymGreaterThanOrEqualTo`, `SymNotEqualTo`, `SymPi`, `SymAlpha`, `SymBeta`, `SymGamma`, `SymTheta`, `SymLambda`, `SymMu`, `SymOmega`, `SymSigma`, `SymFi`, `SymSi`, `SymDegree`, `SymCross`, `SymDividedBy`, `SymDBar`, `SymNaturalNumbers`, `SymRealNumbers`, `SymIntegers`, `SymRationalNumbers`, `SymC`, `SymBelongsTo`, `SymOpenGreatestInteger`, `SymClosedGreatestInteger`, `SymIntersection`, `SymUnion`, `SymPipe`, `SymInfinite`, `SymPHat`, `SymXBar`, `SymMod`, `SymNegation`, `SymConjunction`, `SymDisjunction`, `SymImplies`, `SymCapitalANot`, `SymSmallVNot`, `SymCapitalVNot`

`SymPHat` and `SymXBar` matter for stats — p-hat and x-bar are typed answers in
proportion and mean questions.

---

## 7. Server rejection messages

Match a 400 against this list before guessing:

| Message | Cause |
|---|---|
| `Hint Content is required.` | `Hint` block present with empty/whitespace `Content` |
| `Solution Content is required.` | same, for `Solution` |
| `General Explain Error Content is required.` | same, for `GeneralExplainError` |
| `StepByStep Steps array cannot be empty.` | `StepByStep.Steps` is `null` or `[]` |
| `Tag <n> is not a defined tag type.` | any tag value other than `1` |
| `Tag 1 (TestOnly) is used more than once. Each tag must be unique.` | duplicate tag |
| `Accessible Value must be "true" or "false".` | bad `Details.Accessible.Value` |
| `An item with the same key has already been added. Key: 0` | duplicate or missing `Expressions[].Index` (see FORMAT_B_SCHEMA.md §6) |

**The general rule behind half of these:** a block that is *present* is
validated. Omit a tutor block entirely (or send `null`) rather than supplying it
empty. There is no such thing as a harmless empty block.

---

## 8. Structural rules worth enforcing in the validator

1. Every `Variables[].Set` row has the same number of columns.
2. Every `Expressions[].Index` is unique.
3. At least one answer per step; at least one with `CreditPercentage: 100`.
4. **At least one** 100%-credit answer carries `ShowAsCorrectAnswer: true`.
   Additional correct answers (alternate accepted forms) *may* keep it `false`
   — that's permission, not a requirement. Relevant to
   `hawkes-qb-tech-answers`, where a by-hand and a technology answer both score
   100 and only one needs to be the one shown.

   > Note the writer does **not** follow the "extras stay false" pattern for
   > free response: v2.11.28 deliberately sets `ShowAsCorrectAnswer` on *every*
   > correct FR answer, because the Hawkes UI reads `false` as "inherit the
   > prefix from the previous answer" and that produced duplicated prefixes in
   > multi-box steps. Both satisfy "at least one". Don't change the writer to
   > match the doc's example.
5. FR: every answer has ≥1 text box; every text box has `Value` and `Order`;
   `MathML` is required when `Evaluation` is `Math`.
6. All values are case-sensitive. Copy them exactly.

Items 1, 2 and 5 are already in `hawkes-beg-authoring-rules/scripts/validate_format_b.py`
(this skill's `scripts/validate_format_b.py` is a shim that runs it). Item 4 is not.

---

## 9. What their reference does *not* cover

Do not read its silence as permission:

- **No answer or step count limits are stated.** Ours are real: QB's max is
  10 answers / 6 text boxes per FR step, and the writer clamps and logs an error
  above that. One shape in the BEG4 library needs 32 FR answers and cannot be
  built this way.
- **No `Separator`**, though the field exists and we use it.
- **No `questionHeader` / `questionTemplate` / `stepByStepHeader`** equivalents.
- **No `frPattern`** — the multipleAnswers vs multipleTextBoxes collapse
  (FORMAT_B_SCHEMA.md §4) has no expression in their schema.
- **No graphing** — `Graphs` / `visuals` are absent; their bulk path supports
  only `MultipleChoice` and `FreeResponse` steps.
- **No slot for pipeline metadata.** `objectiveId`, `objective`, `field`,
  `gaise`, `realData`, `dataSource` drive the TOC, the coverage tracker and the
  Objective Manager. The only carrier on their side is `Details`, at 255
  characters per value.
- **No tolerance strategy.** `Tolerance` is documented as a range and nothing
  more. Setting it so all nine technologies and the table read-off are accepted
  without colliding with a distractor is `hawkes-qb-tech-answers`, and it stays
  our job.

---

## 10. Bulk upload — shape only

A bulk file is a JSON **array** of Format C questions:

```json
[ { "Name": "Question 1", ... }, { "Name": "Question 2", ... } ]
```

This is not something we author. Two things follow from it:

1. If the endpoint creates records server-side, it removes the seed-shape
   constraint that `Hawkes_QB_Batch_v0.1` exists to work around — the batch
   runner captures one seed per question shape because the writer's engine can
   trim surplus answer slots but cannot create missing ones. Confirm this with
   engineering before more work goes into the runner.

   > **NARROWED 2026-09-03.** "Cannot create missing ones" is true of exactly
   > one code path — `patchPayloadNativeSynthesis`'s MC main step, which does
   > `Math.min(qAnswers, slots)` and truncates. `multiStepMixed` MC, the
   > nativeSynthesis FR step and every SBS sub-step all grow the array. The
   > constraint that actually binds a batch is **step count**, not answer count.
   > See `BATCH_SAVE_MECHANISM.md` §3 — and §2 of the same file before writing
   > any runner, because a payload-only save commits no variable values.
2. Whatever the path, the content standards are unchanged. A bulk endpoint
   validates structure, not whether a distractor is plausible, an EE names the
   right quantity, or a table has an accessible caption.
