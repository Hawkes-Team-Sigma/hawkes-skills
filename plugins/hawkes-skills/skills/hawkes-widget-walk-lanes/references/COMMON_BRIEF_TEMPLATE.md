# Widget walk: common brief (<BOOK> <widget ids>, <date>)

You are one of 13 independent reviewers of the same widget(s). A merger agent reads all 13 reports afterwards. Your lane, its rule sources and its checks are in the prompt that sent you here.

## Read-only
- Never edit, move or commit anything.
- Return your checklist and findings in your final message. The main session saves them; subagent file writes are blocked.
- Screenshots you take go in `walk\<widget>\<lane>\`.

Run folder: `<path>`

## The widgets
| Widget | Kind (CYU single, multi-part drill, multi-part linked / Explore type) | Book example or section | Frozen copy | Repo file | Live URL |

`widgets\SHA256.txt` ties this review to these exact files. beg-evaluation commit: `<hash>`.

## The walk material (same for every lane)
- `walk\<widget>\<width>_load.png` and `.txt` (780, 620, 375, 320, and 200% zoom at 780)
- `walk\<widget>\a11y_tree.txt`, `console.txt`, `overflow.json`, `svg_text.json`, `builds.json`
- `walk\math_harness.txt`
- the book section text: `book\<section>.txt` (pdftotext -layout), plus BEG4 edition-map notes

Lanes that walk steps drive the frozen copy with Playwright: `file:///<run folder>/widgets/<file>`.

## Decisions already made (never re-raise; a finding that reverses one is dropped)
- `git log --format="%h %ad %s" --date=short -- "<repo path of each widget>"` in `C:\Users\hassaf\GitHub\beg-evaluation`
- earlier walk or review folders for these widgets: `<paths>`
- `python C:\Users\hassaf\GitHub\hawkes-skills\plugins\hawkes-skills\skills\hawkes-beg-authoring-rules\scripts\settled_rules.py`
- Hala's standing rules: memory index `C:\Users\hassaf\.claude\projects\C--Users-hassaf-GitHub-QB-source\memory\MEMORY.md`. Read every memory your lane names and any other the index shows applies.

## Consistency reference set (from the calling skill)
<list>

## Process (binding)
1. Write your checklist first: every rule you apply, quoted, with file and section, numbered.
2. Every finding quotes its rule, is checked against the decisions above, names what the student sees, and gives one exact fix.
3. No rule means it goes under "Dropped (no rule)". JUDGMENT items are allowed only for `student`, `sme` and `design`.
4. Every visual oddity is a finding.
5. Severity is MUST, SHOULD or NIT.
6. Stay in your lane. Other lanes' items go under "Cross-lane notes".
7. Never read other lanes' checklists or findings.

## Output (in your final message)
1. `## Checklist`
2. `## Findings`, as a table: `ID | Widget | Step/Part | Build/Version | Size | What the student sees (quote) | Rule (# + quote + source) | Fix (exact) | Severity`
3. `## Dropped (no rule)`
4. `## Cross-lane notes`
5. `## What I could not check`
