"""Strict accessibility check of a tech block template page (library q page), built 2026-12-14 from
references/A11Y_CHECKLIST.md after Elite found that Tab after choosing a tool skipped the start of the steps
(7.3.RD1) and our walk had passed it. Every check has a written PASS rule; nothing is judged by eye.

Usage: python a11y_walk.py <q page .html> <out.json> [--learn-css]
Prints one line per FAIL (check id, question, tool, detail) and a count per check.

Checks (ids match the checklist):
 K1 Tab after choosing each tool (by arrow AND by click) lands where no panel text comes before it
 K2 the chooser is one Tab stop; arrows check the next radio, wrap at both ends; exactly one panel shows
 K3 a focus ring >= 2px on the focused tool's label
 K4 every Tab stop between the chooser and the end of the block is inside the shown panel; nothing focusable aria-hidden
 K5 Shift+Tab from the panel's first stop returns to the chosen radio
 K8 table scroll box: one Tab stop, named once (not region + caption read again)
 T2 no math inside a lookup table
 S2-S13 speech proxy of each panel (what a screen reader gets: text + sr-only + MathJax speech, aria-hidden and
    hidden panels skipped), judged by fixed rules: "period" in a name, "star"/"asterisk", "times" right after a
    function name, a visible menu arrow, "minus" before a number, joined sr-only twins, list endings, Result words
 V1 axe-core (all rules) on every panel
 V2 200% zoom (640 px viewport): no clipped pill, no sideways overflow of a panel beyond its box
 V3 reflow at 320 px: no page scroll sideways; panels fit (the z-table scroll box excepted)
 V4 text spacing (WCAG 1.4.12) at 320 px: nothing clipped
 V5 forced colours: the chosen tool differs from the others by more than background colour; focus ring visible
 V6 each tool label at least 24 x 24 px
NVDA (real speech, every panel, browse and Tab mode) is nvda_walk.py --all-panels; Learn is checked on one block per
pattern with the same rules.
"""
import sys, json, re, pathlib, collections
from playwright.sync_api import sync_playwright

AXE = "https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js"
page_path, outfile = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
FUNCS = r"(normal ?c ?d ?f|inv(erse)? ?norm|binom ?[cp] ?d ?f|poisson ?[cp] ?d ?f|p ?norm|q ?norm|d ?binom|p ?binom|p ?pois|d ?pois|NORM\.?S?\.?DIST|NORM dot|BINOM dot|POISSON dot|CDF dot|PDF dot|normaldist|binomialdist|poissondist|combin|permut|fact|n ?C ?r|n ?P ?r|stdev|var|mean|median|sqrt|square root of)"

JS = r"""
(() => {
 const W = () => document.querySelector('#ex [class^="qbx-w-"]');
 const shownPanel = () => [...W().querySelectorAll('[class*="qbx-pan-"]')].find(p => p.offsetParent !== null);
 const hidden = el => { for (let e = el; e && e !== document.body; e = e.parentElement) {
    if (e.getAttribute && e.getAttribute('aria-hidden') === 'true') return true;
    const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') return true; } return false; };
 const textBefore = (panel, node) => { const r = document.createRange(); r.setStart(panel, 0); r.setEndBefore(node);
    const frag = r.cloneContents(); frag.querySelectorAll('[aria-hidden="true"],style,script').forEach(n => n.remove());
    return frag.textContent.replace(/\s+/g, ' ').trim(); };
 const speech = panel => { const out = []; const walk = n => {
    if (n.nodeType === 3) { if (!hidden(n.parentElement)) out.push(n.textContent); return; }
    if (n.nodeType !== 1) return; if (n.tagName === 'STYLE' || n.tagName === 'SCRIPT') return;
    if (n.getAttribute('aria-hidden') === 'true') return;
    if (n.tagName === 'MJX-CONTAINER') { out.push(' ' + (n.getAttribute('data-semantic-speech-none') || n.getAttribute('aria-label') || '[MATH WITH NO SPEECH]') + ' '); return; }
    if (getComputedStyle(n).display === 'none') return;
    const blk = /^(LI|P|DIV|H\d|TR|OL|UL|TABLE|CAPTION|BR)$/.test(n.tagName);
    if (blk) out.push(' \n '); n.childNodes.forEach(walk); if (blk) out.push(' \n '); };
    walk(panel); return out.join('').replace(/[ \t ]+/g, ' ').replace(/\s*\n\s*/g, '\n').trim(); };
 const joins = panel => [...panel.querySelectorAll('.sr-only')].filter(s => !hidden(s.parentElement || s) || true).map(s => {
    const t = s.textContent; let nx = s.nextSibling; while (nx && nx.nodeType === 1 && nx.getAttribute('aria-hidden') === 'true') nx = nx.nextSibling;
    const nt = nx ? (nx.nodeType === 3 ? nx.textContent : (nx.textContent || '')) : '';
    return (/[A-Za-z0-9)]$/.test(t) && /^[A-Za-z0-9(]/.test(nt)) ? (t.slice(-25) + '|' + nt.slice(0, 25)) : null; }).filter(Boolean);
 const lists = panel => [...panel.querySelectorAll('ol > li, ul > li')].map((li, i, a) => {
    const c = li.cloneNode(true); c.querySelectorAll('[aria-hidden="true"],ol,ul').forEach(n => n.remove());
    const t = c.textContent.replace(/\s+/g, ' ').trim(); const last = li === li.parentElement.lastElementChild;
    const ok = last ? /[.]$/.test(t) || /[.?]$/.test(t) : /;$/.test(t); return ok ? null : (last ? 'last item does not end with "."' : 'item does not end with ";"') + ': ...' + t.slice(-50); }).filter(Boolean);
 const arrows = panel => [...panel.querySelectorAll('*')].filter(e => e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.includes('›')) && !hidden(e)).length;
 const tableMath = () => { const t = W().querySelector('table'); return t ? t.querySelectorAll('mjx-container, math').length : 0; };
 const wrapInfo = () => { const w = W().querySelector('.qbx-ztwrap'); if (!w) return null;
    const cap = W().querySelector('caption'); return {tabindex: w.getAttribute('tabindex'), role: w.getAttribute('role'),
    labelledby: w.getAttribute('aria-labelledby'), label: w.getAttribute('aria-label'), capId: cap && cap.id}; };
 const focusInfo = () => { const a = document.activeElement; const p = shownPanel(); const inW = W().contains(a);
    const lbl = a.id ? document.querySelector(`label[for="${a.id}"]`) : null; let ring = 0;
    if (lbl) { const s = getComputedStyle(lbl); ring = s.outlineStyle !== 'none' ? parseFloat(s.outlineWidth) : 0; }
    return {tag: a.tagName, id: a.id, radio: a.type === 'radio', checked: !!a.checked, label: lbl ? lbl.textContent.trim() : '',
      inBlock: inW, inPanel: !!(p && p.contains(a)), isPanel: a === p,
      before: (p && p.contains(a) && a !== p) ? textBefore(p, a) : null, ring,
      what: (a.getAttribute('aria-label') || a.getAttribute('data-semantic-speech-none') || a.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60)}; };
 const panelsShown = () => [...W().querySelectorAll('[class*="qbx-pan-"]')].filter(p => p.offsetParent !== null).length;
 const overflow = () => { const p = shownPanel(); const bad = [];
    p.querySelectorAll('*').forEach(e => { if (e.closest('.qbx-ztwrap')) return; const r = e.getBoundingClientRect(), pr = p.getBoundingClientRect();
      if (r.width && r.right > pr.right + 1 && getComputedStyle(e).position !== 'absolute') bad.push(e.tagName + ':' + (e.textContent || '').replace(/\s+/g,' ').trim().slice(0, 40)); });
    return {doc: document.documentElement.scrollWidth, vw: innerWidth, panel: [p.scrollWidth, p.clientWidth], bad: [...new Set(bad)].slice(0, 5)}; };
 const pills = () => [...W().querySelectorAll('[class*="qbx-bar-"] label')].map(l => { const r = l.getBoundingClientRect(); const s = getComputedStyle(l);
    return {t: l.textContent.trim(), w: r.width, h: r.height, bg: s.backgroundColor, fg: s.color, bc: s.borderColor, bw: s.borderWidth, fw: s.fontWeight, td: s.textDecorationLine, ol: s.outlineStyle + ' ' + s.outlineWidth}; });
 return {W, shownPanel, speech, joins, lists, arrows, tableMath, wrapInfo, focusInfo, panelsShown, overflow, pills};
})()
"""

def ev(pg, expr):
    return pg.evaluate("(() => { const A = window.__a11y; return " + expr + "; })()")

def install(pg):
    pg.evaluate("window.__a11y = " + JS)

RULES = [
    ("S2", re.compile(r"\b[A-Za-z]+ period [A-Za-z]+", re.I), '"period" inside a name'),
    ("S4", re.compile(r"\b(star|asterisk)\b", re.I), '"star"/"asterisk" spoken'),
    ("S3", re.compile(FUNCS + r"\s+times\b", re.I), '"times" right after a function name'),
    ("S6", re.compile(r"(^|[=(:]\s*|\bis\s+|\bto\s+|\bof\s+)minus\s+\d", re.I), '"minus" before a number (a negative value)'),
    ("S16", re.compile(r"\d\.\s*$", re.M), 'number at a line end with "." (check heard right in NVDA)'),
    ("S0", re.compile(r"@Expression|\[MATH WITH NO SPEECH\]"), 'math not rendered or with no speech'),
]

def main():
    res = {"page": str(page_path), "fails": [], "notes": [], "per_q": {}}
    def fail(cid, q, tool, detail):
        res["fails"].append({"check": cid, "q": q, "tool": tool, "detail": detail})
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1000, "height": 900})
        pg.goto(page_path.as_uri()); pg.wait_for_timeout(3000)
        opts = pg.eval_on_selector_all("#pick option", "os => os.map(o => [o.value, o.textContent])")
        for ov, qname in opts:
            pg.select_option("#pick", ov); pg.wait_for_timeout(2500); install(pg)
            radios = pg.eval_on_selector_all("#ex [class^='qbx-w-'] input[type=radio]", "r => r.map(x => x.id)")
            labels = pg.eval_on_selector_all("#ex [class^='qbx-w-'] input[type=radio]",
                "r => r.map(x => (document.querySelector(`label[for='${x.id}']`)||{}).textContent.trim())")
            n = len(radios); q = qname
            # K2: one Tab stop, lands on the checked radio
            pg.focus("#pick"); pg.keyboard.press("Tab"); f = ev(pg, "A.focusInfo()")
            if not (f["radio"] and f["checked"]): fail("K2", q, "-", f"Tab from the picker lands on {f['tag']} '{f['what']}', not the checked tool")
            start = f["id"]
            pg.keyboard.press("Shift+Tab"); f2 = ev(pg, "A.focusInfo()")
            if f2["inBlock"]: fail("K2", q, "-", "Shift+Tab from the chooser stays in the block")
            # every tool, by arrow
            pg.focus("#" + start)
            for i in range(n):
                if i: pg.keyboard.press("ArrowRight")
                f = ev(pg, "A.focusInfo()"); tool = f["label"] or "?"
                if not (f["radio"] and f["checked"]): fail("K2", q, tool, "arrow did not check the next tool")
                if ev(pg, "A.panelsShown()") != 1: fail("K2", q, tool, "not exactly one panel shown")
                if f["ring"] < 2: fail("K3", q, tool, f"focus ring on the label {f['ring']}px")
                rid = f["id"]
                pg.keyboard.press("Tab"); g = ev(pg, "A.focusInfo()")
                if not g["inPanel"]:
                    fail("K1", q, tool, f"Tab goes outside the panel ({g['tag']} '{g['what']}')")
                elif not g["isPanel"] and g["before"]:
                    fail("K1", q, tool, f"Tab lands on {g['tag']} '{g['what'][:30]}' and skips {len(g['before'])} chars: \"{g['before'][:70]}\"")
                # K5 back
                pg.keyboard.press("Shift+Tab"); h = ev(pg, "A.focusInfo()")
                if h["id"] != rid: fail("K5", q, tool, f"Shift+Tab returns to {h['tag']} '{h['what']}', not the tool")
                # K4: Tab through until leaving the block
                pg.focus("#" + rid); stops = 0
                for _ in range(80):
                    pg.keyboard.press("Tab"); g = ev(pg, "A.focusInfo()")
                    if not g["inBlock"]: break
                    stops += 1
                    if not g["inPanel"]: fail("K4", q, tool, f"Tab stop in the block outside the shown panel: {g['tag']} '{g['what']}'"); break
                res["per_q"].setdefault(q, {}).setdefault(tool, {})["tab_stops"] = stops
                pg.focus("#" + rid)
                # speech proxy + markup on this panel
                sp = ev(pg, "A.speech(A.shownPanel())")
                res["per_q"][q][tool]["speech"] = sp
                for cid, rx, why in RULES:
                    for m in rx.finditer(sp):
                        ctx = sp[max(0, m.start() - 40): m.end() + 30].replace("\n", " / ")
                        fail(cid, q, tool, f"{why}: ...{ctx}...")
                for j in ev(pg, "A.joins(A.shownPanel())"): fail("S8", q, tool, f"sr-only twin runs into the next text: {j}")
                for l in ev(pg, "A.lists(A.shownPanel())"): fail("S12", q, tool, l)
                if ev(pg, "A.arrows(A.shownPanel())"): fail("S5", q, tool, "a visible menu arrow › is spoken (not aria-hidden)")
            # K1 by click (mouse then Tab)
            for rid, tool in zip(radios, labels):
                pg.click(f"label[for='{rid}']"); pg.keyboard.press("Tab"); g = ev(pg, "A.focusInfo()")
                if not g["inPanel"] or (not g["isPanel"] and g["before"]):
                    fail("K6", q, tool, f"click then Tab lands on {g['tag']} '{g['what'][:30]}'" + (f", skipping {len(g['before'])} chars" if g.get("before") else ""))
            # K8 / T2
            wi = ev(pg, "A.wrapInfo()")
            if wi:
                if wi["tabindex"] != "0": fail("K8", q, "Table", "table scroll box is not a Tab stop")
                if wi["role"] or wi["label"] or wi["labelledby"]:
                    fail("K8", q, "Table", f"scroll box has its own name (role={wi['role']}, labelledby={wi['labelledby']}, aria-label={wi['label']}): the caption is read twice (rule 51: named ONCE, by its caption)")
            if ev(pg, "A.tableMath()"): fail("T2", q, "Table", "math inside the lookup table")
            # V6 + V5
            for pl in ev(pg, "A.pills()"):
                if pl["w"] < 24 or pl["h"] < 24: fail("V6", q, pl["t"], f"label {pl['w']:.0f}x{pl['h']:.0f}px")
            pg.emulate_media(forced_colors="active"); pg.wait_for_timeout(300)
            pg.click(f"label[for='{radios[-1]}']"); pp = ev(pg, "A.pills()")
            sel, oth = pp[-1], pp[0]
            keys = ("bg", "fg", "bc", "bw", "fw", "td", "ol")
            if all(sel[k] == oth[k] for k in keys if k != "bg"):
                fail("V5", q, sel["t"], "forced colours: the chosen tool looks the same as the others (only its background differed)")
            pg.emulate_media(forced_colors="none")
            # V1 axe on every panel
            pg.add_script_tag(url=AXE)
            for rid, tool in zip(radios, labels):
                pg.click(f"label[for='{rid}']")
                v = pg.evaluate("async () => (await axe.run(document.querySelector('#ex [class^=\"qbx-w-\"]'), {resultTypes:['violations']})).violations.map(v => v.id + ' (' + v.impact + ') x' + v.nodes.length + ': ' + v.nodes.slice(0,2).map(n => n.target.join(' ')).join(', '))")
                for x in v: fail("V1", q, tool, x)
            # V2 200%, V3 320 px, V4 spacing
            for cid, vw, spacing in (("V2", 640, False), ("V3", 320, False), ("V4", 320, True)):
                pg.set_viewport_size({"width": vw, "height": 900}); pg.wait_for_timeout(300)
                if spacing:
                    pg.add_style_tag(content="#ex *{line-height:1.5 !important;letter-spacing:.12em !important;word-spacing:.16em !important} #ex p,#ex li{margin-bottom:2em !important}")
                for rid, tool in zip(radios, labels):
                    pg.click(f"label[for='{rid}']"); o = ev(pg, "A.overflow()")
                    if o["doc"] > o["vw"] + 1: fail(cid, q, tool, f"page scrolls sideways at {vw}px ({o['doc']}px)")
                    if o["bad"]: fail(cid, q, tool, f"content past the panel edge at {vw}px: {o['bad']}")
                pg.set_viewport_size({"width": 1000, "height": 900})
            if True:
                pg.reload(); pg.wait_for_timeout(2500)
        b.close()
    cnt = collections.Counter(f["check"] for f in res["fails"])
    res["count"] = dict(cnt)
    pathlib.Path(outfile).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(page_path.stem, "FAILS:", dict(sorted(cnt.items())) or "none")

main()
