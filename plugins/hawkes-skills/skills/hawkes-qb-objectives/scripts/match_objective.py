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

def load():
    bank = json.loads((DATA / "objectives_bank.json").read_text(encoding="utf-8"))["objectives"]
    fw = json.loads((DATA / "framework.json").read_text(encoding="utf-8"))
    build_idf(bank)
    check_stale()
    return bank, fw

def next_id(bank, unit, sub, cog):
    if not (unit and sub and cog): return None
    prefix = f"{unit}-{sub}-{cog}-"
    seqs = []
    for e in bank:
        oid = e.get("objectiveId") or ""
        if oid.startswith(prefix):
            m = re.search(r"-(\d+)$", oid)
            if m: seqs.append(int(m.group(1)))
    return f"{prefix}{(max(seqs)+1) if seqs else 1:02d}"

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
            out["proposedId"] = next_id(bank, a.unit, a.sub, a.cog)
            out["frameworkSlots"] = suggest_slot(a.objective, fw)
        print(json.dumps(out, ensure_ascii=False, indent=2)); return

    print(f"\nCandidate: {a.objective}\nVerdict:   {v}\n")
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
        pid = next_id(bank, a.unit, a.sub, a.cog)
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
