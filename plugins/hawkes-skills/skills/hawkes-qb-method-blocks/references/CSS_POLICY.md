# Inline CSS & interactive elements in QB question content — the policy

**Status: engineering ruling, 2026-07-27 (via Jeff Shirley). Binding on all
BEG/DBS/CLC question authoring.** This file is the single source of truth; the
`hawkes-qb-*` and `qb-question-review` skills point here.

---

## 1. Engineering's position

Inline CSS in question content is **not an officially supported path**.

- It renders, but **quality control and upkeep stay with the authoring team.**
- If a future platform change breaks a question's custom styling, fixing the
  question content is a **content** task, not an engineering bug.
- Bugs caused by custom CSS route to content, not engineering. Engineering is not
  responsible for issues that platform changes cause in these questions.
- Verifying print and export behaviour is **part of our QC for every question
  that uses it.**

Use at your own risk, mileage may vary. If we want a properly supported version
of this, that is a **feature request to file** — not something to assume.

### Two corrections to what we previously believed

1. **CSS does not "survive the sanitizer" as a guarantee.** The filtering that
   lets it through is **CKEditor config in the QB editor**, not a server-side
   promise. **Nothing on the server strips or protects CSS today** — and that can
   change as data-sanitization work evolves. Do **not** build a large content
   library on the assumption that pass-through is permanent.
2. **Global CSS is mid-migration, Bootstrap 4 → 5.** "Renders fine today" is the
   weakest guarantee available right now.

---

## 2. THE HARD RULE

> **CSS may enhance content, never gate it.**
> The default, no-interaction state must show **everything a student needs to
> answer.** Reveal is emphasis, not a gate.

Practical consequence — **no interactive/reveal markup in any pre-answer field**:

| Field | Reveal allowed? |
|---|---|
| `questionStatement`, `questionHeader`, `steps[].questionStatement`, `directions`, `questionTemplate`, answer-choice text | **NO** |
| `solution`, `stepByStep[].instruction`, `hint`, `explainError`, tutor | Yes, with the guardrails below |

**Watch the variable channel.** A `<style>` block or a collapse can reach the stem
through `@Variable.var[X]`. Resolve every variable a pre-answer field references
before you conclude the stem is clean. This is how three deployed questions ended
up with 45–50 `<style>` blocks in their stems undetected.

**Watch the mirror fields.** `questionHeader` and `steps[0].questionTemplate` are
usually byte-for-byte copies of the stem, so a widget exists in 2–3 copies per
question. Any fix must touch every copy or the CSS and markup drift apart.

---

## 3. Print and export — and WHICH FIELDS they touch

**Read this before assuming a widget has export exposure.** Print and export cover
**student-facing question content only**. Tutor fields render on the tutor page and
**do not print and do not go to Word export.**

| Field | Paper test print | Word export |
|---|---|---|
| `questionStatement`, `questionHeader`, `questionTemplate`, `steps[].questionStatement`, `directions`, answer-choice text | **YES** | **YES** |
| `solution`, `stepByStep[].instruction`, `hint`, `explainError`, GEE | **no** | **no** |

Consequence: **the print/export rules below bind on the stem, not on the tutor.**
A 9-tool tab widget or a collapse in a Solution has **no** print or export
exposure. The reasons to keep it guardrail-clean are different ones — on-screen
class collisions with the portal's global CSS (mid Bootstrap 4 → 5 migration), the
possibility of server-side sanitization arriving later, and the ongoing
maintenance liability. Those are real, but they are not print bugs.

Where print and export **do** bind — the stem — the rules are absolute, because a
gated stem is unanswerable on paper and mangled in Word.

### Word export
- **Drops CSS entirely.**
- **Flattens inline SVG to a static image.**
- **Click-to-reveal content exports in raw markup order** — every panel of a
  9-tool tab widget dumps sequentially.
- **A `<style>` block can appear as visible text in the document.**

### Paper test print
- **Renders the default (unrevealed) state.** Anything hidden until click is
  hidden on paper — **unless** an `@media print` block force-shows it.

### `@media print` — what it does and does not do

```css
@media print {
  .qbx-mywidget .qbx-body { display:block !important; }
  .qbx-mywidget .qbx-toggle { display:none !important; }
}
```

- ✅ **Required on any stem-resident reveal.** It **does** rescue the paper-test
  print case.
- ❌ It does **nothing** for Word export, because Word drops all CSS before any
  media query is considered. **Never claim `@media print` makes a reveal
  "Word-safe."**
- ➖ **On a tutor-field widget it is harmless but inert** — tutor content never
  prints and never exports. Keep it (cheap insurance if a field ever becomes
  printable) but do not treat its absence as a defect in a Solution / SBS / hint /
  explainError widget.

The only thing that makes stem content Word-safe is **not hiding it in the first
place** — or shipping a visible text equivalent alongside it.

---

## 4. Guardrails — required if you proceed

| # | Rule |
|---|---|
| **G1** | Wrap each interactive element in a **container div with a prefixed class** (e.g. `qbx-reveal-card`). **Every selector** in the style block must start with that container class. |
| **G2** | **Prefix every class you create with `qbx-`.** Never reuse Bootstrap or portal names: `card`, `btn`, `badge`, `collapse`, `fade`, `show`, `active`, `hidden`, `d-none`. Derived names (`collapse-label`, `collapse-content`) are also out — use `qbx-toggle` / `qbx-body`. |
| **G3** | **No bare tag selectors** (`p`, `div`, `img`), no `*`, no `html` / `body` / `:root`, no `:has()`. Qualify tags with the container: `.qbx-tbl table` not `table`. |
| **G4** | **Prefix `@keyframes` names too** (`qbx-fade-in`). Keyframe names are global to the page. |
| **G5** | **Keep everything inside your container.** No `position: fixed`, no large `z-index`, `max-width: 100%` on visuals. (`position: sticky` inside the container is fine.) |
| **G6** | **No `@import`** and **no external `url()`** references — fonts, images, anything. Everything self-contained; `url(data:...)` is fine. |
| **G7** | **Avoid `!important`.** If you need it to win, the selector scoping is wrong. |
| **G8** | **Don't attach styling to `qml_*` or `hotword` classes** — the print pipeline strips or disables those. |
| **G9** | **Test every new pattern in four places** (see §5). |

### Class-naming template

```
qbx-<widget><-instance>        container   e.g.  qbx-tabs-63qrt
qbx-toggle                    the clickable label
qbx-body                      the revealed region
qbx-ico-open / qbx-ico-closed  the caret glyphs
qbx-tab / qbx-panel           tab bar + panels
qbx-<name>                    everything else you invent
```

Platform-owned classes you must **leave alone**: `btn`, `btn-default`,
`data-table`, `qml_*`, `hotword`, `QGraphContainer`.

---

## 5. The four-place test — per pattern AND per question

Not optional, and not just for new patterns. Every question that uses custom CSS
gets all four before it goes to SME:

1. **Student view** — does it render and behave?
2. **Paper test print preview** — is everything answer-relevant on the page?
3. **Word export** — no leaked `<style>` text, no duplicated panels, no orphan
   toggles or checkboxes with nothing to expand, SVG flattened correctly?
4. **Styles disabled entirely** — is the question still answerable? (Fastest
   proxy for "the platform changed under us.")

Record the four checks in the question's review notes. A question that has not
had all four is not ready for SME review.

---

## 6. Known-bad patterns — do not ship these

| Pattern | Why |
|---|---|
| `<details>` / `<summary>` **in a stem** | Does **not survive Word export** and prints **closed** on paper, so anything inside it is lost from student-facing content. (In a **tutor** field it is fine and in fact the cleanest option available — see §6a.) |
| Reveal or tab holding the data table / figure / values in a **stem** | Violates the hard rule. |
| Illustrator SVG exports whose fills live in a `<style>` block (`.st0`…`.stNN`) | Generic, unprefixed, collide with every other copy on the page, and the fills vanish if the Word exporter fails to flatten the SVG. Put fills on the elements as presentation attributes. |
| Nesting one interactive widget inside another | Does not render for students. |
| `<style>` block in an answer-choice field | Catastrophic — never do it. |
| `@media print` cited as Word-export protection | False. See §3. |

---

## 6a. `<details>` in a tutor field — the LOWEST-risk reveal available

Verified on the live student view 2026-07-27 (`BEG 3e 3.2.PCN2`): a `<details>` /
`<summary>` in a Solution **renders and works normally for students.** The earlier
house note that it was "stripped" referred to the **export** pipeline, not the
student renderer.

Why it is the safest option in `solution` / `stepByStep` / `hint` / `explainError`:

- **It is native HTML, not CSS.** Engineering's ruling governs *inline CSS*. A
  built-in browser element is outside it — no `<style>` block, no selectors, no
  class names. Guardrails G1–G8 do not even apply.
- **Nothing to collide with** during the Bootstrap 4 → 5 migration.
- **No sanitizer exposure** — there is no CSS for a future server-side filter to
  strip.
- **Nothing can leak as visible text** into a Word document, because there is no
  style block.

Its one weakness — it does not survive Word export and prints closed — is
irrelevant in tutor fields, which never print or export. That is precisely why the
constraint is *tutor only*.

Reference implementation: the 14 BEG3 Ch1/Ch3 PCN questions. `BEG 3e 3.2.PCN2` uses
seven of them across Solution, feedback and Step-By-Step with **zero style blocks
and zero custom classes** in the whole question. Leave them as built.

> Still subject to the one open question: whether engineering accepts hidden tutor
> content *at all*. If the answer is no, `<details>` is caught by that too, along
> with every checkbox collapse and the 9-tool widget.

## 7. Audit trail

The 2026-07-27 sweep of `QB-source` (918 writer JSONs) found:

- **1** question gating pre-answer content (`BEG_4e_3_2_RD1_v1`) — fixed by
  removing the stem collapses entirely.
- **153** questions needing guardrail rework; interaction correctly confined to
  post-answer fields in all of them.
- **317** questions with inline `style=` attributes only — no exposure.
- **Zero** instances of `@import`, `:has()`, `position:fixed`, external `url()`,
  `z-index >= 1000`, universal/`:root` selectors, or styling on `qml_*` /
  `hotword`.
- **133 of 154** affected questions come from **three helper functions in two
  scripts** (`method_blocks.py` `collapsible()` / `tech_tabs()` /
  `normal_table()`+`table_highlight()`, and `solm_widget.py`
  `scard()`/`solm_tech_only()`/`solm()`). Fix the generators, then re-emit.

Worklist: `QB_CSS_Remediation_Worklist.xlsx` (repo root).
