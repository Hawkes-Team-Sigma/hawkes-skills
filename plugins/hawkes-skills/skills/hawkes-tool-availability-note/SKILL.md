---
name: hawkes-tool-availability-note
description: >
  The house rule for telling students the Hawkes Tool may not be in their course.
  Use WHENEVER a Hawkes panel is built or edited in any of the three surfaces that
  carry the nine tools — the Function Finder (BEG_Function_Finder.html), the Other
  Technologies learn-screen widget, or a QB Solution/SBS Technology Instructions
  tech block. It owns the approved availability string, the slate tint, where the
  note sits, and the ordering rules that go with it. Triggers: "Hawkes Tool",
  "hawkes panel", "hk card", "availability note", "if available", "if enabled",
  "when available", "select courses", "instructor turned it off", "instructor
  toggle", "hidden by the instructor", "not in my course menu", "BEG4 only",
  "ninth tool", "nine tools", "9-tool widget", "tech block", "Technology
  Instructions", "other technologies tab", "function finder", "FF Hawkes tab",
  "student can't find the tool", "tool not available in DBS or CLC".
---

# Hawkes Tool availability note — FF / OT / QB

The Hawkes Tool is the **ninth** technology in the nine-tool family (TI-84, Excel,
Desmos, R, Minitab, Rguroo, SPSS, JMP, **Hawkes**). Those nine appear in three
places, and all three are seen by students in **BEG4, DBS and CLC**:

| Surface | Where |
|---|---|
| **FF** — Function Finder | `BEG_Function_Finder.html`, per-operation tool tabs |
| **OT** — Other Technologies widget | the learn-screen tab beside Tables and TI-83/84 |
| **QB** — Technology Instructions tech block | the 9-tool widget in a Solution / SBS |

**But the Hawkes Tool ships with BEG4 only, and a BEG4 instructor can hide it.**
So a student in DBS or CLC — or in a BEG4 course whose instructor turned it off —
can follow the Hawkes card's step 1 and find nothing in their course menu.

This skill owns the one note that closes that gap, and the ordering rules that
keep the note from being load-bearing. **Decided with the SME, Sep 2026** (option
W1 + T1 of the availability-note review).

---

## 1. The string — do not reword

```
Available in select courses. If you don't see it in your course menu, use another technology above.
```

Ship it as **one shared constant** per generator family. When Hawkes ships to DBS
and CLC, or the instructor toggle goes away, retiring this is one edit instead of
a sweep through every built question.

Where it lives today:

| Surface | The one copy |
|---|---|
| OT widget | `Other_Technologies/_build/hk_availability.py` — `hkavail(k)`, imported by all eight `build_ch*_otech.py`. CSS `.hkavail` / `.hkavm` in the shared `style_block.css` |
| FF | the `t.k==="hk"` branch of `toolRow()` in `stat-tools/BEG_Function_Finder.html`; CSS `.cavail` / `.cavm` beside the other card classes, with a `#hw-find.dark` override |
| QB | inlined per card in the question JSON (no runtime shared constant — see §5) |

**Never copy the sentence into a builder or a card by hand.** Eight separate
copies in eight builders is how the wording drifts; the shared module exists to
prevent exactly that.

**Why this wording and not the alternatives** — recorded so the decision is not
reopened without knowing the trade:

- **Not "if enabled."** It reads as something the student can switch on, and it
  leaks a mechanism they cannot act on.
- **Not "when available."** Vague about *when*, which is the one thing it sounds
  like it is answering.
- **Not "Included with Beginning Statistics; your instructor may have turned it
  off."** Considered and rejected. It is the honest answer to "why can't I see
  it?", but the same string runs in DBS and CLC, where naming BEG4 advertises a
  book the student did not buy — and it tells every student a switch exists,
  which becomes "please turn on the Hawkes Tool" support traffic.
- **"Select courses" is deliberately vague** so the sentence stays true in all
  three products. If a reviewer calls it evasive, that is the known trade —
  escalate rather than quietly making it specific.

**Never promise the tools agree** ("gives the same result"). They do not, for
quartiles, IQR, mode, percentiles and Welch df — see `hawkes-qb-method-blocks`
and its `references/METHOD_NOTES.md`.

## 2. The tint — slate, achromatic

| Token | Light | Dark |
|---|---|---|
| Fill | `#EDEFF1` | `#23272C` |
| Marker / icon | `#5A6572` | `#9AA6B2` |
| Border — **QB only** | `#DADEE3` | `#31363D` |
| Text | the panel's own secondary grey — **never tinted** | |

GT and QB render light, so the light column is what ships; the dark values are for
any surface that gains a dark mode later.

**Two things make a note loud, and both are banned here:** a hue that means
caution (amber, red), and tinting the body text as well as the fill. The marker
carries the colour; the text stays the panel's normal grey.

Slate was chosen over blue because it claims no meaning at all — no caution, no
correctness, and nothing that collides with whatever the solution renderer already
uses for hints. **Green is specifically wrong**: in a stats product it reads as
"correct", so the note gets mistaken for feedback on the answer.

**The border is QB-only.** In the FF and OT widget the note sits under a tab strip
that already separates it. In a QB Solution it sits directly beneath solution
prose with no strip above it, and slate is pale enough to blur into the panel
without an edge.

## 3. Placement — first thing in the Hawkes panel

**Before step 1, always.** A student who cannot find the menu has already given up
before reaching a footnote; an availability note has to arrive before the step
that depends on it.

- **Real text in a paragraph.** Never a `title` tooltip and never `aria-label`
  alone — neither reaches touch, and QB's aria handling is not a substitute for
  text (5.2.CQ9: Elite tested that question with 24 aria-labels in place and
  still reported the value not announced).
- **Inside the Hawkes panel only.** Not the tab strip, not the question stem, not
  the OT chip row.
- It must survive **styles disabled** — it is a plain `<p>`, so it does.

## 4. What must NOT change

1. **The tab / chip label stays `Hawkes Tool`.** No "(if available)" appended.
   That string would repeat on every question in three products, and Hawkes would
   be the only tool of nine carrying a parenthetical — which reads as a warning
   label on the tool itself.
2. **Hawkes stays last, and never opens by default.** Both surfaces already do
   this — `solm_widget.py`'s tool order ends `…jmp/hk`, and the OT chip row ends
   `… JMP, Hawkes`. Keep it. If the panel a student lands on is one that half the
   audience cannot reach, no sentence rescues it.
   **Exception (instructor tool filter, 2026-09-25):** when a course allows ONLY
   the Hawkes Tool, the OT widget and the Function Finder open it directly. The
   instructor chose it, so everyone in that course can reach it. The filter
   rule in `hawkes-other-technologies-widget` overrules "never opens by default"
   in that one case.
3. **The QB stem is untouched**, and so is the house sentence **"You may also use
   technology."** (linked in the Hint, plain text in the Solution — that rule
   lives in `hawkes-qb-method-blocks`). The caveat lives inside the panel, seen
   only by the student who opened it.
4. **No solution narrative depends on Hawkes.** The prose stays tool-neutral;
   Hawkes is one card of nine, never the route the answer is written from. If a
   Solution says "using the Hawkes Tool we get…", that is a defect regardless of
   this note.

## 5. Per-surface markup

### QB — Technology Instructions tech block

**Inline styles on a `<span>`, not a class on a `<div>`** — matching the card's
own idiom. The shipped 9-tool cards are built entirely from
`<span style="display:block">` elements (a `<div>` inside a `<span>` is invalid),
and they carry inline styles throughout, pre-dating the `qbx-` CSS policy. The
policy's hard rule is that **CSS may enhance content, never gate it**: this note
is visible in the default no-interaction state and hides nothing, so inline
styles satisfy it without adding a `<style>` block to every question.

```html
<span style="background:#edeff1; border-radius:4px; color:#5b636c; display:block; font-size:12.5px; line-height:1.45; padding:7px 12px"><span aria-hidden="true" style="color:#5a6572; font-weight:700; margin-right:6px">&#9432;</span>Available in select courses. If you don't see it in your course menu, use another technology above.</span>
```

Insert it **immediately after the Hawkes card's coloured header `</span>`**, so
it is the first thing in the card body, above the Setup line. That anchor is
stable across every card variant in the bank — including the two 3.1 CQs whose
style attributes are alphabetically sorted rather than in authoring order.
Solution and SBS both. It is a tutor field, so it neither prints nor goes to Word
export — no `@media print` needed.

> If you are building a NEW widget with `qbx-` classes rather than editing a
> shipped card, use a class instead and put the same declarations in the widget's
> own `<style>`. The border is the only value that differs from the OT widget.

### OT — Other Technologies learn-screen widget

The note is prose, so it takes the widget's prose font
(`"Times New Roman",Times,Georgia,serif`), matching `.steps` — **not** the
system-ui used by the chips and the green tool-header badges.

```css
.hkavail{background:#EDEFF1;border-radius:4px;padding:8px 10px;margin:0 0 10px;
  font-size:13px;line-height:1.5;color:#5B636C;
  font-family:"Times New Roman",Times,Georgia,serif}
```

First element in the Hawkes panel's `.steps-col`, above the lead line. No border
(the chip row above already separates it). The note is the panel's first content,
above any Be aware! note (Ch 11 Hawkes panels carry pictures and a df note below it;
OT walk 11.2.1, 2026-12-03).

### FF — Function Finder

Same block as OT, in the Hawkes (`hk`) tab of every operation, above that
operation's `STEPS`. Because the FF is the source of truth the other two surfaces
read from, put it in the **panel chrome once** — not into all 46 operations' step
data, which `ff_snapshot.py` / `ff_cards.py` would then have to strip on the way
into cards.

> **Consequence for card generators:** `op_steps()` must not pull the note into a
> QB or OT card as if it were a step. The note is chrome; the steps are data. If a
> snapshot starts carrying it, that is the bug.

## 6. Before shipping — check

- [ ] String matches §1 **exactly**, from the shared constant.
- [ ] Slate values from §2; text is the panel's grey, not tinted.
- [ ] Border present in QB, absent in FF and OT.
- [ ] Note is the first thing in the Hawkes panel, above step 1.
- [ ] Tab / chip label is plain `Hawkes Tool`.
- [ ] Hawkes is last in the tool order and is not the default-open panel.
- [ ] Stem, hint, and the "You may also use technology." sentence unchanged.
- [ ] Renders with styles disabled (QB tutor-field check).
- [ ] No `title` tooltip and no aria-only variant anywhere.
