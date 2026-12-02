#!/usr/bin/env python3
"""Sign-off for script-built QB questions (decided 2026-11-01).
Bundled copy of QB-source tools/math_signoff.py for the content gate (keep the two in step).

A question cannot be set to "Approved (needs sync)" until a person has signed
off every kind of part it has:

MATH sign-off: free-response parts, and multiple-choice parts whose choices are
numbers (the correct choice is a computed value).
  1. the method (formula, tail, degrees of freedom, rounding rule) was checked
     against the stem and the book;
  2. one iteration (pick the most extreme one) was worked BY HAND from the stem,
     as a student sees it;
  3. every computed part's hand answer matches that iteration's key: a
     free-response part after rounding to its decimal places, a numeric
     multiple-choice part after rounding to the decimals the correct choice shows;
  4. who checked it, and when.

CONCEPT sign-off: multiple-choice parts whose choices are words.
  1. a person read EVERY scenario (versions that repeat a scenario with new numbers
     count once) and confirmed the keyed answer is right in each one and no wrong
     choice could fairly be defended;
  2. how many scenarios were read, who, and when.

Each record stores a fingerprint. If anything it covers changes later (a rebuild
from review notes, or the version read back from QB after approval), the record
reads "redo" and approval is blocked again.
- math covers every data value, key, expression and answer setting;
- concept covers all of that plus the stem, the part questions and the choices.
So a wording-only fix redoes the concept sign-off but not the math one.

Fingerprint v2 (Hala 2026-12-02 "Fix the gate"): the same contents, but every @Variable.X[COL] /
\variable[X][COL] reference is replaced by that column's values in every version, and columns are
kept by their values, not their letters (empty columns are not counted). Moving data to other
column letters therefore changes nothing; a changed value, key, expression or setting still does.
A record is current when its "fingerprint" (v1) equals today's v1 OR its "fp_v2" equals today's v2;
new records store both. Records made before v2 store only v1: `carry` adds fp_v2 to such a record
only when the copy that was signed (--from-file) still has the stored v1 fingerprint AND has the
same v2 as the question now (the two differ in column letters only). It records no new approval.

Records live in math_signoff.json at the repo root, keyed by the question's file
name (without _writer.json / .json), so moving a file keeps its record.

Usage (Claude runs this when a person reports their check):
  python3 tools/math_signoff.py check "<question json>"
  python3 tools/math_signoff.py add "<question json>" --iter 17 \
      --hand 1=0.2345 --hand 2=-2.70 --by Hala --method-ok
  python3 tools/math_signoff.py concept "<question json>" --scenarios-read 6 \
      --by Elite --keys-ok
  python3 tools/math_signoff.py carry "<question json>" --kind math \
      --from-file "<the copy that was signed>"     (run by Hala, never by Claude)
"""
import argparse, datetime, hashlib, json, os, re, sys
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the content gate keeps its sign-offs next to the files (_content_gate/signoffs.json) and sets
# MATH_SIGNOFF_STORE; the QB-source copy keeps math_signoff.json at the repo root
STORE = os.environ.get("MATH_SIGNOFF_STORE") or os.path.join(ROOT, "math_signoff.json")
VAR_RE = re.compile(r"^\\variable\[([^\]]+)\]\[([A-Za-z]+)\]$")
VAR_ANY = re.compile(r"\\variable\[([^\]]+)\]\[([A-Za-z]+)\]")
AT_EXPR = re.compile(r"@Expression\[(\d+)\]")
AT_VAR = re.compile(r"@Variable\.([A-Za-z0-9_]+)\[([A-Za-z]+)\]")
NUM_RE = re.compile(r"^\s*\$?\s*(-?\d[\d,]*\.?\d*|-?\.\d+)\s*(%|[A-Za-z][A-Za-z ]{0,20})?\s*$")


# ---------- reading a question ----------

def file_key(path):
    return re.sub(r"(_writer)?\.json$", "", os.path.basename(path), flags=re.I)


def load_q(path):
    d = json.load(open(path, encoding="utf-8"))
    if isinstance(d, list):
        d = d[0] if d else {}
    return d


def col_index(letters):
    n = 0
    for ch in letters.upper():
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def var_rows(q):
    """{variable name (lower case): list of rows} for Set variables."""
    out = {}
    for v in q.get("variables") or []:
        if isinstance(v, dict) and isinstance(v.get("set"), list):
            out[str(v.get("name")).lower()] = v["set"]
    return out


def n_iterations(q):
    rows = var_rows(q)
    return max((len(r) for r in rows.values()), default=1) or 1


def cell(rows, name, col, i):
    r = rows.get(str(name).lower())
    c = col_index(col)
    if not r or i >= len(r) or c >= len(r[i]):
        return None
    return str(r[i][c]).strip()


def norm(x):
    s = str(x).strip()
    try:
        return repr(round(float(s), 12))
    except ValueError:
        return s


def resolve(value, rows, i):
    """A free-response answer's value in iteration i (0-based), or None."""
    s = re.sub(r"\\percent$|\\%$", "", str(value).strip())
    m = VAR_RE.match(s)
    if m:
        return cell(rows, m.group(1), m.group(2), i)
    try:
        float(s)
        return s
    except ValueError:
        return None


def expr_values(q):
    return {int(e.get("index", -1)): str(e.get("value", "")) for e in q.get("expressions") or []}


def render_text(text, q, rows, i):
    """A choice's text in iteration i with expressions and variables filled in."""
    exprs = expr_values(q)

    def fill_vars(s):
        s = VAR_ANY.sub(lambda m: cell(rows, m.group(1), m.group(2), i) or m.group(0), s)
        return AT_VAR.sub(lambda m: cell(rows, m.group(1), m.group(2), i) or m.group(0), s)

    s = AT_EXPR.sub(lambda m: fill_vars(exprs.get(int(m.group(1)), m.group(0))), str(text))
    s = fill_vars(s)
    s = re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ")
    s = s.replace("\\percent", "%").replace("\\%", "%").replace("\\$", "$")
    s = re.sub(r"\\[,;! ]", "", s)
    s = re.sub(r"\\(text|mathrm)\{([^}]*)\}", r" \2", s)   # units such as \text{ years}
    return s.strip()


def as_number(s):
    m = NUM_RE.match(s or "")
    if not m:
        return None
    return m.group(1).replace(",", "")


def step_type(s):
    return str(s.get("answerType", "")).lower()


def step_kind(q, s):
    """'math' for a computed part, 'concept' for a word-choice part, '' otherwise."""
    t = step_type(s)
    if t == "freeresponse":
        # letters or words typed in a box (A, B, C) are a reading task, not a computation
        rows = var_rows(q)
        vals = []
        for a in s.get("answers") or []:
            if (a.get("credit") or 0) < 100 and not a.get("isCorrect"):
                continue
            for b in (a.get("textBoxes") or [a]):
                v = resolve(b.get("value"), rows, 0)
                vals.append(v if v is not None else render_text(str(b.get("value", "")), q, rows, 0))
        if vals and all(re.fullmatch(r"[A-Za-z]+", str(v).strip()) for v in vals):
            return "concept"
        return "math"
    if t == "multiplechoice":
        rows, n = var_rows(q), n_iterations(q)
        correct = [a for a in s.get("answers") or [] if a.get("isCorrect")]
        if correct and all(as_number(render_text(correct[0].get("text", ""), q, rows, i)) is not None
                           for i in range(n)):
            return "math"
        return "concept"
    return ""


def kinds_needed(q):
    return sorted({k for k in (step_kind(q, s) for s in q.get("steps") or []) if k})


def scenario_count(q):
    """Versions that differ only in numbers count as one scenario."""
    rows = var_rows(q)
    if not rows:
        return 1
    n = n_iterations(q)
    seen = set()
    for i in range(n):
        key = []
        for name in sorted(rows):
            r = rows[name]
            if i < len(r):
                key.append(tuple(str(c).strip() for c in r[i] if as_number(str(c)) is None
                                 and not str(c).strip().startswith("<")))
        seen.add(tuple(key))
    return max(1, len(seen))


# ---------- fingerprints ----------

def _math_blob(q):
    """What the math sign-off certifies (narrowed 2026-11-17, fp 4): the computed parts' answers and settings, the
    expressions those answer values use, data tables, and the number cells the question shows or an answer uses
    (a number shown only in the Solution, hint or a note is display, not certified)."""
    rows = var_rows(q)
    msteps = [s for s in q.get("steps") or [] if step_kind(q, s) == "math"]
    ans_vals = json.dumps([[a.get("value", a.get("text", "")), [b.get("value") for b in a.get("textBoxes") or []]]
                           for s in msteps for a in s.get("answers") or []])
    used_cols = set(VAR_ANY.findall(ans_vals)) | set(AT_VAR.findall(ans_vals))
    used_cols = {(n.lower(), c.upper()) for n, c in used_cols}
    # what the student is given: header, statement, each part's question and choices, and the expressions there
    given = json.dumps([q.get("questionHeader"), q.get("questionStatement")] +
                       [[s.get("questionStatement"), s.get("questionTemplate"),
                         [a.get("text") for a in s.get("answers") or []]] for s in q.get("steps") or []])
    ev = expr_values(q)
    given += json.dumps([ev.get(int(i), "") for i in AT_EXPR.findall(given)])
    shown_cols = {(n.lower(), c.upper()) for n, c in set(VAR_ANY.findall(given)) | set(AT_VAR.findall(given))}
    data = {}
    for name, r in sorted(rows.items()):
        keep = []
        for ci in range(max((len(x) for x in r), default=0)):
            colv = [str(x[ci]) if ci < len(x) else "" for x in r]
            letters = ""
            n = ci + 1
            while n:
                n, rem = divmod(n - 1, 26)
                letters = chr(65 + rem) + letters
            if ((name, letters) in used_cols or ((name, letters) in shown_cols and any(as_number(v) is not None for v in colv))
                    or any("<td" in v for v in colv)):
                keep.append((letters, [norm(v) for v in colv]))
        data[name] = keep
    steps = []
    for s in msteps:
        md = s.get("metadata") or {}
        steps.append({
            "type": str(s.get("answerType", "")),
            "dp": str(md.get("DecimalAccuracy", "")),
            "tol": str(md.get("Tolerance", "")),
            "answers": [[a.get("credit"), bool(a.get("isCorrect")), str(a.get("value", a.get("text", ""))).strip(),
                         [str(b.get("value", "")).strip() for b in a.get("textBoxes") or []]]
                        for a in s.get("answers") or []],
        })
    used = {int(i) for i in AT_EXPR.findall(ans_vals)}
    exprs = sorted((k, v.strip()) for k, v in expr_values(q).items() if k in used)
    return {"data": data, "steps": steps, "expressions": exprs, "fp": 4}

def _blob(q, kind):
    blob = _math_blob(q)
    if kind == "concept":
        blob["text"] = [str(q.get(k, "")).strip() for k in ("questionHeader", "questionStatement", "scenario")]
        blob["parts"] = [[str(s.get("questionStatement", "")).strip(),
                          [str(a.get("text", "")).strip() for a in s.get("answers") or []]]
                         for s in q.get("steps") or []]
    return blob


def fingerprint(q, kind="math"):
    """v1: column letters are part of what is fingerprinted."""
    return hashlib.sha256(json.dumps(_blob(q, kind), sort_keys=True).encode("utf-8")).hexdigest()[:16]


def _column_token(rows, name, letters):
    """A column reference as its values in every version (None for an unknown variable set)."""
    r = rows.get(str(name).lower())
    if r is None:
        return None
    c = col_index(letters)
    return "{col:" + "|".join(norm(x[c]) if c < len(x) else "" for x in r) + "}"


def _letters_resolved(x, rows):
    if isinstance(x, str):
        x = VAR_ANY.sub(lambda m: _column_token(rows, m.group(1), m.group(2)) or m.group(0), x)
        return AT_VAR.sub(lambda m: _column_token(rows, m.group(1), m.group(2)) or m.group(0), x)
    if isinstance(x, dict):
        return {k: _letters_resolved(v, rows) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_letters_resolved(v, rows) for v in x]
    return x


def fingerprint_v2(q, kind="math"):
    """The same contents as fingerprint(), independent of iteration-table column letters (2026-12-02):
    every variable reference is replaced by its column's values in every version, the kept data columns
    are listed by their values (sorted, letters dropped) and an empty column is not counted."""
    rows = var_rows(q)
    blob = _blob(q, kind)
    blob["data"] = {name: sorted(json.dumps(vals) for _, vals in cols if any(v != "" for v in vals))
                    for name, cols in blob["data"].items()}
    blob = _letters_resolved(blob, rows)
    blob["fp"] = "v2"
    return hashlib.sha256(json.dumps(blob, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def is_current(rec, q, kind, fps=None):
    """True when a record still covers the question: v1 fingerprint equal, or v2 equal (letters moved only)."""
    v1, v2 = fps or (fingerprint(q, kind), fingerprint_v2(q, kind))
    return rec.get("fingerprint") == v1 or (bool(rec.get("fp_v2")) and rec.get("fp_v2") == v2)


# ---------- store and status ----------

def load_store():
    if os.path.exists(STORE):
        return json.load(open(STORE, encoding="utf-8"))
    return {}


def save_store(store):
    with open(STORE, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2, ensure_ascii=False, sort_keys=True)
        f.write("\n")


def _rec_ok(rec, kind):
    if not rec:
        return False
    if rec.get("type") == "review":          # an SME review that covers this kind
        return bool(rec.get("counted"))
    return bool(rec.get("match") and rec.get("method_ok")) if kind == "math" else bool(rec.get("counted"))


def checks(entry, kind):
    """Every recorded check of one kind (a question may have two independent ones)."""
    out = list(entry.get(kind + "_checks") or [])
    if entry.get(kind) and entry[kind] not in out:
        out.append(entry[kind])
    return out


def statuses(path, store=None):
    """{kind: 'ok' | 'redo' | 'none'} for each kind of sign-off the question needs.
    'ok' when at least one counted check still matches the question as it is now."""
    try:
        q = load_q(path)
    except Exception:
        return {}
    entry = (store if store is not None else load_store()).get(file_key(path)) or {}
    out = {}
    for kind in kinds_needed(q):
        good = [c for c in checks(entry, kind) if _rec_ok(c, kind)]
        if not good:
            out[kind] = "none"
        else:
            fps = (fingerprint(q, kind), fingerprint_v2(q, kind))
            out[kind] = "ok" if any(is_current(c, q, kind, fps) for c in good) else "redo"
    return out


def status_for(path, store=None):
    """Overall: '' (nothing needed), 'ok', 'redo' (something changed), 'none'."""
    st = statuses(path, store)
    if not st:
        return ""
    if "none" in st.values():
        return "none"
    if "redo" in st.values():
        return "redo"
    return "ok"


# ---------- commands ----------

WORDS = {"ok": "signed off, unchanged since",
         "redo": "was signed off, but something it covers has changed since: redo it",
         "none": "not signed off"}


def cmd_check(a):
    q = load_q(a.json)
    st = statuses(a.json)
    if not st:
        print(f"{file_key(a.json)}: no part needs a sign-off")
    for kind, s in st.items():
        print(f"{file_key(a.json)}: {kind} {WORDS[s]}")
    parts = ", ".join(f"{s.get('step')} ({step_kind(q, s) or 'none'})" for s in q.get("steps") or [])
    print(f"iterations: {n_iterations(q)}; scenarios: {scenario_count(q)}; parts: {parts}")
    rec = load_store().get(file_key(a.json))
    if rec:
        print(json.dumps(rec, indent=2))


STATED = [(r"nearest whole|whole number|nearest dollar|nearest integer", 0), (r"nearest tenth|one decimal place", 1),
          (r"nearest hundredth|nearest cent|two decimal places", 2), (r"three decimal places|nearest thousandth", 3),
          (r"four decimal places", 4)]


def stated_decimals(text):
    """The rounding the part tells the student (it can differ by version), or None."""
    for pat, dp in STATED:
        if re.search(pat, text or "", re.I):
            return dp
    return None


def round_half_up(x, dp):
    q = Decimal(1).scaleb(-dp) if dp > 0 else Decimal(1)
    return Decimal(str(x).replace(",", "")).quantize(q, rounding=ROUND_HALF_UP)


def decimals_shown(s):
    return len(s.split(".")[1]) if "." in s else 0


def cmd_add(a):
    q = load_q(a.json)
    steps = [s for s in q.get("steps") or [] if step_kind(q, s) == "math"]
    if not steps:
        sys.exit("This question has no computed part; no math sign-off is needed.")
    n = n_iterations(q)
    if not 1 <= a.iter <= n:
        sys.exit(f"Iteration must be 1 to {n}.")
    hand = {}
    for h in a.hand or []:
        k, _, v = h.partition("=")
        hand[int(k)] = v.strip()
    for s in steps:
        s["step"] = int(s.get("step"))
    missing = [s.get("step") for s in steps if s.get("step") not in hand]
    if missing and not a.rest_covered_by:
        sys.exit("Give a hand answer for every computed part: missing part(s) " + ", ".join(map(str, missing)))
    steps = [s for s in steps if s.get("step") in hand]
    rows, i = var_rows(q), a.iter - 1
    parts, all_match = {}, True
    for s in steps:
        if step_type(s) == "freeresponse":
            dp = int(str((s.get("metadata") or {}).get("DecimalAccuracy") or 6))
            sd = stated_decimals(render_text(s.get("questionStatement", ""), q, rows, i))
            if sd is not None and sd < dp:      # the version asks for fewer places than the setting
                dp = sd
            keys = []
            if s.get("frPattern") == "multipleTextBoxes":   # one box per answer, all must be right
                vals = [resolve(x.get("value"), rows, i) for x in s.get("answers") or [] if x.get("isCorrect")]
                if vals and None not in vals:
                    keys.append(";".join(vals))
            for x in ([] if s.get("frPattern") == "multipleTextBoxes" else s.get("answers") or []):
                if (x.get("credit") or 0) < 100:
                    continue
                if x.get("textBoxes"):      # several boxes in one answer: hand answers comma-separated
                    vals = []
                    for b in x["textBoxes"]:
                        refs = VAR_ANY.findall(str(b.get("value", "")))
                        if len(refs) > 1:     # a list in one box: every value, in order
                            vals += [cell(rows, nm, c, i) for nm, c in refs]
                        else:
                            vals.append(resolve(b.get("value"), rows, i))
                    if None not in vals:
                        keys.append(";".join(vals))
                else:
                    v = resolve(x.get("value"), rows, i)
                    if v is not None:
                        keys.append(v)
            kind_txt = "free response"
        else:
            keys = [as_number(render_text(x.get("text", ""), q, rows, i)) for x in s.get("answers") or []
                    if x.get("isCorrect") or (x.get("credit") or 0) >= 100]
            keys = [k for k in keys if k is not None]
            dp = decimals_shown(keys[0]) if keys else 6
            kind_txt = "multiple choice"
        try:
            hs = [round_half_up(h.strip().strip("$% "), dp) for h in re.split(r"[;,]", hand[s["step"]])]
            ok = any([round_half_up(v, dp) for v in k.split(";")] == hs for k in keys)
        except (InvalidOperation, ValueError):
            ok = False
        all_match &= ok
        parts[str(s["step"])] = {"type": kind_txt, "hand": hand[s["step"]], "keys": keys,
                                 "decimal_places": dp, "match": ok}
    rec = {"by": a.by, "date": a.date or datetime.date.today().isoformat(),
           "method_ok": bool(a.method_ok), "iteration": a.iter, "parts": parts,
           "match": all_match, "fingerprint": fingerprint(q, "math"), "fp_v2": fingerprint_v2(q, "math")}
    if missing:
        rec["parts_covered_elsewhere"] = {"parts": missing, "by": a.rest_covered_by}
    if a.note:
        rec["note"] = a.note
    _save(a.json, q, "math", rec)
    for k, p in parts.items():
        print(f"part {k} ({p['type']}): hand {p['hand']} vs key {', '.join(p['keys'])} -> "
              f"{'MATCH' if p['match'] else 'NO MATCH'}")
    if not a.method_ok:
        print("Method not confirmed: recorded, but it does not count until it is.")
    print("MATH SIGNED OFF" if all_match and a.method_ok else "MATH NOT SIGNED OFF: approval stays blocked")


def cmd_concept(a):
    q = load_q(a.json)
    if "concept" not in kinds_needed(q):
        sys.exit("This question has no word-choice part; no concept sign-off is needed.")
    found = scenario_count(q)
    counted = bool(a.keys_ok) and a.scenarios_read >= found
    rec = {"by": a.by, "date": a.date or datetime.date.today().isoformat(),
           "keys_ok": bool(a.keys_ok), "scenarios_read": a.scenarios_read, "scenarios_found": found,
           "counted": counted, "fingerprint": fingerprint(q, "concept"),
           "fp_v2": fingerprint_v2(q, "concept")}
    if a.note:
        rec["note"] = a.note
    _save(a.json, q, "concept", rec)
    if a.scenarios_read < found:
        print(f"The question has {found} scenarios and {a.scenarios_read} were read: every scenario must be read.")
    if not a.keys_ok:
        print("Keyed answers not confirmed: recorded, but it does not count until they are.")
    print("CONCEPT SIGNED OFF" if counted else "CONCEPT NOT SIGNED OFF: approval stays blocked")


def cmd_review(a):
    """An SME review recorded as a sign-off (decided 2026-11-01): Elite's review solves
    3-4 iterations of every question independently and compares the content with
    the textbook. It counts for the kinds given, for the version they reviewed: pass
    --reviewed-file with the question as it stood at their last review note; if the
    math (or wording) changed since, the record reads "redo" until checked again."""
    q = load_q(a.json)
    then = load_q(a.reviewed_file) if a.reviewed_file else q
    kinds = kinds_needed(q) if a.kind == "both" else [a.kind]
    for kind in kinds:
        if kind not in kinds_needed(q):
            continue
        rec = {"type": "review", "by": a.by, "date": a.date or datetime.date.today().isoformat(),
               "basis": a.basis, "counted": True, "fingerprint": fingerprint(then, kind),
               "fp_v2": fingerprint_v2(then, kind)}
        if a.note:
            rec["note"] = a.note
        _save(a.json, q, kind, rec)
        same = is_current(rec, q, kind)
        print(f"{kind}: review by {a.by} recorded" + ("" if same else
              " (changed since that review: reads redo until checked again)"))


CARRY_NOTE = "carried over: column letters only, checked by fingerprint"


def cmd_carry(a):
    """Add fp_v2 to a record that holds only a v1 fingerprint, when the copy that was signed (--from-file)
    and the question now differ in column letters only. Run by Hala. It records no approval: a record that
    did not count before does not count after, and nothing is written unless every check passes."""
    global STORE
    if a.store:
        STORE = os.path.abspath(a.store)
    q, then = load_q(a.json), load_q(a.from_file)
    key = file_key(a.json)
    if file_key(a.from_file) != key:
        sys.exit(f"REFUSED: --from-file is {file_key(a.from_file)}, not {key}.")
    if a.kind not in kinds_needed(q):
        sys.exit(f"REFUSED: {key} has no part that needs a {a.kind} sign-off.")
    store = load_store()
    entry = store.get(key)
    if not entry:
        sys.exit(f"REFUSED: {STORE} has no record for {key}.")
    v1_then, v2_then = fingerprint(then, a.kind), fingerprint_v2(then, a.kind)
    v1_now, v2_now = fingerprint(q, a.kind), fingerprint_v2(q, a.kind)
    recs = [c for c in ([entry.get(a.kind)] + list(entry.get(a.kind + "_checks") or []))
            if isinstance(c, dict) and c.get("fingerprint") == v1_then]
    if not recs:
        have = sorted({c.get("fingerprint") for c in checks(entry, a.kind)})
        sys.exit(f"REFUSED: no {a.kind} record of {key} was signed on --from-file "
                 f"(its fingerprint {v1_then}; stored {', '.join(map(str, have)) or 'none'}).")
    if v2_then != v2_now:
        sys.exit(f"REFUSED: {key} {a.kind}: the question changed in more than column letters since that copy "
                 f"(v2 {v2_then} -> {v2_now}); the sign-off must be redone.")
    if v1_then == v1_now:
        print(f"{key} {a.kind}: the stored fingerprint already matches the question; nothing to carry.")
        return
    note = f"{CARRY_NOTE} ({datetime.date.today().isoformat()}, from {os.path.basename(a.from_file)})"
    for c in recs:                     # entry[kind] and its copy in <kind>_checks are separate objects
        c["fp_v2"] = v2_now
        c["carry_note"] = note
    save_store(store)
    who = sorted({f"{c.get('by')} {c.get('date')}" for c in recs})
    print(f"{key} {a.kind}: CARRIED OVER ({'; '.join(who)}): fp_v2 {v2_now} added to {STORE}")
    if not any(_rec_ok(c, a.kind) for c in recs):
        print("Note: that record did not count before and still does not count.")


def _save(path, q, kind, rec):
    store = load_store()
    entry = store.get(file_key(path)) or {}
    entry["question"] = q.get("name") or file_key(path)
    entry["file"] = os.path.relpath(os.path.abspath(path), ROOT).replace("\\", "/")
    entry[kind] = rec
    lst = [c for c in entry.get(kind + "_checks") or []
           if not (c.get("by") == rec.get("by") and c.get("type") == rec.get("type"))]
    entry[kind + "_checks"] = lst + [rec]     # a new check by the same person replaces theirs
    store[file_key(path)] = entry
    save_store(store)
    _mirror(path, q, kind, rec)


def _mirror(path, q, kind, rec):
    """The gate keeps its own store (_content_gate/signoffs.json), but the QB-source library page reads
    QB-source/math_signoff.json. A gate sign-off of a file inside QB-source is written there too, so the
    page shows it (Hala 2026-11-18: the Chapter 7 gate sign-offs never reached the page). The entry's
    'file' points at the question in the repo when one with the same key exists."""
    ap = os.path.abspath(path)
    parts = ap.replace("\\", "/").split("/")
    if "QB-source" not in parts:
        return
    repo = "/".join(parts[:parts.index("QB-source") + 1])
    mirror = os.path.join(repo, "math_signoff.json")
    if os.path.abspath(mirror) == os.path.abspath(STORE) or not os.path.exists(mirror):
        return
    key = file_key(path)
    m = json.load(open(mirror, encoding="utf-8"))
    e = m.get(key) or {}
    e["question"] = q.get("name") or key
    if not e.get("file"):
        import glob as _g
        hit = _g.glob(os.path.join(repo, "*", "json writer", "*", key + ".json"))
        e["file"] = os.path.relpath(hit[0] if hit else ap, repo).replace("\\", "/")
    e[kind] = rec
    lst = [c for c in e.get(kind + "_checks") or [] if not (c.get("by") == rec.get("by") and c.get("type") == rec.get("type"))]
    e[kind + "_checks"] = lst + [rec]
    m[key] = e
    with open(mirror, "w", encoding="utf-8") as f:
        json.dump(m, f, indent=2, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    print("also recorded in", mirror)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("json")
    c.set_defaults(fn=cmd_check)
    d = sub.add_parser("add", help="math sign-off")
    d.add_argument("json")
    d.add_argument("--iter", type=int, required=True, help="iteration worked by hand, counted from 1")
    d.add_argument("--hand", action="append",
                   help="PART=ANSWER, one per computed part; a part with several boxes takes ANSWER;ANSWER")
    d.add_argument("--by", required=True)
    d.add_argument("--rest-covered-by", help="computed parts not given here rest on this earlier check, whose keys for them are unchanged (say which)")
    d.add_argument("--method-ok", action="store_true", help="method checked against the stem and the book")
    d.add_argument("--date")
    d.add_argument("--note")
    d.set_defaults(fn=cmd_add)
    e = sub.add_parser("concept", help="concept sign-off")
    e.add_argument("json")
    e.add_argument("--scenarios-read", type=int, required=True)
    e.add_argument("--by", required=True)
    e.add_argument("--keys-ok", action="store_true",
                   help="every keyed answer is right and no wrong choice can fairly be defended")
    e.add_argument("--date")
    e.add_argument("--note")
    e.set_defaults(fn=cmd_concept)
    r = sub.add_parser("review", help="record an SME review as a sign-off")
    r.add_argument("json")
    r.add_argument("--by", required=True)
    r.add_argument("--kind", choices=["math", "concept", "both"], default="both")
    r.add_argument("--basis", required=True, help="what the review covers, in plain words")
    r.add_argument("--reviewed-file", help="the question as it stood at the review")
    r.add_argument("--date")
    r.add_argument("--note")
    r.set_defaults(fn=cmd_review)
    k = sub.add_parser("carry", help="carry a sign-off over a column-letter-only change (run by Hala)")
    k.add_argument("json", help="the question as it is now")
    k.add_argument("--from-file", required=True, help="the copy of the question that was signed")
    k.add_argument("--kind", choices=["math", "concept"], required=True)
    k.add_argument("--store", help="the sign-off store to update (default: %s)" % ("MATH_SIGNOFF_STORE or math_signoff.json"))
    k.set_defaults(fn=cmd_carry)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
