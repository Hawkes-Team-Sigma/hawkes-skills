# How a save actually reaches QB — and why the disarm-and-save ritual exists
## (measured 2026-09-03, against HQ Writer v2.11.48 and a live BEG4 Chapter 3 run)

Written after a folder runner wrote 38 questions with empty variable values.
Everything here is observed behaviour, not design intent.

---

## 1. There is no read endpoint

`/questionbuilder/api/questions` answers **POST and PUT only**. A GET by id
returns a 171-byte `application/json` 404, and reloading an edit screen issues
no question fetch at all: QB **server-renders the model into the page**.

Consequences:

- A tool that needs a question's payload reads it from the **Angular scope** —
  `angular.element(el).scope().nc.Question` — which is what the Collector has
  always done, and why it was written that way.
- Serialise it with `angular.toJson`, never `JSON.stringify`: Angular decorates
  `ng-repeat` items with `$$hashKey`, and `toJson` strips `$$`-prefixed keys.
- There is no server-side "give me question X" call to build a batch on.

---

## 2. The armed save patches the PAYLOAD. The disarmed save commits the SCOPE.

This is the mechanism behind the two-save ritual, and the single most expensive
thing in this document.

HQ Writer does **two unrelated things** when you press Save:

| what | where | what it carries |
|---|---|---|
| `installInterceptor()` rewrites the outgoing XHR body | payload | Name, statement, answers, tutor fields |
| the Save-click hook runs `expandVariableColumns(q)` | Angular scope | `nc.Question.Variables`, **including each variable's `Set`** |

The interceptor fires only while the writer is armed (`WRITER_KEY` in its own GM
storage). So:

- **Save 1, armed** — the payload is patched with the new content, and
  `expandVariableColumns` writes the variable Sets into the scope.
- **Save 2, disarmed** — nothing patches the body; the app serialises from the
  scope, which now holds the expanded Sets. **This is the save that commits the
  variable values.**

**Do only the first save and the question saves `200` with its variables
empty.** Answer text referencing `@Variable.VAR[H]` renders as
`Remove values: ,` and data tables render with blank cells. Nothing reports it —
not a 400, not a validator warning. Measured on 38 questions, 2026-09-03.

> **The corollary matters as much.** A disarmed save is only safe *after* an
> armed one, because it serialises whatever the scope holds. A runner that
> patches payloads directly (without `expandVariableColumns`) and then does a
> disarmed save will push the STALE on-screen content over the good data.

**For any automation: drive the writer, do not reimplement it.** Feed the JSON
into the writer's own file input (`#hq-writer-file`, via a `DataTransfer`, since
Tampermonkey storage is per-script and no other script can set `WRITER_KEY`),
wait for its panel to confirm `Variant loaded & armed`, click Save, click
`#hq-writer-clear`, click Save again. Every step is then the writer's own code
path. `Hawkes_QB_Batch_v0.3` does exactly this; v0.2 patched payloads itself and
is the version that caused the damage above.

`__HQ_WRITER.patchPayloadWith` is still the right tool for **validating** a
payload offline (that is what `Hawkes_QB_Preflight` uses it for). It is not
sufficient for saving one.

---

## 3. The seed-shape constraint is PER PATH, not global

`SERVER_FIELD_REFERENCE.md` §10 says the engine "can trim surplus answer slots
but cannot create missing ones." That is true of exactly one code path.

| path | answers | behaviour |
|---|---|---|
| `patchPayloadNativeSynthesis` — MC main step | `Math.min(qAnswers, slots)`, then truncates | **trims, never grows** |
| `patchPayloadNativeSynthesis` — FR main step | `while (len < qAnswers) push({…})` | grows |
| `patchPayloadMultiStepMixed` — MC | `while (len < qAnswers) push({…})` | grows |
| SBS sub-steps | built fresh from `sbs.answers` | grows |

So a base with too few MC slots silently drops answers **only** for
single-step MC questions.

**The constraint that actually binds a batch is STEP COUNT.** Both multi-step
paths patch `Math.min(qSteps.length, pSteps.length)` and neither truncates the
surplus, so:

- base with **fewer** steps than the question → the extra steps are dropped;
- base with **more** steps → the surplus stays and **saves as part of the
  question**, carrying another question's content.

Comparing only the authored steps hides the second case. A preflight must
compare `payload.Steps.length` to the authored count, not just walk the
authored ones.

Measured on BEG4 Chapter 3 (38 questions): a 1-step base passed 29 and failed 9;
a 3-step base passed 1 and failed 37. **One base per step count is required** —
Chapter 3 needs three.

---

## 4. What a `200` does not tell you

Three defects in this session all returned `200`:

1. variables never committed (the one-save bug above);
2. a 32-answer question clamped to QB's ceiling of 10 — `clampAnswers` logs and
   truncates, the server accepts what it is sent;
3. answers dropped by the MC trim in §3.

**A batch run's log is not evidence the content is right.** Verify by scraping
one question back with the Collector and diffing against its repo JSON.

Good news from that check, 2026-09-03: a full round trip through the writer
preserves hand-authored `mathml` **byte-for-byte** (26 `<mn>@Variable…` refs in
3.1.CQ7 went up and came back as 26). Accessibility work in the JSON survives a
push. What does not survive is a human opening the expression in the Expression
Builder — see `EXPRESSION_BUILDER_RULE.md`.
