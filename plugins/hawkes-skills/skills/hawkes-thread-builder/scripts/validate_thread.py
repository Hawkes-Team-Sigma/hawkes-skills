#!/usr/bin/env python3
"""Validate a Hawkes thread (folder of BEG_4e_<section>_THn.json question files).

Checks the thread-level invariants the skill promises, most importantly Rule 0:
every stage of the 2026 GAISE College Report's process of working with data
(Understand Research Context, Data Gathering, Data Investigation, Data Analysis,
Communicating Results) is reached by at least one question step. Also checks the
thread's GAISE map, naming, verified/cited real data, and per-step solutions.
This is the check before the build review and before approval (SKILL.md pipeline steps 3-5).

    python validate_thread.py <thread_dir> [--order 1.1,1.2,2.3,...]

Stage coverage is read from the thread's GAISE map, <thread_dir>/_build/thn_gaise_map.json
(the evidence steps only; each question's main stage must also appear in its own
evidence). A thread labeled with the 2026 stage names must have a map (failure if
not). A thread still on GAISE II labels with no map falls back to its labels and
gets a remap note. Run once the JSONs and the map exist, and before approval.

Exit code 0 = clean (warnings allowed), 1 = hard failures. Prints a report.
"""
import json, os, re, sys, glob, argparse

STAGE_IDS = ["context", "gathering", "investigation", "analysis", "communicating"]
STAGE_NAME = {"context": "Understand Research Context", "gathering": "Data Gathering",
              "investigation": "Data Investigation", "analysis": "Data Analysis",
              "communicating": "Communicating Results"}
# GAISE II labels a thread may still carry before it is remapped (warning, not failure)
LEGACY = {"formulate": "context", "collect": "gathering", "analyz": "analysis", "interpret": "communicating"}


def load_process(thread_dir):
    """Stage names + bullets: the repo copy next to the threads, else the skill's copy."""
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(thread_dir, "..", "_build", "gaise_2026_process.json"),
              os.path.join(here, "..", "references", "gaise_2026_process.json")):
        if os.path.isfile(p):
            try:
                return json.load(open(p, encoding="utf-8"))
            except Exception:
                pass
    return None


def stage_of(g):
    """(stage id, is_legacy) for a `gaise` label, or (None, False)."""
    g = (g or "").strip().lower()
    for sid, name in STAGE_NAME.items():
        if g == name.lower():
            return sid, False
    for k, sid in LEGACY.items():
        if g.startswith(k):
            return sid, True
    return None, False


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
    ap.add_argument("--order", help="comma-separated section order (CaseSort order)")
    a = ap.parse_args()

    qs = load(a.thread_dir)
    errs, warns, notes = [], [], []
    if not qs:
        print("FAIL: no BEG_4e_*_THn.json files found in", a.thread_dir); sys.exit(1)

    proc = load_process(a.thread_dir)
    if proc:
        for st in proc.get("stages", []):
            if st.get("id") in STAGE_NAME: STAGE_NAME[st["id"]] = st.get("name", STAGE_NAME[st["id"]])

    th = re.search(r"TH(\d+)", os.path.basename(os.path.normpath(a.thread_dir)))
    n = th.group(1) if th else None
    map_path = os.path.join(a.thread_dir, "_build", f"th{n}_gaise_map.json") if n else None
    gmap = None
    no_map_msg = "GAISE map missing or unreadable; write it following references/GAISE_MAP.md (rule 23)"
    if map_path and os.path.isfile(map_path):
        try:
            gmap = json.load(open(map_path, encoding="utf-8")).get("questions") or {}
        except Exception as e:
            errs.append(f"GAISE map does not parse: {e}")
    else:
        no_map_msg = (f"no GAISE map ({os.path.basename(map_path or '_build/thn_gaise_map.json')}); "
                      "write it following references/GAISE_MAP.md (rule 23)")

    reached = {}          # stage id -> ["1.1 s2", ...]
    bullets = set()       # (stage id, bullet index)
    parse_ok = []
    legacy_seen = []
    for d in qs:
        f = os.path.basename(d["_file"]); key = f[:-5]
        if d.get("_error"):
            errs.append(f"{f}: does not parse as JSON ({d['_error']})"); continue
        parse_ok.append(d)
        sec, thn = section_from_name(d.get("name"))
        # naming
        if not sec:
            errs.append(f"{f}: internal name '{d.get('name')}' != 'BEG 4e <sec>.THn'")
        else:
            want = f"BEG_4e_{sec.replace('.', '_')}_TH{thn}.json"
            if f != want:
                warns.append(f"{f}: filename should be {want} to match the case name")
        # verified + cited real data
        if str(d.get("realData", "")).lower() != "yes":
            errs.append(f"{f}: realData is not 'Yes' (thread data must be real)")
        if not (d.get("dataSource") or "").strip():
            errs.append(f"{f}: dataSource is empty — real data must be cited")
        # required metadata
        for k in ("objective", "field", "gaise", "questionStatement"):
            if not (d.get(k) or "").strip():
                (warns if k == "objective" else errs).append(f"{f}: missing '{k}'")
        if not (d.get("objectiveId") or "").strip():
            warns.append(f"{f}: objectiveId blank — resolve via hawkes-qb-objectives before push")
        # GAISE label (rule 20): one of the five 2026 stage names
        sid, legacy = stage_of(d.get("gaise"))
        if not sid:
            errs.append(f"{f}: gaise '{d.get('gaise')}' is not a 2026 GAISE stage name")
        elif legacy and gmap is not None:
            errs.append(f"{f}: gaise '{d.get('gaise')}' is a GAISE II label; this thread has a GAISE map, "
                        "so relabel it with the map's main stage name")
            legacy_seen.append(f)
        elif legacy:
            new = ("'Data Investigation' or 'Data Analysis'" if sid == "analysis" else f"'{STAGE_NAME[sid]}'")
            warns.append(f"{f}: gaise '{d.get('gaise')}' is a GAISE II label; use {new}, "
                         "the main stage the thread's GAISE map gives this question")
            legacy_seen.append(f)
        nsteps = len(d.get("steps") or [])
        # GAISE map entry
        if gmap is not None:
            ent = gmap.get(key)
            if not ent:
                errs.append(f"{f}: no entry in the GAISE map")
            else:
                if ent.get("main") not in STAGE_NAME:
                    errs.append(f"{f}: map 'main' '{ent.get('main')}' is not a stage id {STAGE_IDS}")
                elif sid and sid != ent["main"] and not legacy:
                    errs.append(f"{f}: gaise label '{d.get('gaise')}' != map main stage '{STAGE_NAME[ent['main']]}'")
                if ent.get("main") in STAGE_NAME and ent["main"] not in {ev.get("stage") for ev in ent.get("evidence") or []}:
                    errs.append(f"{f}: main stage '{STAGE_NAME[ent['main']]}' has no evidence step in this question")
                for ev in ent.get("evidence") or []:
                    st = ev.get("stage")
                    if st not in STAGE_NAME:
                        errs.append(f"{f}: evidence stage '{st}' is not a stage id"); continue
                    bad = [s for s in ev.get("steps") or [] if not (1 <= int(s) <= nsteps)]
                    if bad:
                        errs.append(f"{f}: map cites step(s) {bad} but the question has {nsteps} steps")
                    if not (ev.get("why") or "").strip():
                        errs.append(f"{f}: evidence for {st} steps {ev.get('steps')} has no 'why'")
                    if ev.get("bullet") is not None:
                        bullets.add((st, int(ev["bullet"])))
                    reached.setdefault(st, []).append(f"{sec} s{','.join(str(s) for s in ev.get('steps') or [])}")
        elif sid:
            reached.setdefault(sid, []).append(sec or f)
        # per-step solutions (rule 4)
        for i, s in enumerate(d.get("steps") or [], 1):
            if not (s.get("solution") or "").strip():
                warns.append(f"{f}: step {i} has no solution (rule 4: detail every step)")
    if gmap is not None:
        files = {os.path.basename(d["_file"])[:-5] for d in parse_ok}
        for k in gmap:
            if k not in files:
                errs.append(f"GAISE map has an entry for {k}, but no such question file")

    if gmap is None:
        if any(stage_of(d.get("gaise"))[0] and not stage_of(d.get("gaise"))[1] for d in parse_ok):
            errs.append(no_map_msg)
        else:
            warns.append(no_map_msg)
    if legacy_seen and gmap is None:
        notes.append("This thread still uses the four GAISE II stages. GAISE II's Analyze covers both "
                     "Data Investigation and Data Analysis, so coverage cannot be read from these labels. "
                     "Remap it: write _build/thn_gaise_map.json (references/GAISE_MAP.md), then relabel each question.")
    # Rule 0 — every stage reached (HARD)
    print("GAISE coverage (2026 GAISE College Report, five stages):")
    for st in STAGE_IDS:
        got = reached.get(st, [])
        print(f"  {'OK     ' if got else 'MISSING'} {STAGE_NAME[st]}: {'; '.join(got) if got else '—'}")
        if not got:
            errs.append(f"GAISE coverage: no question step reaches '{STAGE_NAME[st]}' (Rule 0 requires >=1)")
    if proc and gmap is not None:
        print("\nReport bullets not reached (fine when the thread's design rules them out; record why in the thread spec):")
        for st in proc.get("stages", []):
            for i, b in enumerate(st.get("bullets", [])):
                if (st["id"], i) not in bullets:
                    print(f"  - {st['name']}: {b}")

    # ends on Communicating Results (the decision)
    order = [s.strip() for s in a.order.split(",")] if a.order else None
    last_sec = order[-1] if order else (max((section_from_name(d.get("name"))[0] for d in parse_ok if section_from_name(d.get("name"))[0]),
                                            key=lambda s: [int(x) for x in s.split(".")], default=None))
    last_q = next((d for d in parse_ok if section_from_name(d.get("name"))[0] == last_sec), None)
    if last_q:
        lsid, _ = stage_of(last_q.get("gaise"))
        if lsid != "communicating":
            warns.append(f"thread ends on §{last_sec} ({last_q.get('gaise')}); it should end on Communicating Results (the decision)")

    for nt in notes: print("\nNOTE:", nt)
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
