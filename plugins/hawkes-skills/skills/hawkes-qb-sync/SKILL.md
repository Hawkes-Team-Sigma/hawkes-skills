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
  writer library page, question status (To do / In progress / Elite review /
  Sigma review / Edits needed / Approved (needs sync) / Done), why a synced
  question did not flip to Done, why the repo JSON is stale after an SME edited a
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

## FIRST: no repo file is not the same as a missing question

A scrape whose `name` matches **nothing** in the repo has two very different
causes, and they need opposite actions:

| | |
|---|---|
| never built in the repo | sync it in, then re-tag via `hawkes-qb-objectives` and set `field` |
| **built, then deliberately reverted** | do NOT sync it — the repo is correct and QB is stale |

**Check git before syncing an unmatched scrape:**

```bash
git log --oneline --all -- "*<slot>*"        # e.g. "*2_2_TB8*"
git log --oneline --all --grep="<slot>" -i   # e.g. --grep="TB8"
```

A revert commit is the answer. Real case, 2026-09-10: `BEG 4e 2.2.TB8` showed up
in a QB-vs-repo folder comparison as "in QB, no repo file", was scraped in as a
missing question, and was one step from being tagged — when
`3f45026 Revert 2.2.TB8 — the objective is already covered by TB7` turned out to
be the reason it was absent. That revert had removed the builder, the JSON, the
iteration table, the TOC row **and the minted objective `GD-10-R-06`**, which
existed only for that question.

Two tells that should stop you even before the git check:

- **The objective matcher points at a sibling question's objective.** That is the
  duplication the revert was usually about. Re-tagging would either double up the
  sibling's `objectiveId` or re-mint a code that was deliberately deleted. For
  2.2.TB8 the matcher's top hit was `GD-10-U-04` — which is 2.2.TB7's objective,
  and the exact reason for the revert.
- **The scrape has no `objectiveId`/`objective`/`field` AND no repo file.** Tags
  are always lost in a scrape (§ below), but a question that was ever synced has a
  repo file to restore them from. Nothing to restore from at all means it was never
  carried in the pipeline — ask why before assuming it should be.

When a question is confirmed reverted, the repo is right and **QB is the stale
side**: it stays live in its QB folder and re-appears in every folder comparison
until it is deleted there. Say so rather than syncing it back.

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
   **Tag preservation (critical):** QB has no place to store the pipeline tags,
   so a scrape never carries them back. Because the converter writes to the
   existing repo file, it now **preserves `objectiveId`, `objective`, `field`,
   `realData`, and `dataSource` from that file** before overwriting — so an SME
   edit + re-scrape never loses them. It prints a WARNING if a file ends up
   without `objectiveId`/`field` (a genuinely new question with nothing to
   preserve → re-tag it via `hawkes-qb-objectives` and set `field`).
3. Overwrite the repo JSON with the converted/writer file (tags carried through).
4. Validate: run `validate_format_b.py` (from `hawkes-beg-authoring-rules`) — 0
   errors required — and confirm `objectiveId` + `field` are present (the
   converter warns if not).
5. Regenerate the iteration table:
   ```
   python3 scripts/json_to_iteration.py <target_writer.json>
   ```
   Writes `<base>_iterations.xlsx` to the parallel `iteration tables/...` path
   (header `iter, A, B, …`; SVG/HTML columns shown as `[svg]`/`[style]`/`[html]`).
6. **(Now automatic on push.)** The `publish-qb-library.yml` Action rebuilds
   `index.html` and bumps the submodule for you — you only commit + push. Manual
   fallback `python3 QB-source/build_library.py` is in Publishing below.
7. Tell the user to **push QB-source `main`** (the Action does the rest). The
   synced file carries `_editUrl`, so the library knows it is synced — but do
   **not** promise it will show **Done**. For a CQ/RD it lands on **Sigma
   review**, and any stored status wins over both. See the pipeline below.

## Status pipeline (the /qb-writer/ library)

Statuses: `To do · In progress · Elite review · Sigma review · Edits needed ·
Approved (needs sync) · Done`. (**`SME review` is gone** — it split into Elite
review and Sigma review. The page migrates a stored `"SME review"` record to
`"Sigma review"` on load, so old records still resolve.)

| Stage | Status | Set by |
|---|---|---|
| Build / AI review / fix | **In progress** | automatic default (not-yet-synced file) |
| Ready for Team Elite | **Elite review** | user (manual) |
| Ready for Team Sigma | **Sigma review** | user (manual), or automatic on a synced CQ/RD |
| Reviewer wants changes | **Edits needed** | user/SME (manual) |
| SME approved, repo not refreshed | **Approved (needs sync)** | user (manual) |
| Reviewed and finished | **Done** | **user (manual)** — never automatic for a CQ/RD |

**Math sign-off gate (author, 2026-11-01).** A question with a computed
(free-response) answer cannot be set to **Approved (needs sync)** until its math
is signed off (`hawkes-qb-rebuild`, "The math sign-off"); the option is disabled
on the page and reads "needs math sign-off" or "math sign-off out of date". After
a sync, check the row still shows **math ✓**. **math: redo** right after a sync
means the keys or data read back from QB differ from the checked file: compare
the two and report the difference to Hala. Do not record a new sign-off to clear
it, and do not mark the question Done.

**Done is not automatic. Say so when you finish a sync.** The old rule
("a file with `_editUrl` shows Done") is dead; two things now override it.

*The baked default* (`build_library.py`, the `defstat` ladder ~line 270) is
resolved in this order — first match wins:

1. `placeholder` → **To do**
2. lesson in `LESSON_STATUS` → that value (currently `1.1` → Done, `6.2`/`6.4`
   → Sigma review). Baked so real progress survives a rebuild.
3. `elite` in the key → **Sigma review**
4. `synced` (has `_editUrl`) → **Sigma review** if the key matches
   `[._-](cq|rd)\d`, else **Done**
5. otherwise → **In progress**

So step 4 is the trap: a synced **CQ or RD never defaults to Done**, by design —
a conceptual question coming back from QB still wants Sigma's eyes. Only
non-CQ/RD questions reach Done automatically.

*The shared store then overrides the default unconditionally.* `loadStatuses`
sets `sel.value = rec.status` for any row with a stored record whose status is
in `STATUSES` — there is **no** "synced wins" check. A question left at
**Approved (needs sync)** before the sync still reads that afterwards. Nothing
clears a stale status on sync; the user re-sets it on the page (bulk-select
works).

**Status + notes are shared team-wide, not per-browser.** The page reads/writes a
server store via `GET`/`POST /api/statuses` (see `loadStatuses`/`postStatus`/
`wireNotes` in the generated `index.html`), each record carrying `status`, `notes`,
`updatedBy`, and `updatedAt`. So when an SME sets a status (e.g. **Edits needed**)
or leaves a note, everyone sees it on their next page load/refresh — there is no
live push, so it updates on refresh, not instantly. The store is the source of
truth; the baked-in defaults only show until it loads. (Older builds used a
per-browser `localStorage` key `qbLibStatus` — that is no longer how it works.)

To add or reorder a status, edit the `STATUSES` list in `build_library.py` and its
matching CSS/JS touchpoints: the `--<name>` color var, `.sumpill.s-<name>`, the two
`li.row[data-status="…"]` rules (select border + box-shadow), the bulk-set
`<option>`, the filter `.chip[data-f="…"]`, and the `cls` map in `updateSummary()`.
Then rebuild (`python3 build_library.py`) and push so the Action redeploys.

## Publishing — AUTOMATED via GitHub Action (preferred)

Publishing is now hands-off. A GitHub Action in **QB-source**
(`.github/workflows/publish-qb-library.yml`) runs on every push to `main` and:

1. rebuilds `index.html` (`python3 build_library.py`) and commits it back with
   `[skip ci]` so it doesn't re-trigger itself;
2. checks out `beg-evaluation`, bumps the `qb-writer` submodule to the new
   QB-source `main`, and pushes;
3. that push fires `beg-evaluation`'s Azure Static Web Apps deploy, which
   rebuilds the live `/qb-writer/` page.

So the whole publish flow is just: **commit your question changes to QB-source
and push.** No manual `build_library.py`, no submodule bump, no `git pull` dance.

**One-time setup:** the Action writes to a *second* repo, so it needs a token.
Create a PAT with **Contents: read+write on both `QB-source` and
`beg-evaluation`** (classic `repo` scope is simplest; a fine-grained token must
include both repos and be org-approved; authorize SSO if the org uses it). Store
it in QB-source → Settings → Secrets and variables → Actions as
**`BEG_EVAL_TOKEN`**. A `403 "Write access to repository not granted"` on the
bump step means the token lacks **write** on `beg-evaluation` (it could read —
the checkout passed — but not push); fix the token and **Re-run failed jobs**.

**Manual fallback** (Action disabled or failing):

```powershell
# 1. QB-source: rebuild page + commit + push
cd "<...>/QB-source"; python3 build_library.py; git add -A; git commit -m "..."; git push
# 2. bump the submodule so the site rebuilds
cd "<...>/beg-evaluation/qb-writer"; git checkout main; git pull origin main
cd ..; git add qb-writer; git commit -m "Update QB Writer Library"; git push
```

Always remember: **editing files locally does not change the live site — only a
push (which now triggers the Action) does.** Most "nothing changed" reports are a
missing push, a stale `index.html` (now auto-rebuilt), or one of the git gotchas
below.

## Post-sync normalisation — THREE things every scrape gets wrong
### (measured on 6.2.CQ8/CQ9/CQ10 with Collector v4.27, 2026-08-18)

Do these on every synced file, before validating. None is a collector bug and
none will ever stop happening — they are properties of QB's own storage.

**1. Tags are always lost.** QB has nowhere to keep `objectiveId`, `objective`,
`field`, `realData` or `dataSource`, so a scrape carries **none** of them. All
three files above came back with all five absent. Restore from the repo file
before overwriting — the repo is the only tag source there is.

**2. Body paragraph breaks come back as DIVIDERS.** QB stores a paragraph break
in the Content box as `<br />\n<br />\n`, which is divider-shaped. `flattenHdr()`
collapses those **inside the Header only** — the Body is reproduced faithfully,
dividers and all. CQ8 and CQ10 came back with **3 dividers per solution field**
where the repo had 1. The writer splits on the FIRST divider, so the split is
still correct, but the extra ones render as oversized gaps and fail the house
rule. **The `<br /><br />` vs `<br />\n<br />\n` distinction cannot survive a
round trip for body text.** Keep the first divider, demote the rest:

```python
DIV=re.compile(r'<br\s*/?>\s*\n\s*<br\s*/?>\s*\n')
def keep_first_divider(t):
    m=DIV.search(t)
    return t if not m else t[:m.end()] + DIV.sub('<br /><br />', t[m.end():])
```

**3. A true minus (U+2212) comes back as an ASCII hyphen.** The collector does no
character normalisation, so this is QB-side. CQ8 lost it on 10 values, CQ10 on
20. It matters because those columns feed `<mn>@Variable.VAR[X]</mn>`, and an
ASCII hyphen inside `<mn>` is not a numeric literal — the reader spells the token
out, which is the "minus 1 period 45" defect from 6.2.CQ2. Restore the repo's
character wherever a cell differs *only* by the sign glyph:

```python
if a!=b and a.replace('−','-')==b: dr[i]=a       # a=repo, b=scrape
```

> **`_collector` lies.** v4.27 still stamps `'hybrid-v4.12'`. You cannot tell the
> collector version from a scrape — ask the user, and treat the stamp as noise.

## Gotchas
- Match by name/slot, never `questionId`.
- Convert raw `hawkes_qb_*` scrapes; `hawkes_writer_*` files are already Format B.
- **Copy Data button falls BELOW the divider on scrape (v4.12 reconstruction):**
  QB stores the tutor recap/statement split, and the collector re-places the
  Header/Body divider right after `</table>` — orphaning the Copy Data button
  into the body (`</table><br />\n<br />\n<button …>Copy Data</button>`).
  After every merge, move the button back up: `</table><button …>Copy Data</button>&nbsp;`
  then the divider. The house-rules `validate_format_b.py` now FAILS on this
  pattern (and on missing `width: 500px`, raw numbers in data-table `<td>`s,
  "You can also use" wording, and `font-style:italic`) — so always validate with
  the **hawkes-beg-authoring-rules** validator after a merge; it catches QB's
  markup drift automatically.
- **A scrape can be OLDER than the repo.** Repo-side work added after the last
  QB paste (tech widgets, precision columns, new variable columns) is absent
  from the scrape. Never blind-overwrite: diff first, use the scrape as base
  (QB truth + SME edits), then re-apply repo-only additions, then remind the
  user to re-paste the merged version into QB.
- Always re-validate after converting, and regenerate the iteration `.xlsx`.
- When a JSON's filename changes (e.g. a swap), archive its now-orphan
  iteration `.xlsx` too, or the library shows a phantom "no json" row.
- **Tutor Header/Body divider — fully fixed in Collector v4.18 (2026-08-11).**
  QB stores each tutor field as two separate textareas, `#solutionHeader` /
  `#solutionContent` (`sc.Step.Solution.Header` / `.Content`), and the same for
  Hint and GeneralExplainError. **The divider does not exist in QB** — the
  Collector constructs it when it joins the two boxes. v4.12 joined them
  correctly and then `reconstructHeader()` undid the join, so the fix took two
  further versions to get right:

  | Version | Behaviour |
  |---|---|
  | v4.12/4.16 | joins correctly, then `reconstructHeader` re-derives a boundary heuristically — overshot and pulled body text up into the Header |
  | v4.17 | skipped `reconstructHeader` for authoritative fields — but that also skipped the header **flattening** it did, producing TWO dividers so the writer split mid-Header |
  | **v4.18** | flattens divider-shaped breaks INSIDE the Header at join time, and skips only the boundary *guess* |

  The subtlety that cost two rounds: `reconstructHeader` does **two** jobs. The
  boundary guessing is wrong for a field QB already split; the header flattening
  is **essential**, because QB's Header box legitimately contains its own
  `<br /><br />` paragraph breaks (`…information.<br /><br />A bolt manufacturer…`)
  and the writer splits on the FIRST divider it finds. v4.18:

  ```js
  const flattenHdr = h => h.split('<br />\n<br />\n').join('<br /><br />');
  [flattenHdr(cleanHtml(obj.Header)), cleanHtml(obj.Content)].join(DIV)
  ```

  Confirmed end to end: a v4.18 scrape loaded back through the writer reproduces
  the identical question. Files scraped with **v4.17 or earlier** are unreliable —
  re-scrape with v4.18 rather than patching. `fix_dividers.py` and
  `scrape_to_writer.py` still carry a repair for older scrapes; both are no-ops
  on v4.18 output.

- **Collector v4.19-v4.23 (2026-08-12).** v4.18 fixed the divider for the MAIN
  step only, and three answer-shape bugs were still live. Use **v4.24**; discard
  4.19 through 4.23, each of which shipped incomplete:

  | Version | State |
  |---|---|
  | v4.19 | branched from v4.16 by mistake -- silently lost every v4.18 divider fix |
  | v4.20 | intended two grouping fixes, a failed assertion aborted the patch before the write, so only the SBS half landed |
  | v4.21 | added the additional-step flag, still missing main-step grouping |
  | v4.22 | grouping correct, but the SBS frPattern LABEL still said 'multipleTextBoxes' |
  | v4.23 | correct, but SBS still flattened a SINGLE multi-box answer |
  | **v4.24** | all six, each verified present in the file rather than trusted from the patch output |

  What v4.23 adds on top of v4.18:

  1. **Additional steps carry `_tutorAuthoritative`.** v4.18 wired it for step 1
     only, so `reconstructHeader` kept re-deriving the boundary for every later
     step -- 3.3.TB5 step 2's GEE split after the restatement and left the
     data-set link block as the entire Body while step 1 was correct.
  2. **N answers x M text boxes is preserved**, main step and SBS sub-steps
     alike. The old code expanded every box into its own answer: lossless for a
     single answer (the writer's `multipleTextBoxes` collapse rebuilds it), but
     for several it destroyed the grouping. 3.3.CQ1 (8 FRAnswers x 4 TextBoxes)
     scraped as 32 flat answers with `credit=100` copied onto four of them, and
     a reload collapsed all 32 into ONE answer with 32 boxes. v4.22 emits
     per-answer `textBoxes[]` with `frPattern='multipleAnswers'`, the shape
     Writer v2.11.38 + v2.11.34 already support.

  3. **The SBS frPattern LABEL must agree with the shape.** v4.20 preserved the
     grouping but left the label at `multipleTextBoxes`, which tells the writer
     "ONE FRAnswer with N TextBoxes" -- a reload would have collapsed the answers
     and kept only the first. 3.2.CQ1 step0 sbs[2] carries two answers, the
     accepted form with and without `\percent`, both credit=100; the second
     would have been lost and students entering the un-suffixed form marked
     wrong. A genuinely single multi-box answer is still `multipleTextBoxes`.

  Confirmed against live scrapes, each matched field-by-field against the repo or
  a QB model dump: 3.3.TB5 (both steps split correctly), 3.3.CQ1 (8 answers x 4
  boxes, 1 correct), 12.2.TH6 (3 x 3 on step 1 of a 6-step question), 3.2.CQ1
  (5 x 6 on the main step AND 2 x 2 in SBS), 10.5.PCN16 (byte-identical round
  trip).

  4. **SBS keeps `textBoxes[]` unconditionally** (v4.24). v4.20 preserved the
     grouping only when a sub-step had MORE THAN ONE multi-box answer, leaving a
     single multi-box answer on the flattening path. There is no reason to
     flatten in either case -- the writer reads `textBoxes[]` directly.

  **A note on comparing against the repo.** Twice today a repo seed disagreed
  with QB and the seed was the stale one: 11.3.2 (Set 43 columns vs SetMathML 49)
  and 10.5.QB3 TT (repo `_v4` seed has 3 SBS text boxes, QB has 1). When a scrape
  and a repo file differ, get a **Dump QB model** before concluding the scraper
  is wrong -- QB is the source of truth, and the `_v*` seeds in BEG 3e 10.5 look
  like undeployed drafts.

- **Entity encoding across a round trip (2026-08-12).** QB preserves typographic
  entities and decodes mathematical ones: `&nbsp;`, `&rsquo;` and `&mdash;` come
  back as entities; `&sigma;` and `&le;` come back as literal `σ` and `≤`. A rule
  written as an entity is therefore safe for the first group and not for the
  second -- check for the literal character when the symbol is mathematical.

- **What the scrape does and does not carry.** Metadata round-trips completely
  (`Tolerance`, `DecimalAccuracy`, `TextBoxSize`, `ShowPreviousStepAnswer`,
  `Evaluation`, `EvaluateAs`, `Separator`, `ShuffleSetOfValues`,
  `RequireUnsimplifiedCheck`, `AnswersPerLine`), as do per-answer
  `tolerance`/`decimalAccuracy`/`credit` and every expression's `value` +
  `mathml`. **Native graphs (`qml_`/`<graph>`) still do not round-trip** — fix
  those in QB and re-scrape.

- **SBS sub-step tutor fields.** `StepByStep.Description` is the step-by-step
  header and IS captured (as `stepByStepHeader`). The per-sub-step
  `Steps[i].Hint/.Solution/.GeneralExplainError` are usually `null`; v4.18 reads
  their `.Header` too if ever populated, and no longer stringifies the object
  into a literal `"[object Object]"` when `.Content` is empty.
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
- **`.gitignore` clobber silently eats NEW files (the worst trap):** if a bare
  `*` line ends up in `QB-source/.gitignore` — e.g. the `qb-writer` submodule's
  `.gitignore` (which *is* `*`) bleeds over, or a bad/UTF-16 encoding makes git
  parse a line as `*` — git **ignores every new file** while still tracking
  already-committed ones. So edits to existing questions commit fine and only
  brand-new question files vanish: no error, just absent from `git status` and
  GitHub Desktop. Diagnose with
  `git check-ignore -v "BEG4/json writer/Chapter 1/ZZZ_test_writer.json"` — it
  prints the offending `source:line:pattern`. Fix by rewriting `.gitignore` clean
  in ASCII (PowerShell `Set-Content -Encoding ascii`), keeping only `~$*`,
  `.DS_Store`, `Thumbs.db`, `desktop.ini`, `*.review.json`. Stop-gap to commit a
  file right now: `git add -f <path>`.
- **OneDrive cloud-only placeholders:** files written by an agent/tool may sit as
  cloud-only stubs that git and GitHub Desktop don't list as changes (they exist
  with real `Length` but won't show). Right-click the `GitHub` folder → **Always
  keep on this device**, or open/read the file to materialize it. OneDrive also
  sometimes serves a **truncated** copy of large files (`build_library.py`, the
  collector `.user.js`) to a sandbox/agent — run or edit those on the real
  machine, not the sandbox, or you'll get bogus syntax errors.
- **Two QB-source checkouts:** edits live in the standalone `…/GitHub/QB-source`;
  `…/GitHub/beg-evaluation/qb-writer` is the **submodule** (a second clone of the
  same repo) whose `.gitignore` is `*` — it ignores everything, so **never edit
  question files there**, they're inert. A "nothing to commit" in a
  `qb-writer`/`beg-evaluation` folder means the user is committing in the wrong
  place — direct them to the standalone QB-source. To stop GitHub Desktop nagging
  that the submodule is "dirty," run once inside `beg-evaluation`:
  `git config submodule.qb-writer.ignore dirty`.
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
- **Iteration `.xlsx` regen is mandatory after value edits** (`json_to_iteration.py`);
  it's the most-forgotten step. If only tutor text changed, the `.xlsx` legitimately
  won't change — confirm by comparing its contents to `variables[].set`, not its mtime.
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
