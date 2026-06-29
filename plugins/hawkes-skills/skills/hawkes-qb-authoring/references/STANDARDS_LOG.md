# Standards & Feedback Log

A running record of the standards that govern question generation in this toolkit, organized chronologically by source. When a rule shows up in `ANATOMY.md`, `EXAMPLES.md`, or `AI_PROMPT.md`, it traces back to one of the entries here.

Use this doc to:
- Understand WHY a rule exists (not just WHAT the rule is)
- Onboard new SMEs and curriculum specialists
- Trace which feedback drove which change

---

## Apr 28, 2026 — Rebecca Johnson, Senior SME (15 years), VLM2 13.2 Case 2 review

Source: review of the Sports Banquet rebuild (the first fully tool-generated rebuild that was sent to her after the v3 captures).

### Standards established

#### 1. No italics or bolding without explicit AC instruction

> *"We would prefer that no italics or bolding be used unless somehow explicitly asked for in the provided Acceptance Criteria."*

**Where it applies:** all question content — `questionStatement`, `instruction`, `hint`, `solution`, `explainError`.

**Exceptions:** the bolded final answer at the end of `solution` (e.g., `SD = <strong>1,250</strong>`); explicit AC instructions like "bold this term."

**Where encoded:** `ANATOMY.md` (Formatting standards section) · `EXAMPLES.md` ("don't" list) · `AI_PROMPT.md` (DO NOT section)

#### 2. Standalone calculations must be centered

> *"Calculations not included as part of sentences should be centered."*

**Implementation:** wrap standalone math in `<div style="text-align:center;">…</div>`. Embedded math (part of a sentence) stays inline.

**Where encoded:** `ANATOMY.md` (Formatting standards section #2) · `EXAMPLES.md` (don't list) · `AI_PROMPT.md` (DO NOT section)

#### 3. Numbers should use ExpressionBuilder

> *"Although there are some exceptions to this, numbers should be in ExpressionBuilder even if they are not variables."*

**Implementation:** prefer `<expression>` rendering over raw HTML text for numeric values — even literals. Some inline integers in prose are exceptions; default to ExpressionBuilder when in doubt.

**Where encoded:** `ANATOMY.md` (Formatting standards section #3)

#### 4. SBS instructions do NOT open with "Step N."

> *"The question statements of each SBS screen do not need to begin with 'Step 1.'"*

**Scope:** universal — applies to ALL new questions, including CB rebuilds. Even when the original CB question had "Step 1." formatting, **drop it** in the rebuild. QB labels the steps automatically.

**Why this matters:** the CB rebuilds shipped before this date (VLM2 13.2/13.3 cases 2-5) all opened SBS with `<strong>Step 1.</strong>` because the originals did. That convention is now retired.

**Where encoded:** `ANATOMY.md` (Formatting standards section #4 + voice description) · `EXAMPLES.md` (all 3 examples cleaned + don't list) · `AI_PROMPT.md` (DO NOT section + verification checklist)

#### 5. Named references must be preserved exactly

> *"The AC for SBS4 said: 'Provide the completed Pairwise Comparison Grid for Banquet Cuisine table.' Instead of providing the table that is titled 'Pairwise Comparison Grid for Banquet Cuisine,' the SBS wording says 'see the grid in the previous step.' But the table used in the previous step is not the same as the one we wanted shown in this step."*

**Implementation:** if the AC mentions a specific table, figure, or grid by name, the generated content MUST use that exact name. Do NOT substitute generic phrasing. If the AC names something but doesn't provide its content, STOP and ASK.

**Why this matters:** this is the most operationally important rule from this round of feedback. The AI substituted a generic reference when the AC explicitly named a specific element, and the wrong table was shown to students. SMEs cannot reliably catch this on review without comparing to the original AC.

**Where encoded:** `ANATOMY.md` (Formatting standards section #5) · `EXAMPLES.md` (don't list) · `AI_PROMPT.md` (DO NOT section)

#### 6. Explain Errors must be sourced explicitly

> *"No Explain Errors were created; can we include that information for question creation in the future? In this case, they would be copied from the existing code-based questions, so nothing was mentioned about them in the provided Acceptance Criteria."*

**Implementation:** the AI must NOT silently skip Explain Errors. If the AC doesn't specify EE wording or its source, the AI ASKS before generating:

> *"The AC doesn't specify Explain Errors. For CB rebuilds, EE typically comes from the existing CB. For new AC questions, the AC should provide them. How should I source the EE for this question?"*

**Where encoded:** `AI_PROMPT.md` (DO NOT section + field completeness section [g])

### Things flagged but NOT encoded as automated rules

These are SME-review responsibilities, not AI rules:

- **Wording preferences** that don't violate AC: minor stylistic edits SMEs make based on preference. Not an AI failure mode; expected SME proofing work.
- **Solution wording precision** that involves variables: harder for SME proofers to catch. Currently relies on the SME comparing against the original CB. Future improvement opportunity, not an immediate rule.
- **Iteration verification**: Rebecca confirmed iterations matched the original CB correctly. No change needed — current pipeline works.

---

## Jun 29, 2026 — SD-to-mean ratio for normal models

### Standard established

#### 7. SD ≤ one-third of the mean (non-negative quantities)
When a normal model describes a quantity that cannot be negative (time, weight, counts,
prices, vitals, scores), choose/iterate μ and σ so **σ ≤ μ/3**. Then 0 lies ≥ 3 SD below
the mean and P(X<0) = Φ(−μ/σ) is negligible (~0.13% at μ/3, ~2.3% at μ/2, ~16% at μ).
Exempt quantities that can legitimately be negative (investment returns, temperature
changes, z-scores) and pure standard-normal (z) drills. Cited real data may exceed the
ratio — flag for the SME rather than distorting the source. Enforced on the review side
by qb-question-review (`scripts/sd_ratio_check.py`); see also hawkes-beg-authoring-rules
§8 and hawkes-interactive-html.

## How to use this log

When you encounter conflicting feedback or an unclear rule, find the entry that established it. The verbatim quote tells you what the SME actually said; the implementation note tells you how it was encoded; the "where encoded" lines tell you which docs to update if the rule changes.

When new feedback comes in, add a new dated section. Don't edit old entries — add a "supersedes" note to old standards if a newer one replaces them.

---

## Future standards to confirm

These are open questions that haven't been raised in feedback yet but may need clarification:

- **Bolding of variable-substituted candidate names** in MC questions (e.g., `<strong>@Variable.var[A]</strong>`). Currently used in shipped questions; may or may not fall under Rule #1's "no bolding" prohibition.
- **Inline math vs. ExpressionBuilder threshold**: where exactly does "exception for inline integers" apply? Currently judged case by case.
- **Solution voice consistency** between original CB wording and rebuild: Rebecca noted "minor wording changes" between original and rebuild that should be SME-caught. Whether to add automatic exact-match validation is an open question.
