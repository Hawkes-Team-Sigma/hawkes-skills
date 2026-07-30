#!/usr/bin/env python3
r"""
probe_desmos_layout.py -- WHY does the graph sit behind the expression panel?

    python probe_desmos_layout.py --headed          all candidate widths
    python probe_desmos_layout.py --headed --api v1.12

The harness forces the panel wider with CSS !important. Desmos's panel/graph split
is INTERNAL state, so the graph pane may keep its old left edge and end up partly
covered. Calc.resize() does not fix it -- resize() re-reads the container, not the
panel width.

This measures, for each candidate panel width, the real client rects of
  * .dcg-exppanel-outer / .dcg-exppanel   (the panel)
  * the grapher / graphpaper container    (the graph)
and reports the OVERLAP between them, plus how wide the expression card actually
needs to be (its ink) so we know the narrowest width that does not wrap the
Summary table.

"native" = inject NO width CSS at all: whatever Desmos chooses for itself. If the
overlap is 0 only there, the answer is to stop forcing the width.

Writes docs/desmos_layout_probe.json + docs/probe_shots/layout_<w>.png
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "docs")
SHOTS = os.path.join(DOCS, "probe_shots")
HEADED = "--headed" in sys.argv
API = None
for i, a in enumerate(sys.argv):
    if a == "--api" and i + 1 < len(sys.argv):
        API = sys.argv[i + 1]

sys.path.insert(0, HERE)
import desmos_live_shots as D

CANDIDATES = ["native", 512, 560, 620, 720]
VIEW = (1180, 560)

MEASURE_JS = r"""() => {
  const r = (sel) => { const el = document.querySelector(sel);
    if (!el) return null; const b = el.getBoundingClientRect();
    return {sel: sel, left: Math.round(b.left), right: Math.round(b.right),
            width: Math.round(b.width), height: Math.round(b.height)}; };
  const first = (...sels) => { for (const s of sels) { const x = r(s); if (x) return x; }
    return null; };
  const panel = first('.dcg-exppanel-outer', '.dcg-exppanel-container', '.dcg-exppanel');
  const graph = first('.dcg-grapher', '.dcg-graphpaper', '.dcg-graph-outer',
                      '[class*=grapher]', '.dcg-graph-container');
  // how wide is the CARD's content really? Range over the row's children gives the
  // painted extent, which is what decides whether the Summary table wraps.
  let card = 0;
  for (const row of document.querySelectorAll('.dcg-expressionitem')) {
    for (const el of row.querySelectorAll('*')) {
      if (!el.childNodes.length) continue;
      const rg = document.createRange(); rg.selectNodeContents(el);
      for (const b of rg.getClientRects())
        if (b.width > 0 && b.height > 0) card = Math.max(card, Math.ceil(b.right));
    }
  }
  return {panel: panel, graph: graph, card_right: card,
          overlap: (panel && graph) ? Math.max(0, Math.round(panel.right - graph.left)) : null};
}"""


def main():
    try:
        from playwright.sync_api import sync_playwright
        from PIL import Image                                    # noqa: F401
    except ImportError:
        sys.exit("Run: pip install playwright pillow ; python -m playwright install chromium")
    if API:
        D.set_api_version(API)
    os.makedirs(SHOTS, exist_ok=True)
    out = {"api": D.API_VER, "viewport": VIEW, "configs": {}}
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=not HEADED)
        for cand in CANDIDATES:
            html = D.HARNESS_HTML
            if cand == "native":
                # strip the forced-width rule entirely
                html = html.replace(
                    ".dcg-exppanel-outer,.dcg-exppanel,.dcg-exppanel-container"
                    "{{width:{pw}px !important}}", "")
                pw_val = 620                      # unused, but format() needs it
            else:
                pw_val = cand
            path = os.path.join(HERE, "_probe_layout.html")
            open(path, "w", encoding="utf-8").write(
                html.format(key=D.API_KEY, pw=pw_val, graph="true"))
            page = b.new_page(viewport={"width": VIEW[0], "height": VIEW[1]},
                              device_scale_factor=2)
            page.goto("file:///" + path.replace("\\", "/"),
                      wait_until="domcontentloaded")
            page.wait_for_function(
                "() => !!(window.Calc && typeof Calc.setState==='function')",
                timeout=30000)
            # the real row: a distribution with its sections open
            page.evaluate("""()=>{Calc.setExpression(
                {id:'d1', latex:'\\\\operatorname{binomialdist}\\\\left(15,0.1\\\\right)'});}""")
            page.wait_for_timeout(1200)
            m = page.evaluate(MEASURE_JS)
            out["configs"][str(cand)] = m
            print("pw=%-7s panel %s" % (cand, m["panel"]))
            print("          graph %s" % (m["graph"],))
            print("          OVERLAP %s px   card ink ends at %s px"
                  % (m["overlap"], m["card_right"]))
            page.screenshot(path=os.path.join(SHOTS, "layout_%s.png" % cand))
            page.close()
            os.remove(path)
        b.close()
    os.makedirs(DOCS, exist_ok=True)
    json.dump(out, open(os.path.join(DOCS, "desmos_layout_probe.json"), "w",
                        encoding="utf-8"), indent=1)
    print("\nwrote docs/desmos_layout_probe.json and docs/probe_shots/layout_*.png")
    best = [k for k, v in out["configs"].items() if v.get("overlap") == 0]
    print("zero-overlap config(s): %s" % (best or "NONE -- read the screenshots"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
