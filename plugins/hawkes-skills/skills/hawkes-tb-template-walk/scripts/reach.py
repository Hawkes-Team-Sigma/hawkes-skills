"""Reach of a walk finding: which templates carry the same text, and which questions use them.
One fix, one page, one yes (CLAUDE.md): run this for every finding before its page.

python reach.py "<regex>" [--tool ti|xl|ds|r|mt|rg|sp|jmp|hk] [--not "<regex>"] [--root QB-source]

  regex   searched in the spoken-free panel text (tags stripped, entities decoded) of every template
          in tools/tech_block_templates/*.html; case-insensitive
  --tool  only that tool's panel
  --not   leave out templates whose panel ALSO matches this (e.g. the fix is already there)
Examples:
  python reach.py "Edit" --tool ti --not "CLEAR|ClrList"     (TI data entry with no clear step)
  python reach.py "widen Decimals" --tool sp
  python reach.py "Copy the|paste"                            (blocks that paste copied data)
"""
import re, json, html, argparse, pathlib, collections

ap = argparse.ArgumentParser()
ap.add_argument("regex"); ap.add_argument("--tool"); ap.add_argument("--not", dest="neg")
ap.add_argument("--root", default="C:/Users/hassaf/GitHub/QB-source")
a = ap.parse_args()
ROOT = pathlib.Path(a.root)
TOOLS = ["ti", "xl", "ds", "r", "mt", "rg", "sp", "jmp", "hk"]
pat = re.compile(a.regex, re.I); neg = re.compile(a.neg, re.I) if a.neg else None

def panels(s):
    """{tool: text} from a template's HTML (panel classes qbx-p-<code>-<tool>)."""
    out = {}
    marks = [(m.start(), m.group(1)) for m in re.finditer(r'class="[^"]*qbx-p-\w+-(ti|xl|ds|r|mt|rg|sp|jmp|hk)\b', s)]
    for i, (st, t) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(s)
        txt = html.unescape(re.sub(r"<[^>]+>", " ", s[st:end]))
        out[t] = re.sub(r"\s+", " ", txt)
    return out

m = json.loads((ROOT / "tools/tech_block_map.json").read_text(encoding="utf-8"))
uses = collections.defaultdict(list)
for e in m["entries"]:
    uses[e["template"]].append(e["question"])

hits = []
for f in sorted((ROOT / "tools/tech_block_templates").glob("*.html")):
    ps = panels(f.read_text(encoding="utf-8"))
    for t in ([a.tool] if a.tool else TOOLS):
        txt = ps.get(t, "")
        mm = pat.search(txt)
        if not mm or (neg and neg.search(txt)):
            continue
        ctx = txt[max(0, mm.start() - 60): mm.end() + 60].strip()
        hits.append((f.stem, t, ctx))

by = collections.defaultdict(list)
for name, t, ctx in hits:
    by[name].append((t, ctx))
nq = 0
for name in sorted(by):
    qs = uses.get(name, [])
    nq += len(qs)
    print(f"{name}  [{', '.join(t for t, _ in by[name])}]  questions: {len(qs)} {('(' + ', '.join(qs) + ')') if qs else '(none yet)'}")
    print(f"    …{by[name][0][1]}…")
print(f"\n{len(by)} template(s), {nq} question block(s) on them")
