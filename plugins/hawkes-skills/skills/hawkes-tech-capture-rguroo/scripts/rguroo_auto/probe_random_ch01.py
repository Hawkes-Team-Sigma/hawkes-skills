#!/usr/bin/env python3
"""probe_random_ch01.py -- Example 1.3.3 (2026-10-29). Open Rguroo's Data > Functions >
Transform and Probability-Simulation > Probability > Random Selection, and dump every
visible form field (name, title, class, value) plus a screenshot of each. Changes
nothing in the account. Writes probe_random_ch01.json and probe_random_*.png.

    python -u probe_random_ch01.py [--headed]
"""
import io
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PROFILE = Path(sys.argv[sys.argv.index("--profile") + 1]) if "--profile" in sys.argv else HERE / "rguroo_profile"
DRIVER = (HERE / "rguroo_driver.js").read_text(encoding="utf-8")
APP = "https://app.rguroo.com"

FIELDS_JS = r"""() => {
  const out = [], seen = {};
  document.querySelectorAll('[eventproxy]').forEach(el => {
    const id = el.getAttribute('eventproxy'); if (seen[id]) return; seen[id] = 1;
    const w = window[id];
    if (!w || typeof w.getItems !== 'function') return;
    try { if (!w.isDrawn() || !w.isVisible()) return; } catch (e) { return; }
    (w.getItems() || []).forEach(it => {
      let vm = null;
      try { vm = it.getValueMap ? it.getValueMap() : null; } catch (e) {}
      out.push({form: id, name: it.name, title: (it.title || '').replace(/<[^>]+>/g, ''),
                cls: it.Class || it.editorType || it.type, value: (function(){try{return it.getValue()}catch(e){return null}})(),
                valueMap: vm});
    });
  });
  return out;
}"""


def inject(page):
    page.evaluate(DRIVER)


def main():
    headed = "--headed" in sys.argv
    out = {}
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(str(PROFILE), headless=not headed,
                                                   viewport={"width": 1568, "height": 900})
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(APP)
        page.wait_for_timeout(5000)
        inject(page)
        if not page.evaluate("RG.ready()"):
            print(">>> Sign in to Rguroo in the window that opened (waiting up to 5 minutes)...", flush=True)
            for _ in range(150):
                page.wait_for_timeout(2000)
                try:
                    inject(page)
                    if page.evaluate("RG.ready()"):
                        break
                except Exception:
                    pass
            else:
                print("NOT LOGGED IN")
                ctx.close()
                return 2
            page.wait_for_timeout(3000)
            inject(page)
        out["menus"] = page.evaluate("RG.menuSurveyAll()")

        page.evaluate("RG.openDataSection()")
        page.wait_for_timeout(800)
        out["open_transform"] = page.evaluate("RG.openFunction('Transform')")
        page.wait_for_timeout(3000)
        inject(page)
        out["transform_fields"] = page.evaluate(FIELDS_JS)
        out["transform_widgets"] = page.evaluate("RG.widgetSurvey('')")[:200]
        page.screenshot(path=str(HERE / "probe_random_transform.png"))

        out["open_probsim"] = page.evaluate("RG.openSection('Probability-Simulation')")
        page.wait_for_timeout(800)
        inject(page)
        menus = page.evaluate("RG.menuSurveyAll()")
        out["menus_after_probsim"] = menus
        prob = page.evaluate("""() => {
          const mb = Object.values(window).find(w => w && w.Class && /Menu/.test(w.Class)
              && /^Probability$/i.test(((w.title||'')+'').replace(/<[^>]+>/g,'').trim())
              && w.isDrawn && w.isDrawn());
          if (mb && mb.showMenu) { mb.showMenu(); return true; } return false; }""")
        out["probability_menu_shown"] = prob
        page.wait_for_timeout(600)
        out["click_random_selection"] = page.evaluate("RG.clickMenuItem('Random Selection')")
        page.wait_for_timeout(3000)
        inject(page)
        out["random_fields"] = page.evaluate(FIELDS_JS)
        page.screenshot(path=str(HERE / "probe_random_selection.png"))
        ctx.close()
    (HERE / "probe_random_ch01.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print("open_transform", out["open_transform"], "| random selection",
          out["probability_menu_shown"], out["click_random_selection"])
    print("transform fields:", len(out["transform_fields"]), "| random fields:", len(out["random_fields"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
