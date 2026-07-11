#!/usr/bin/env python3
"""Sync TH thread questions into the BEG4 New TOC (beg4_toc.json).

The repo's sync_toc.py only recognizes CQ|RD|TB names, so thread (TH) questions
never reach the TOC. This adds them: for every THn folder it emits one row per
case with Chapter="TH", Lesson Prefix="TH.n", CaseSort in GAISE order, and
BaseCase = the question name. It NEVER removes or edits existing rows — it only
appends BaseCases the TOC doesn't already have (idempotent).

    python sync_toc_threads.py --root "<Threads dir>" --toc beg4_toc.json [--spec TH1.thread.json] [--write]

Order of a thread's cases = its spec's caseSort if a THn.thread.json / --spec is
found, else inferred (GAISE stage order, then section number). Dry run by
default; --write saves (a .bak is written first). Exit 1 (dry run) if rows would
be added.
"""
import json, os, re, sys, glob, argparse, shutil

STAGE_ORDER = {"formulate": 0, "collect": 1, "analyze": 2, "interpret": 3}
def stage_key(g):
    g = (g or "").strip().lower()
    for k in STAGE_ORDER:
        if g.startswith(k[:6]) or g.startswith(k): return STAGE_ORDER[k]
    return 9

def sec_num(sec):
    try: return tuple(int(p) for p in sec.split("."))
    except Exception: return (99, 99)

def find_spec(thdir, thread_n, explicit):
    for c in ([explicit] if explicit else []) + glob.glob(os.path.join(thdir, "*.thread.json")):
        if c and os.path.exists(c):
            try:
                s = json.load(open(c))
                if int(s.get("thread", -1)) == thread_n or explicit: return s
            except Exception: pass
    return None

def load_questions(thdir):
    qs = []
    for f in glob.glob(os.path.join(thdir, "BEG_4e_*_TH*.json")):
        try: d = json.load(open(f, encoding="utf-8"))
        except Exception: continue
        m = re.search(r"BEG 4e (\d+\.\d+)\.TH(\d+)", d.get("name", ""))
        if not m: continue
        d["_sec"] = m.group(1); d["_th"] = int(m.group(2)); qs.append(d)
    return qs

def order_sections(qs, spec):
    if spec and spec.get("sections"):
        rank = {s["section"]: s["caseSort"] for s in spec["sections"]}
        return sorted(qs, key=lambda d: rank.get(d["_sec"], 999))
    return sorted(qs, key=lambda d: (stage_key(d.get("gaise")), sec_num(d["_sec"])))

def build_rows(toc_cols, qs_ordered, thread_n, lesson_name):
    idx = {c: i for i, c in enumerate(toc_cols)}
    rows = []
    for cs, d in enumerate(qs_ordered, 1):
        row = [""] * len(toc_cols)
        row[idx["Chapter"]] = "TH"
        row[idx["Lesson Prefix"]] = f"TH.{thread_n}"
        row[idx["LessonName"]] = lesson_name
        row[idx["Lesson"]] = f"TH.{thread_n} {lesson_name}"
        row[idx["LessonID"]] = ""
        row[idx["CaseSort"]] = cs
        row[idx["BaseCase"]] = d.get("name")
        row[idx["ObjectiveID"]] = d.get("objectiveId", "") or ""
        row[idx["ObjectiveName"]] = d.get("objective", "") or ""
        row[idx["GAISE"]] = d.get("gaise", "") or ""
        row[idx["Scenario Field"]] = d.get("field", "") or ""
        row[idx["Real data"]] = "Yes" if str(d.get("realData", "")).lower() == "yes" else ""
        row[idx["Data Source"]] = d.get("dataSource", "") or ""
        rows.append(row)
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="Threads dir containing THn folders")
    ap.add_argument("--toc", required=True)
    ap.add_argument("--spec", help="explicit thread spec json (for a single thread)")
    ap.add_argument("--names", help="optional json map {thread_n: lesson_name}")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    toc = json.load(open(a.toc, encoding="utf-8"))
    cols = toc["columns"]; bidx = cols.index("BaseCase")
    have = {r[bidx] for r in toc["rows"] if len(r) > bidx and r[bidx]}
    names = json.load(open(a.names)) if a.names else {}

    added = []
    for thdir in sorted(glob.glob(os.path.join(a.root, "TH*"))):
        m = re.match(r"TH(\d+)$", os.path.basename(thdir))
        if not os.path.isdir(thdir) or not m: continue
        n = int(m.group(1))
        qs = load_questions(thdir)
        if not qs: continue
        spec = find_spec(thdir, n, a.spec)
        lesson_name = (spec or {}).get("name") or names.get(str(n)) or f"Thread {n}"
        ordered = order_sections(qs, spec)
        for row in build_rows(cols, ordered, n, lesson_name):
            bc = row[bidx]
            if bc in have: continue
            toc["rows"].append(row); have.add(bc); added.append(bc)

    print(f"Would add {len(added)} TH rows:" if not a.write else f"Added {len(added)} TH rows:")
    for bc in added: print("  +", bc)
    if not added: print("  (none — TOC already current)")
    if a.write and added:
        shutil.copy(a.toc, a.toc + ".bak")
        json.dump(toc, open(a.toc, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"wrote {a.toc} (backup {a.toc}.bak)")
    sys.exit(1 if (added and not a.write) else 0)

if __name__ == "__main__":
    main()
