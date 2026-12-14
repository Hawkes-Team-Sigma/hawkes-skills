#!/usr/bin/env python3
"""Check 5: look at every panel at Learn's width (Hala 2026-12-14: "the walk need to open all panels and check").

Why: the Ch7 walk read the panels' text by script and never looked at them. After fix X1 the 7.3.TB12 Excel formula
was 755 px in Learn's 604 px panel; the panel body is overflow:hidden, so the end was cut off with no scrollbar, and
Hala found it in Learn.

For every question block on the page and every tool (each radio clicked in turn), at Learn's block width (640 px):
  - a picture of the shown panel:  <out>/shots/<page>__<code>.png   (look at them: this is the check)
  - FAIL  cut off: a box in the panel with overflow hidden is wider inside than its width (scrollWidth > clientWidth),
          or a math line (not a screen-reader copy) ends past the box that clips it
  - WARN  a single math line wider than 90% of the panel: it cannot wrap, so another version's longer numbers may
          push it over; check those versions
  - INFO  a table in a box that scrolls sideways (overflow auto/scroll): it scrolls, it is not cut off
Math inside .sr-only (hidden spoken copies) and inside a table caption is not looked at: it is never on screen.

Run:  python panel_look.py <QB-source>/tech_block_library/q/<template>.html <out folder>
      python panel_look.py <QB-source>/tech_block_library/q --all <out folder>     (every template page)
Exit 1 if any FAIL. Writes <out>/panel_look.json and prints one line per FAIL/WARN.
"""
import sys, json, pathlib, http.server, threading, functools
from playwright.sync_api import sync_playwright

WIDTH = 640           # Learn's tech block width (measured in Learn 2026-12-14: block 640, panel body 604)
WARN_AT = 0.90

JS = r"""async ([code, width]) => {
  if (!document.getElementById('pl640')) { const st = document.createElement('style'); st.id = 'pl640';
    st.textContent = '[class^="qbx-w-"],[class*=" qbx-w-"]{width:' + width + 'px!important;max-width:' + width + 'px!important}';
    document.head.appendChild(st); }
  const r = document.getElementById('qbx-' + code); r.click(); await new Promise(z => setTimeout(z, 80));
  const p = [...document.querySelectorAll('[class*="qbx-p-' + code + '"]')].find(x => x.offsetParent);
  if (!p) return null;
  p.scrollIntoView({block: 'start'});
  const out = {fail: [], warn: [], info: []};
  const hidden = el => el.closest('.sr-only,caption');
  p.querySelectorAll('div').forEach(d => {
    const ox = getComputedStyle(d).overflowX;
    if (d.scrollWidth <= d.clientWidth + 2) return;
    if (ox === 'hidden') {
      // a box wider inside than its width: cut off, unless all that sticks out is hidden screen-reader text
      const sticks = [...d.querySelectorAll('*')].some(e => !hidden(e) && e.getClientRects().length &&
        e.getBoundingClientRect().right > d.getBoundingClientRect().right + 1 && !e.closest('.sr-only'));
      if (sticks) out.fail.push('box ' + d.clientWidth + ' px wide holds ' + d.scrollWidth + ' px (overflow hidden, no scrollbar)');
    } else if (ox === 'auto' || ox === 'scroll') {
      out.info.push('box scrolls sideways: ' + d.clientWidth + ' px shows ' + d.scrollWidth + ' px');
    }
  });
  let cw = 0;
  p.querySelectorAll('mjx-container').forEach(m => {
    if (hidden(m) || m.closest('table')) return;
    let a = m.parentElement, clip = null;
    while (a && a !== p.parentElement) { if (getComputedStyle(a).overflowX !== 'visible') { clip = a; break; } a = a.parentElement; }
    if (!clip) return;
    const mr = m.getBoundingClientRect(), cr = clip.getBoundingClientRect(); cw = clip.clientWidth;
    const txt = (m.getAttribute('aria-label') || m.textContent || '').slice(0, 70);
    if (mr.right > cr.right + 1) out.fail.push('math ends ' + Math.round(mr.right - cr.right) + ' px past the panel: ' + txt);
    else if (mr.width > 0.90 * clip.clientWidth) out.warn.push('math ' + Math.round(mr.width) + ' px of ' + clip.clientWidth + ' px (cannot wrap; check other versions): ' + txt);
  });
  out.fail = [...new Set(out.fail)]; out.warn = [...new Set(out.warn)]; out.info = [...new Set(out.info)];
  return out;
}"""
CODES = r"""() => [...document.querySelectorAll('input[type=radio][id^="qbx-"]')].map(r => r.id.slice(4))"""


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__); sys.exit(2)
    allp = "--all" in a; a = [x for x in a if x != "--all"]
    src, out = pathlib.Path(a[0]), pathlib.Path(a[1])
    pages = sorted(src.glob("*.html")) if allp else [src]
    root = pages[0].parent
    (out / "shots").mkdir(parents=True, exist_ok=True)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *x):
            pass
    H = functools.partial(Quiet, directory=str(root))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    res, nfail, nwarn, npan = {}, 0, 0, 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1100, "height": 1000})
        for f in pages:
            pg.goto(f"http://127.0.0.1:{port}/{f.name}"); pg.wait_for_timeout(1500)
            for code in pg.evaluate(CODES):
                r = pg.evaluate(JS, [code, WIDTH])
                if r is None:
                    continue
                npan += 1
                loc = pg.locator(f'[class*="qbx-p-{code}"]:visible').first
                loc.screenshot(path=str(out / "shots" / f"{f.stem}__{code}.png"))
                if r["fail"] or r["warn"] or r["info"]:
                    res[f"{f.stem} {code}"] = r
                for x in r["fail"]:
                    nfail += 1; print(f"FAIL {f.stem} {code}: {x}")
                for x in r["warn"]:
                    nwarn += 1; print(f"WARN {f.stem} {code}: {x}")
        b.close()
    srv.shutdown()
    (out / "panel_look.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(pages)} page(s), {npan} panels at {WIDTH} px: {nfail} FAIL, {nwarn} WARN; pictures in {out / 'shots'}")
    sys.exit(1 if nfail else 0)


if __name__ == "__main__":
    main()
