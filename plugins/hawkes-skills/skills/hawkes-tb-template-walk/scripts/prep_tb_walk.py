"""Prepare a tech block template walk (hawkes-tb-template-walk, step 1).

python prep_tb_walk.py <template> [--root C:/Users/hassaf/GitHub/QB-source] [--lib http://127.0.0.1:8807]

Makes QB-source/Claude outputs/TB_walk_<template>_<YYYY-MM-DD>/ and writes:
  questions.md     every question on the template (from tools/tech_block_map.json): file, field, slots
                   (column or SLOT_HAND), the rounding its part asks for, its Copy Data table shape
  clip_<q>.txt     version 1's Copy Data clipboard text, exactly as Learn copies it (TAB between cells,
                   CRLF between rows, header row included); clip_<q>__<column>.txt = that column's numbers only
  panels_full.txt  every tool panel's text per question, as the library page shows version 1
                   (needs the library served: python -m http.server 8807 from QB-source/tech_block_library)
  walk.md          the four-check sheet to fill in, one row per tool and question, with the panel's Result line
"""
import sys, json, re, html, string, pathlib, datetime, argparse, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("template")
ap.add_argument("--root", default="C:/Users/hassaf/GitHub/QB-source")
ap.add_argument("--lib", default="http://127.0.0.1:8807")
a = ap.parse_args()
ROOT = pathlib.Path(a.root)
RUN = ROOT / "Claude outputs" / f"TB_walk_{a.template}_{datetime.date.today():%Y-%m-%d}"
RUN.mkdir(parents=True, exist_ok=True)
TOOLS = ["ti", "xl", "ds", "r", "mt", "rg", "sp", "jmp", "hk"]
NAMES = dict(zip(TOOLS, ["TI-84", "Excel", "Desmos", "R", "Minitab", "Rguroo", "SPSS", "JMP", "Hawkes"]))

m = json.loads((ROOT / "tools/tech_block_map.json").read_text(encoding="utf-8"))
ents = [e for e in m["entries"] if e["template"] == a.template]
if not ents:
    sys.exit(f"no question uses template {a.template}: nothing to walk (pick another template)")

W = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
def rounding(text):
    t = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    out = []
    for mm in re.finditer(r"[Rr]ound[^.]*?(?:to (?:the )?(one|two|three|four|five|six) decimal places?|to the nearest (whole number|tenth|hundredth|thousandth))", t):
        if mm.group(1): out.append(f"{W[mm.group(1)]} dp")
        else: out.append({"whole number": "0 dp", "tenth": "1 dp", "hundredth": "2 dp", "thousandth": "3 dp"}[mm.group(2)])
    return out or ["no rounding phrase found: read the stem"]

def col(c):
    n = 0
    for ch in c: n = n * 26 + string.ascii_uppercase.index(ch) + 1
    return n - 1

def walk(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)

def clip_tables(d):
    """Version 1 of every Copy Data table in the question: list of (source id, rows)."""
    sets = [v for v in d.get("variables", []) if v.get("type") == "Set"]
    ex = {e["index"]: e for e in d.get("expressions", [])}
    def fill(s):
        for _ in range(3):
            s = re.sub(r"@Expression\[(\d+)\]", lambda mm: str(ex[int(mm.group(1))].get("value", "")), s)
        if sets:
            row = sets[0]["set"][0]
            s = re.sub(r"\\variable\[(\w+)\]\[(\w+)\]", lambda mm: str(row[col(mm.group(2))]), s)
            s = re.sub(r"@Variable\.(\w+)\[(\w+)\]", lambda mm: str(row[col(mm.group(2))]), s)
        return s
    out, seen = [], set()
    for s in walk(d):
        for tid in re.findall(r'data-clipboard-target="([^"]+)"', s):
            if tid in seen: continue
            mt = re.search(r'<table[^>]*data-clipboard-source="' + re.escape(tid) + r'"[^>]*>.*?</table>', s, re.S)
            if not mt: continue
            seen.add(tid)
            rows = []
            for tr in re.findall(r"<tr.*?</tr>", fill(mt.group(0)), re.S):
                cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S)
                rows.append([html.unescape(re.sub(r"<[^>]+>", "", c)).replace("\u2212", "-").strip() for c in cells])
            out.append((tid, rows))
    return out

def safe(q): return re.sub(r"[^A-Za-z0-9.]+", "_", q).strip("_")

qmd = [f"# Questions on {a.template}\n"]
for e in ents:
    d = json.loads((ROOT / e["file"]).read_text(encoding="utf-8"))
    si = int(re.search(r"steps\[(\d+)\]", e["field"]).group(1)) if "steps[" in e["field"] else 0
    st = d["steps"][si] if d.get("steps") else {}
    rnd = rounding(st.get("questionStatement", "")) if st else rounding(d.get("questionStatement", ""))
    if rnd[0].startswith("no") : rnd = rounding(d.get("questionStatement", ""))
    n_it = max((len(v.get("set", [])) for v in d.get("variables", []) if v.get("type") == "Set"), default=1)
    qmd.append(f"## {e['question']}  ({e['field']}, {n_it} version(s))\n- file: `{e['file']}`\n- rounding asked: {', '.join(rnd)}")
    for name, sl in e.get("slots", {}).items():
        where = f"column {sl['column']}" if sl.get("column") else f"value {str(sl.get('value', ''))[:60]!r}"
        qmd.append(f"- slot `{name}` ({sl.get('label', '')}): {where}; {sl.get('agree', '')}")
    tabs = clip_tables(d)
    if not tabs:
        qmd.append("- Copy Data: none in this question")
    for tid, rows in tabs:
        tag = safe(e["question"]) + ("" if len(tabs) == 1 else "_" + tid)
        (RUN / f"clip_{tag}.txt").write_text("\r\n".join("\t".join(r) for r in rows), encoding="utf-8")
        ncol = max(len(r) for r in rows)
        shape = ("one column + header row" if ncol == 1 else "label column + values" if ncol == 2
                 else "horizontal, values in rows (breaks the one-column-per-variable rule)" if ncol >= 7 else f"{ncol} columns")
        qmd.append(f"- Copy Data `{tid}`: {len(rows)} rows incl. header, {ncol} column(s): {shape}; header {rows[0]}")
        if ncol > 1 and len(rows) > 1:
            for j, h in enumerate(rows[0]):
                vals = [r[j] for r in rows[1:] if j < len(r)]
                (RUN / f"clip_{tag}__{safe(h)[:30]}.txt").write_text("\r\n".join(vals), encoding="utf-8")
    qmd.append("")
(RUN / "questions.md").write_text("\n".join(qmd), encoding="utf-8")

# panels from the library page
url = f"{a.lib}/q/{a.template}.html"
try:
    urllib.request.urlopen(url, timeout=5)
    ok = True
except Exception:
    ok = False
panels = {}
if ok:
    from playwright.sync_api import sync_playwright
    JS = r"""() => { const out = [];
      document.querySelectorAll('#ex [class*="qbx-p-"]').forEach(e => { if (e.offsetParent) out.push(e.innerText); });
      return out.join('\n'); }"""
    lines = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1000, "height": 900})
        pg.goto(url); pg.wait_for_timeout(3000)
        opts = pg.eval_on_selector_all(".ex-top select option", "os => os.map(o => [o.value, o.textContent])")
        for v, name in opts:
            pg.select_option(".ex-top select", v); pg.wait_for_timeout(2500)
            lines.append(f"===== {name}")
            for fid in pg.eval_on_selector_all("#ex label[class*='-l-']", "ls => ls.map(l => l.getAttribute('for'))"):
                pg.evaluate("f => document.querySelector('#ex label[for=\"' + f + '\"]').click()", fid)
                pg.wait_for_timeout(300)
                txt = [l for l in pg.evaluate(JS).split("\n") if l.strip()]
                lines.append(f"--- {fid}"); lines += txt
                i = next((k for k, l in enumerate(txt) if l.strip().startswith("Result")), None)
                res = ""
                if i is not None:
                    res = " ".join(l.strip() for l in txt[i:i + 14])
                    res = res.split(" approximately")[0]
                    for _ in range(3):
                        res = re.sub(r"(\S+) \1(?=\s|$)", r"\1", res)
                    res = re.sub(r"(\d+(?:\.\d+)?)%  %", r"%", res)
                    if "≈" in res and ")" in res.split("≈", 1)[1]:
                        res = res.split("≈", 1)[0] + "≈" + res.split("≈", 1)[1].split(")")[0] + ")"
                    res = res[:160]
                panels[(name, fid.split("-")[-1])] = res
        b.close()
    (RUN / "panels_full.txt").write_text("\n".join(lines), encoding="utf-8")

# walk sheet
w = [f"# Walk sheet: {a.template} ({datetime.date.today()})\n",
     "Checks (Hala 2026-12-10): 1 steps as written give exactly what the panel says; 2 NVDA; 3 keyboard + axe;",
     "4 the answer and the digits shown are what the panel says (judged for THIS problem's rounding).\n"]
for e in ents:
    w.append(f"## {e['question']}\n\n| Tool | Panel Result line | 1. Steps | 4. Shown vs panel | Copy Data paste | Notes |\n|---|---|---|---|---|---|")
    for t in TOOLS:
        res = next((v for (q, tool), v in panels.items() if e["question"] in q and tool == t), "")
        w.append(f"| {NAMES[t]} | {res} |  |  |  |  |")
    w.append("")
w.append("## 2. NVDA\n\n## 3. Keyboard + axe\n\n## Findings (rule quoted, reach over all templates, recommended fix)\n")
if not (RUN / "walk.md").exists():
    (RUN / "walk.md").write_text("\n".join(w), encoding="utf-8")

print(f"run folder: {RUN}")
print(f"{len(ents)} question block(s) on {a.template}: " + ", ".join(e["question"] for e in ents))
print("panels_full.txt written" if ok else f"library not served at {a.lib}: start it (python -m http.server 8807 in QB-source/tech_block_library) and rerun")
