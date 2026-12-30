---
name: hawkes-voice-scan
description: Final voice scan of BEG4 content before it goes to Elite or to customers. Compares questions, thread questions, guides and widgets (CYU, Explore, Read the Output) with the authors' own text in the BEG3 chapters, finds wording the authors rarely or never use (long dashes, AI words, idioms, "the null", all capitals), and has a fresh reader propose rewrites in the book's words on one before/after page. Use for "does this sound like AI", "AI detector", "scan for AI language", "final scan", "voice scan", "is this in the book's voice", "check the guides for AI wording". Runs inside every question, thread, CYU and Explore walk (the voice reviewer reads its packets), alone for guides and for chapters walked before 2026-12-31, and as a quick script check before Elite. It does not decide who wrote a text.
---

# Final voice scan

Asked for by Hala 2026-12-30: "we have all kind of walks but we kind of need a final scan". It changes no content.

## When it runs (Hala 2026-12-30: "yes, inside every walk")
| Content | When | How |
|---|---|---|
| Questions, threads and the thread's guides | inside hawkes-qb-multireview-walk | prep_walk.py writes `voice/`; the voice reviewer reads it; findings go to the one merged list |
| CYU, Explore | inside hawkes-cyu-walk / hawkes-explore-walk | step 4 writes `voice/` with every passage; the voice lane reads it |
| Guides that have no walk, Read the Output | once, when finished | the steps below |
| Chapters walked before 2026-12-31 | once per chapter | the steps below; say first how many walk marks the fixes would clear |
| Everything, before Elite | at the walk's close and before a chapter goes to Elite | `voice_scan.py quick --chapter N` (script only): 0 passages to fix |

Inside a walk: `voice_check.py <walk folder>` blocks when a passage was not read, and `--accept` at the close records
the passages that were read and stay (QB-source `tools/voice_scan_accepted.json`), so `quick` lists only new wording.

**What it can say:** this wording is rare in the authors' book, and here is how they would write it.
**What it cannot say:** whether a person or an AI wrote it. Never report a result as "human written".

## Steps (a scan on its own)
1. **Scan** (about 15 seconds):
   `python scripts/voice_scan.py scan --chapter 11 --out "<QB-source>/Claude outputs/BEG4_Ch11_voice_scan_<date>"`
   For guides or any other files: `scan --files <.html .docx .json .txt> --out <folder>`.
   For widgets, and for a chapter that was already walked, add `--all --per-packet 230`: the readers get every passage in page order. The script finds almost
   nothing in widgets, so a sample tells little (Chapter 11: 40 passages gave 1 finding, all 1,072 gave 20).
   Exit code 1 with "NOT SCANNED" means a file gave almost no text: fix the reading of it, never report it as clean.
2. **Chapter text for the readers:** `pdftotext -enc UTF-8 "<BEG3 chapter PDF>" <scratchpad>/book_chNN.txt`.
3. **Readers:** one fresh subagent per `packet_<n>.md`, brief `references/READER.md`. Copy the packets to the scratchpad and
   give each reader only the brief, its packet, the chapter text and TEAM_CONTENT_RULES.md. The packet does not say which
   passages the script listed; do not tell the reader. Save each full reply to a text file.
4. **Page:** `python scripts/voice_page.py <folder> --returns <replies> --book <book_chNN.txt> --title "Chapter 11"`.
   It stops if a passage has no verdict and marks each rewrite that changed a number, a filled-in value or the length limit.
5. **Read the findings yourself** before Hala sees the page: drop one that breaks a written rule or reverses an approved
   wording (`git log` of the file, DECIDED.md), and correct each "Not ready" rewrite in `corrections.json` ({id: rewrite}).
   Check every OTHER note in the file itself: a sentence that is a wrong choice on purpose, or a hidden book passage, is
   not an error. Put the true ones in `facts.json` ([[where, now, proposed]]), then rebuild with `--corrections` and `--facts`.
6. **Hala approves the page.** Then the fixes go into the writer files, templates (tech block wording) or widgets by their
   own skills. A walked question that is changed loses its walk mark; say how many before asking for the yes.
7. **A pattern she approves** that the script did not list is added to `PATTERNS` in `voice_scan.py`; run `baseline` again.

## Testing the readers
Add `--controls` after any change to the brief or the patterns. It hides 12 real book passages and 6 planted AI-style
sentences in the packets, and `voice_page.py` prints how many of each were marked. Readers who mark book passages are
too strict; do not use that run. `controls_key.json` is never shown to a reader.

## Files
- `references/book_baseline.json`: counts and word list from the 12 BEG3 chapters. Rebuild with `voice_scan.py baseline`.
- `scan.json`, `summary.md`: every hit and the counts, including words the book never uses and repeated sentences.
