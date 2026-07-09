# Method patterns — worked examples

All examples assume an "area to the LEFT of z" lookup (the building block for
between / two-tail / 0-to-z / left / right questions — every one decomposes into
left-area lookups). `@Variable.Table[A]` = the per-iteration z magnitude (e.g.
2.09); B, C = the looked-up areas; F = the curve SVG.

## A. Technology only

Solution (results shown):
```python
tech = tech_cards([("-@Variable.Table[A]", "@Variable.Table[B]"),
                   ("@Variable.Table[A]",  "@Variable.Table[C]")])
solution_body = ("Using technology, the area to the left of @Expression[31] is "
                 "@Expression[32] and to the left of @Expression[33] is "
                 "@Expression[34].<br />\n"
                 + method_section("technology", tech_inner=tech, suf="sol"))
```
SBS step (function only -> result=None):
```python
tech = tech_cards([("-@Variable.Table[A]", None)])
sbs1_instr = ("Find the area to the left of @Expression[19]. Use technology.<br />\n"
              + method_section("technology", tech_inner=tech, suf="s1"))
```

## B. Table only

Solution (highlight the lookup). Put the highlight in a `.zthl` wrapper and bake
the per-iteration `<style>` into a variable column (here column G):
```python
# build time: VARSET = [row + [table_highlight(row[0])] for row in set]   # col G
table_inner = ('@Variable.Table[G]<div class="zthl">' + normal_table() + '</div>'
               "<br />\nLooking up the table, the area to the left of @Expression[31] "
               "is @Expression[32] and to the left of @Expression[33] is @Expression[34].")
solution = ZTSTYLE + sol_header + SEP + (
    "... subtract the former from the latter.<br />\n"
    + method_section("table", table_inner=table_inner, suf="sol")
    + "<br />\nTherefore, ... is @Expression[37].")
```
SBS (plain table, no highlight, no .zthl, result not revealed):
```python
table_inner = normal_table() + "<br />\nFind the area to the left of @Expression[19] in the table."
sbs1 = ZTSTYLE + "Find the area to the left of @Expression[19]. Use the table.<br />\n" \
       + method_section("table", table_inner=table_inner, suf="s1")
```

## C. Both

Default (student-safe) = two checkbox collapsibles:
```python
section = method_section("both", table_inner=table_inner, tech_inner=tech,
                         layout="collapsibles", suf="sol")
```
Tabs (nicer; confirm on student screen; table goes DIRECTLY in the tab):
```python
section = method_section("both", table_inner=table_inner, tech_inner=tech,
                         layout="tabs", suf="sol")
```

## D. Value-filled 9-tool tabs (BEG 4e 6.2.28 pattern)

Per-tool, value-filled instructions in one tab bar (Table + TI-84, Excel, Desmos,
R, Minitab, Rguroo, SPSS, JMP, Hawkes). Reference: `BEG_4e_6.2.28_RD_table_tech_tabs`;
lesson 6.4 CQ2-CQ6 use it for `inverse-normal`. Desmos uses the latest forms
(`inversecdf(area)`, `cdf(lower, upper)`).
```python
import re
from method_blocks import normal_table, build_table_tab, tech_tabs
table_html = re.search(r'<table class="zt">.*?</table>', normal_table(), re.S).group(0)
readoff = ("In the body of the table, find the area @Expression[7] and read off "
           "the matching z-score, z &asymp; @Expression[8].")
tab_inner = build_table_tab("@Variable.V[K]", table_html, readoff)  # V[K] = table_highlight(...)
# inverse-normal: area -> z
section = tech_tabs("cq2solm", "inverse-normal", tab_inner,
                    {"a": "@Expression[7]", "res": "@Expression[8]"})
# normal cdf (bounds -> area): vals = {"lo","hi","z","res"}; Desmos = cdf(lo, hi)
```
Drop `section` into the Solution body after the "find the z-score" prose. One
widget per field; give each a unique `suf`. SBS practice: omit the `res` reveal
or keep the Table tab plain (no `.zthl`).

## Field assembly rules

- Prepend `ZTSTYLE` once to any field that contains a table. Keep widget CSS with
  its widget (the functions already bundle it) -- do NOT pile all `<style>` before
  the `You were asked to` header.
- Header / body split: the first `<br />\n<br />\n` divides Header from Content.
  Keep "You were asked to ... <givens>" above it; everything else (curve,
  explanation, method block, "Therefore") below.
- Graph belongs only in the Solution. Keep it out of `stepByStepHeader`.
- Highlight only in the Solution; SBS tables stay plain.

## Why each rule (failure modes seen live)

| Tried | Result on student screen |
|---|---|
| `<details>`/`<summary>` | stripped — nothing |
| checkbox collapsible, top level | works |
| checkbox collapsible nested in radio tab | collapsible link did not render |
| all `<style>` hoisted before header | whole field blank |
| id-based `#x:checked` selectors | break in SBS sub-steps (editor re-ids) |
| nth-child highlight by position | works; bake to a variable col, scope `.zthl` |
| `@media print` expand rules | required so Word/PDF show everything |

## z-arg / result quick reference

- left of z1 = -A : z_arg `"-@Variable.Table[A]"`
- left of z2 = +A : z_arg `"@Variable.Table[A]"`
- left of 0       : z_arg `"0"`, result `"0.5"`
- right of z      : not a left-area; right = 1 - left. For a pure right-tail use
  `("-@Variable.Table[A]", ...)` via symmetry, or compute 1 - NORM.S.DIST in the card text.
