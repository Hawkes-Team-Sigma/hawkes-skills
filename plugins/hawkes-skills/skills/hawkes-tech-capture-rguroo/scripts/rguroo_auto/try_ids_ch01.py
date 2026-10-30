#!/usr/bin/env python3
"""try_ids_ch01.py -- Example 1.3.3 trial (2026-10-29): can a student make the store IDs
1 to 325 in Rguroo with Create New Dataset + Transform (R code 1:325)? Runs one STEP per
call so each can be looked at before the next:

    python -u try_ids_ch01.py open_create     # Data Import > Create New Dataset, dump + shot
    python -u try_ids_ch01.py <step> ...

Writes try_<step>.png and try_<step>.json. Uses the signed-in rguroo_profile.
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PROFILE = HERE / "rguroo_profile"
DRIVER = (HERE / "rguroo_driver.js").read_text(encoding="utf-8")
APP = "https://app.rguroo.com"
sys.path.insert(0, str(HERE))
from probe_random_ch01 import FIELDS_JS  # noqa: E402

BUTTONS_JS = r"""() => Array.from(document.querySelectorAll('[eventproxy]')).map(el => {
  const w = window[el.getAttribute('eventproxy')]; if (!w) return null;
  try { if (!w.isDrawn() || !w.isVisible()) return null; } catch (e) { return null; }
  const t = ((w.title || w.prompt || '') + '').replace(/<[^>]+>/g, '').trim();
  return t && /Button|Img/.test(w.Class) ? w.Class + ' : ' + t + ' : ' + w.ID : null;
}).filter(Boolean).filter((v, i, a) => a.indexOf(v) === i)"""


def session(p, headed):
    # Attach to the window rguroo_keepalive.py holds open (one sign-in for every step).
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    ctx = browser.contexts[0]
    page = ctx.pages[0]
    for _ in range(300):
        page.wait_for_timeout(1000)
        try:
            page.evaluate(DRIVER)
            if page.evaluate("RG.ready()"):
                break
        except Exception:
            pass
    else:
        raise SystemExit("not signed in after 5 minutes")
    page.wait_for_timeout(1500)
    page.evaluate(DRIVER)
    return ctx, page


def dump(page, step, extra=None):
    page.evaluate(DRIVER)
    data = {"fields": page.evaluate(FIELDS_JS), "buttons": page.evaluate(BUTTONS_JS)}
    if extra:
        data.update(extra)
    (HERE / ("try_%s.json" % step)).write_text(json.dumps(data, indent=1, default=str), encoding="utf-8")
    page.screenshot(path=str(HERE / ("try_%s.png" % step)))


def open_create(page):
    page.evaluate("RG.openDataSection()")
    page.wait_for_timeout(600)
    items = page.evaluate("RG.openDataImportMenu()")
    page.wait_for_timeout(600)
    clicked = page.evaluate("RG.clickMenuItem('Create New Dataset')")
    page.wait_for_timeout(2500)
    return {"menu": items, "clicked": clicked}


SET_JS = r"""([name, val]) => {
  const seen = {};
  for (const el of document.querySelectorAll('[eventproxy]')) {
    const id = el.getAttribute('eventproxy'); if (seen[id]) continue; seen[id] = 1;
    const w = window[id];
    if (!w || typeof w.getItems !== 'function') continue;
    try { if (!w.isDrawn() || !w.isVisible()) continue; } catch (e) { continue; }
    const it = (w.getItems() || []).find(i => i.name === name);
    if (it) { it.setValue(val); try { w.itemChanged && w.itemChanged(it, val); } catch (e) {}
              try { it.changed && it.changed(w, it, val); } catch (e) {} return it.getValue(); }
  }
  return null;
}"""


def click_id(page, wid):
    """A REAL click on a SmartClient widget, by its eventproxy id (playbook rule 1)."""
    page.locator('[eventproxy="%s"]' % wid).first.click()


def click_title(page, title):
    wid = page.evaluate("""t => { for (const el of document.querySelectorAll('[eventproxy]')) {
      const w = window[el.getAttribute('eventproxy')]; if (!w) continue;
      try { if (!w.isDrawn() || !w.isVisible()) continue; } catch (e) { continue; }
      const x = ((w.title || w.prompt || '') + '').replace(/<[^>]+>/g, '').trim();
      if (x === t && /Button|Img/.test(w.Class)) return w.ID; } return null; }""", title)
    if not wid:
        raise RuntimeError("no visible button titled %r" % title)
    click_id(page, wid)
    return wid


def make_325(page):
    if not page.evaluate("() => !!document.querySelector('[eventproxy]')"):
        raise RuntimeError("no app")
    r = page.evaluate(SET_JS, ["RC", "325"])
    c = page.evaluate(SET_JS, ["CC", "1"])
    page.wait_for_timeout(400)
    wid = click_title(page, "Create Dataset")
    page.wait_for_timeout(3000)
    return {"rows": r, "cols": c, "clicked": wid}


MSG_JS = r"""() => Array.from(document.querySelectorAll('[eventproxy]')).map(el => {
  const w = window[el.getAttribute('eventproxy')]; if (!w) return null;
  try { if (!w.isDrawn() || !w.isVisible()) return null; } catch (e) { return null; }
  return /Dialog|Window|Label/.test(w.Class) ? (w.Class + ' : ' + ((w.title||'') + ' ' + (w.contents||w.message||'')).replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim()).slice(0,200) : null;
}).filter(Boolean).filter(t => t.length > 12).slice(0, 20)"""


def save_empty(page):
    page.evaluate(SET_JS, ["Z169", "Stores"])
    page.wait_for_timeout(300)
    wid = click_title(page, "Save As...")
    page.wait_for_timeout(3500)
    return {"clicked": wid, "messages": page.evaluate(MSG_JS)}


STEPS = {"open_create": open_create, "make_325": make_325, "save_empty": save_empty}


def main():
    step = sys.argv[1]
    with sync_playwright() as p:
        ctx, page = session(p, "--headed" in sys.argv)
        try:
            extra = STEPS[step](page)
            dump(page, step, extra)
            print(step, "done:", json.dumps(extra, default=str)[:300])
        finally:
            pass   # leave the shared window open


if __name__ == "__main__":
    main()
