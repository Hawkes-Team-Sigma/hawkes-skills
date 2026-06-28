---
name: hawkes-qb-sync
description: >
  Sync an SME-approved Hawkes QB question from the live QB platform back into the
  QB-source repo, and manage the question status pipeline + the /qb-writer/
  library. Use this whenever the user uploads a scraped question JSON
  (hawkes_qb_*.json) or a "Copy as Writer" file (hawkes_writer_*.json) and wants
  it synced into the repo; mentions syncing an approved question, the Hawkes QB
  Collector v4.12, the "⚡ Scrape current → Writer (B)" button, "🐛 Dump QB model",
  scrape_to_writer, json_to_iteration, regenerating an iteration .xlsx, the QB
  writer library page, question status (To do / In progress / SME review /
  Approved (needs sync) / Done), why the repo JSON is stale after an SME edited a
  question in QB, or extending the scraper to a question type (frPattern,
  multipleTextBoxes, per-step Step-By-Step, graphing). This is the POST-APPROVAL
  sync side — distinct from hawkes-qb-authoring (building new questions) and
  qb-question-review (proofing scraped questions).
---

# Hawkes QB Sync (approved question → repo)

After an SME reviews and approves a question **in the QB platform**, they often
edit it there. The repo's writer JSON (the build seed) is then **stale** — QB is
the source of truth. This skill pulls the approved version back into the repo in
writer (Format B) form, regenerates the iteration table, and tracks status.

Scripts (in `scripts/`): `scrape_to_writer.py`, `json_to_iteration.py`,
`sync_one.py` (gated orchestrator).

## Gated sync pipeline — hard AI-review gate (preferred)

Run the full sync through `scripts/sync_one.py`, which chains the steps with a
**hard AI-review gate**: the iteration `.xlsx` and the commit will **not** happen
until the question passes review. Order:

    scrape/convert -> save -> validate -> [AI REVIEW gate] -> iteration xlsx -> commit -> (you push)

The AI review is **your** job via the `qb-question-review` skill (no API key — you
are the reviewer). The gate is enforced with a marker file `<target>.review.json`,
so a script alone can't bypass it.

1. **prep** — convert (if a raw scrape) + save to the matched repo file + validate.
   Stops on a clean validation; writes the `awaiting-review` marker. No xlsx, no commit.

       python3 scripts/sync_one.py prep <scrape.json> --target "<...>/json writer/Chapter N/<name>_writer.json"

2. **AI review (the gate)** — run `qb-question-review` on the target JSON. Read the
   verdicts (Copy/Tutor, QB/Platform, SME/Stats). **If anything is a blocking issue,
   STOP** — fix the JSON and re-run `prep`. Only when it genuinely passes:

       python3 scripts/sync_one.py approve "<target>_writer.json" --reviewer Claude --notes "stats+tutor pass"

3. **finish** — refuses to run unless the marker says `approved`. Re-validates,
   builds the iteration xlsx, rebuilds the library page, and **commits**. It does
   **NOT push** — review the diff, then push yourself (push is irreversible; never
   auto-push).

       python3 scripts/sync_one.py finish "<target>_writer.json"

The manual steps below are exactly what `sync_one.py` automates — use them when you
need to do a step by hand or debug.

## When the user hands you a file

- **`hawkes_writer_*.json`** — already Format B, from the Collector's
  **⚡ Scrape current → Writer (B)** button (one click; no Capture / Copy-as-Writer
  / convert). It drops straight onto the repo file. **This is the normal path.**
- **`hawkes_qb_*.json`** — a legacy raw scrape (Format A: an array, has
  `iterations[]`, `_collector`, `_editUrl`; no `_writerMode`). Only old scrapes
  look like this; convert with `scrape_to_writer.py`.
- **`qb_model_dump_*.json`** — QB's raw internal model (from the **🐛 Dump QB
  model** debug button). Not a question file — it's for *extending* the collector
  to a new type (see below).

## What the v4.12 collector reproduces faithfully

The **⚡** button scrapes QB's current state straight to writer Format B, matching
what the **HQ Writer** loader expects (its Tampermonkey source is the authoritative
spec — read it when mapping a new field):

- single- & multi-step (`nativeSynthesis` / `multiStepMixed`), `questionHeader`
  from QB's `Question.Description`;
- MC answers (`{text, isCorrect, credit, explainError}`) and free-response
  (`{value, isCorrect, credit, …}`);
- **frPattern** — `multipleAnswers` (1 correct + distractors-with-EE → one box)
  vs `multipleTextBoxes` (one FR answer with N labeled boxes → expand each
  `TextBox` to an answer with prefix/suffix);
- **per-step Step-By-Step** — read from canonical `nc.Question.Steps[*].StepByStep`
  (mixed MC/FR sub-steps; `stepByStepHeader` from its `Description`);
- tutor Header/Body reconstruction (recap + statement/table above the divider).

Because it reads QB's *current* state, the scrape can be **more complete than an
older seed** (e.g. SBS the SME added in QB) — correct, not a bug.

**Extending to a new type:** if a type comes back wrong, have the user click
**🐛 Dump QB model** and send the dump. Diff QB's model fields against the authored
seed and the HQ Writer loader, map them, patch the collector, and verify in Node
against the dump. That's how multi-box, per-step SBS, and 5-step mixed questions
were added. **Not yet supported:** graphing answers (`startingGraphXml` /
per-answer `graphXml`, `Type='Graphing'`).

## Match the scrape to its repo file — by NAME, not id

QB assigns a fresh `questionId` on save, so the scrape's id will **not** match
any repo file. Match by the question **name/slot** (e.g. `BEG 4e 1.1.CQ3` →
`BEG_4e_1_1_CQ3_writer.json`). The name may gain an editor tag like
`(Business)`; map letter→field from the editor (CQ1a=Business, CQ1b=Sports…).

## The sync steps

1. Identify the scrape's `name`; find the matching active repo JSON by name/slot.
2. Convert (only if it's a raw `hawkes_qb_*` scrape):
   ```
   python3 scripts/scrape_to_writer.py <scrape.json> <target_writer.json>
   ```
   The converter unwraps the array, infers `_writerMode` (1 step →
   `nativeSynthesis`, 2+ → `multiStepMixed`), lifts `answerType` +
   `questionStatement` to the top, empties `iterations[]` (the `variables[].set`
   is the source), drops scraper artifacts, **keeps `_editUrl`**, and keeps the
   expression `mathml` (collector v4.12 captures it; older scrapes get a
   generated MathML for simple expressions).
3. Overwrite the repo JSON with the converted/writer file.
4. Validate: run `validate_format_b.py` (from `hawkes-beg-authoring-rules`) — 0
   errors required.
5. Regenerate the iteration table:
   ```
   python3 scripts/json_to_iteration.py <target_writer.json>
   ```
   Writes `<base>_iterations.xlsx` to the parallel `iteration tables/...` path
   (header `iter, A, B, …`; SVG/HTML columns shown as `[svg]`/`[style]`/`[html]`).
6. Rebuild the library page: `python3 QB-source/build_library.py`.
7. Tell the user to **push** (see below). The synced file carries `_editUrl`, so
   the library auto-shows it as **Done**.

## Status pipeline (the /qb-writer/ library)

Statuses: `To do · In progress · SME review · Approved (needs sync) · Done`.

| Stage | Status | Set by |
|---|---|---|
| Build / AI review / fix | **In progress** | automatic default (not-yet-synced file) |
| Ready for SME | **SME review** | user (manual) |
| SME approved, repo not refreshed | **Approved (needs sync)** | user (manual) |
| Synced back into repo | **Done** | automatic — a file with `_editUrl` shows Done |

The page (`build_library.py`) detects `_editUrl` in each JSON to set the default:
synced → **Done**, else → **In progress** (synced overrides a manual status).
Status is saved in the browser (`localStorage` key `qbLibStatus`), so it is
per-browser; the page self-heals unknown/renamed saved values.

## Publishing — REQUIRED, nothing is live until pushed

The live `/qb-writer/` only updates after a push + GitHub-Actions deploy of the
`beg-evaluation` repo (which carries `QB-source` as the `qb-writer` submodule):

```powershell
# 1. QB-source (questions, iteration tables, rebuilt page)
cd "<...>/QB-source"; python3 build_library.py; git add -A; git commit -m "..."; git push
# 2. bump the submodule so the site rebuilds
cd "<...>/beg-evaluation/qb-writer"; git checkout main; git pull origin main
cd ..; git add qb-writer; git commit -m "Update QB Writer Library"; git push
```

Always remind the user: **editing files locally does not change the live site —
only a push does.** Most "nothing changed" reports are a missing push.

## Gotchas
- Match by name/slot, never `questionId`.
- Convert raw `hawkes_qb_*` scrapes; `hawkes_writer_*` files are already Format B.
- Always re-validate after converting, and regenerate the iteration `.xlsx`.
- When a JSON's filename changes (e.g. a swap), archive its now-orphan
  iteration `.xlsx` too, or the library shows a phantom "no json" row.
- **Tutor Header/Body divider (fixed at source in v4.12):** QB stores each
  tutor field as a separate `Header` and `Content`. Collector **v4.12** joins
  them with the canonical `<br />\n<br />\n` divider, so the writer splits
  Header/Body correctly on reload (earlier versions joined with `\n\n`, which
  dropped the header into the body). No post-hoc divider guessing is needed.
  `scrape_to_writer.py` carries this through. Files scraped with an **older**
  collector are unreliable — **re-scrape them with v4.12** rather than patching.
  Validate with the **hawkes-beg-authoring-rules** `validate_format_b.py` (the
  house-rules one), not the stricter qb-authoring one whose `_writerMode` check
  false-flags valid `multiStepMixed` questions.
- **Tutor header carries the statement (v4.12):** QB stores the tutor as a recap
  (Header) + statement-plus-explanation (Content), so the question statement/data
  table lands in the *body*. v4.12 reconstructs it: it moves the Header/Body
  divider to *after* the question statement (detected by the data table block, or
  by matching the question statement / `questionHeader` prefix, or the explanation
  marker), so the recap **and** the full statement/table sit above the divider and
  only the explanation is below. Same logic in `scrape_to_writer.py`
  (`_apply_reconstruction`). Verify with `validate_format_b.py` — with the correct
  statement it now flags a table left in the body. Multi-step textual-scenario
  solution/hint depend on `questionHeader` being captured (v4.12 does) and are
  best-effort on the exact split — spot-check those.
- **Question statement & header (fixed in v4.12):** the statement now comes from
  QB's Angular model (`Steps[].Statement`), not the rendered preview (which used
  to capture the "Low/Medium/High Difficulty" tab labels), and the question
  header is captured into `questionHeader`.
- Collector lives at `QB-source/tools/Hawkes_QB_Collector_v4.12.user.js`. The
  **⚡ Scrape current → Writer (B)** button emits faithful Format B in one click
  (correct dividers, statement, question header, frPattern, per-step SBS, MC/FR).
  The **🐛 Dump QB model** button is for extending to new types.
- **tolerance / decimalAccuracy** come from QB's step `Metadata`, which may differ
  from an older seed's authoring values (QB's `DecimalAccuracy` is comparison
  precision, not display rounding). Exact round-trip would emit a per-step
  `metadata` object (HQ Writer v2.11.39 copies it into `pStep.Metadata`) — a known
  refinement, not yet implemented.
- **Editing the collector:** OneDrive can serve the sandbox a truncated/padded
  copy of the large `.user.js` (bash `node --check` may falsely fail). Edit via
  the Edit tool (Windows side); verify logic by extracting the changed function and
  running it in Node against a real dump, not by checking the whole file in bash.
- **OneDrive ⇄ git phantom deletions (warn the user before any commit):** OneDrive
  turns repo files into "cloud-only" placeholders, so `git status` can show `D `
  deletions of files that still exist — often paired with `??` untracked copies of
  the same name. Committing that would delete the collector / `build_library.py` /
  `index.html` / docs. Before advising a commit, check `git status` for phantom
  deletions; if present, have the user set the `GitHub` folder to "Always keep on
  this device", run `git add -A` to reconcile the `D`+`??` pairs, and confirm no
  `deleted:` lines for important files. Also verify the committed HEAD still
  contains those files (`git cat-file -e HEAD:<path>`) and that the synced JSON in
  HEAD is the fixed version before declaring success.
- **Two QB-source checkouts:** edits/scrapes live in the standalone
  `…/GitHub/QB-source`; the submodule `…/GitHub/beg-evaluation/qb-writer` is a
  separate clone bumped only at publish time. A "nothing to commit" in a
  `qb-writer`/`beg-evaluation` folder means the user is committing in the wrong
  place — direct them to the standalone QB-source.
- **Iteration `.xlsx` regen is mandatory after value edits** (`json_to_iteration.py`);
  it's the most-forgotten step. If only tutor text changed, the `.xlsx` legitimately
  won't change — confirm by comparing its contents to `variables[].set`, not its mtime.
