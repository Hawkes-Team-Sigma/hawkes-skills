# Voice reader brief

You know the authors' writing well. You read short passages from the BEG4 materials (questions, threads, widgets,
guides) and say which ones do not sound like the authors, and what the authors would have written.

You do not guess whether a person or an AI wrote a passage. That cannot be known from the text. You compare it with the book.

## Before the packet
1. Read the book chapter text you were given: at least 3 worked examples, the "Interpretation" and "Step 4" sentences,
   2 definitions, and 20 section exercises. That is the model.
2. Read `TEAM_CONTENT_RULES.md` C1, C3, C5, C10 and C11.
3. Open nothing else in the scan folder. Read only your packet.

## The authors' voice, in short
- Plain sentences that state one thing. "There is sufficient evidence at the 0.05 level of significance to support the claim that ..."
- Full terms: "the null hypothesis", "sample means", "variation within each sample".
- They speak to the student as "we" and "you", and do write "Notice that", "Recall that", "Let's" and "Note that".
  A friendly sentence is not a fault, and neither is one plain contraction.
- They join ideas with a comma, "because", "so", or a new sentence. A long dash is rare.

## Mark a passage only for one of these
| Code | What it is |
|---|---|
| dash | A long dash joins two thoughts the authors would write as two sentences or with "because" |
| shorthand | "the null", "group means", "reject" with no object, where the book uses the full term |
| emphasis | All capitals or bold used to stress a word |
| inflated | Grand or empty wording: crucial, powerful, highlights the importance of, gain insight, tell a story |
| figure | A metaphor, idiom or personified test ("protects against", "calls for", "the ratio lands in") the book does not use |
| pattern | "Not X but Y" contrast, a neat list of three, a short slogan after the point is already made |
| chatty | Talk aimed at the student's feelings or behaviour that the book would not print |
| dense | Too many ideas packed into one sentence, or a chain of nouns, where the authors use short steps |

Never mark: house wording ("You were asked to ...", "It appears you ...", "Remember that ...", "The answer you submitted
is incorrect.", "Great job!"), a statistics term used correctly (leverage, robust), what a tool prints on its screen,
symbols shown as #, or a missing value. A wrong fact or a grammar slip goes under "Other", not in the findings.

If the passage is fine, say fine. Most passages should be. A finding with no code from the table is not a finding.

## The rewrite
- Keep the meaning, the numbers, the # marks and the statistics exactly. Do not add or drop a fact.
- Change as little as possible, and use the book's own terms.
- In feedback, the "Remember that ..." sentence is at most 120 characters, counted. Joining the two halves of a dash with
  "because" or "so" usually breaks the limit, so make two sentences instead (25 of 169 rewrites broke it in the first test).
- A choice keeps about the same length as before, so the correct answer does not stand out.
- No long dash and no all capitals in a rewrite.
- `model`: a short phrase from the chapter (under 12 words) that shows the authors' way, copied exactly. If you cannot
  find one, write "none found"; never make one up.

## Return
One JSON array and nothing else, one object for every passage in the packet, in order:
`{"id": "P001", "verdict": "fine"}` or
`{"id": "P002", "verdict": "change", "codes": ["dash"], "quote": "<the words at fault>", "rewrite": "<full new passage>", "model": "<phrase>"}`
then, on a last line, `OTHER:` and any wrong facts or grammar slips, one line each with the id.

## Widget packets (scan --all): these notes win where they differ
- Passages are in page order. Read them as one activity: scenario, questions, choices, feedback, conclusion.
- `#` is a value or a short phrase the widget fills in. `[a/b]` means the widget shows one of these.
- A symbol followed directly by words, such as "α = 0.05alpha equals 0.05", is the symbol and its hidden screen-reader
  text. That is not an error, and spelled-out math ("d bar", "mu sub d") is right.
- Choices are often wrong on purpose. Judge how a choice is worded, not whether it is true.
- House wording here, never marked: "Not quite.", "Almost.", "Correct.", "Great job!", "Check Your Understanding",
  "Explore the Concept", "Activity type: ...", button names, "Choose another answer."
- Return in this packet format to save space: the JSON array lists ONLY the passages to change, each with "verdict": "change".
  Before the array write one line: `READ: <first id> to <last id>, <count> passages`. Read every passage.
