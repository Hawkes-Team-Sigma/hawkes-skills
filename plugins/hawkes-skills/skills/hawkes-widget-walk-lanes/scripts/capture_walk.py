"""Capture the shared walk material for a widget walk.

Usage:
    python capture_walk.py <widgets folder or file> <walk output folder> [--builds 30]

For each .html widget it saves, under <walk>/<widget stem>/:
    <width>_load.png / .txt   screenshot and innerText (hidden sr-only text included)
                              at 780, 620, 375, 320 px, and 780 at 200% zoom ("780z200")
    a11y_tree.txt             ARIA snapshot (roles, names, states) at 780 px
    console.txt               console errors/warnings, page errors, failed requests
    overflow.json             boxes whose content overflows, and text under 14 px, per width
                              ("small_text": shown at load, including ::before/::after
                              text such as counter() step numbers and visible
                              aria-hidden twins, marked; "hidden_small_text": text in
                              parts not shown at load, such as a payoff; lesson 6.1 walk T5)
    small_text_states.json    text under 14 px that appears only after interaction, per
                              width and state: each <select> option, each choice
                              answered, and a forward walk (Show answer / Continue /
                              Next / Try another / Check, else the next choice, else
                              "1" typed in empty boxes; never Start over), up to 25
                              clicks (lesson 6.1 walk T5)
    svg_text.json             graph (SVG) text in rendered px, per width and state: load,
                              each option of every <select> (an Explore's graph
                              preview) and each choice answered; "under_12" lists the
                              states under 12 px (lesson 2.2 walk L2: 2.2a was 10 px at
                              320 px only once answered, the Explore 8.6 px in previews)
    math_scripts.json         MathML script text (lesson 4.5 walk T6): per width, the sub-
                              and superscripts of msub / msup / msubsup / mmultiscripts
                              under 12 px ("under_12"; CF152: the 71% script size under the
                              12 px floor), and scripts forced to their base's full size
                              ("forced_full_size", the base over 12 px); "css_forced" lists
                              the <style> rules that set font-size 1em / 100% / inherit on
                              those elements (4.5c: mmultiscripts > * { font-size: 1em })
    builds.json               N builds from the test hook (__hwTest or __cyuTest), if present

Screenshots and text are of the loaded state; lanes walk the steps themselves.

    python capture_walk.py <folder> <out> --small-text-only
        only the small-text scans (load, hidden at load, after interaction) at
        780 and 320 px, into <out>/<widget>/small_text_states.json; searches
        subfolders, skips _folders and Finder pages (a gate run over a book)
"""
import argparse
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

WIDTHS = [780, 620, 375, 320]
HEIGHT = 900

OVERFLOW_JS = r"""
() => {
  const out = {overflow: [], small_text: [], hidden_small_text: [], page_scroll_x: document.documentElement.scrollWidth > window.innerWidth};
  const desc = el => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    if (el.className && typeof el.className === 'string') s += '.' + el.className.trim().split(/\s+/).slice(0, 3).join('.');
    return s;
  };
  const seen = new Set();
  const hseen = new Set();
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (cs.display === 'none' || cs.visibility === 'hidden' || r.width === 0 || r.height === 0) {
      // Not shown yet (a payoff, a later part, feedback): its text size is
      // already set, so text under 14 px is listed for the states no walk
      // reaches (lesson 6.1 walk T5: Explore 6.1's .payh, 12.5 px, shows only
      // when the last part is done). sr-only text and scripts are left out.
      if (!el.closest('.sr-only, .visually-hidden, script, style, template, noscript, svg') &&
          [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) {
        const fs = parseFloat(cs.fontSize), key = desc(el) + fs;
        if (fs < 14 && !hseen.has(key)) { hseen.add(key);
          out.hidden_small_text.push({el: desc(el), font_px: fs, text: el.textContent.trim().slice(0, 60)}); }
      }
      continue;
    }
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
        const item = {el: desc(el), font_px: fs, text: el.textContent.trim().slice(0, 60)};
        // a visible aria-hidden twin (the spoken word is in an sr-only twin) is
        // still text a student reads: kept, and marked (lesson 6.1 walk T5)
        if (el.closest('[aria-hidden="true"]')) item.aria_hidden = true;
        out.small_text.push(item);
      }
    }
    // ::before / ::after text (lesson 6.1 walk T5): step numbers drawn with
    // content: counter(...), check marks and labels written in CSS have no
    // text node, so the scan above never saw Explore 6.1's 12 px step circles.
    if (el.closest('svg') === null) {
      for (const pseudo of ['::before', '::after']) {
        const ps = getComputedStyle(el, pseudo);
        const c = ps.content;
        if (!c || c === 'none' || c === 'normal' || ps.display === 'none' || ps.visibility === 'hidden') continue;
        const shown = c.replace(/\s*\/\s*(".*?"|'.*?')\s*$/, '');           // drop the alt text after "/"
        const isText = /counter|attr\(/.test(shown) || /["'][^"']*\S[^"']*["']/.test(shown);
        if (!isText) continue;
        const fs = parseFloat(ps.fontSize);
        const key = desc(el) + pseudo + fs;
        if (fs < 14 && !seen.has(key)) {
          seen.add(key);
          out.small_text.push({el: desc(el) + pseudo, font_px: fs, text: shown.slice(0, 60), pseudo: true});
        }
      }
    }
  }
  // MathML scripts (lesson 4.5 walk T6): the sub- and superscripts of
  // msub / msup / msubsup / mmultiscripts, shown or hidden at load (a payoff
  // formula), under the 12 px floor (CF152: the browser draws scripts at 71%,
  // so 14 px text gives 9.9 px scripts and 15.2 px gives 10.81 px), or forced
  // to their base's full size (font-size:1em on the scripts: 4.5c's nCr read
  // as "14 C" with a full-size 4). sr-only math is left out.
  out.math_scripts = [];
  const mseen = new Set();
  const mtext = e => (e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 30);
  for (const m of document.querySelectorAll('msub, msup, msubsup, mmultiscripts')) {
    if (m.closest('.sr-only, .visually-hidden, script, template')) continue;
    const kids = [...m.children];
    if (kids.length < 2) continue;
    const base = kids[0];
    const scripts = kids.slice(1).filter(k => !/^(mprescripts|none)$/i.test(k.localName));
    const bpx = parseFloat(getComputedStyle(base).fontSize);
    const mr = m.getBoundingClientRect(), mcs = getComputedStyle(m);
    const hidden = mr.width === 0 || mr.height === 0 || mcs.display === 'none' || mcs.visibility === 'hidden';
    const holder = m.closest('math');
    const where = holder && holder.parentElement ? desc(holder.parentElement) : desc(m);
    for (const sc of scripts) {
      const t = mtext(sc);
      if (!t) continue;
      const px = parseFloat(getComputedStyle(sc).fontSize);
      const under = px < 12, forced = bpx > 12.01 && px >= bpx - 0.01;
      if (!under && !forced) continue;
      const key = m.localName + t + px + bpx + hidden;
      if (mseen.has(key)) continue;
      mseen.add(key);
      out.math_scripts.push({el: where, element: m.localName, base: mtext(base), script: t,
        font_px: Math.round(px * 100) / 100, base_px: Math.round(bpx * 100) / 100,
        kind: under ? 'under_12' : 'forced_full_size', hidden});
    }
  }
  return out;
}
"""

# Lesson 4.5 walk T6: <style> rules that force a full-size font on MathML
# scripts (font-size 1em / 100% / inherit / initial / unset on a selector that
# names msub, msup, msubsup or mmultiscripts and reaches into it).
SCRIPT_CSS_RE = re.compile(r"([^{}]*\b(?:msub|msup|msubsup|mmultiscripts)\b[^{}]*)\{([^{}]*)\}", re.I)
FULL_SIZE_RE = re.compile(r"font-size\s*:\s*(?:1em|100%|inherit|initial|unset)\s*(?:!important)?\s*(?:;|$)", re.I)


def css_forced_scripts(html_text):
    out = []
    for style in re.findall(r"<style[^>]*>([\s\S]*?)</style>", html_text, re.I):
        style = re.sub(r"/\*[\s\S]*?\*/", " ", style)
        for sel, body in SCRIPT_CSS_RE.findall(style):
            sel = " ".join(sel.split())
            if FULL_SIZE_RE.search(body) and re.search(r"(?:msub|msup|msubsup|mmultiscripts)\b[^,]*(?:>|\s)\s*\S", sel, re.I):
                out.append(f"{sel} {{{' '.join(body.split())}}}")
    return out


def math_scripts_report(overflow_by_width, html_text, script_states=None):
    """{css_forced, per_width: {w: {under_12, forced_full_size}}} from the
    OVERFLOW_JS scans at load and the interacted states (lesson 4.5 walk
    T6); an item found only after interaction carries its "state"."""
    per = {}
    for w, o in overflow_by_width.items():
        items = list(o.get("math_scripts", []))
        keys = {(x["element"], x["script"], x["font_px"], x["base_px"]) for x in items}
        for st, got in (script_states or {}).get(w, {}).items():
            for x in got:
                k = (x["element"], x["script"], x["font_px"], x["base_px"])
                if k not in keys:
                    keys.add(k)
                    items.append({**x, "state": st})
        per[w] = {"under_12": [x for x in items if x["kind"] == "under_12"],
                  "forced_full_size": [x for x in items if x["kind"] == "forced_full_size"]}
    return {"css_forced": css_forced_scripts(html_text), "per_width": per}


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
async ([MEASURE, CHOICE, SMALL]) => { const measure = eval(MEASURE), small = eval(SMALL), res = {}, html = {}, scripts = {};
  const pause = () => new Promise(r => setTimeout(r, 400));
  // graph text, and (lesson 6.1 walk T5) HTML text under 14 px in the same state
  const take = (state) => { const a = measure(); if (a.length) res[state] = { min_px: Math.min(...a.map(x => x.px)),
    small: a.filter(x => x.px < 14).slice(0, 12) };
    const o = small(), h = o.small_text; if (h.length) html[state] = h;
    if (o.math_scripts && o.math_scripts.length) scripts[state] = o.math_scripts; };
  if (CHOICE < 0) {
    take('load');
    for (const sel of [...document.querySelectorAll('select')].slice(0, 4)) {
      if (sel.disabled || sel.closest('[hidden]')) continue;
      for (const o of [...sel.options].slice(0, 12)) {
        sel.value = o.value; sel.dispatchEvent(new Event('input', { bubbles: true })); sel.dispatchEvent(new Event('change', { bubbles: true }));
        await pause(); take('preview ' + (sel.id ? '#' + sel.id : 'select') + ' = ' + o.textContent.trim().slice(0, 30));
      }
    }
    return { states: res, html, scripts, choices: [...document.querySelectorAll('[role=radio],button.choice')].filter(e => !e.closest('[hidden]')).length };
  }
  const c = [...document.querySelectorAll('[role=radio],button.choice')].filter(e => !e.closest('[hidden]'))[CHOICE];
  if (c && !c.disabled && c.getAttribute('aria-disabled') !== 'true') {
    c.click(); await pause(); take('answered: ' + (c.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 30));
  }
  return { states: res, html, scripts }; }
"""

# Lesson 6.1 walk T5: walk forward through a widget the way a student who
# gives up would, so the states after load (feedback, the next part, the
# finished payoff) get the small-text scan too. Each round clicks the first
# visible, enabled Show answer / Continue / Next / Try another / Check button,
# or else the first unanswered choice; never Start over or Reset. At most
# ROUNDS clicks; the scan runs after each.
FORWARD_JS = r"""
async ([SMALL, ROUNDS]) => { const small = eval(SMALL), html = {}, scripts = {};
  const pause = () => new Promise(r => setTimeout(r, 350));
  const vis = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !e.closest('[hidden]'); };
  const live = e => vis(e) && !e.disabled && e.getAttribute('aria-disabled') !== 'true';
  const label = e => (e.textContent || '').trim().replace(/\s+/g, ' ');
  const FWD = /^(show (the )?answer|continue|next|try another|check)/i, STOP = /start over|reset|again from/i;
  const tried = new Set();
  for (let k = 0; k < ROUNDS; k++) {
    let t = [...document.querySelectorAll('button, [role=button]')].find(e => live(e) && FWD.test(label(e)) && !STOP.test(label(e)));
    if (!t) t = [...document.querySelectorAll('[role=radio],button.choice')].find(e => live(e) && !tried.has(e) &&
      e.getAttribute('aria-checked') !== 'true');
    if (!t) {
      // a typed or drawing step: type 1 in each empty box (a wrong value
      // usually brings up the feedback and its Show answer button)
      const boxes = [...document.querySelectorAll('input[type=number], input[type=text], input:not([type])')]
        .filter(e => live(e) && !e.readOnly && e.value === '' && !tried.has(e));
      if (!boxes.length) break;
      for (const e of boxes) { tried.add(e); e.value = '1';
        for (const ev of ['input', 'change']) e.dispatchEvent(new Event(ev, { bubbles: true })); }
      await pause();
      const o = small(), h = o.small_text, st = 'forward ' + (k + 1) + ': typed 1 in ' + boxes.length + ' box(es)';
      if (h.length) html[st] = h;
      if (o.math_scripts && o.math_scripts.length) scripts[st] = o.math_scripts;
      continue;
    }
    tried.add(t);
    try { t.click(); } catch (e) { break; }
    await pause();
    const o = small(), h = o.small_text, st = 'forward ' + (k + 1) + ': ' + label(t).slice(0, 30);
    if (h.length) html[st] = h;
    if (o.math_scripts && o.math_scripts.length) scripts[st] = o.math_scripts;
  }
  return { html, scripts }; }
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


def _merge_html(into, got, load_keys):
    """Keep, per state, the small-text items not already in the load scan."""
    for st, items in got.items():
        new = [x for x in items if (x["el"], x["font_px"]) not in load_keys]
        if not new:
            continue
        have = {(x["el"], x["font_px"]) for x in into.get(st, [])}
        into.setdefault(st, []).extend(x for x in new if (x["el"], x["font_px"]) not in have)


def _merge_scripts(into, got):
    """Keep each MathML script finding once (lesson 4.5 walk T6), under the
    first state it shows in."""
    have = {(x["element"], x["script"], x["font_px"], x["base_px"]) for v in into.values() for x in v}
    for st, items in got.items():
        new = [x for x in items if (x["element"], x["script"], x["font_px"], x["base_px"]) not in have]
        if new:
            into.setdefault(st, []).extend(new)
            have |= {(x["element"], x["script"], x["font_px"], x["base_px"]) for x in new}


def svg_states(page, url, max_choices=6, loads=3, rounds=25):
    """Graph text in every state at this width: load and the <select>
    previews on this page, then each choice answered on a fresh load (an
    answer can lock the question), on `loads` loads, since a randomized
    widget draws another scenario each time (2.2a was under 12 px in 2 of 4).
    Returns ({state: {min_px, small}}, {state: [HTML text under 14 px]},
    {state: [MathML scripts under 12 px or forced to full size]}): the
    graph states keep the smallest per state; the HTML states (lesson 6.1
    walk T5) list only text under 14 px that the load scan did not already
    list, including a forward walk on one more fresh load (FORWARD_JS); the
    MathML script states (lesson 4.5 walk T6) list each script once, at the
    first state it shows in."""
    try:
        load_items = page.evaluate(OVERFLOW_JS)["small_text"]
        first = page.evaluate(SVG_STATES_JS, [SVG_TEXT_JS, -1, OVERFLOW_JS])
    except Exception as e:  # noqa: BLE001
        return {"error": {"min_px": 99, "small": [str(e)[:120]]}}, {}, {}
    load_keys = {(x["el"], x["font_px"]) for x in load_items}
    states, html, scripts = dict(first["states"]), {}, {}
    _merge_html(html, first.get("html", {}), load_keys)
    _merge_scripts(scripts, first.get("scripts", {}))
    for _ in range(loads):
        for i in range(min(first.get("choices", 0), max_choices)):
            try:
                page.goto(url, wait_until="load")
                page.wait_for_timeout(800)
                got = page.evaluate(SVG_STATES_JS, [SVG_TEXT_JS, i, OVERFLOW_JS])
            except Exception:  # noqa: BLE001
                return states, html, scripts
            for k, v in got["states"].items():
                if k not in states or v["min_px"] < states[k]["min_px"]:
                    states[k] = v
            _merge_html(html, got.get("html", {}), load_keys)
            _merge_scripts(scripts, got.get("scripts", {}))
    try:
        page.goto(url, wait_until="load")
        page.wait_for_timeout(800)
        fw = page.evaluate(FORWARD_JS, [OVERFLOW_JS, rounds])
        _merge_html(html, fw.get("html", {}), load_keys)
        _merge_scripts(scripts, fw.get("scripts", {}))
    except Exception:  # noqa: BLE001
        pass
    return states, html, scripts


def capture_small_text(page_factory, html: Path, out_dir: Path, widths=(780, 320)):
    """--small-text-only: the load scan and the interacted states' scan
    (lesson 6.1 walk T5), with no screenshots, text, tree, builds or graph
    text. One choice load each; for a gate run over a whole book."""
    out_dir.mkdir(parents=True, exist_ok=True)
    url = html.resolve().as_uri()
    res = {}
    for w in widths:
        ctx, page = page_factory(w, HEIGHT, 1)
        try:
            page.goto(url, wait_until="load")
            page.wait_for_timeout(1500)
            o = page.evaluate(OVERFLOW_JS)
            load, hidden, scripts = o["small_text"], o["hidden_small_text"], list(o.get("math_scripts", []))
            _, st, sst = svg_states(page, url, loads=1)
            for v in sst.values():
                scripts.extend(x for x in v if x not in scripts)
        except Exception as e:  # noqa: BLE001
            load, hidden, scripts, st = [], [], [], {"error": [{"el": "-", "font_px": 0, "text": str(e)[:120]}]}
        ctx.close()
        res[str(w)] = {"load": load, "states": st, "hidden_at_load": hidden, "math_scripts": scripts}
    res["css_forced_math_scripts"] = css_forced_scripts(html.read_text(encoding="utf-8", errors="replace"))
    (out_dir / "small_text_states.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    widths_res = [v for k, v in res.items() if k != "css_forced_math_scripts"]
    n_load = sum(len(v["load"]) for v in widths_res)
    n_states = sum(len(x) for v in widths_res for x in v["states"].values())
    n_hidden = sum(len(v["hidden_at_load"]) for v in widths_res)
    n_under = sum(1 for v in widths_res for x in v["math_scripts"] if x["kind"] == "under_12")
    n_forced = sum(1 for v in widths_res for x in v["math_scripts"] if x["kind"] == "forced_full_size")
    return (f"{html.name}: {n_load} small-text items at load, {n_states} more after interaction, "
            f"{n_hidden} in parts hidden at load, {n_under} MathML script(s) under 12 px, "
            f"{n_forced} forced to full size, {len(res['css_forced_math_scripts'])} CSS rule(s) forcing it")


def capture(page_factory, html: Path, out_dir: Path, n_builds: int):
    out_dir.mkdir(parents=True, exist_ok=True)
    url = html.resolve().as_uri()
    console, overflow, svg_text, html_states, script_states = [], {}, {}, {}, {}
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
            svg_text[str(w)], html_states[str(w)], script_states[str(w)] = svg_states(page, url)
        ctx.close()
    (out_dir / "console.txt").write_text("\n".join(console) or "no errors, warnings or failed requests", encoding="utf-8")
    (out_dir / "overflow.json").write_text(json.dumps(overflow, indent=1), encoding="utf-8")
    under = {w: sorted(k for k, v in st.items() if v["min_px"] < 12) for w, st in svg_text.items()}
    (out_dir / "svg_text.json").write_text(json.dumps({"under_12": under, "states": svg_text}, indent=1),
                                           encoding="utf-8")
    (out_dir / "small_text_states.json").write_text(json.dumps(html_states, indent=1, ensure_ascii=False),
                                                    encoding="utf-8")
    ms = math_scripts_report(overflow, html.read_text(encoding="utf-8", errors="replace"), script_states)
    (out_dir / "math_scripts.json").write_text(json.dumps(ms, indent=1, ensure_ascii=False), encoding="utf-8")
    n_ms_under = sum(len(v["under_12"]) for v in ms["per_width"].values())
    n_ms_forced = sum(len(v["forced_full_size"]) for v in ms["per_width"].values())
    n_over = sum(len(v["overflow"]) for v in overflow.values())
    n_small = sum(len(v["small_text"]) for v in overflow.values())
    n_after = sum(len(x) for st in html_states.values() for x in st.values())
    n_hidden = sum(len(v.get("hidden_small_text", [])) for v in overflow.values())
    return (f"{html.name}: {len(console)} console lines, {n_over} overflow boxes, {n_small} small-text items, "
            f"{n_after} more small-text items after interaction, {n_hidden} in parts hidden at load, "
            f"graph text under 12 px at 320 px in {len(under.get('320', []))} state(s), "
            f"{n_ms_under} MathML script(s) under 12 px, {n_ms_forced} forced to full size, "
            f"{len(ms['css_forced'])} CSS rule(s) forcing it")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("widgets")
    ap.add_argument("walk")
    ap.add_argument("--builds", type=int, default=30)
    ap.add_argument("--small-text-only", action="store_true",
                    help="only the small-text scan at load and after interaction, at 780 and 320 px "
                         "(gate runs over many widgets; lesson 6.1 walk T5)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    src = Path(a.widgets)
    files = [src] if src.is_file() else sorted(src.rglob("*.html") if a.small_text_only else src.glob("*.html"))
    if a.small_text_only:
        files = [f for f in files if not any(p.startswith("_") for p in f.parts) and "Finder" not in f.name
                 and "Instructor_Guide" not in f.name]
    if not files:
        sys.exit(f"no .html widgets in {src}")
    with sync_playwright() as p:
        browser = p.chromium.launch()

        def factory(width, height, scale):
            ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=scale)
            return ctx, ctx.new_page()

        for f in files:
            if a.small_text_only:
                print(capture_small_text(factory, f, Path(a.walk) / f.stem), flush=True)
            else:
                print(capture(factory, f, Path(a.walk) / f.stem, a.builds))
        browser.close()


if __name__ == "__main__":
    main()
