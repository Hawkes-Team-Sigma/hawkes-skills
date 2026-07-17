#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Resolve a BUILD QUEUE selector to the exact authoring spec for one (or a few) tasks.

The BUILD QUEUE (BEG_TEXTBOOK_BUILD_BACKLOG.xlsx "BUILD QUEUE" tab) plus the
new-edition BEG4 exercises (coverage/beg4_exercises.json) are the single source of
truth for what to build and what to NAME it. This prints the row's full spec so the
question can be authored with the hawkes-qb-* skills and named EXACTLY, which is what
keeps the coverage tracker / build plan status-sync working.

Usage (any one selector):
    python queue_task.py --name "BEG 4e 6.3.TB6"
    python queue_task.py --priority 1 [--tier 1]
    python queue_task.py --section 6.3
    python queue_task.py --tier 1 --next 5          # next 5 not-yet-built tier-1 tasks
    python queue_task.py --next 5                    # next 5 not-yet-built by tier,priority
    python queue_task.py --json                      # add to any selector for machine output

Paths auto-detect; override with --backlog / --beg4 / --qb-dir.
"""
import argparse, glob, json, os, re
import openpyxl

BACKLOG_CANDS = [
    r"C:\dev\QB-source\coverage\BEG_TEXTBOOK_BUILD_BACKLOG.xlsx",
    "/sessions/confident-amazing-cannon/mnt/dev/QB-source/coverage/BEG_TEXTBOOK_BUILD_BACKLOG.xlsx",
]
BEG4_CANDS = [
    r"C:\dev\QB-source\coverage\beg4_exercises.json",
    "/sessions/confident-amazing-cannon/mnt/dev/QB-source/coverage/beg4_exercises.json",
]
QB_DIR_CANDS = [
    r"C:\dev\QB-source\BEG4\json writer",
    "/sessions/confident-amazing-cannon/mnt/dev/QB-source/BEG4/json writer",
]
QB_REPO_CANDS = [r"C:\dev\QB-source\BEG4\json writer", "/sessions/confident-amazing-cannon/mnt/dev/QB-source/BEG4/json writer"]


def _first(cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return None


def _g(r, i):
    return "" if i is None or r[i] is None else str(r[i]).strip()


def load_queue(backlog):
    wb = openpyxl.load_workbook(backlog, read_only=True, data_only=True)
    ws = wb["BUILD QUEUE"]
    rows = list(ws.iter_rows(values_only=True))
    h = [(c or "").strip() if isinstance(c, str) else c for c in rows[0]]
    col = lambda *n: next((h.index(x) for x in n if x in h), None)
    ix = {k: col(*v) for k, v in {
        "tier": ["Tier"], "priority": ["Priority"], "ch": ["Ch"], "section": ["Section"],
        "type": ["Type"], "skill": ["Skill"], "part": ["Part (if any)"],
        "leverage": ["Scenarios (leverage)"], "closes": ["Closes new"], "exercises": ["Exercises"],
        "qbname": ["Proposed QB name"], "directions": ["Directions"], "sample": ["Sample stem"],
    }.items()}
    out = []
    for r in rows[1:]:
        if ix["section"] is None or r[ix["section"]] is None:
            continue
        tier = _g(r, ix["tier"])
        m = re.search(r"TIER\s*(\d+)", tier, re.I)
        out.append({k: _g(r, ix[k]) for k in ix})
        out[-1]["tier_num"] = int(m.group(1)) if m else 9
    return out


def load_beg4_new(beg4, backlog):
    """new-edition BEG4 exercises not present in the BEG3 'All exercises' tab."""
    if not beg4 or not os.path.exists(beg4):
        return []
    wb = openpyxl.load_workbook(backlog, read_only=True, data_only=True)
    beg3 = set()
    if "All exercises" in wb.sheetnames:
        rows = list(wb["All exercises"].iter_rows(values_only=True)); hh = list(rows[0])
        si, ei = hh.index("Section"), hh.index("Ex #")
        for r in rows[1:]:
            if r[si] is None or r[ei] is None:
                continue
            ex = r[ei]
            if isinstance(ex, float) and ex.is_integer():
                ex = int(ex)
            beg3.add((str(r[si]).strip(), str(ex).strip()))
    data = json.load(open(beg4, encoding="utf-8"))
    out = []
    for section, exmap in data.items():
        for ex, info in exmap.items():
            if (section, str(ex)) in beg3:
                continue
            out.append({
                "tier": "NEW BEG4 - new-edition exercises (not in BEG3)", "tier_num": 0,
                "priority": "", "ch": section.split(".")[0], "section": section, "type": "NEW BEG4",
                "skill": (info.get("group") or "").strip(), "part": "", "leverage": "1", "closes": "1",
                "exercises": str(ex), "qbname": "BEG 4e %s.TB%s" % (section, ex),
                "directions": (info.get("text") or "").strip(), "sample": (info.get("text") or "").strip(),
            })
    return out


def filename_of(qbname):
    # "BEG 4e 6.3.TB5" -> "BEG_4e_6_3_TB5.json"
    return qbname.replace(" ", "_").replace(".", "_") + ".json"


def built_names(qb_dir):
    names = set()
    for p in glob.glob(os.path.join(qb_dir, "Chapter *", "*.json")):
        if "TB" not in os.path.basename(p).upper():
            continue
        try:
            nm = (json.load(open(p, encoding="utf-8")).get("name") or "").strip()
            if nm:
                names.add(nm)
        except Exception:
            pass
    return names


def enrich(t, built):
    ch = t.get("ch") or (t["section"].split(".")[0] if t.get("section") else "")
    qbname = t.get("qbname", "")
    t["built"] = qbname in built
    t["target_file"] = "BEG4/json writer/Chapter %s/%s" % (ch, filename_of(qbname)) if qbname else ""
    return t


def show(t, as_json):
    if as_json:
        print(json.dumps(t, ensure_ascii=False)); return
    print("=" * 70)
    print("PROPOSED QB NAME (use EXACTLY as the JSON 'name'):  %s" % t.get("qbname"))
    print("TARGET FILE:   %s" % t.get("target_file"))
    print("ALREADY BUILT: %s" % ("YES" if t.get("built") else "no"))
    print("-" * 70)
    for k in ["tier", "priority", "section", "type", "skill", "part", "leverage", "closes", "exercises"]:
        if t.get(k):
            print("%-10s %s" % (k + ":", t[k]))
    if t.get("directions"):
        print("\nDIRECTIONS / textbook text:\n%s" % t["directions"])
    if t.get("sample") and t.get("sample") != t.get("directions"):
        print("\nSAMPLE STEM:\n%s" % t["sample"])
    print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backlog"); ap.add_argument("--beg4"); ap.add_argument("--qb-dir")
    ap.add_argument("--name"); ap.add_argument("--section"); ap.add_argument("--priority")
    ap.add_argument("--tier"); ap.add_argument("--next", type=int); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    backlog = a.backlog or _first(BACKLOG_CANDS) or BACKLOG_CANDS[0]
    beg4 = a.beg4 or _first(BEG4_CANDS)
    qb_dir = a.qb_dir or _first(QB_DIR_CANDS) or QB_DIR_CANDS[0]

    tasks = load_beg4_new(beg4, backlog) + load_queue(backlog)
    built = built_names(qb_dir)
    for t in tasks:
        enrich(t, built)

    sel = tasks
    if a.name:
        sel = [t for t in tasks if t.get("qbname", "").lower() == a.name.strip().lower()]
    elif a.section:
        sel = [t for t in tasks if t.get("section") == a.section.strip()]
    if a.tier:
        sel = [t for t in sel if str(t.get("tier_num")) == str(a.tier)]
    if a.priority:
        sel = [t for t in sel if str(t.get("priority")) == str(a.priority)]
    if a.next:
        sel = [t for t in sel if not t["built"]]
        sel = sorted(sel, key=lambda t: (t["tier_num"], int(t["priority"]) if str(t.get("priority")).isdigit() else 9999))[:a.next]

    if not sel:
        print("[!] no task matched that selector."); return
    for t in sel[:(a.next or 20)]:
        show(t, a.json)
    print("[i] %d task(s) matched (of %d in queue)." % (len(sel), len(tasks)))


if __name__ == "__main__":
    main()
