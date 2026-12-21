# Elite's OT accessibility notes: watch for these in every walk

Madhavi and Hiteesha (Elite) reviewed `Example_6.2.10a` on 2026-09-29/30: 18 notes, marked
"verified and fixed" on 2026-10-01. Hala had them re-checked on 2026-12-15: 16 held, two were
only half done (E2b, E10). Hala: "maybe those notes can be added to the walk skill to watch out
for", and the fixes go to every widget, not only the lesson walked.

Every note is a rule in `scripts/check_elite_ot_notes.py`. Run it in walk step 6 (all widgets,
`--live` for the keyboard rules, and `--ff` for the Function Finder and INSTR copies) and give each
reviewer its tool's rows for check 7. A hit on a
rule that passed before is a MUST; a hit on a rule never met (E2b, E10, E10b at 2026-12-15) is a
SHOULD whose reach is every widget it lists, fixed in that walk's one batch.

| Rule | Elite note (2026-09) | What must hold now | How it is checked |
|---|---|---|---|
| E1 | Rguroo μ and σ not math variables | Greek letters in `<var class="sym">` with a spoken twin | static E14: the whole panel (a Result after a data block too), one hit per Result line; typed text in a key box stays as typed (9.1.1-9.1.3 `σ1`, OT walk 6.3 T4) |
| E1b | "SD" read as "S D" | "SD" has a spoken twin "the standard deviation" | static |
| E2a | Dashes around JMP method titles read aloud | dashes in `<span aria-hidden="true">` | static |
| E2b | Method titles are paragraphs, not headings | each Method 1 / Method 2 title is a heading one level below the panel title (h6 under the h5 badge), same look | static (`<p class="mhdr">` = hit, named by the panel it sits in: OT walk 6.3 T4) |
| E3 | Tab does not reach the chosen view (Dialog / Result) | views are `role=tabpanel` labelled by their toggle; Tab from the chosen toggle reaches its picture | live |
| E4 | Extra spaces inside a typed formula | no space after "(" in a key box | static |
| E5 | OK is plain bold | finishing buttons (OK, Calculate, Create Distribution, Preview, Update Results) in key boxes (Update Results added by OT walk ch09 S32, Hala 2026-12-21) | static, only where the step clicks or presses the bold button ("click **Preview**"); a pane name ("the dialog's **Preview**") or "Before Preview" is not a hit (OT walk 6.3 T4); `--ff` on the Finder and INSTR |
| E6 | SPSS `CDF.NORMAL(?,?,?)` and "Change the ?s" not read | typed text with ? , ( ) has a spoken twin; no "?s" wording | static (E6, E6b) |
| E7 | Dialog / Output toggles don't say which is selected | `role=tab`, id, `aria-controls`, roving tabindex | live |
| E8 | Copy button reads the expression twice, no "Copied" | short name ("Copy expression"), status message "Copied to clipboard." | static |
| E9 | Confusing Excel step 1 / SPSS wording | (wording: walk checks 3 and 12) | reviewers |
| E10 | Math in steps is plain text | every P(...) in a lead or step sentence is MathML with a spoken twin, like the Result line. Labels copied from a tool's screen and typed text stay as shown. | static; screen labels are not hits: Hawkes `P(n, r)` reads, toggles and captions, JMP `P(Success)`, the Hawkes `P(x)` box and the Rguroo `P(x)` Frequency choice, the Desmos F-template names `P(x)`, `P(c)` (OT walk 6.3 T4, 44 hits); `--ff` on the Finder and INSTR |
| E10b | (same note) | the hidden page title says the answer in words ("P of z less than 1.45, approximately 0.9265"), not symbols | static, on what is said: MathML or a span with `aria-hidden` beside its sr-only twin is not said, and tags (`<sub>`, `<i>`) are not symbols (OT walk 6.3 T4, 9 false hits) |
| E11 | Panel titles not headings | panel title is a heading (h5 under the hidden h4) | static |
| E12 | Video plays with nothing read | video has a description (`aria-describedby`), a Pause button and a keyboard Enlarge | static |
| E13 | Clickable picture not in the Tab order | every picture in a button; Enter opens it (new tab, or the in-page view with focus inside and back on Escape) | live |
| E15 | Mixed apostrophes | no curly apostrophe on screen | static |
| E16 | Arrow keys select the tool tab | arrows move focus only; Enter or Space selects | live |
| E17 | Captions show file names | no file name on screen | static |
| E18 | Generic alt text | every alt says what the picture shows, with its values | static (plus walk check 7); `--ff` on the Finder and INSTR |
| E19 | Tab after choosing a tool goes to Sources | Tab goes into the chosen tool's panel; Sources after | live |

**Function Finder and INSTR (`--ff`, OT walk 6.3 T4, pattern P6).** The Finder cards and the INSTR
pages copy the OT steps and lag the walked forms (6.3 F21: 53 Finder sites of click **Preview**).
`python check_elite_ot_notes.py --ff` runs E5, E10 and E18 on the Finder STEPS (step text and alts)
and on every `stat-tools/instructions/*_Instructions.html` page, with the same screen-label rules.

A new Elite note on an OT widget adds its row here and its rule to the script in the same commit.
