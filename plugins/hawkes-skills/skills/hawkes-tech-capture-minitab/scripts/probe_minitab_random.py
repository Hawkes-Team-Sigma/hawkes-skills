#!/usr/bin/env python3
"""probe_minitab_random.py -- list the Calc > Random Data menu and the controls of
the Random Data (Integer), Sample From Columns and Simple Set of Numbers dialogs in
Minitab web, for the 1.3.3 capture (2026-10-29). Writes minitab_random_map.txt.

    python -u probe_minitab_random.py [--headed]
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import minitab_capture as MC          # noqa: E402
import minitab_graph_capture as MG    # noqa: E402

OUT = os.path.join(HERE, "minitab_random_map.txt")

DUMP = """() => Array.from(document.querySelectorAll('input,select,textarea,button,label')).map(e => {
  const r = e.getBoundingClientRect();
  if (!r.width || !r.height) return null;
  const o = e.tagName === 'SELECT' ? Array.from(e.options).map(x => x.text).join(' | ') : '';
  return [e.tagName, e.id, e.type || '', (e.innerText || e.value || '').trim().slice(0, 60),
          e.getAttribute('aria-label') || '', e.checked === undefined ? '' : String(e.checked), o].join(' ; ');
}).filter(Boolean)"""


def ascii_(s):
    return s.encode("ascii", "replace").decode()


def dump(page, title, lines):
    page.wait_for_timeout(1500)
    for f in page.frames:
        if "mssdialogs" in (f.url or ""):
            lines.append("== %s ==" % title)
            lines.extend(ascii_(x) for x in f.evaluate(DUMP))


def main():
    from playwright.sync_api import sync_playwright
    headed = "--headed" in sys.argv
    lines = []
    with sync_playwright() as p:
        ctx = MC._ctx(p, headed=headed)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        MC.open_analytics(page)
        try:
            MC._menu(page, "Calc")
            page.wait_for_timeout(600)
            MC._menu(page, "Random Data", hover=True)
            page.wait_for_timeout(900)
            items = page.locator('[role="menuitem"]').all_inner_texts()
            lines.append("== Calc menu items visible ==")
            lines.extend(ascii_(t.strip()) for t in items if t.strip())
            page.keyboard.press("Escape"); page.keyboard.press("Escape")
            for path, title in ((["Random Data"], "Random Data"),
                                (["Random Data", "Sample From Columns"], "Sample From Columns"),
                                (["Make Patterned Data", "Simple Set of Numbers"], "Simple Set of Numbers")):
                try:
                    MG.open_menu_path(page, "Calc", path)
                    if title == "Random Data":
                        f = [fr for fr in page.frames if "mssdialogs" in (fr.url or "")][0]
                        page.wait_for_timeout(1200)
                        for sel in f.locator("select").all():
                            try:
                                sel.select_option(label="Integer"); break
                            except Exception:
                                pass
                    dump(page, title, lines)
                    for fr in page.frames:
                        if "mssdialogs" in (fr.url or ""):
                            try:
                                fr.locator("#cancel-button").first.click(timeout=2000)
                            except Exception:
                                pass
                except Exception as e:
                    lines.append("== %s: could not open (%s) ==" % (title, ascii_(str(e))[:120]))
        finally:
            MC.close_project(page)
            ctx.close()
    io.open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
