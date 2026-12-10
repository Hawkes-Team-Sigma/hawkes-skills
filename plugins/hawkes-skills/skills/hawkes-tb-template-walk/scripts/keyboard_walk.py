"""Keyboard + axe check of a tech block as students see it (library q page), with real key
presses in Chromium. For each question on the page: Tab into the block, arrow through every
tool, record focus target, whether the focus ring is visible, and whether the panel follows;
then Tab on into the panel and out. Runs axe-core on each panel.
Usage: python keyboard_walk.py <q page path> <outfile>"""
import sys, json, pathlib
from playwright.sync_api import sync_playwright

page_path, outfile = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
AXE = "https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js"
FOCUS_JS = """() => { const a = document.activeElement; if (!a) return null;
 const l = a.id ? document.querySelector(`label[for="${a.id}"]`) : null;
 const ring = el => { if (!el) return false; const s = getComputedStyle(el);
   return (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || s.boxShadow !== 'none'; };
 const vis = [...document.querySelectorAll('#ex ol, #ex table')].filter(e => e.offsetParent !== null);
 return {tag: a.tagName, id: a.id, type: a.type || '', checked: a.checked ?? null,
   label: l ? l.textContent.trim() : (a.textContent || '').trim().slice(0, 40),
   ring_on_control: ring(a), ring_on_label: ring(l), control_visible: a.getBoundingClientRect().width > 1,
   visible_panel_start: vis.length ? vis[0].innerText.trim().slice(0, 60) : ''}; }"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1000, "height": 900})
    pg.goto(page_path.as_uri())
    pg.wait_for_timeout(2500)
    opts = pg.eval_on_selector_all(".ex-top select option", "os => os.map(o => o.value)")
    for qi, ov in enumerate(opts):
        pg.select_option(".ex-top select", ov)
        pg.wait_for_timeout(1500)
        q = res.setdefault(ov, {"steps": []})
        pg.focus(".ex-top select")
        pg.keyboard.press("Tab")
        q["steps"].append(("Tab", pg.evaluate(FOCUS_JS)))
        n = pg.eval_on_selector_all("#ex input[type=radio]", "r => r.length")
        for _ in range(n):
            pg.keyboard.press("ArrowRight")
            q["steps"].append(("ArrowRight", pg.evaluate(FOCUS_JS)))
        for _ in range(4):
            pg.keyboard.press("Tab")
            q["steps"].append(("Tab", pg.evaluate(FOCUS_JS)))
        # axe on every tool's panel
        pg.add_script_tag(url=AXE)
        q["axe"] = {}
        for rid in pg.eval_on_selector_all("#ex input[type=radio]", "r => r.map(x => x.id)"):
            pg.click(f"label[for='{rid}']")
            v = pg.evaluate("async () => (await axe.run('#ex', {resultTypes:['violations']})).violations"
                            ".map(v => ({id: v.id, impact: v.impact, n: v.nodes.length, help: v.help,"
                            " where: v.nodes.slice(0,3).map(n => n.target.join(' '))}))")
            q["axe"][rid] = v
    b.close()
pathlib.Path(outfile).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
for ov, q in res.items():
    print("==", ov)
    for k, f in q["steps"]:
        print(f"  {k:10} -> {f['tag']} {f['id']} [{f['label']}] checked={f['checked']} ring(ctrl/label)={f['ring_on_control']}/{f['ring_on_label']} panel='{f['visible_panel_start'][:40]}'")
    allv = {}
    for rid, vs in q["axe"].items():
        for v in vs:
            allv.setdefault((v["id"], v["impact"], v["help"]), []).append(rid.split("-")[-1])
    for k, rids in allv.items():
        print("  axe:", k, "in", rids)
