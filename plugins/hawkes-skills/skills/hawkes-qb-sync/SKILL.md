---
name: hawkes-qb-sync
description: >
  Sync an SME-approved Hawkes QB question from the live QB platform back into the
  QB-source repo, and manage the question status pipeline + the /qb-writer/
  library. Use this whenever the user uploads a scraped question JSON
  (hawkes_qb_*.json) or a "Copy as Writer" file (hawkes_writer_*.json) and wants
  it synced/converted into the repo; mentions syncing an approved question, the
  Hawkes QB Collector, "Copy as Writer", scrape_to_writer, json_to_iteration,
  regenerating an iteration .xlsx, the QB writer library page, question status
  (To do / In progress / SME review / Approved (needs sync) / Done), or why the
  repo JSON is stale after an SME edited a question in QB. This is the
  POST-APPROVAL sync side — distinct from hawkes-qb-authoring (building new
  questions) and qb-question-review (proofing scraped questions).
---

# Hawkes QB Sync (approved question → repo)

After an SME reviews and approves a question **in the QB platform**, they often
edit it there. The repo's writer JSON (the build seed) is then **stale** — QB is
the source of truth. This skill pulls the approved version back into the repo in
writer (Format B) form, regenerates the iteration table, and tracks status.

Scripts (in `scripts/`): `scrape_to_writer.py`, `json_to_iteration.py`.

## When the user hands you a file

- **`hawkes_writer_*.json`** — already Format B, from the Collector's
  **"📝 Copy as Writer"** button. No conversion needed; it drops straight onto
  the repo file.
- **`hawkes_qb_*.json`** — a raw scrape (Format A: an array, has `iterations[]`,
  `_collector`, `_editUrl`; no `_writerMode`). Convert it first with
  `scrape_to_writer.py`.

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
   expression `mathml` (collector v4.10 captures it; older scrapes get a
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
- **Multi-step questions:** the scraper emits the extra steps' Header/Body
  divider as `<br /><br />` (newlines lost), which fails the house-rules
  validator ("Header will be blank"). Collector **v4.11** repairs this in the
  "Copy as Writer" export, and `scrape_to_writer.py` repairs it for raw scrapes;
  for any file that slips through, run `scripts/fix_dividers.py <json>` (restores
  the first `<br /><br />` after a "You were asked to" header to
  `<br />\n<br />\n`). Validate with the **hawkes-beg-authoring-rules**
  `validate_format_b.py` (the house-rules one), not the stricter qb-authoring
  one whose `_writerMode` check false-flags valid `multiStepMixed` questions.
- Collector lives at `QB-source/tools/Hawkes_QB_Collector_v4.11.user.js`
  (captures MathML; "Copy as Writer" emits Format B and repairs multi-step
  dividers).
