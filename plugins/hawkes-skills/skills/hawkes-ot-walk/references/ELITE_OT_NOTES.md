# Elite's OT accessibility notes: watch for these in every walk

Madhavi and Hiteesha (Elite) reviewed `Example_6.2.10a` on 2026-09-29/30: 18 notes, marked
"verified and fixed" on 2026-10-01. Hala had them re-checked on 2026-12-15: 16 held, two were
only half done (E2b, E10). Hala: "maybe those notes can be added to the walk skill to watch out
for", and the fixes go to every widget, not only the lesson walked.

Every note is a rule in `scripts/check_elite_ot_notes.py`. Run it in walk step 6 (all widgets,
`--live` for the keyboard rules) and give each reviewer its tool's rows for check 7. A hit on a
rule that passed before is a MUST; a hit on a rule never met (E2b, E10, E10b at 2026-12-15) is a
SHOULD whose reach is every widget it lists, fixed in that walk's one batch.

| Rule | Elite note (2026-09) | What must hold now | How it is checked |
|---|---|---|---|
| E1 | Rguroo μ and σ not math variables | Greek letters in `<var class="sym">` with a spoken twin | static E14 |
| E1b | "SD" read as "S D" | "SD" has a spoken twin "the standard deviation" | static |
| E2a | Dashes around JMP method titles read aloud | dashes in `<span aria-hidden="true">` | static |
| E2b | Method titles are paragraphs, not headings | each Method 1 / Method 2 title is a heading one level below the panel title (h6 under the h5 badge), same look | static (`<p class="mhdr">` = hit) |
| E3 | Tab does not reach the chosen view (Dialog / Result) | views are `role=tabpanel` labelled by their toggle; Tab from the chosen toggle reaches its picture | live |
| E4 | Extra spaces inside a typed formula | no space after "(" in a key box | static |
| E5 | OK is plain bold | finishing buttons (OK, Calculate, Create Distribution, Preview) in key boxes | static |
| E6 | SPSS `CDF.NORMAL(?,?,?)` and "Change the ?s" not read | typed text with ? , ( ) has a spoken twin; no "?s" wording | static (E6, E6b) |
| E7 | Dialog / Output toggles don't say which is selected | `role=tab`, id, `aria-controls`, roving tabindex | live |
| E8 | Copy button reads the expression twice, no "Copied" | short name ("Copy expression"), status message "Copied to clipboard." | static |
| E9 | Confusing Excel step 1 / SPSS wording | (wording: walk checks 3 and 12) | reviewers |
| E10 | Math in steps is plain text | every P(...) in a lead or step sentence is MathML with a spoken twin, like the Result line. Labels copied from a tool's screen and typed text stay as shown. | static |
| E10b | (same note) | the hidden page title says the answer in words ("P of z less than 1.45, approximately 0.9265"), not symbols | static |
| E11 | Panel titles not headings | panel title is a heading (h5 under the hidden h4) | static |
| E12 | Video plays with nothing read | video has a description (`aria-describedby`), a Pause button and a keyboard Enlarge | static |
| E13 | Clickable picture not in the Tab order | every picture in a button; Enter opens it (new tab, or the in-page view with focus inside and back on Escape) | live |
| E15 | Mixed apostrophes | no curly apostrophe on screen | static |
| E16 | Arrow keys select the tool tab | arrows move focus only; Enter or Space selects | live |
| E17 | Captions show file names | no file name on screen | static |
| E18 | Generic alt text | every alt says what the picture shows, with its values | static (plus walk check 7) |
| E19 | Tab after choosing a tool goes to Sources | Tab goes into the chosen tool's panel; Sources after | live |

A new Elite note on an OT widget adds its row here and its rule to the script in the same commit.
