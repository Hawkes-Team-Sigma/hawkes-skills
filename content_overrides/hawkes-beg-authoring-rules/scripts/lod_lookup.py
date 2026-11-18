#!/usr/bin/env python3
"""Level of difficulty (LOD) for a NEW statistics question, from its objective.

    python scripts/lod_lookup.py <ObjectiveID> [<ObjectiveID> ...]

Prints Low, Medium or High and the reason. A new question takes its objective's
level: the share of answers students missed on questions with that objective.
A new objective takes its subtopic's level (estimated). No objective ID means no
level yet: choose the objective first (hawkes-qb-objectives).

Levels: Low under 17.2% missed, Medium 17.2% to under 31.7%, High 31.7% or more.
In the writer JSON, "difficulty" is "Low", "Medium" or "High".
Data: lod_levels.json next to this script (objective and subtopic averages only).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "lod_levels.json"), encoding="utf-8"))
LO, HI = D["cuts"]
NAMES = ["Low", "Medium", "High"]


def level(m):
    return 0 if m < LO else (1 if m < HI else 2)


def lookup(oid):
    oid = (oid or "").strip()
    if oid in D["objectives"]:
        m = D["objectives"][oid]
        return NAMES[level(m)], f"objective {oid} average {m:g}% missed"
    s = re.match(r"^[A-Z]+-\d+", oid)
    if s and s.group() in D["subtopics"]:
        m = D["subtopics"][s.group()]
        return NAMES[level(m)], f"new objective; subtopic {s.group()} average {m:g}% missed (estimated)"
    return None, "no level: not a known objective or subtopic ID"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for k in sys.argv[1:]:
        lv, why = lookup(k)
        print(f"{k} -> {lv or 'none'} | {why}")
