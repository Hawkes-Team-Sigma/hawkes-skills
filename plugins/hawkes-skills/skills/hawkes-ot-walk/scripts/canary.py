#!/usr/bin/env python3
r"""Test set ("canary") for silent tool changes (layer 3 of the tool watch).

Five book examples x eight tools. Each example exercises a route where a tool update has
changed, or could change, what students see: quartile method, normal probability, t
interval, chi-square test, Welch two-sample t (Minitab 22.6 changed its df, 2026-10-21).

    python canary.py freeze                 # write canary_set.json: today's Result numbers per
                                            # panel + the existing capture/check files for each
    python canary.py routes [TOOL]          # list the existing drivers that redo each row
    python canary.py compare RUN_FOLDER     # compare a fresh run with the frozen numbers

A fresh run (RUN_FOLDER) holds:
    values.json    {"<tool>": {"<ex>": "every number the tool shows, as text", ...}, ...}
                   written by the drivers' logs, or by an agent that reads the new pictures
    versions.json  {"<tool>": "version seen in Help > About / R.version.string", ...}
    <tool>/<ex>/*.png   the new pictures (kept as evidence)

compare writes RUN_FOLDER/CANARY_REPORT.md:
    SAME     every frozen number appears in the new output
    DRIFT    a frozen number is missing (different value, different decimals, or gone)
    NOT RUN  no new output for that row
and records versions.json into tool_manifest.json (current versions), so the manifest
knows the web tools' versions too.

A DRIFT row means: re-capture that panel, then git-grep the old claim in beg-evaluation,
QB-source and hawkes-skills (OT, Function Finder, QB tech blocks, instructor guides) and
fix every copy the same day (memory minitab-22-6-welch-df).
"""
import datetime
import glob
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tool_manifest as tm  # noqa: E402

BUILD = os.path.join(tm.OT, "_build")
SET = os.path.join(BUILD, "canary_set.json")
SENTINELS = {
    "3.3.3": "quartiles (each tool's percentile method)",
    "6.3.1": "normal probability",
    "8.3.3": "t confidence interval for a mean, from data",
    "10.6.1": "chi-square goodness-of-fit test",
    "11.2.1": "Welch two-sample t test (df decimals)",
}
TOOLS = ["xl", "ds", "mt", "r", "rg", "sp", "jmp", "hk"]
FILE_KEYS = {"xl": ["excel"], "ds": ["desmos"], "mt": ["minitab"], "r": ["r_", "_r_", "r ch"],
             "rg": ["rguroo"], "sp": ["spss"], "jmp": ["jmp"], "hk": ["hawkes"]}


def result_numbers(text):
    text = re.sub(r"\s+", " ", text)
    return [m.group(1).rstrip(".,") for m in re.finditer(r"(?:=|≈|:|±)\s*\(?\s*([−-]?[\d.,]*\d)", text)] + \
           [m.group(1) for m in re.finditer(r",\s*([−-]?\d[\d.,]*\d)\)", text)]


def norm(s):
    """Drop thousands commas and every leading zero before a decimal point (0.1079 -> .1079)."""
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s.replace("−", "-"))
    return re.sub(r"(?<![\d.])(-?)0\.(?=\d)", r"\1.", s)


def found(num, text):
    t = norm(text.replace("−", "-"))
    n = norm(num)
    return re.search(r"(?<![\d.])%s(?!\d)" % re.escape(n), t) is not None or \
        re.search(r"(?<![\d.])%s(?!\d)" % re.escape(n.lstrip("-").lstrip(".")), t) is not None


def panel_result(ex, k):
    ch = "ch%02d" % int(ex.split(".")[0])
    f = glob.glob(os.path.join(tm.OT, ch, "Example_%s_other_technologies*.html" % ex))[0]
    s = open(f, encoding="utf-8").read()
    starts = [(m.start(), m.group(1)) for m in tm.PANEL.finditer(s)]
    for i, (pos, kk) in enumerate(starts):
        if kk == k:
            seg = s[pos: starts[i + 1][0] if i + 1 < len(starts) else len(s)]
            import lxml.html
            doc = lxml.html.fromstring(tm.MEDIA.sub("", seg))
            out = []
            for r in doc.xpath('//*[contains(concat(" ", normalize-space(@class), " "), " result ")]'):
                for x in r.xpath('.//*[contains(concat(" ", normalize-space(@class), " "), " sr-only ")]'):
                    x.drop_tree()
                out.append(re.sub(r"\s+", " ", r.text_content()).strip())
            return " ".join(out)
    return ""


def routes(ex, k):
    """Existing capture/check files in _build that name this example and this tool."""
    hits = []
    pat = re.compile(r"(?<![\d.])%s(?![\d])" % re.escape(ex))
    ch = int(ex.split(".")[0])
    for f in glob.glob(os.path.join(BUILD, "*")):
        b = os.path.basename(f).lower()
        if b.startswith(("apply_", "patch_", "wire_", "fix_", "crop_")):
            continue                                   # patchers change widgets; they do not redo a route
        if not any(key in b for key in FILE_KEYS[k]) or not re.search(r"\.(csv|py|jsl|sps|bat|R)$", b, re.I):
            continue
        if not re.search(r"ch0?%d(?!\d)" % ch, b) and ex.replace(".", "_") not in b and ex not in b:
            continue
        try:
            if pat.search(open(f, encoding="utf-8", errors="ignore").read()):
                hits.append(os.path.basename(f))
        except OSError:
            pass
    return sorted(hits)


def cmd_freeze():
    rows = {}
    for ex, why in SENTINELS.items():
        for k in TOOLS:
            res = panel_result(ex, k)
            rows["%s|%s" % (ex, k)] = {"example": ex, "tool": k, "route": why, "result_line": res,
                                       "numbers": result_numbers(res), "drivers": routes(ex, k)}
    data = {"frozen": datetime.date.today().isoformat(),
            "about": "Canary rows for the OT tool watch; written by hawkes-ot-walk/scripts/canary.py freeze. "
                     "Re-freeze only after a re-capture Hala approved.",
            "rows": rows}
    json.dump(data, open(SET, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    no_driver = [k for k, r in rows.items() if not r["drivers"]]
    print("froze %d rows into %s" % (len(rows), SET))
    print("rows with no existing driver file (redo by hand or by agent): %d" % len(no_driver))
    for k in no_driver:
        print("   ", k)


def cmd_routes(only=None):
    data = json.load(open(SET, encoding="utf-8"))
    for key, r in data["rows"].items():
        if only and r["tool"] != only:
            continue
        print("%-10s %-14s %s" % (r["example"], tm.NAMES[r["tool"]], ", ".join(r["drivers"]) or "NO DRIVER FILE"))


def cmd_compare(run):
    data = json.load(open(SET, encoding="utf-8"))
    vals = json.load(open(os.path.join(run, "values.json"), encoding="utf-8")) \
        if os.path.exists(os.path.join(run, "values.json")) else {}
    vers = json.load(open(os.path.join(run, "versions.json"), encoding="utf-8")) \
        if os.path.exists(os.path.join(run, "versions.json")) else {}
    lines = ["# Canary report, %s" % datetime.date.today().isoformat(), "",
             "Frozen set: %s. Run folder: `%s`." % (data["frozen"], run), "",
             "| Example | Tool | Version | Status | Missing numbers | Route |", "|---|---|---|---|---|---|"]
    counts = {"SAME": 0, "DRIFT": 0, "NOT RUN": 0}
    for key, r in data["rows"].items():
        out = vals.get(r["tool"], {}).get(r["example"])
        if out is None:
            st, miss = "NOT RUN", ""
        else:
            missing = [n for n in r["numbers"] if not found(n, out)]
            st, miss = ("DRIFT" if missing else "SAME"), ", ".join(missing)
        counts[st] += 1
        lines.append("| %s | %s | %s | %s | %s | %s |" % (r["example"], tm.NAMES[r["tool"]],
                                                       vers.get(r["tool"], ""), st, miss, r["route"]))
    lines += ["", "SAME %(SAME)d, DRIFT %(DRIFT)d, NOT RUN %(NOT RUN)d." % counts, "",
              "DRIFT: re-capture the panel, then git-grep the old value/claim in beg-evaluation, QB-source "
              "and hawkes-skills and fix every copy the same day. Log the cause with "
              "`tool_manifest.py release TOOL VERSION DATE \"what changed\" --affects REGEX`."]
    open(os.path.join(run, "CANARY_REPORT.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    if vers:
        m = tm.load()
        m["current"].update(vers)
        m["current_checked"] = datetime.date.today().isoformat()
        tm.save(m)
    print("SAME %(SAME)d, DRIFT %(DRIFT)d, NOT RUN %(NOT RUN)d" % counts, "->", os.path.join(run, "CANARY_REPORT.md"))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    c = sys.argv[1]
    if c == "freeze":
        cmd_freeze()
    elif c == "routes":
        cmd_routes(sys.argv[2] if len(sys.argv) > 2 else None)
    elif c == "compare":
        cmd_compare(os.path.abspath(sys.argv[2]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
