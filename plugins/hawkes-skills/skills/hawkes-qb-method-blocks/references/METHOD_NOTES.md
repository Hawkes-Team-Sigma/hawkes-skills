# Method-disagreement notes for descriptive tech blocks (3.1 mode, 3.3 quartiles/IQR)

These are the standard **closing notes** that go under the 9-tool technology widget
when the tools legitimately disagree. Paste the matching block verbatim into the
tech block's closing note (renderer-safe: `<ul>`/`<li>`/`<b>`/`<i>` only — never
`<details>`/`<summary>`). Verified against the live tools in the BEG4 3.1 / 3.3
Other-Technologies capture (2026-07).

The tool groupings here are the **source of truth** for planning method-consistent
100%-credit answer boxes with `hawkes-qb-tech-answers` `percentile`.

---

## Quartiles / IQR (lesson 3.3)

**Three methods** — they differ only in how they treat the median when splitting
the data:

| Cluster | Method | Odd-n behavior | Tools |
|---|---|---|---|
| A | Exclude the median (median-of-halves) | drop the middle value | this textbook, TI-83/84 Plus, Hawkes, **Desmos** |
| B | Include the median (Tukey hinges) | median goes in BOTH halves | **Rguroo**, R `fivenum()` |
| C | Interpolate (position formula) | between the two nearest values | Excel `QUARTILE.EXC` **and** `QUARTILE.INC`, Minitab, SPSS, R `quantile()` |

Clusters A and B give the SAME values for even n but DIFFERENT values for odd n
(the median is dropped vs shared). Within C, `QUARTILE.EXC` uses (n+1)·p and
`QUARTILE.INC` uses (n−1)·p+1, so they too differ. Plan one 100%-credit answer box
per distinct value that actually appears across the nine tools for THIS data set.

**JMP:** not re-verified in the 3.3 capture — confirm its Q1/Q3 on the actual data
before assigning it to a cluster (historically grouped with the interpolators).

### Closing-note HTML — collapsible footer INSIDE the widget box

Insert this as the LAST child inside the `.mp-*` widget box (after the last tool
panel, before the box's closing `</div>`) so it reads as part of the card. It is
a **collapsible** footer: a hidden checkbox + `<label>` header "Important —
methods differ!" (warning-amber) that expands the explanation on click
(renderer-safe — uses the same `input:checked ~` CSS trick as the widget tabs;
never `<details>/<summary>`).

Replace `{SFX}` with the widget's own suffix (e.g. `q33qrt` for the quartile
widget, `q33iqr` for the IQR widget) so the checkbox id and scoped CSS are unique
per instance. Keep the small 11px font.

```html
<style>.dmw-{SFX} .dmb{display:none;}.dmw-{SFX} .dmt:checked ~ .dmb{display:block;}.dmw-{SFX} .dmh::after{content:"\25B8";margin-left:6px;color:#9a3412;}.dmw-{SFX} .dmt:checked ~ .dmh::after{content:"\25BE";}</style>
<div class="dmw-{SFX}" style="border-top:1px solid #f2c879;background:#fff8ec;">
<input type="checkbox" id="dm-{SFX}" class="dmt" style="display:none">
<label for="dm-{SFX}" class="dmh" style="display:block;padding:8px 16px;font-size:11.5px;font-weight:800;color:#9a3412;letter-spacing:.2px;cursor:pointer;user-select:none;">Important &mdash; methods differ!</label>
<div class="dmb" style="padding:0 16px 11px;font-size:11px;color:#3a444f;line-height:1.4;">
<i>The tools differ only in how they treat the median when splitting the data.</i>
<ul style="margin:5px 0 3px;padding-left:18px">
<li><b>Exclude the median</b> &mdash; split the data into halves and drop the middle value when <i>n</i> is odd; each quartile is the median of its half. <i>Tools: this textbook, TI-83/84 Plus, Hawkes, Desmos.</i></li>
<li><b>Include the median (Tukey hinges)</b> &mdash; the median goes into <i>both</i> halves when <i>n</i> is odd. <i>Tools: Rguroo, R&rsquo;s fivenum().</i></li>
<li><b>Interpolate between values</b> &mdash; a position formula slides between the two nearest data points. <i>Tools: Excel (QUARTILE.EXC and QUARTILE.INC), Minitab, SPSS, R&rsquo;s quantile().</i></li>
</ul>
<b>Careful with the names:</b> Excel&rsquo;s QUARTILE.<b>EXC</b> and QUARTILE.<b>INC</b> are <i>both</i> interpolation formulas &mdash; &ldquo;EXC/exclusive&rdquo; does <i>not</i> mean the exclude-the-median method. Each tool&rsquo;s method-consistent value is accepted as correct.</div>
</div>
```

---

## Mode (lesson 3.1)

Mode is not a lookup, so build the 9-tool widget with `solm_widget.py` (no Table
tab) and close it with the note below. **Rguroo has no mode output** in its Summary
Statistic function, so its card should say so (do not invent a value).

### Closing-note HTML — collapsible footer INSIDE the widget box

Same collapsible pattern as the quartile note above; replace `{SFX}` with the
mode widget's suffix. Header reads "Important — methods differ!".

```html
<style>.dmw-{SFX} .dmb{display:none;}.dmw-{SFX} .dmt:checked ~ .dmb{display:block;}.dmw-{SFX} .dmh::after{content:"\25B8";margin-left:6px;color:#9a3412;}.dmw-{SFX} .dmt:checked ~ .dmh::after{content:"\25BE";}</style>
<div class="dmw-{SFX}" style="border-top:1px solid #f2c879;background:#fff8ec;">
<input type="checkbox" id="dm-{SFX}" class="dmt" style="display:none">
<label for="dm-{SFX}" class="dmh" style="display:block;padding:8px 16px;font-size:11.5px;font-weight:800;color:#9a3412;letter-spacing:.2px;cursor:pointer;user-select:none;">Important &mdash; methods differ!</label>
<div class="dmb" style="padding:0 16px 11px;font-size:11px;color:#3a444f;line-height:1.4;">
<ul style="margin:5px 0 3px;padding-left:18px">
<li><b>No mode</b> &mdash; when every value occurs equally often this textbook says there is <i>no mode</i>. Excel&rsquo;s MODE.SNGL returns #N/A; other tools leave the field blank.</li>
<li><b>Multiple modes</b> &mdash; more than one value ties for most frequent. Excel&rsquo;s MODE.MULT lists them all; SPSS prints the smallest with a &ldquo;multiple modes&rdquo; footnote.</li>
<li><b>No mode output at all</b> &mdash; Rguroo&rsquo;s Summary Statistic has no mode; read it from the data or a frequency count.</li>
</ul>
Always compare a tool&rsquo;s output against the definition in the text.</div>
</div>
```
