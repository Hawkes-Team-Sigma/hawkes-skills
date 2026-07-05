#!/usr/bin/env python3
"""Rebuild the matcher's objective bank from the REPO SEED (the deploy source of
truth), not from the archived BEG4CQL workbook.

Use this instead of refresh_from_xlsx.py now that the workbook is archived. The
repo's objectives_seed.json is what the Objective Manager holds and what deploys,
so matching against it keeps the matcher's suggested ObjectiveIDs consistent with
what actually ships.

    python refresh_from_seed.py [path/to/objectives_seed.json] [path/to/objectives_bank.json]

Defaults:
    seed  = <repo>/QB-source/objectives_seed.json   (resolved relative to this file)
    bank  = ../data/objectives_bank.json

Writes ../data/objectives_bank.json (count + objectives), sorted by topic then text.
framework.json is left untouched (it is the subtopic taxonomy, not per-objective codes).
"""
import json, sys, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

COG = {"R": "Reasoning", "U": "Understanding", "A": "Application"}

def find_seed():
    # walk up looking for QB-source/objectives_seed.json
    for base in [HERE, *HERE.parents]:
        cand = base / "QB-source" / "objectives_seed.json"
        if cand.exists():
            return cand
    return None

def main():
    seed_path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_seed()
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else (DATA / "objectives_bank.json")
    if not seed_path or not Path(seed_path).exists():
        sys.exit("could not find objectives_seed.json — pass its path as arg 1")

    seed = json.loads(Path(seed_path).read_text(encoding="utf-8"))
    rows = seed["objectives"] if isinstance(seed, dict) else seed

    bank = []
    blank = 0
    for o in rows:
        oid = (o.get("id") or "").strip()
        if not oid:
            blank += 1
        cog = (o.get("cog") or "").strip().upper()
        cognitive = COG.get(cog) or COG.get((oid.split("-")[2:3] or [""])[0], "")
        bank.append({
            "objective": str(o.get("objective", "")).strip(),
            "objectiveId": oid or None,
            "unit": (oid.split("-")[0] or None) if oid else None,
            "topic": o.get("topic") or None,
            "subtopic": o.get("subtopic") or None,
            "cognitiveType": cognitive or None,
            "gaise": o.get("gaise") or None,
            "questionType": o.get("qtype") or None,
            "source": "seed",
        })
    bank.sort(key=lambda e: ((e.get("topic") or ""), e["objective"]))
    Path(out_path).write_text(
        json.dumps({"count": len(bank), "objectives": bank}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"refreshed bank from seed: {len(bank)} objectives ({blank} without a code) -> {out_path}")

if __name__ == "__main__":
    main()
