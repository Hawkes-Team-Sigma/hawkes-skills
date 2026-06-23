---
name: hawkes-qb-method-blocks
description: >
  Build the "how to find the value" method block for a Hawkes QB question whose
  solution or Step-By-Step shows a lookup — area under the normal curve, a
  probability, a cumulative/critical value. ALWAYS use this when a BEG/DBS/CLC
  stats question needs to show the table method, the technology method, or both.
  It pins the house standard: ask the author "table instructions, technology, or
  both"; then emit the proven HTML — a scrollable standard-normal table (with
  textbook-style row/column/intersection highlighting in the solution), TI-84 /
  Excel / Desmos formula-bar cards, and the both-methods layout — using only the
  markup that survives the Hawkes student renderer. Triggers: "table or
  technology", "using technology", "external technology software", "standard
  normal table in the solution", "show both methods", "method tabs", "Table tab
  / Technology tab", "normalcdf / NORM.S.DIST / Desmos cdf card", "collapsible
  table", "6.2 area question with table and technology".
---

# Hawkes QB Method Blocks — table / technology / both

Use this WITH `hawkes-qb-authoring` and `hawkes-beg-authoring-rules`. It owns one
thing: the block in a Solution / SBS that shows **how** the student finds a value
(an area, a probability, a critical value) — by reading a **table**, by
**external technology software** (TI-84 / Excel / Desmos), or **both**.

## Step 0 — ALWAYS ask which tool(s)

Before writing any method block, ask the author with tappable options:

> **Which tool should this question's instructions cover?**
> - Table instructions
> - External technology software
> - Both (table + technology)

Do not assume. The objective wording follows the answer ("using a table",
"using technology", or "using a table or technology").

## What each choice emits

- **Table** -> a **scrollable standard-normal table** (cumulative, area to the
  LEFT of z; z = -3.4 ... 3.4; sticky header). In the **Solution**, highlight the
  looked-up row + column teal and the intersection cell(s) yellow, textbook-style.
  In the **SBS** (practice), show the table **plain** (no highlight) so the
  student reads the value themselves.
- **Technology** -> three formula-bar cards: **TI-84 Plus** `normalcdf(...)`,
  **Excel** `=NORM.S.DIST(...)`, **Desmos** `normaldist(0,1).cdf(...)`. Show the
  **result** in the Solution; show the **function only** (no result) in the SBS.
- **Both** -> the two blocks together. Default layout = **two checkbox
  collapsibles** ("Using a table" / "Using external technology software").
  Radio "tabs" are an alternative the author may prefer -- but read Gotchas first.

## RENDERING RULES — the student renderer is strict (read before building)

Learned the hard way; breaking these ships a question that looks fine in the QB
editor but is blank/broken for students.

1. **`<details>` / `<summary>` are STRIPPED.** Never use them for collapsibles.
2. **`<input type="checkbox">` collapsibles work** — the `qbcoll` pattern
   (hidden checkbox + `label[for]` + `.collapse-content`, class-based
   `:checked ~` selectors) placed at the **top level of the tutor field**.
3. **Do NOT nest an interactive widget inside another.** A checkbox-collapsible
   placed *inside* a radio-tab panel does **not** render for students. If you use
   tabs, put the table **directly** in the tab (the tab itself hides it until
   clicked) -- no inner collapse.
4. **Do NOT hoist a pile of `<style>` blocks before the `You were asked to`
   header.** It can break the whole field. One leading table-CSS block is fine;
   keep widget CSS with its widget.
5. **Always add `@media print { ... display:block ... }`** so every collapsible /
   tab expands for Word/PDF export.
6. **Per-iteration highlight = position, not id.** The editor rewrites element
   ids, so target cells with `nth-child(row)`/`nth-child(col)`, bake the tiny
   `<style>` into a variable column, inject it **only in the Solution**, and
   **scope it** with a wrapper class (`.zthl`) so it never bleeds into SBS tables.
7. **Class-based selectors only** in any `:checked ~` rule
   (`.mt input.rt:checked ~ .pans .pt`), never id-based (`#x:checked`) -- id
   selectors break in SBS sub-steps (the editor re-ids those elements).

The safest "both" layout fully confirmed on the student screen is **two top-level
checkbox collapsibles**. Radio tabs render in the editor and look nicer, but treat
them as unconfirmed until tested in the live student view.

## Scripts

`scripts/method_blocks.py` — importable, dependency-light (`statistics`):

- `tech_cards(rows)` — TI/Excel/Desmos cards. `rows` = list of
  `(z_arg, result_or_None)`; `None` -> SBS (function only).
- `normal_table()` / `ZTSTYLE` — static scrollable cumulative table + its CSS.
- `table_highlight(zstr)` — per-iteration solution highlight `<style>` (bake into
  a variable column; inject inside a `.zthl` wrapper in the Solution only).
- `collapsible(suf, label, content)` — checkbox collapsible (qbcoll).
- `method_section(method, table_inner, tech_inner, layout)` — assembles
  `"table"` / `"technology"` / `"both"`.

See module docstrings and `references/METHOD_PATTERNS.md` for exact HTML, the
z-arg/result conventions, and worked Solution vs SBS examples.

## Deliverable conventions

- Question JSON -> `.../json writer/Chapter N/`, named like
  `BEG_4e_<section>_RD_<desc>.json`; keep a preview HTML alongside.
- Validate with both `validate_format_b.py` scripts (0 errors) before delivery.
