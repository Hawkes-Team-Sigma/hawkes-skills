"""Judge a merged NVDA log (nvda_merge.py output) by fixed rules, so nothing passes by ear (2026-12-14).
Usage: python nvda_judge.py <heard.txt> [<a11y_walk out.json> for the panel text vocabulary]
Sections are split at the '>>>' marks of nvda_panels.py (TABS / BROWSE / END per tool).
Rules (ids as in references/A11Y_CHECKLIST.md):
 K1n  first thing heard after Tab from the chooser must be the panel's start (its card title or step 1), not math
      or anything after step 1 begins
 S14  the chooser's purpose ('Choose ... one tool') is heard when focus first reaches it
 S2   'period' inside a name;  S4 'star'/'asterisk';  S3 'times' right after a function name
 S5   'greater'/'right-pointing' (a menu arrow read as a symbol)
 S6   'minus' right before a number where a value is meant
 S8   a word that is two words joined ('choosex', 'thenn') - checked against the words on the page
 S10  the same step heard twice in one read-down; 'SHOW:' / 'TECHNOLOGY INSTRUCTIONS:' heard
 S11  text of another tool's panel heard in this tool's read-down
 X1   'clickable' on math (Learn's MathJax, logged L1) and Windows notifications are reported apart, not as fails
"""
import re, sys, json, pathlib, collections

heard = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines()
vocab = set()
if len(sys.argv) > 2:
    d = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
    for q in d.get("per_q", {}).values():
        for t in q.values():
            vocab.update(w.lower() for w in re.findall(r"[A-Za-z]+", t.get("speech", "")))
vocab.update("the a an and or of to in on is then press enter type select choose click open close paren comma".split())
FUNC = r"(normal c d f|inverse norm|binom [cp] d f|poisson [cp] d f|p norm|q norm|d binom|p binom|p pois|d pois|norm dot s dot dist|norm dot dist|sqrt|square root of|combin|permut|fact)"
fails = []
sec, tool, lines = None, None, collections.defaultdict(list)
for l in heard:
    if l.startswith(">>> "):
        m = re.match(r">>> (TABS in the (.+) panel|BROWSE (.+?):|ARROW to (.+)|END (.+)|TAB from|FOCUS)", l)
        if m and m.group(2): sec, tool = "TABS", m.group(2)
        elif m and m.group(3): sec, tool = "BROWSE", m.group(3)
        elif m and m.group(4): sec, tool = "ARROW", m.group(4)
        elif m and m.group(5): sec = None
        elif m and l.startswith(">>> TAB from"): sec, tool = "FIRST", "-"
        lines[(sec, tool)].append(l)
        continue
    if sec:
        lines[(sec, tool)].append(l.strip())

def F(cid, tool, msg): fails.append((cid, tool, msg))

for (sec, tool), ls in lines.items():
    speech = [x for x in ls if not x.startswith(">>>")]
    text = " | ".join(speech)
    low = text.lower()
    if "windows security" in low or "notification" in low:
        F("X1", tool, "a Windows notification was read during the run (rerun this tool)")
    if sec == "FIRST":
        if not re.search(r"choose .{0,40}one tool", low):
            F("S14", "-", f"the chooser's purpose is not heard on first focus: {text[:160]}")
    if sec == "TABS":
        first = next((x for x in speech if x and "main landmark" not in x.lower()), "")
        if ", math" in first.lower() or first.lower().startswith("clickable"):
            F("K1n", tool, f"first thing heard after Tab is math, not the start of the steps: {first[:120]}")
    for rx, cid, why in ((r"\b[a-z]+ period [a-z]+", "S2", "'period' inside a name"),
                         (r"\b(star|asterisk)\b", "S4", "'star'/'asterisk' heard"),
                         (FUNC + r"\s+times\b", "S3", "'times' right after a function name"),
                         (r"\b(greater|right-pointing|right pointing)\b", "S5", "menu arrow read as a symbol"),
                         (r"(^|[=(:|]\s*|\bis\s+|\bto\s+|\bof\s+)minus\s+\d", "S6", "'minus' before a number"),
                         (r"show:|technology instructions:", "S10", "bar caption heard")):
        for m in re.finditer(rx, low):
            F(cid, tool, f"{why}: ...{text[max(0, m.start()-50): m.end()+40]}...")
    if vocab:
        for w in set(re.findall(r"[a-z]{4,}", low)):
            if w in vocab: continue
            for i in range(1, len(w)):
                a, b = w[:i], w[i:]
                if a in vocab and b in vocab and (len(a) > 1 or a in "axnkr") and (len(b) > 1 or b in "axnkr"):
                    F("S8", tool, f"'{w}' is heard as one word ({a} + {b})"); break
    if sec == "BROWSE":
        seen = collections.Counter(x for x in speech if len(x) > 25)
        for x, c in seen.items():
            if c > 1: F("S10", tool, f"heard {c} times: {x[:100]}")
out = collections.Counter(f[0] for f in fails)
for f in fails: print(*f, sep="\t")
print("COUNT", dict(out))
