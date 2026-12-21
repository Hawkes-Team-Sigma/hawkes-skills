#!/usr/bin/env python3
"""Match a candidate objective against the Hawkes objective bank.

Given the objective you are about to attach to a new (or reviewed) question,
this tells you whether an equivalent objective already exists — so you reuse it
instead of creating a near-duplicate (plural/singular, article, tense, wording).

Usage:
    python match_objective.py "Interpret the meaning of the mean in context"
    python match_objective.py "..." --unit ND --sub 30 --cog U   # hints for a new-id draft
    python match_objective.py "..." --json                        # machine-readable

Verdicts:
    EXACT   normalized text is identical  -> reuse this objective + its ID
    NEAR    high similarity (>=0.86)      -> almost certainly a duplicate; reuse
    WEAK    0.72-0.86                     -> review; may be a variant or distinct
    NONE    nothing close                 -> draft a NEW objective (see framework)

Scoring (changed 2026-08-20):
    score = min(surface, concept)
      surface = difflib ratio on the whole string
      concept = IDF-weighted Jaccard over content tokens

    Surface similarity alone is dominated by shared boilerplate. House objectives
    are written from templates ("... for a real data context and determine an
    appropriate decision based on the result"), so two objectives about DIFFERENT
    skills scored up to 0.99 and the matcher said "reuse". Measured on the bank,
    205 pairs of distinct objectives scored NEAR, including
    independent-vs-dependent events, sigma-known-vs-unknown, and z-test-vs-t-test
    — the pairs where one token flips the meaning. Weighting by IDF makes the rare,
    operative term (bayes, dependent, unknown) outweigh the common template tail.
    Result: 205 -> 46 false NEARs, with 100% recall retained on plural / article /
    word-order / dash / HTML-entity variants (2,138 control pairs).

    The 46 that remain differ by a single scope word ("interpret", "two",
    "variance"). Those are genuine review candidates, so they are left visible —
    and every verdict now prints the differing tokens so the caller can judge.

Data (bundled snapshot): ../data/objectives_bank.json, ../data/framework.json
Refresh with scripts/refresh_from_seed.py after the seed changes (the snapshot
going stale silently hid the whole PR-35 Bayes subtopic on 2026-08-20).
"""
import json, re, sys, argparse, difflib, math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

STOP = {"a","an","the","of","and","or","to","for","in","on","with","from","by",
        "between","using","given","its","their","when","then"}

def singular(w):
    if len(w) > 3 and w.endswith("ies"): return w[:-3] + "y"
    if len(w) > 3 and w.endswith("es") and w[-3] in "sxzo": return w[:-2]
    if len(w) > 2 and w.endswith("s") and not w.endswith("ss"): return w[:-1]
    return w

def clean(s):
    s = re.sub(r"&[a-z]+;", " ", str(s or "").lower())      # strip html entities
    s = re.sub(r"[‐-―]", "-", s)                  # normalize dashes
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return " ".join(s.split())

def key(s):
    """Order-independent, singularized, stop-word-free key for duplicate detection."""
    toks = [singular(t) for t in clean(s).split() if t not in STOP]
    return " ".join(sorted(toks))

def ratio(a, b):
    return difflib.SequenceMatcher(None, clean(a), clean(b)).ratio()

def tokset(s):
    return {singular(t) for t in clean(s).split() if t not in STOP}

# --- IDF over the bank, so the rare operative term outweighs template boilerplate
_IDF = {}
_IDF_N = 0

def build_idf(bank):
    global _IDF, _IDF_N
    _IDF_N = len(bank)
    df = {}
    for e in bank:
        for t in tokset(e.get("objective", "")):
            df[t] = df.get(t, 0) + 1
    _IDF = df

def idf(t):
    return math.log((_IDF_N + 1) / (_IDF.get(t, 0) + 1)) + 1.0

def concept(a, b):
    """IDF-weighted Jaccard over content tokens."""
    A, B = tokset(a), tokset(b)
    if not A or not B:
        return 0.0
    union = sum(idf(t) for t in A | B)
    return (sum(idf(t) for t in A & B) / union) if union else 0.0

def score(a, b):
    """Agreement requires BOTH shared phrasing and shared concepts."""
    return min(ratio(a, b), concept(a, b))

def differing(a, b):
    """The tokens that separate the two, heaviest (rarest) first — this is what a
    reviewer actually needs to see to accept or reject a NEAR."""
    A, B = tokset(a), tokset(b)
    only_a = sorted(A - B, key=lambda t: -idf(t))
    only_b = sorted(B - A, key=lambda t: -idf(t))
    return only_a, only_b

def check_stale():
    """The bundled snapshot silently going stale is a real failure mode: it hid the
    entire PR-35 (Bayes' Theorem) subtopic, so Bayes questions matched NONE and
    authors were about to mint duplicates of objectives that already existed."""
    bankp = DATA / "objectives_bank.json"
    for base in [DATA, *DATA.parents]:
        seed = base / "QB-source" / "objectives_seed.json"
        if seed.exists():
            if seed.stat().st_mtime > bankp.stat().st_mtime:
                print(f"WARNING: {seed} is newer than the bundled bank snapshot.\n"
                      f"         Run: python scripts/refresh_from_seed.py\n",
                      file=sys.stderr)
            return

UNCODED = []

def load():
    allb = json.loads((DATA / "objectives_bank.json").read_text(encoding="utf-8"))["objectives"]
    # An entry with no ObjectiveID is not an objective to reuse: it is one the library harvest copied
    # from a question file that never got its code. Matching it said EXACT with nothing to reuse, so a
    # question kept no code (BEG3 8.5 splits, found 2026-12-08). Match only coded entries; the uncoded
    # ones are reported so the author gives the objective a code.
    bank = [e for e in allb if str(e.get("objectiveId") or "").strip()]
    UNCODED[:] = [e for e in allb if not str(e.get("objectiveId") or "").strip()]
    fw = json.loads((DATA / "framework.json").read_text(encoding="utf-8"))
    build_idf(bank)
    check_stale()
    return bank, fw

def uncoded_twin(cand):
    ck = key(cand)
    return next((e for e in UNCODED if key(e["objective"]) == ck), None)

def find_qb_source(explicit=None):
    """QB-source checkout: --qb-source, then $HAWKES_QB_SOURCE, then a QB-source folder
    next to this skill (repo layout), in the working directory's parents, or ~/GitHub."""
    import os
    cands = [explicit, os.environ.get("HAWKES_QB_SOURCE")]
    for base in [DATA, *DATA.parents, Path.cwd(), *Path.cwd().parents]:
        cands += [base / "QB-source", base if base.name == "QB-source" else None]
    cands.append(Path.home() / "GitHub" / "QB-source")
    for c in cands:
        if c and (Path(c) / "tools" / "objective_crosswalk.json").exists():
            return Path(c)
    return None

def used_ids(bank, qb_source=None):
    """Every ObjectiveID that must never be handed to a NEW objective: the bank's IDs,
    both sides of QB-source tools/objective_crosswalk.json (oldId AND newId), and the
    ObjectiveID / Old ObjectiveID columns of the title audits (beg3/dbs2/dis4_audit.json),
    and the objectiveId of every approved plan in QB-source coverage/beg4_*plan*.json.
    Why (2026-11-19): BEG 3e 2.3.PCN8 was proposed GD-50-U-02, the crosswalk's oldId of
    the time-series objective (now DS-60-U-01); the publish workflow and
    build_title_audit.py then re-filed the new objective under DS-60-U-01.
    Returns (ids, sources_read)."""
    ids = {str(e.get("objectiveId") or "").strip() for e in bank}
    read = ["bundled bank"]
    root = find_qb_source(qb_source)
    if root:
        xp = root / "tools" / "objective_crosswalk.json"
        try:
            xw = json.loads(xp.read_text(encoding="utf-8"))
            rows = xw if isinstance(xw, list) else xw.get("rows", xw.get("crosswalk", []))
            for r in rows:
                for k in ("oldId", "newId"):
                    ids.add(str(r.get(k) or "").strip())
            read.append(str(xp))
        except Exception as ex:
            print(f"WARNING: could not read {xp}: {ex}", file=sys.stderr)
        for f in ("beg3_audit.json", "dbs2_audit.json", "dis4_audit.json"):
            ap = root / f
            if not ap.exists():
                continue
            try:
                d = json.loads(ap.read_text(encoding="utf-8"))
                cols, rows = d["columns"], d["rows"]
                for col in ("ObjectiveID", "Old ObjectiveID"):
                    if col not in cols:
                        continue
                    i = cols.index(col)
                    for r in rows:
                        v = r.get(col) if isinstance(r, dict) else (r[i] if i < len(r) else None)
                        ids.add(str(v or "").strip())
                read.append(str(ap))
            except Exception as ex:
                print(f"WARNING: could not read {ap}: {ex}", file=sys.stderr)
        # Approved plans reserve codes before any question file carries them
        # (2026-12-21: the BEG4 guide plan of 2026-12-17 approved DS-40-U-13..15,
        # not yet in the seed, and the matcher proposed DS-40-U-13 again for 1.4).
        for pp in sorted((root / "coverage").glob("beg4_*plan*.json")):
            try:
                d = json.loads(pp.read_text(encoding="utf-8"))
                qs = d.get("questions", []) if isinstance(d, dict) else d
                for q in qs:
                    if isinstance(q, dict):
                        ids.add(str(q.get("objectiveId") or "").strip())
                read.append(str(pp))
            except Exception as ex:
                print(f"WARNING: could not read {pp}: {ex}", file=sys.stderr)
    else:
        print("WARNING: QB-source not found (pass --qb-source or set HAWKES_QB_SOURCE); "
              "the proposed ID was checked against the bundled bank only and may "
              "collide with an OLD ID in tools/objective_crosswalk.json.", file=sys.stderr)
    ids.discard("")
    return ids, read

def next_id(bank, unit, sub, cog, qb_source=None):
    """Lowest-free is NOT used: the next number after the highest ID ever used in the
    slot (bank, crosswalk old/new, audits), so an old ID is never re-issued."""
    if not (unit and sub and cog): return None
    prefix = f"{unit}-{sub}-{cog}-"
    ids, _ = used_ids(bank, qb_source)
    seqs = []
    for oid in ids:
        if oid.startswith(prefix):
            m = re.fullmatch(re.escape(prefix) + r"(\d+)", oid)
            if m: seqs.append(int(m.group(1)))
    n = (max(seqs) + 1) if seqs else 1
    while f"{prefix}{n:02d}" in ids:
        n += 1
    return f"{prefix}{n:02d}"

def match(cand, bank, topk=6):
    ck = key(cand)
    scored = []
    for e in bank:
        o = e["objective"]
        exact = (key(o) == ck)
        r = 1.0 if exact else score(cand, o)
        scored.append((r, exact, e))
    scored.sort(key=lambda x: (-x[0], not x[1]))
    return scored[:topk]

def verdict(score, exact):
    if exact: return "EXACT"
    if score >= 0.86: return "NEAR"
    if score >= 0.72: return "WEAK"
    return "NONE"

def suggest_slot(cand, fw):
    """Best framework subtopic by keyword overlap — a starting point for a new objective."""
    ck = set(key(cand).split())
    best = []
    for s in fw["subtopics"]:
        text = f"{s.get('subtopic','')} {s.get('topic','')} {s.get('textbookObjective','')}"
        overlap = len(ck & set(key(text).split()))
        if overlap: best.append((overlap, s))
    best.sort(key=lambda x: -x[0])
    return [s for _, s in best[:3]]

def main():
    # Objectives use U+2011 and other non-ASCII characters; a Windows console (cp1252) crashed printing them.
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("objective")
    ap.add_argument("--unit"); ap.add_argument("--sub"); ap.add_argument("--cog", choices=["R","U","A"])
    ap.add_argument("--topk", type=int, default=6); ap.add_argument("--json", action="store_true")
    ap.add_argument("--qb-source", help="QB-source checkout (crosswalk + audits) for the new-ID check; "
                    "default $HAWKES_QB_SOURCE or a QB-source folder found nearby")
    a = ap.parse_args()
    bank, fw = load()
    hits = match(a.objective, bank, a.topk)
    top_r, top_exact, _ = hits[0]
    v = verdict(top_r, top_exact)

    if a.json:
        out = {"candidate": a.objective, "verdict": v,
               "matches": [{"score": round(r,3), "verdict": verdict(r,ex),
                            "objective": e["objective"], "objectiveId": e.get("objectiveId"),
                            "topic": e.get("topic"), "subtopic": e.get("subtopic"),
                            "cognitiveType": e.get("cognitiveType"),
                            "onlyInCandidate": differing(a.objective, e["objective"])[0],
                            "onlyInExisting": differing(a.objective, e["objective"])[1]}
                           for r,ex,e in hits]}
        # Emit the proposed id whenever the caller supplied a slot — an author who
        # has judged a NEAR to be a template collision still needs the new code.
        if a.unit or a.sub or a.cog or v == "NONE":
            out["proposedId"] = next_id(bank, a.unit, a.sub, a.cog, a.qb_source)
            out["frameworkSlots"] = suggest_slot(a.objective, fw)
        if uncoded_twin(a.objective):
            out["uncodedInBank"] = True
        print(json.dumps(out, ensure_ascii=False, indent=2)); return

    print(f"\nCandidate: {a.objective}\nVerdict:   {v}\n")
    if uncoded_twin(a.objective):
        print("NOTE: this wording is already in the bank WITHOUT a code (harvested from a question file that\n"
              "      has no objectiveId). That is not a match: settle it below, then put the code in the file.\n")
    print("Closest existing objectives:")
    for r, ex, e in hits:
        print(f"  [{verdict(r,ex):5} {r:.2f}] {e.get('objectiveId') or '(no id)':13} {e['objective']}")
        print(f"           topic={e.get('topic')} | subtopic={e.get('subtopic')} | cog={e.get('cognitiveType')}")
        if not ex:
            oa, ob = differing(a.objective, e["objective"])
            if oa or ob:
                print(f"           differs by: yours={oa or '-'} | theirs={ob or '-'}")
    if v in ("EXACT", "NEAR"):
        e = hits[0][2]
        print(f"\n>>> REUSE this objective: {e.get('objectiveId') or '(assign from framework)'} — {e['objective']}")
        if not hits[0][1]:
            oa, ob = differing(a.objective, e["objective"])
            print(f"    CHECK FIRST — the two differ by: yours={oa or '-'} | theirs={ob or '-'}\n"
                  f"    House objectives share long templates. If those tokens name a\n"
                  f"    DIFFERENT skill or cognitive type, this is a template collision,\n"
                  f"    not a duplicate — mint a new objective instead "
                  f"(pass --unit/--sub/--cog for the code).")
    elif v == "WEAK":
        print("\n>>> REVIEW: similar objectives exist. Reuse one if it means the same skill; "
              "otherwise draft a new one (below).")
    if v in ("WEAK", "NONE") or a.unit or a.sub or a.cog:
        pid = next_id(bank, a.unit, a.sub, a.cog, a.qb_source)
        print("\n>>> DRAFT A NEW OBJECTIVE from the framework:")
        if pid: print(f"    proposed ObjectiveID: {pid}  (pass --unit/--sub/--cog to compute)")
        else:   print("    proposed ObjectiveID: pass --unit --sub --cog (e.g. --unit ND --sub 30 --cog U)")
        for s in suggest_slot(a.objective, fw):
            print(f"    framework slot: {s.get('unit')}-{s.get('subNum')} {s.get('subtopic')} "
                  f"| verb={s.get('recommendedVerb')} | qtype={s.get('questionType')} "
                  f"| bloom={s.get('bloom')} | GAISE={s.get('gaise')}")
    print()

if __name__ == "__main__":
    main()
