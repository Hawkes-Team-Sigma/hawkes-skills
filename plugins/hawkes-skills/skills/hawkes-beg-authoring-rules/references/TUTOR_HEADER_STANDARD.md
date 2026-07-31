# Tutor Header Standard (ENFORCED)

This is the rule that kept getting missed by hand. It is now enforced by
`validate_format_b.py` — a build that breaks it **fails validation** and is not
shipped. Add this section to `references/HAWKES_TUTOR_RULES.md` (or SKILL.md) and
replace the old `scripts/validate_format_b.py` with the upgraded one.

## The rule

A tutor field is split into a **Header** (above the first divider) and a **Body**
(below it). The divider is the first `<br />\n<br />\n` (two `<br>` with a real
newline between them).

**GEE (step `explainError`), Hint, Solution, and SBS step header** — the Header
must:

1. Start with `"You were asked to <task>"` (a short paraphrase of the question,
   lowercased first verb).
2. Then carry the **full question context the student needs — including any data
   table and any graph/image** — joined with single `<br />` or `<br /><br />`
   breaks so it all stays *above* the divider.
3. The single `<br />\n<br />\n` divider comes **only** between this Header and
   the explanation Body. Everything before it — graph/table included — is the
   Header.

Do **not** put the graph/table below the divider. If it renders in the body, the
Header/Body split was placed too early (a `<br />\n<br />\n` was used before the
graph instead of a single break).

### GEE header closer — `<br />&nbsp;` (QB editors, 2026-07-31)

The **GEE** (`steps[].explainError`) Header ends with `<br />&nbsp;` immediately
before the divider:

```
You were asked to …<full restatement, graph/table included><br />&nbsp;<br />
<br />
<body>
```

The `&nbsp;` gives the trailing line content, so the renderer keeps a visible
blank line between the restated question and the sentence below it. Without it
the spacing collapses and the GEE reads as one block — editors add it by hand.

Scope is the GEE only; the editor did not call out Hint or Solution headers, so
those keep their current form. Do not put the `&nbsp;` *after* the divider — it
belongs in the Header, at the very end of the restatement.

**Per-distractor EE** (a wrong MC answer's `explainError`) — the opposite:

1. **No** `"You were asked to"` header.
2. **No** graph/table (it is already shown above in the GEE).
3. State the misconception briefly (start with `"Remember that ..."`) and end
   with `"You may want to check your work and try again."`
4. That closing redirect goes **on its own line**, preceded by the
   `<br />\n<br />\n` divider:

   ```
   Remember that the median is the middle value of the ordered data.<br />
   <br />
   You may want to check your work and try again.
   ```

   Not run on after the misconception sentence, and not a single `<br />` or a
   `<br /><br />`. A per-distractor EE has no Header/Body split, so this divider
   costs nothing structurally — it is pure formatting.

   **The GEE is different.** Its divider count is fixed by the Header/Body
   standard: one for MC, two for FR (the second being exactly this redirect).
   Adding a divider to an MC GEE to match this rule would break that one.

## Why it breaks if you get the separator wrong

The writer makes the **first** `<br />\n<br />\n` the Header/Body divider. So:

- Single break `<br />` (or `<br /><br />` with no newline) = stays in the same
  region. Use these *inside* the Header to keep the graph/table up top.
- `<br />\n<br />\n` = the divider. Use it **once**, right before the body.

## Enforced checks (validate_format_b.py)

- ERROR — GEE/Hint/Solution/SBS-header Header does not start with `You were
  asked to`.
- ERROR — the field has no divider at all (Header would render blank).
- ERROR — the question shows a graph/table but it is missing from the Header
  (i.e. it leaked into the body).
- ERROR — a per-distractor EE uses the `You were asked to` header, or repeats the
  graph/table.
- WARN — a per-distractor EE does not end with `... try again.`
- ERROR — a GEE Header does not end with `<br />&nbsp;` before the divider.
- ERROR — a per-distractor EE runs its "You may want to ..." redirect on
  without the `<br />\n<br />\n` divider in front of it.
- ERROR — any field uses a fake list marker (`&bull;`, `&#8226;`, `&#x2022;`,
  `•`, `-`+`<br />`, or hand-numbered `1.` / `2.` lines) instead of
  `<ol><li>` / `<ul><li>`. Variable columns are scanned too.

Run before every delivery: `python validate_format_b.py question.json`

## The restatement itself must not contain a divider (SME 6.1.CQ8)

The whole problem — statement, question, and any reminder — belongs in the first
prompt box (the Header); only the Hint/Solution/GEE verbiage belongs in the
second (the Body). Because the writer splits on the **first** `<br />\n<br />\n`,
a stray divider *inside* the restatement splits the problem across both boxes —
the exact defect flagged in 6.1.CQ8, where the setup landed half in the prompt
box and half in the answer box. Inside the restatement use single `<br />`
breaks only; spend the one `<br />\n<br />\n` divider solely between the full
restatement and the body.

## Multi-step (multiStepMixed) addendum

In a 2+ step question the shared scenario and graph/table live in the top-level
`questionHeader` (rendered above every step). That does NOT exempt the steps:
**each step's GEE/Hint/Solution header must still open with `You were asked to …`
and carry the full statement + graph/table**, exactly like a single-step item.
The graph therefore appears in both `questionHeader` (question display) and in
every step's tutor header (tutor panel).

`validate_format_b.py` now enforces this: it accepts
`_writerMode: "multiStepMixed"`, treats `questionHeader` as a graph/table source,
and flags any step whose tutor header is missing the shared graph/table.
