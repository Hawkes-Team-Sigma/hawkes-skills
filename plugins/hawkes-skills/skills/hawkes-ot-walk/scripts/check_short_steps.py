"""Check 3 (clear and brief) by script. python check_short_steps.py [chNN | 8.3.4 ...] [--root <Other_Technologies>]

Hala 2026-12-19: "why nitrate written twice?", "why the steps are tooo long?", "click ok does not need to be its own
step", "several steps can be in one line". Run before the walk and again after every fix batch. Flags per panel:
  BUTTON   a step that only clicks OK, Continue, Run, Calculate, Preview...
  HEADING  a heading over the panel's only data list
  TWICE    a heading that repeats the first line of its list
  LONG     a method with more than 10 steps (look at it: can actions on one screen share a line?)
Exit 1 on BUTTON, HEADING or TWICE. LONG is for the reviewer to read.
"""
import glob, html, os, re, sys

ROOT = r"C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies"
a = sys.argv[1:]
if "--root" in a:
    i = a.index("--root"); ROOT = a[i + 1]; del a[i:i + 2]
SR = re.compile(r'<span class="sr-only">.*?</span>', re.S)
TOK = re.compile(r'<ol\b[^>]*>|</ol>|<li\b[^>]*>|</li>')
BTN = re.compile(r'(Click|Press) (OK|Continue|Run|Calculate|Preview|Create Test|Create Dataset|Apply)( \(.{0,20}\))?\.')


def see(s):
    s = re.sub(r'<details.*?</details>', '', SR.sub('', s), flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def lists(p):
    """each <ol> as the visible text of its own steps"""
    st, out = [], []
    for m in TOK.finditer(p):
        g = m.group(0)
        if g.startswith('<ol'): st.append([]); out.append(st[-1])
        elif g == '</ol>' and st: st.pop()
        elif g.startswith('<li') and st:
            st[-1].append(see(re.split(r'<ol\b|</li>', p[m.end():], maxsplit=1)[0]))
    return out


n, hard, soft = 0, [], []
for f in sorted(glob.glob(os.path.join(ROOT, "ch*", "Example_*_other_technologies_inline.html"))):
    ex, ch = os.path.basename(f).split("_")[1], os.path.basename(os.path.dirname(f))
    if a and ex not in a and ch not in a: continue
    t = re.sub(r'data:[a-z]+/[^"]{200,}', '', open(f, encoding="utf8").read())
    for p in re.split(r'(?=<div[^>]*id="otpan-)', t)[1:]:
        k = re.search(r'otpan-(\w+)', p).group(1); p = p.split('<details class="qsrc"')[0]; n += 1
        for L in lists(p):
            hard += [(ex, k, "BUTTON", x) for x in L if BTN.fullmatch(x)]
            if len(L) > 10: soft.append((ex, k, "LONG", "%d steps" % len(L)))
        heads = [see(x) for x in re.findall(r'<p class="otdata-h">(.*?)</p>', p, re.S)]
        firsts = [see(x.strip().split("\n")[0]) for x in re.findall(r'<pre class="rawvals">(.*?)</pre>', p, re.S)]
        if heads and p.count('<details class="rawdata') == 1: hard.append((ex, k, "HEADING", heads[0]))
        hard += [(ex, k, "TWICE", h) for h in heads if h in firsts]
for r in hard + soft: print(*r, sep=" | ")
print("panels %d: %d to fix, %d long to look at" % (n, len(hard), len(soft)))
sys.exit(1 if hard else 0)
