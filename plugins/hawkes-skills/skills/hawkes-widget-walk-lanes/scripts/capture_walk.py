"""Capture the shared walk material for a widget walk.

Usage:
    python capture_walk.py <widgets folder or file> <walk output folder> [--builds 30]

For each .html widget it saves, under <walk>/<widget stem>/:
    <width>_load.png / .txt   screenshot and innerText (hidden sr-only text included)
                              at 780, 620, 375, 320 px, and 780 at 200% zoom ("780z200")
    a11y_tree.txt             ARIA snapshot (roles, names, states) at 780 px
    console.txt               console errors/warnings, page errors, failed requests
    overflow.json             boxes whose content overflows, and text under 14 px, per width
    svg_text.json             graph (SVG) text in rendered px, per width and state: load,
                              each option of every <select> (an Explore's graph
                              preview) and each choice answered; "under_12" lists the
                              states under 12 px (lesson 2.2 walk L2: 2.2a was 10 px at
                              320 px only once answered, the Explore 8.6 px in previews)
    builds.json               N builds from the test hook (__hwTest or __cyuTest), if present

Screenshots and text are of the loaded state; lanes walk the steps themselves.
"""
import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

WIDTHS = [780, 620, 375, 320]
HEIGHT = 900

OVERFLOW_JS = r"""
() => {
  const out = {overflow: [], small_text: [], page_scroll_x: document.documentElement.scrollWidth > window.innerWidth};
  const desc = el => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    if (el.className && typeof el.className === 'string') s += '.' + el.className.trim().split(/\s+/).slice(0, 3).join('.');
    return s;
  };
  const seen = new Set();
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const srOnly = (el.className && String(el.className).includes('sr-only')) || (r.width <= 1 && r.height <= 1);
    if (srOnly) continue;
    const clipsX = el.scrollWidth > el.clientWidth + 1 && ['hidden', 'clip'].includes(cs.overflowX);
    const scrollsX = el.scrollWidth > el.clientWidth + 1 && ['auto', 'scroll'].includes(cs.overflowX) && el.tagName !== 'BODY' && el.tagName !== 'HTML';
    const clipsY = el.scrollHeight > el.clientHeight + 1 && ['hidden', 'clip'].includes(cs.overflowY) && el.clientHeight > 0;
    const pastViewport = r.right > window.innerWidth + 1;
    if (clipsX || scrollsX || clipsY || pastViewport) {
      out.overflow.push({el: desc(el), clipsX, scrollsX, clipsY, pastViewport,
        box: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)],
        text: (el.innerText || '').trim().slice(0, 80)});
    }
    const hasOwnText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (hasOwnText) {
      const fs = parseFloat(cs.fontSize);
      const key = desc(el) + fs;
      if (fs < 14 && !seen.has(key) && el.closest('svg') === null) {
        seen.add(key);
        out.small_text.push({el: desc(el), font_px: fs, text: el.textContent.trim().slice(0, 60)});
      }
    }
  }
  return out;
}
"""

BUILDS_JS = r"""
(n) => {
  const hook = window.__hwTest || window.__cyuTest;
  if (!hook) return null;
  const res = [];
  for (let i = 0; i < n; i++) {
    try {
      if (i > 0 && typeof hook.build === 'function') hook.build();
      const g = typeof hook.get === 'function' ? hook.get() : null;
      res.push(JSON.parse(JSON.stringify(g, (k, v) => (typeof v === 'function' ? undefined : v))));
    } catch (e) { res.push({error: String(e)}); }
  }
  return {meta: hook.meta || null, builds: res};
}
"""

# Rendered px of every visible SVG text: computed font-size times the SVG's
# on-screen scale (a viewBox that shrinks at 320 px shrinks its text).
SVG_TEXT_JS = r"""
() => { const out = [];
  for (const t of document.querySelectorAll('svg text')) {
    const s = (t.textContent || '').trim();
    if (!s || t.closest('[hidden]')) continue;
    const r = t.getBoundingClientRect(), cs = getComputedStyle(t);
    if (r.width === 0 || r.height === 0 || cs.display === 'none' || cs.visibility === 'hidden') continue;
    const m = t.getScreenCTM(); if (!m) continue;
    out.push({ px: Math.round(parseFloat(cs.fontSize) * Math.hypot(m.a, m.b) * 100) / 100, text: s.slice(0, 30) });
  }
  return out; }
"""

# The states the graphs show in: load, each <select> option, each choice
# answered (the page is reloaded before each choice by the caller).
SVG_STATES_JS = r"""
async ([MEASURE, CHOICE]) => { const measure = eval(MEASURE), res = {};
  const pause = () => new Promise(r => setTimeout(r, 400));
  const take = (state) => { const a = measure(); if (a.length) res[state] = { min_px: Math.min(...a.map(x => x.px)),
    small: a.filter(x => x.px < 14).slice(0, 12) }; };
  if (CHOICE < 0) {
    take('load');
    for (const sel of [...document.querySelectorAll('select')].slice(0, 4)) {
      if (sel.disabled || sel.closest('[hidden]')) continue;
      for (const o of [...sel.options].slice(0, 12)) {
        sel.value = o.value; sel.dispatchEvent(new Event('input', { bubbles: true })); sel.dispatchEvent(new Event('change', { bubbles: true }));
        await pause(); take('preview ' + (sel.id ? '#' + sel.id : 'select') + ' = ' + o.textContent.trim().slice(0, 30));
      }
    }
    return { states: res, choices: [...document.querySelectorAll('[role=radio],button.choice')].filter(e => !e.closest('[hidden]')).length };
  }
  const c = [...document.querySelectorAll('[role=radio],button.choice')].filter(e => !e.closest('[hidden]'))[CHOICE];
  if (c && !c.disabled && c.getAttribute('aria-disabled') !== 'true') {
    c.click(); await pause(); take('answered: ' + (c.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 30));
  }
  return { states: res }; }
"""

INNER_TEXT_JS = r"""
() => {
  // innerText plus hidden screen-reader text, marked [sr: ...]
  const clone = document.body.cloneNode(true);
  clone.querySelectorAll('.sr-only, .visually-hidden').forEach(e => { e.textContent = ' [sr: ' + e.textContent + '] '; e.className = ''; });
  clone.querySelectorAll('script, style').forEach(e => e.remove());
  document.body.appendChild(clone); clone.style.position = 'absolute'; clone.style.left = '-99999px';
  const t = clone.innerText; clone.remove(); return t;
}
"""


def svg_states(page, url, max_choices=6, loads=3):
    """Graph text in every state at this width: load and the <select>
    previews on this page, then each choice answered on a fresh load (an
    answer can lock the question), on `loads` loads, since a randomized
    widget draws another scenario each time (2.2a was under 12 px in 2 of 4).
    Returns {state: {min_px, small}}, keeping the smallest per state."""
    try:
        first = page.evaluate(SVG_STATES_JS, [SVG_TEXT_JS, -1])
    except Exception as e:  # noqa: BLE001
        return {"error": {"min_px": 99, "small": [str(e)[:120]]}}
    states = dict(first["states"])
    for _ in range(loads):
        for i in range(min(first.get("choices", 0), max_choices)):
            try:
                page.goto(url, wait_until="load")
                page.wait_for_timeout(800)
                got = page.evaluate(SVG_STATES_JS, [SVG_TEXT_JS, i])["states"]
            except Exception:  # noqa: BLE001
                return states
            for k, v in got.items():
                if k not in states or v["min_px"] < states[k]["min_px"]:
                    states[k] = v
    return states


def capture(page_factory, html: Path, out_dir: Path, n_builds: int):
    out_dir.mkdir(parents=True, exist_ok=True)
    url = html.resolve().as_uri()
    console, overflow, svg_text = [], {}, {}
    for w in WIDTHS + ["780z200"]:
        zoom = w == "780z200"
        width = 390 if zoom else w  # 780 px at 200% zoom = 390 CSS px viewport, scale 2
        ctx, page = page_factory(width, HEIGHT // (2 if zoom else 1), 2 if zoom else 1)
        page.on("console", lambda m: console.append(f"[{w}] {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: console.append(f"[{w}] pageerror: {e}"))
        page.on("requestfailed", lambda r: console.append(f"[{w}] requestfailed: {r.url} {r.failure}"))
        page.goto(url, wait_until="load")
        page.wait_for_timeout(1500)  # MathJax / canvas first draw
        page.screenshot(path=str(out_dir / f"{w}_load.png"), full_page=True)
        (out_dir / f"{w}_load.txt").write_text(page.evaluate(INNER_TEXT_JS), encoding="utf-8")
        overflow[str(w)] = page.evaluate(OVERFLOW_JS)
        if w == 780:
            try:
                # Playwright 1.49+: ARIA snapshot (role "name" [state]) of the whole page
                (out_dir / "a11y_tree.txt").write_text(page.locator("body").aria_snapshot(), encoding="utf-8")
            except Exception as e:  # noqa: BLE001
                (out_dir / "a11y_tree.txt").write_text(f"accessibility snapshot failed: {e}", encoding="utf-8")
            builds = page.evaluate(BUILDS_JS, n_builds)
            (out_dir / "builds.json").write_text(
                json.dumps(builds if builds is not None else {"hook": "none (fixed content or no test hook)"}, indent=1),
                encoding="utf-8")
        if not zoom:  # last: it reloads the page and answers choices
            svg_text[str(w)] = svg_states(page, url)
        ctx.close()
    (out_dir / "console.txt").write_text("\n".join(console) or "no errors, warnings or failed requests", encoding="utf-8")
    (out_dir / "overflow.json").write_text(json.dumps(overflow, indent=1), encoding="utf-8")
    under = {w: sorted(k for k, v in st.items() if v["min_px"] < 12) for w, st in svg_text.items()}
    (out_dir / "svg_text.json").write_text(json.dumps({"under_12": under, "states": svg_text}, indent=1),
                                           encoding="utf-8")
    n_over = sum(len(v["overflow"]) for v in overflow.values())
    n_small = sum(len(v["small_text"]) for v in overflow.values())
    return (f"{html.name}: {len(console)} console lines, {n_over} overflow boxes, {n_small} small-text items, "
            f"graph text under 12 px at 320 px in {len(under.get('320', []))} state(s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("widgets")
    ap.add_argument("walk")
    ap.add_argument("--builds", type=int, default=30)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    src = Path(a.widgets)
    files = [src] if src.is_file() else sorted(src.glob("*.html"))
    if not files:
        sys.exit(f"no .html widgets in {src}")
    with sync_playwright() as p:
        browser = p.chromium.launch()

        def factory(width, height, scale):
            ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=scale)
            return ctx, ctx.new_page()

        for f in files:
            print(capture(factory, f, Path(a.walk) / f.stem, a.builds))
        browser.close()


if __name__ == "__main__":
    main()
