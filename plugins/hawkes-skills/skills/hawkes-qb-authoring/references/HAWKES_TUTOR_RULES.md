# Hawkes QB — Tutor Panel Rules

Reference for authoring the `hint`, `solution`, and `explainError` fields (and per-distractor SEEs) so they render correctly in the Hawkes student-facing Tutor panel.

Verified by direct testing in the Hawkes UI on April 30, 2026 against the BEG 4e Real Data Thread 2 questions and the `vlm_13_3_case2_writer.json` reference.

---

## 1. Core insight

**Hawkes does NOT auto-display the `questionStatement` field in the Tutor panel.** The Tutor panel (Hint / Learn / Solution / Explain Error tabs) shows ONLY what's inside the corresponding `hint`, `solution`, or `explainError` field.

Consequence: those fields must include enough context for the student to recall what the question was about. They cannot rely on Hawkes showing the question above them.

---

## 2. Visual layout in the Tutor panel

Every Tutor body (hint / solution / GEE) is split visually into two regions by a single horizontal divider line that Hawkes renders from the first `<br />\n<br />\n` it encounters:

```
┌─────────────────────────────────────────────┐
│  HEADER  (above the divider)                │
│  • "You were asked to [paraphrase]."        │
│  • scenario / data / table / image / cite   │
│    (NOT the verbatim question prompt)       │
├──────────── divider line ───────────────────┤
│  BODY  (below the divider)                  │
│  • hint text / worked solution / GEE body   │
└─────────────────────────────────────────────┘
```

For FR GEEs there is a second divider before the closing redirect line:

```
HEADER
──── divider ────
"The answer you submitted is incorrect. You may have made one of the following mistakes:"
[bullet list]
──── divider ────
"You may want to check your work and try again."
```

---

## 3. Separator semantics — critical

Hawkes treats three different `<br>` patterns differently:

| Token | Renders as | Use for |
|---|---|---|
| `<br />\n<br />\n` (with newlines) | **Visual horizontal divider line** | Major section boundaries only |
| `<br /><br />` (no newlines) | Paragraph break, no line | Spacing between paragraphs inside a section |
| `<br />` | Line break inside a paragraph | Soft line breaks |

In code, use named constants to keep this honest:

```python
SEP      = "<br />\n<br />\n"   # divider — renders as visual line
SEP_PARA = "<br /><br />"       # plain paragraph break
```

**Rule of thumb:** every `SEP` you place is a visible horizontal line. Every other paragraph break uses `SEP_PARA`. Inside the body content (the part below the header divider), use `SEP_PARA` between paragraphs unless you specifically want another visible line.

---

## 4. The "You were asked to..." paraphrase

The first line of every Hint, Solution, and explainError is a short paraphrase of what the student was asked, prefixed with "You were asked to". This:

- Recaps the question concisely (the asked-to phrase IS the question recap)
- Means the verbatim question prompt does NOT need to be repeated below it
- Lowercases the first verb of the task ("find", "determine", "compute", "interpret"...)

Format: `"You were asked to <verb-the-task>."`

Examples:
- "You were asked to determine which measure of center better represents the income of a typical Texas household, and why."
- "You were asked to find the probability that the sample mean of 50 Texas households exceeds $130,000."
- "You were asked to interpret the probability you computed in Part 1."
- "You were asked to find the lower bound of the 95% confidence interval for the mean Harris County one-way commute time."

For multi-step questions, each step gets its OWN asked-to phrase reflecting what that specific step asked — not the thread's overall goal.

**Say "Part", not "Step", in anything the student reads.** Write "the probability you computed in **Part 1**", never "Step 1" — QB numbers the steps in its own chrome, and the two words together confuse students. See `ANATOMY.md` §13 and `review_rubric.md` §9 (carried by `copy_all` item 20). The word "step" is still correct when describing the JSON structure — `steps[]`, `make_step(n=1)`, an SBS sub-step — because that is authoring vocabulary, not student-facing prose. Related: never hand-type a step label such as `<strong>Step 1.</strong>` at the start of an `instruction`; QB labels them automatically (`ANATOMY.md`, STANDARDS_LOG).

---

## 5. Header context

After the asked-to paraphrase, the header may include the scenario context the student needs to work the problem: the dataset, table, image, citation, etc. **Do NOT include the verbatim question prompt** — the asked-to phrase already covered it, and repeating it makes the tutor body look duplicative.

### Single-step questions
- `questionStatement` field = scenario + verbatim question prompt
- Tutor body header context = scenario only (no verbatim question prompt)
- Pass these as separate values: full `qstm` to the question, `tutor_context` (which is `qstm` minus the question prompt) to the tutor builders

### Multi-step questions
- `questionHeader` field at the top level = thread scenario (used by Hawkes in the question display)
- `step.questionStatement` = the actual question for that step
- Tutor body header context = `questionHeader` (the thread scenario)
- Step prompt is NOT duplicated in the tutor body header — asked-to covers it

### GEE header closer — `<br />&nbsp;` (editor standard, 2026-07-31)

In the **GEE** (`steps[].explainError`) the header ends with `<br />&nbsp;`
right before the divider:

```
You were asked to …<context, table/image included><br />&nbsp;
──── divider ────
"The answer you submitted is not correct."
```

The `&nbsp;` occupies the trailing line so the renderer keeps a blank line
between the restated question and the sentence that follows; without it the two
run together. Editors add this by hand when it's missing.

Applies to the GEE header only. Hint and Solution headers keep their current
form until an editor says otherwise.

---

## 6. Body content

### Hint
The hint body — guidance on how to approach the problem without giving away the answer.

### Solution
Worked solution showing how to arrive at the correct answer. Inside the body, use `SEP_PARA` between paragraphs and single `<br />` for line breaks within calculation blocks. Centered formulas: `<p class="text-center">...</p>` or `<div style="text-align:center;margin:0.5em 0;">...</div>`.

### GEE (General Explain Error) — Multiple Choice
A single line: `"The answer you submitted is not correct."`

That's it. The asked-to paraphrase above the divider gives the recap; the per-distractor SEE (if present) gives the diagnosis.

### GEE (General Explain Error) — Free Response
Three sections separated by two dividers:

```
[asked-to + context]
─── divider ───
"The answer you submitted is incorrect. You may have made one of the following mistakes:"
[bullet list of common mistakes]
─── divider ───
"You may want to check your work and try again."
```

The bullets describe common mistakes generically (no value reveals). The bullet list uses standard `<ul><li>...</li></ul>` HTML.

**Real list markup everywhere, not just here** (editor standard, 2026-07-31):
`<ol><li>…</li></ol>` for numbered/sequenced lists, `<ul><li>…</li></ul>` for
bullets. Never `&bull;` / `&#8226;` / `•`, never a leading `-` before `<br />`,
never hand-typed `1.` / `2.` lines separated by `<br />` — in any field, stem
included.

---

## 7. Per-distractor SEE (Specific Explain Error)

Shown inline next to the wrong answer the student selected. Hawkes renders the SEE alongside (NOT above) the main GEE, so the SEE does not need its own asked-to or context — those are already in the GEE above.

Structure (no major dividers inside, just paragraph breaks):

```python
def see(diagnosis: str) -> str:
    return (
        f"The answer you submitted is incorrect.{SEP_PARA}"
        f"{diagnosis}{SEP_PARA}"
        f"You may want to check your work and try again."
    )
```

Diagnosis text is short (1–2 sentences) and DIAGNOSES the misconception, not the calculation:
- ✅ "It appears you are applying the Law of Large Numbers to the wrong question. The LLN concerns convergence of a sample mean to the population mean — not which summary is best for describing a typical value in a skewed distribution."
- ❌ "The correct answer is the median, $78,500." (reveals value, doesn't diagnose)

---

## 8. Images

Embedded images use `max-width:75%` (NOT 100%) so they don't dominate the tutor panel:

```html
<p style="text-align:center;">
  <img src="..." alt="..." style="max-width:75%;height:auto;"/>
</p>
```

Apply this to images in BOTH the `questionStatement` field and the `tutor_context` (since the same image typically appears in both).

Always include a meaningful `alt` attribute on the wrapper `<img>` for WCAG compliance.

---

## 9. Code skeleton (Python)

```python
SEP      = "<br />\n<br />\n"
SEP_PARA = "<br /><br />"
GEE_REDIRECT = "You may want to check your work and try again."


def _tutor_header(asked_to: str, context: str | None = None) -> str:
    if context:
        return f"{asked_to}{SEP_PARA}{context}"
    return asked_to


def see(diagnosis: str) -> str:
    return (
        f"The answer you submitted is incorrect.{SEP_PARA}"
        f"{diagnosis}{SEP_PARA}"
        f"You may want to check your work and try again."
    )


def hint(asked_to, body, context=None):
    return f"{_tutor_header(asked_to, context)}{SEP}{body}"


def solution(asked_to, body, context=None):
    return f"{_tutor_header(asked_to, context)}{SEP}{body}"


def gee_mc(asked_to, context=None):
    return (f"{_tutor_header(asked_to, context)}{SEP}"
            f"The answer you submitted is not correct.")


def gee_fr(asked_to, bullets_html, context=None, redirect=GEE_REDIRECT):
    return (
        f"{_tutor_header(asked_to, context)}{SEP}"
        f"The answer you submitted is incorrect. You may have made one of "
        f"the following mistakes:{SEP_PARA}"
        f"{bullets_html}{SEP}"
        f"{redirect}"
    )
```

---

## 10. Worked example — single-step MC

Question: Q1 (BEG 4e 3.1.TH2) — mean vs. median for Texas household income.

```python
# The full question shown to the student in the question area
qstm = (
    "The U.S. Census Bureau's ACS publishes detailed statistics on "
    "household incomes... [scenario]"
    f"{SEP_PARA}"
    "<table>...income statistics...</table>"
    f"{SEP_PARA}"
    "The histogram below shows the distribution..."
    f"{SEP_PARA}"
    f'<p style="text-align:center;"><img src="..." alt="..." '
    'style="max-width:75%;height:auto;"/></p>'
    f"{SEP_PARA}"
    + CITE_INCOME
    + f"{SEP_PARA}"
    + "Which measure of center better represents the income of a typical "
      "Texas household, and why?"
)

# Just the scenario context — what's shown in the tutor panel
# (everything in qstm EXCEPT the final "Which measure..." prompt)
tutor_context = (
    "The U.S. Census Bureau's ACS publishes detailed statistics on "
    "household incomes... [scenario]"
    f"{SEP_PARA}"
    "<table>...income statistics...</table>"
    f"{SEP_PARA}"
    "The histogram below shows the distribution..."
    f"{SEP_PARA}"
    f'<p style="text-align:center;"><img src="..." alt="..." '
    'style="max-width:75%;height:auto;"/></p>'
    f"{SEP_PARA}"
    + CITE_INCOME
)

asked_to = ("You were asked to determine which measure of center better "
            "represents the income of a typical Texas household, and why.")

step["questionStatement"] = qstm
step["hint"]         = hint(asked_to, hint_body,        context=tutor_context)
step["solution"]     = solution(asked_to, solution_body, context=tutor_context)
step["explainError"] = gee_mc(asked_to,                  context=tutor_context)
```

---

## 11. Worked example — multi-step (FR + MC)

Question: Q3 (BEG 4e 7.2.TH2) — Step 1 FR (find probability) + Step 2 MC (interpret).

```python
# Thread scenario shown above each step's question
header = (
    "Based on the U.S. Census ACS, Texas household income has mean ≈ $110,000 "
    "and standard deviation ≈ $113,000..."
    f"{SEP_PARA}"
    "Suppose a researcher takes a random sample of 50 Texas households..."
    f"{SEP_PARA}"
    + CITE_INCOME
)

# Step 1: FR — find probability
step1 = make_step(
    n=1, total=2,
    prompt="Find the probability that the sample mean exceeds $130,000. "
           "Round your answer to four decimal places.",
    answer_type="freeResponse",
    answers=[...],
    asked_to=("You were asked to find the probability that the sample mean "
              "of 50 Texas households exceeds $130,000."),
    hint_body=...,
    solution_body=...,
    gee_bullets_html=bullets([...common mistakes...]),
    question_header=header,   # ← thread scenario goes here
)

# Step 2: MC — interpret
step2 = make_step(
    n=2, total=2,
    prompt="Which statement correctly interprets the probability you "
           "computed in Part 1?",
    answer_type="multipleChoice",
    answers=[...],
    asked_to="You were asked to interpret the probability you computed in Part 1.",
    hint_body=...,
    solution_body=...,
    question_header=header,   # ← same thread scenario
)
```

The step's `prompt` (its actual question) goes into `step.questionStatement` for the question display, but is NOT included in the tutor body — only the `question_header` (thread scenario) and the `asked_to` paraphrase appear above the tutor divider.

---

## 12. Common mistakes (things I got wrong before getting it right)

1. **Assumed Hawkes auto-displays `questionStatement` in the Tutor panel.** False. The Tutor panel only shows what's in the hint/solution/explainError fields.
2. **Used `SEP` for every paragraph break.** This made every paragraph in the body render as a separate visually-divided section. Use `SEP_PARA` for paragraph breaks within a section; reserve `SEP` for true section boundaries.
3. **Used a generic "You were asked to answer the following question." prefix and then dumped the verbatim question.** Reference convention is a SHORT paraphrase that recaps the task — not a generic prefix followed by a verbatim repeat.
4. **Repeated the verbatim question prompt below the asked-to paraphrase.** Redundant. The asked-to phrase IS the question recap.
5. **For multi-step, included `step.questionStatement` in the tutor body header.** Same problem — the asked-to phrase covers the question. Only `questionHeader` (thread scenario) belongs in the context.
6. **Embedded images at `max-width:100%`.** Too big in the tutor panel. Use `max-width:75%`.

---

## 13. Final checklist for a new question

Before calling a writer JSON done, verify:

- [ ] Every Hint, Solution, and explainError starts with `"You were asked to ..."`
- [ ] The asked-to phrase is a paraphrase, not a generic prefix + verbatim Q
- [ ] The verbatim question prompt is NOT in the tutor body (only in `questionStatement`)
- [ ] The scenario / table / image / citation IS in the tutor body header (above the divider)
- [ ] For multi-step: `questionHeader` (thread scenario) is the context, NOT `step.questionStatement`
- [ ] Hint / Solution / MC GEE each have exactly **1** divider (`<br />\n<br />\n`)
- [ ] FR GEE has exactly **2** dividers (one before body, one before redirect)
- [ ] No internal `SEP` inside body content — use `SEP_PARA` for paragraph spacing
- [ ] Embedded images use `max-width:75%`, have `alt` attributes
- [ ] Every GEE header ends with `<br />&nbsp;` before its divider
- [ ] Every list uses `<ol><li>` / `<ul><li>` — no `&bull;`, `•`, `-`+`<br />`, or hand-numbered lines
- [ ] FR GEE bullets describe mistakes generically (no value reveals)
- [ ] Per-distractor SEEs diagnose the misconception (no value reveals)


## A Solution must end with a full stop (reviewer, 2.1.RD2, 2026-09-09)

The last thing a Solution renders is punctuated: `Therefore, the answer is
"@Expression[3]".` A Solution that ends on a bare value, a trailing `<br />`, a
blank line or an unpunctuated closing quote is a finding.

Note what this is NOT. Whether a Solution carries a "Therefore, the correct
answer is …" closer at all is an editorial judgment call and stays one — Elite
cut it from 6.2.CQ2, the 6.4.RD5 reviewer asked for it, and the registry keeps
that as `solution-closer`, an advisory NOTE. This rule is only the punctuation
on whatever the Solution does end with.

A check has to RESOLVE `@Expression` and `@Variable` references before reading
the last character: 101 Solutions in BEG4 end on a reference, and most of those
variable cells carry the period themselves. Resolved, 14 in 11 files are real.
An expression never supplies one — its value is LaTeX.
