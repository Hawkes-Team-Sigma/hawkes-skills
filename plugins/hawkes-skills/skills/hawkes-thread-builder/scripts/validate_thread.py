#!/usr/bin/env python3
"""Validate a Hawkes thread (folder of BEG_4e_<section>_THn.json question files).

Checks the thread-level invariants the skill promises — most importantly Rule 0,
GAISE coverage — plus naming, verified/cited real data, and per-step solutions.
This is the pre-design and pre-approval gate check (SKILL.md gates 9 & 10).

    python validate_thread.py <thread_dir> [--order 1.1,1.2,2.3,...]

Exit code 0 = clean (warnings allowed), 1 = hard failures. Prints a report.
"""
import json, os, re, sys, glob, argparse

STAGES = ["Formulate", "Collect", "Analyze", "Interpret"]

def stage_of(g):
    g = (g or "").strip().lower()
    if g.startswith("formulate"): return "Formulate"
    if g.startswith("collect"):   return "Collect"
    if g.startswith("analyz"):    return "Analyze"
    if g.startswith("interpret"): return "Interpret"
    return None

def section_from_name(name):
    m = re.search(r"BEG 4e (\d+\.\d+)\.TH(\d+)", name or "")
    return (m.group(1), m.group(2)) if m else (None, None)

def load(thread_dir):
    qs = []
    for f in sorted(glob.glob(os.path.join(thread_dir, "BEG_4e_*_TH*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            qs.append({"_file": f, "_error": str(e)}); continue
        d["_file"] = f; qs.append(d)
    return qs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("thread_dir")
    ap.add_argument("--order", help="comma-separated section order (GAISE/CaseSort order)")
    a = ap.parse_args()

    qs = load(a.thread_dir)
    errs, warns = [], []
    if not qs:
        print("FAIL: no BEG_4e_*_THn.json files found in", a.thread_dir); sys.exit(1)

    stages_present = {}
    parse_ok = []
    for d in qs:
        f = os.path.basename(d["_file"])
        if d.get("_error"):
            errs.append(f"{f}: does not parse as JSON ({d['_error']})"); continue
        parse_ok.append(d)
        sec, th = section_from_name(d.get("name"))
        # naming
        if not sec:
            errs.append(f"{f}: internal name '{d.get('name')}' != 'BEG 4e <sec>.THn'")
        else:
            want = f"BEG_4e_{sec.replace('.', '_')}_TH{th}.json"
            if f != want:
                warns.append(f"{f}: filename should be {want} to match the case name")
        # verified + cited real data
        if str(d.get("realData", "")).lower() != "yes":
            warns.append(f"{f}: realData is not 'Yes' (thread data must be real)")
        if not (d.get("dataSource") or "").strip():
            errs.append(f"{f}: dataSource is empty — real data must be cited")
        # required metadata
        for k in ("objective", "field", "gaise", "questionStatement"):
            if not (d.get(k) or "").strip():
                (warns if k == "objective" else errs).append(f"{f}: missing '{k}'")
        if not (d.get("objectiveId") or "").strip():
            warns.append(f"{f}: objectiveId blank — resolve via hawkes-qb-objectives before push")
        # GAISE
        stg = stage_of(d.get("gaise"))
        if not stg:
            errs.append(f"{f}: gaise '{d.get('gaise')}' not a GAISE stage")
        else:
            stages_present.setdefault(stg, []).append(sec or f)
        # per-step solutions (rule 4)
        for i, s in enumerate(d.get("steps") or [], 1):
            if not (s.get("solution") or "").strip():
                warns.append(f"{f}: step {i} has no solution (rule 4: detail every step)")

    # Rule 0 — GAISE coverage (HARD)
    print("GAISE coverage:")
    for st in STAGES:
        got = stages_present.get(st, [])
        mark = "OK " if got else "MISSING"
        print(f"  {mark} {st}: {', '.join(got) if got else '—'}")
        if not got:
            errs.append(f"GAISE coverage: no question tagged '{st}' (Rule 0 requires >=1)")

    # ends on Interpret
    order = [s.strip() for s in a.order.split(",")] if a.order else None
    if order:
        last = order[-1]
        last_q = next((d for d in parse_ok if section_from_name(d.get("name"))[0] == last), None)
        if last_q and stage_of(last_q.get("gaise")) != "Interpret":
            warns.append(f"thread ends on §{last} ({last_q.get('gaise')}); a thread should end on Interpret (the decision)")

    print(f"\nQuestions: {len(parse_ok)} parsed / {len(qs)} files")
    if warns:
        print(f"\nWARNINGS ({len(warns)}):")
        for w in warns: print("  -", w)
    if errs:
        print(f"\nFAILURES ({len(errs)}):")
        for e in errs: print("  X", e)
        print("\nRESULT: FAIL"); sys.exit(1)
    print("\nRESULT: PASS" + (" (with warnings)" if warns else "")); sys.exit(0)

if __name__ == "__main__":
    main()
