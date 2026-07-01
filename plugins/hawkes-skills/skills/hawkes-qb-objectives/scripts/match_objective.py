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

Data (bundled snapshot): ../data/objectives_bank.json, ../data/framework.json
Refresh with scripts/refresh_from_xlsx.py after Master_Objective changes.
"""
import json, re, sys, argparse, difflib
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

def load():
    bank = json.loads((DATA / "objectives_bank.json").read_text(encoding="utf-8"))["objectives"]
    fw = json.loads((DATA / "framework.json").read_text(encoding="utf-8"))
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
        r = 1.0 if exact else ratio(cand, o)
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
                            "cognitiveType": e.get("cognitiveType")} for r,ex,e in hits]}
        if v == "NONE":
            out["proposedId"] = next_id(bank, a.unit, a.sub, a.cog)
            out["frameworkSlots"] = suggest_slot(a.objective, fw)
        print(json.dumps(out, ensure_ascii=False, indent=2)); return

    print(f"\nCandidate: {a.objective}\nVerdict:   {v}\n")
    print("Closest existing objectives:")
    for r, ex, e in hits:
        print(f"  [{verdict(r,ex):5} {r:.2f}] {e.get('objectiveId') or '(no id)':13} {e['objective']}")
        print(f"           topic={e.get('topic')} | subtopic={e.get('subtopic')} | cog={e.get('cognitiveType')}")
    if v in ("EXACT", "NEAR"):
        e = hits[0][2]
        print(f"\n>>> REUSE this objective: {e.get('objectiveId') or '(assign from framework)'} — {e['objective']}")
    elif v == "WEAK":
        print("\n>>> REVIEW: similar objectives exist. Reuse one if it means the same skill; "
              "otherwise draft a new one (below).")
    if v in ("WEAK", "NONE"):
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
