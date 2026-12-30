#!/usr/bin/env python3
r"""Tool-version manifest for the Other Technologies pictures (layer 1 of the tool watch).

The manifest lives beside the widgets:
    beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies\_build\tool_manifest.json

    python tool_manifest.py build            # date every panel's pictures from git history
    python tool_manifest.py current          # read the installed desktop tool versions
    python tool_manifest.py record TOOL VERSION EX [EX ...] [--source TEXT]
                                             # after a re-capture: these panels now show VERSION
                                             # ORDER: commit the widget, run build, THEN record
                                             # (build clears a record whose pictures changed
                                             # after it; OT walk 11.2.2, 2026-12-03)
    python tool_manifest.py release TOOL VERSION DATE "what changed" [--affects REGEX]
                                             # log a vendor release (the monthly watch does this);
                                             # --affects = the procedures it changed, matched against
                                             # the panel text (e.g. "2-Sample t"); without it every
                                             # older panel of that tool counts as at risk
    python tool_manifest.py fixkeys          # one-time: move keys written with a tool name (6.5.3|Excel)
                                             # to the code (6.5.3|xl); build runs it first (OT walk 6.5 F35)
    python tool_manifest.py stale [TOOL]     # panels whose pictures are older than the tool's
                                             # latest logged release, or whose recorded version
                                             # differs from the current one

TOOLS: xl (Excel), ds (Desmos), mt (Minitab Web), r (R on posit.cloud), rg (Rguroo),
       sp (SPSS), jmp (JMP Student), hk (Hawkes), ti (TI-SmartView, for the TI tab and QB cards)

What "build" can and cannot know: git tells WHEN a panel's pictures last changed, not which
tool version made them. Those panels get tool_version "unknown (before manifest)". A version
appears only when a capture run records it (record), so the manifest gets more exact with
every re-capture. Desktop versions are read from the installed program files; the web tools
(Minitab Web, R on posit.cloud, Rguroo, Desmos, Hawkes) have no installed file, so their
version is written by the capture or canary run that saw it (Help > About, R.version.string).
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

OT = r"C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies"
REPO = r"C:\Users\hassaf\GitHub\beg-evaluation"
PATH = os.path.join(OT, "_build", "tool_manifest.json")
NAMES = {"xl": "Excel", "ds": "Desmos", "mt": "Minitab Web", "r": "R (posit.cloud)", "rg": "Rguroo",
         "sp": "SPSS", "jmp": "JMP Student", "hk": "Hawkes", "ti": "TI-SmartView CE"}
DESKTOP = {
    "sp": [r"C:\Program Files\IBM\SPSS Statistics\stats.exe"],
    "jmp": [r"C:\Program Files\JMP\JMPSTUDENT\*\jmp.exe", r"C:\Program Files\JMP\*\*\jmp.exe"],
    "xl": [r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE"],
    "ti": [r"C:\Program Files\TI Education\TI-SmartView CE for the TI-84 Plus Family\*.exe"],
}
PANEL = re.compile(r'<div[^>]*role="tabpanel"[^>]*data-k="(\w+)"')
MEDIA = re.compile(r'data:(?:image|video)/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+')


# OT walk 6.5 F35 (6.4 N12): a panel key is "<example>|<tool code>". record took any word, and 43 keys were
# written with tool names (11.4.1|Hawkes, 6.5.3|Excel, 9.2.1|excel ...), which build and stale never read.
TOOL_CODES = {"excel": "xl", "desmos": "ds", "minitab": "mt", "minitab web": "mt", "r": "r",
              "rguroo": "rg", "spss": "sp", "jmp": "jmp", "jmp student": "jmp", "hawkes": "hk",
              "ti": "ti", "ti-84": "ti", "ti-smartview ce": "ti"}


def tool_code(t):
    """The tool code for a code or a tool name; anything else is refused."""
    if t in NAMES:
        return t
    c = TOOL_CODES.get(t.strip().lower())
    if not c:
        sys.exit("unknown tool %r: use one of %s" % (t, ", ".join(NAMES)))
    return c


def fix_keys(m):
    """Move each panel key written with a tool name to its code. The version record is kept only when the
    code key has no version of its own and the record is not older than the pictures it would describe
    (pictures_changed); otherwise it described pictures that are gone, and it is dropped."""
    moved, dropped = [], []
    for key in sorted(k for k in m["panels"] if k.split("|", 1)[1] not in NAMES):
        ex, name = key.split("|", 1)
        code = TOOL_CODES.get(name.strip().lower())
        if not code:
            print("fixkeys: %s left as it is (no tool of that name)" % key)
            continue
        rec = m["panels"].pop(key)
        ck = "%s|%s" % (ex, code)
        tgt = m["panels"].get(ck)
        if tgt is None:
            m["panels"][ck] = rec
            moved.append(key)
        elif (tgt.get("tool_version", "").startswith("unknown")
              and rec.get("recorded", "") >= (tgt.get("pictures_changed") or "~")):
            tgt.update({k: rec[k] for k in ("tool_version", "recorded") if k in rec})
            tgt["source"] = "%s (key %s renamed, OT walk 6.5 F35)" % (rec.get("source", ""), key)
            moved.append(key)
        else:
            dropped.append(key)
    if moved or dropped:
        print("fixkeys: %d record(s) moved to the tool code, %d dropped (older than the pictures, or the code "
              "key has its own version): %s" % (len(moved), len(dropped), ", ".join(dropped) or "none"))
    return moved, dropped


def load():
    if os.path.exists(PATH):
        return json.load(open(PATH, encoding="utf-8"))
    return {"about": "Tool version behind every Other Technologies panel's pictures. "
                     "Written by hawkes-ot-walk/scripts/tool_manifest.py; do not hand-edit.",
            "panels": {}, "current": {}, "releases": {}}


def save(m):
    json.dump(m, open(PATH, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)
    print("wrote", PATH)


def panel_hashes(html):
    """{tool: sha1 of the panel's pictures/video} for one widget's HTML."""
    out, starts = {}, [(m.start(), m.group(1)) for m in PANEL.finditer(html)]
    for i, (pos, k) in enumerate(starts):
        seg = html[pos: starts[i + 1][0] if i + 1 < len(starts) else len(html)]
        out[k] = hashlib.sha1("".join(MEDIA.findall(seg)).encode()).hexdigest()[:16]
    return out


def ex_of(path):
    return re.sub(r"_other_technologies.*", "", os.path.basename(path)).replace("Example_", "")


def cmd_build(m):
    """For each panel, walk the widget's commits newest -> oldest; the date the CURRENT
    picture hash first appeared is when the pictures last changed."""
    rel_ot = os.path.relpath(OT, REPO).replace("\\", "/")
    files = subprocess.run(["git", "-C", REPO, "ls-files", rel_ot + "/ch*/*.html"],
                           capture_output=True, text=True).stdout.split()
    cat = subprocess.Popen(["git", "-C", REPO, "cat-file", "--batch"], stdin=subprocess.PIPE,
                           stdout=subprocess.PIPE)

    def blob(rev, path):
        cat.stdin.write(("%s:%s\n" % (rev, path)).encode())
        cat.stdin.flush()
        head = cat.stdout.readline().decode().split()
        if len(head) < 3 or head[1] == "missing":
            return None
        data = cat.stdout.read(int(head[2]))
        cat.stdout.read(1)
        return data.decode("utf-8", "replace")

    fix_keys(m)
    n = 0
    for f in files:
        ex = ex_of(f)
        log = subprocess.run(["git", "-C", REPO, "log", "--format=%H %cs", "--", f],
                             capture_output=True, text=True).stdout.split("\n")
        commits = [l.split() for l in log if l.strip()]
        now = panel_hashes(open(os.path.join(REPO, f), encoding="utf-8").read())
        since = {k: None for k in now}
        open_k = set(now)
        for h, date in commits:
            if not open_k:
                break
            old = blob(h, f)
            hs = panel_hashes(old) if old else {}
            for k in list(open_k):
                if hs.get(k) == now[k]:
                    since[k] = (date, h[:8])
                else:
                    open_k.discard(k)
        for k, hsh in now.items():
            key = "%s|%s" % (ex, k)
            rec = m["panels"].get(key, {})
            if rec.get("hash") != hsh:          # pictures changed since the last record
                rec = {"tool_version": "unknown (before manifest)", "source": "git history"}
            if rec.get("same_capture") == hsh:   # only cropped since the capture (black edges, 2026-12-30):
                rec["file"] = f; n += 1; continue   # keep the capture's own date and version
            rec.update({"hash": hsh, "file": f,
                        "pictures_changed": since[k][0] if since[k] else "uncommitted",
                        "commit": since[k][1] if since[k] else ""})
            m["panels"][key] = rec
            n += 1
    cat.stdin.close()
    cat.wait()
    m["built"] = datetime.date.today().isoformat()
    print("%d panels dated" % n)
    save(m)


def cmd_current(m):
    import glob
    for k, pats in DESKTOP.items():
        for p in pats:
            hit = sorted(glob.glob(p))
            if hit:
                v = subprocess.run(["powershell", "-NoProfile", "-Command",
                                    "(Get-Item '%s').VersionInfo.ProductVersion" % hit[-1]],
                                   capture_output=True, text=True).stdout.strip()
                m["current"][k] = v
                print("%-16s %s" % (NAMES[k], v))
                break
    for k in ("mt", "r", "rg", "ds", "hk"):
        print("%-16s %s (web: recorded by the last capture/canary run)" % (NAMES[k], m["current"].get(k, "not recorded yet")))
    m["current_checked"] = datetime.date.today().isoformat()
    save(m)


def cmd_record(m, args):
    src = ""
    if "--source" in args:
        i = args.index("--source")
        src = args[i + 1]
        args = args[:i] + args[i + 2:]
    tool, ver, exs = tool_code(args[0]), args[1], args[2:]
    m["current"][tool] = ver
    for ex in exs:
        key = "%s|%s" % (ex, tool)
        rec = m["panels"].setdefault(key, {})
        rec.update({"tool_version": ver, "recorded": datetime.date.today().isoformat(),
                    "source": src or "capture run"})
    print("recorded %s %s on %d panel(s); record only after the widget is committed and build has run: build clears a record made before the pictures were committed" % (tool, ver, len(exs)))
    save(m)


def cmd_release(m, args):
    aff = None
    if "--affects" in args:
        i = args.index("--affects")
        aff = args[i + 1]
        args = args[:i] + args[i + 2:]
    tool, ver, date, what = args[0], args[1], args[2], " ".join(args[3:])
    lst = [r for r in m["releases"].setdefault(tool, []) if r["version"] != ver]
    lst.append({"version": ver, "date": date, "changes": what, "affects": aff})
    m["releases"][tool] = sorted(lst, key=lambda r: r["date"])
    save(m)


_text_cache = {}


def panel_text(rec, k):
    f = os.path.join(REPO, rec["file"])
    if f not in _text_cache:
        _text_cache[f] = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
    html = _text_cache[f]
    starts = [(mm.start(), mm.group(1)) for mm in PANEL.finditer(html)]
    for i, (pos, kk) in enumerate(starts):
        if kk == k:
            seg = html[pos: starts[i + 1][0] if i + 1 < len(starts) else len(html)]
            seg = MEDIA.sub("", seg)
            return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", seg))
    return ""


def _norm_ver(v):
    """A version as compared by stale (OT walk 6.3 T3, N7): a trailing build in parentheses and
    trailing ".0" groups dropped, so "32.0.0.0 (134)" and "32.0.0.0.0" are one SPSS build."""
    v = re.sub(r"\s*\([^)]*\)\s*$", "", (v or "").strip())
    return re.sub(r"(\.0)+$", "", v)


def cmd_stale(m, args):
    only = args[0] if args else None
    rows = []
    for key, rec in sorted(m["panels"].items()):
        ex, k = key.split("|")
        if "file" not in rec:      # a version recorded for a panel build did not find (OT walk ch10, 2026-12-28)
            continue
        if only and k != only:
            continue
        why = []
        for r in m["releases"].get(k, []):
            if rec.get("pictures_changed", "") >= r["date"]:
                continue
            if r.get("affects") and not re.search(r["affects"], panel_text(rec, k), re.I):
                continue
            why.append("pictures %s, older than %s %s (%s: %s)" % (rec.get("pictures_changed"), NAMES[k],
                       r["version"], r["date"], r.get("affects") or "any procedure"))
        tv, cv = rec.get("tool_version", ""), m["current"].get(k)
        if cv and not tv.startswith("unknown") and _norm_ver(tv) != _norm_ver(cv):
            why.append("captured on %s, current %s" % (tv, cv))
        if why:
            rows.append("%-8s %-12s %s" % (ex, NAMES[k], "; ".join(why)))
    print("\n".join(rows) if rows else "no stale panels (by the releases logged so far)")
    print("%d stale panel(s)" % len(rows))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    m = load()
    c, a = sys.argv[1], sys.argv[2:]
    {"build": lambda: cmd_build(m), "current": lambda: cmd_current(m),
     "record": lambda: cmd_record(m, a), "release": lambda: cmd_release(m, a),
     "stale": lambda: cmd_stale(m, a), "fixkeys": lambda: (fix_keys(m), save(m))}[c]()


if __name__ == "__main__":
    main()
