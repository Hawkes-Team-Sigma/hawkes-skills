#!/usr/bin/env python3
"""Sync TH thread questions into the BEG4 New TOC — the thread-aware companion to
sync_toc.py (which only handles CQ/RD/TB).

For every BEG4/json writer/Threads/THn question JSON it ADDS or RECONCILES one TOC
row with Chapter="TH", Lesson Prefix="TH.n", CaseSort in GAISE order, BaseCase =
the question name, and fills EVERY objective-derived column from objectives_seed
(topic/subtopic/qtype/ktype/bloom/gaise + objective id/name) plus Scenario Field,
Real data, and Data Source from the JSON — exactly like sync_toc does for CQ/RD.
GAISE is then overridden by the question's own `gaise` field when it has one (a
thread question's stage is its place in the thread; the 2026 stage names).

Idempotent, never removes rows. Run in the publish pipeline right after
sync_toc.py.  Dry run by default; --write saves (a .bak is written first).
"""
import os, re, sys, json, glob, argparse, shutil

# Old four-stage labels (GAISE II) and the 2026 GAISE College Report's five stages,
# so threads sort correctly before and after they are remapped.
STAGE_ORDER = {"formulate": 0, "understand research context": 0,
               "collect": 1, "data gathering": 1, "data investigation": 2,
               "analyze": 3, "data analysis": 3,
               "interpret": 4, "communicating results": 4}
def stage_key(g):
    g = (g or "").strip().lower()
    for k in STAGE_ORDER:
        if g.startswith(k): return STAGE_ORDER[k]
    return 9
def sec_num(sec):
    try: return tuple(int(p) for p in sec.split("."))
    except Exception: return (99, 99)
def norm(s):
    s = str(s or "")
    for d in ("‑", "–", "—"): s = s.replace(d, "-")
    s = re.sub(r"<[^>]+>", " ", s)
    return " ".join(re.sub(r"[^a-z0-9 -]", " ", s.lower()).split())

def thread_name(n, root):
    """Display name for thread n, from Threads/_build/datasets2.json if present."""
    p = os.path.join(root, "BEG4", "json writer", "Threads", "_build", "datasets2.json")
    try:
        for d in json.load(open(p, encoding="utf-8")):
            if int(d.get("n", -1)) == n:
                nm = d.get("name", "")
                if "—" in nm: nm = nm.split("—")[-1]     # keep the memorable title
                return nm.strip().strip('"“”').strip() or f"Thread {n}"
    except Exception:
        pass
    return f"Thread {n}"

def sync(root=None, tocp=None, seedp=None, write=False):
    root = root or os.path.dirname(os.path.abspath(__file__))
    tocp = tocp or os.path.join(root, "beg4_toc.json")
    seedp = seedp or os.path.join(root, "objectives_seed.json")
    a_root, a_write = root, write

    srows = (lambda s: s["objectives"] if isinstance(s, dict) else s)(json.load(open(seedp, encoding="utf-8")))
    seed_by_id = {o["id"]: o for o in srows if o.get("id")}
    seed_by_txt = {norm(o.get("objective", "")): o for o in srows if o.get("objective")}

    toc = json.load(open(tocp, encoding="utf-8"))
    cols, rows = toc["columns"], toc["rows"]
    ix = {c: i for i, c in enumerate(cols)}
    by_basecase = {str(r[ix["BaseCase"]]).strip(): r for r in rows if len(r) > ix["BaseCase"] and str(r[ix["BaseCase"]]).strip()}

    FIELDMAP = [("MainObjective", "topic"), ("SubObjective", "subtopic"),
                ("Question type", "qtype"), ("Kowledge Type", "ktype"),
                ("Bloom's level", "bloom"), ("GAISE", "gaise")]

    def fill(row, q, cs, n, name):
        row[ix["Chapter"]] = "TH"
        row[ix["Lesson Prefix"]] = f"TH.{n}"
        row[ix["LessonName"]] = name
        row[ix["Lesson"]] = f"TH.{n} {name}"
        if "LessonID" in ix: row[ix["LessonID"]] = row[ix["LessonID"]] or ""
        row[ix["CaseSort"]] = cs
        row[ix["BaseCase"]] = q["_name"]
        # objective-derived columns (by JSON id first, then by objective text)
        rec = seed_by_id.get(q.get("objectiveId")) or seed_by_txt.get(norm(q.get("objective")))
        if rec:
            if rec.get("id"): row[ix["ObjectiveID"]] = rec["id"]
            if rec.get("objective"): row[ix["ObjectiveName"]] = rec["objective"]
            for col, fld in FIELDMAP:
                if col in ix and rec.get(fld) is not None: row[ix[col]] = rec[fld]
            # A thread question's GAISE stage is its place in the thread, which the
            # JSON records (and which orders the rows above). The objective's stage is
            # only the default for its topic, so the question's own stage wins here.
            if "GAISE" in ix and q.get("gaise"): row[ix["GAISE"]] = q["gaise"]
        else:                                   # uncoded objective: keep JSON text, leave codes blank
            if q.get("objectiveId"): row[ix["ObjectiveID"]] = q["objectiveId"]
            if q.get("objective"): row[ix["ObjectiveName"]] = q["objective"]
            if "GAISE" in ix and q.get("gaise"): row[ix["GAISE"]] = q["gaise"]
        if "Scenario Field" in ix and q.get("field"): row[ix["Scenario Field"]] = q["field"]
        if "Real data" in ix: row[ix["Real data"]] = "Yes" if str(q.get("realData", "")).lower() == "yes" else row[ix["Real data"]]
        if "Data Source" in ix and q.get("dataSource"): row[ix["Data Source"]] = q["dataSource"]

    added, reconciled = [], []
    for thdir in sorted(glob.glob(os.path.join(a_root, "BEG4", "json writer", "Threads", "TH*"))):
        m = re.match(r"TH(\d+)$", os.path.basename(thdir))
        if not (os.path.isdir(thdir) and m): continue
        n = int(m.group(1)); name = thread_name(n, a_root)
        qs = []
        for f in glob.glob(os.path.join(thdir, "BEG_4e_*_TH*.json")):
            try: d = json.load(open(f, encoding="utf-8"))
            except Exception: continue
            mm = re.search(r"BEG 4e (\d+\.\d+)\.TH(\d+)", d.get("name", ""))
            if not mm: continue
            d["_name"] = d["name"]; d["_sec"] = mm.group(1); qs.append(d)
        qs.sort(key=lambda d: (stage_key(d.get("gaise")), sec_num(d["_sec"])))
        for cs, q in enumerate(qs, 1):
            bcn = q["_name"]
            if bcn in by_basecase:
                fill(by_basecase[bcn], q, cs, n, name); reconciled.append(bcn)
            else:
                row = [""] * len(cols); fill(row, q, cs, n, name)
                rows.append(row); by_basecase[bcn] = row; added.append(bcn)

    # Keep thread rows in thread order. Without this a newly added row stays
    # wherever it was appended -- the end of the sheet -- instead of landing in
    # its own thread block (sync_toc.py does the equivalent for CQ/RD/TB). TH
    # rows form one contiguous run, so sort them among themselves and write them
    # back into the same slots; no non-TH row ever moves.
    def _thkey(r):
        m = re.match(r"TH\.(\d+)", str(r[ix["Lesson Prefix"]]).strip())
        v = str(r[ix["CaseSort"]]).strip()
        return (int(m.group(1)) if m else 9999,
                int(v) if v.lstrip("-").isdigit() else 9999,
                str(r[ix["BaseCase"]]).strip())
    th_slots = [i for i, r in enumerate(rows)
                if len(r) > ix["Chapter"] and str(r[ix["Chapter"]]).strip() == "TH"]
    before = [id(rows[i]) for i in th_slots]
    for slot, r in zip(th_slots, sorted((rows[i] for i in th_slots), key=_thkey)):
        rows[slot] = r
    reordered = [id(rows[i]) for i in th_slots] != before

    print(f"  sync_toc_threads: {len(added)} added, {len(reconciled)} reconciled (all columns filled from seed)")
    for bc in added: print("    + " + bc)
    print(f"  thread rows reordered into thread position: {reordered}")
    if a_write and (added or reconciled or reordered):
        shutil.copy(tocp, tocp + ".bak")
        json.dump(toc, open(tocp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"  wrote {os.path.basename(tocp)}")

def main():
    ap = argparse.ArgumentParser()
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--root", default=here)
    ap.add_argument("--toc", default=None)
    ap.add_argument("--seed", default=None)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    sync(a.root, a.toc, a.seed, a.write)

if __name__ == "__main__":
    main()
