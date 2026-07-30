#!/usr/bin/env python3
r"""
probe_desmos_dist.py -- learn the Desmos Inference menu ONCE, locally.

    python probe_desmos_dist.py --survey --headed     <-- DO THIS FIRST
    python probe_desmos_dist.py --headed              smoke-test the binomial path

Desmos is not reachable from the authoring sandbox, so this script is how the
real DOM gets pinned. Run it, commit what it writes, and no later lesson has to
rediscover any of it.

--survey  walks EVERY entry on the + > inference start screen --
          Probability Distribution, z-test, t-test, z-test for proportions,
          chi^2 test for independence, chi^2 goodness of fit test -- and for the
          Probability Distribution builder it also opens the distribution
          drop-down and lists every distribution in it.
          Writes docs/desmos_inference_map.json + docs/probe_shots/*.png.
          One run serves ch5 (binomial, Poisson), ch8/ch9 (z, t, proportions)
          and ch10+ (chi-square).

default   drives the seven dist* verbs a real method-2 row uses and prints
          PASS/FAIL per control. Run it after any Desmos API bump.

PINNED 2026-07-29, API v1.11 -- the first survey's findings:
  * the + menu item is "inference", not "distribution"
  * it opens .dcg-add-inference-wizard__start-screen, NOT the builder: the
    builder is two clicks in, behind the "Probability Distribution" button
  * wizard buttons carry screen-reader text ('"z"\nz\n-test'), so match on a
    SUBSTRING of innerText, never the accessible name
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "docs")
SHOTS = os.path.join(DOCS, "probe_shots")
MAP_OUT = os.path.join(DOCS, "desmos_inference_map.json")
SMOKE_OUT = os.path.join(DOCS, "desmos_dist_selectors.json")
HEADED = "--headed" in sys.argv
SURVEY = "--survey" in sys.argv
# --api v1.12 : does a newer Desmos build render the Summary section that v1.11
# lacks? The probe is the ONLY place a version other than v1.11 may be used --
# every existing recording was made at v1.11.
API = None
for _i, _a in enumerate(sys.argv):
    if _a == "--api" and _i + 1 < len(sys.argv):
        API = sys.argv[_i + 1]

sys.path.insert(0, HERE)
import desmos_live_shots as D          # reuse the harness + Recorder verbatim

# Every control on an open popup, described by geometry and text -- no reliance on
# class names we have not seen yet. RAW string: the regexes contain \s and \d.
DUMP_JS = r"""() => {
  const vis = (el) => { const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0; };
  const txt = (el) => (el.innerText || el.textContent || '').trim().slice(0, 70);
  const out = {buttons: [], selects: [], inputs: [], dropdowns: [],
               sections: [], mathfields: 0, classes: [], tables: []};
  for (const el of document.querySelectorAll('button,[role=button]')) if (vis(el))
    out.buttons.push({text: txt(el), cls: el.className.toString().slice(0, 90)});
  for (const el of document.querySelectorAll('select')) if (vis(el))
    out.selects.push({cls: el.className.toString(),
                      options: [...el.options].map(o => o.label || o.text)});
  for (const el of document.querySelectorAll('input,textarea')) if (vis(el))
    out.inputs.push({cls: el.className.toString().slice(0, 90),
                     type: el.type || '', ph: el.placeholder || '',
                     val: (el.value || '').slice(0, 20)});
  const dsel = '[class*=dropdown],[class*=Dropdown],[role=combobox],[role=listbox],'
             + '[aria-haspopup],[class*=select]';
  for (const el of document.querySelectorAll(dsel)) if (vis(el))
    out.dropdowns.push({tag: el.tagName.toLowerCase(), text: txt(el),
                        cls: el.className.toString().slice(0, 90),
                        role: el.getAttribute('role') || ''});
  for (const el of document.querySelectorAll(
        '[class*=section-title],[class*=sectionTitle],h1,h2,h3,label')) if (vis(el))
    out.sections.push(txt(el));
  out.mathfields = document.querySelectorAll('.dcg-mq-editable-field').length;
  for (const el of document.querySelectorAll('table')) if (vis(el))
    out.tables.push(txt(el).replace(/\s+/g, ' '));
  const seen = new Set();
  for (const el of document.querySelectorAll('[class*=dcg-]')) if (vis(el))
    for (const c of el.className.toString().split(/\s+/))
      if (c.startsWith('dcg-') && !seen.has(c)) { seen.add(c); out.classes.push(c); }
  return out;
}"""

# The buttons on the start screen, by a substring of their innerText. Kept as data
# so a new Desmos entry only needs a line here.
WIZARD_ENTRIES = ["Probability Distribution", "-test", "t-test",
                  "proportions", "independence", "goodness of fit"]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_") or "entry"


def new_page(b):
    harness = os.path.join(HERE, "_probe_dist.html")
    open(harness, "w", encoding="utf-8").write(
        D.HARNESS_HTML.format(key=D.API_KEY, pw=560, graph="true"))
    page = b.new_page(viewport={"width": 1180, "height": 820})
    page.goto("file:///" + harness.replace("\\", "/"), wait_until="domcontentloaded")
    page.wait_for_function("() => !!(window.Calc && typeof Calc.setState==='function')",
                           timeout=30000)
    page.wait_for_timeout(500)
    return page


def survey(b, Image):
    """Walk the whole inference menu. One page per entry -- a fresh page is the
    only reliable reset; closing the wizard sometimes leaves a stub expression."""
    os.makedirs(SHOTS, exist_ok=True)
    report = {"api": "v1.11", "menu_item": D.DIST_MENU_ITEM, "entries": {}}

    # --- the start screen itself -----------------------------------------
    page = new_page(b)
    rec = D.Recorder(page, Image)
    D.wizard_open(rec, page)
    start = page.evaluate(DUMP_JS)
    report["start_screen"] = start
    page.screenshot(path=os.path.join(SHOTS, "00_start_screen.png"))
    labels = [b_["text"] for b_ in start["buttons"] if b_["text"]]
    print("start screen buttons (%d):" % len(labels))
    for l in labels[:12]:
        print("   %r" % l.replace("\n", " "))
    page.close()

    # --- each entry -------------------------------------------------------
    for i, entry in enumerate(WIZARD_ENTRIES, start=1):
        page = new_page(b)
        rec = D.Recorder(page, Image)
        e = {"clicked": entry}
        try:
            D.wizard_open(rec, page)
            D.wizard_entry(rec, page, entry)
            page.wait_for_timeout(700)
            e["dom"] = page.evaluate(DUMP_JS)
            e["state"] = page.evaluate(
                "()=>Calc.getState().expressions.list.map(x=>x.latex||x.type)")
            shot = os.path.join(SHOTS, "%02d_%s.png" % (i, slug(entry)))
            page.screenshot(path=shot)
            e["shot"] = os.path.basename(shot)
            print("\n== %s" % entry)
            print("   fields: %d math, %d input | selects: %d | dropdowns: %d"
                  % (e["dom"]["mathfields"], len(e["dom"]["inputs"]),
                     len(e["dom"]["selects"]), len(e["dom"]["dropdowns"])))
            if e["dom"]["selects"]:
                for s in e["dom"]["selects"]:
                    print("   <select> options: %s" % s["options"])
            if e["dom"]["tables"]:
                print("   table: %s" % e["dom"]["tables"][0][:90])
            if e["dom"]["sections"]:
                print("   labels: %s" % e["dom"]["sections"][:8])

            # the Probability Distribution builder: enumerate the distributions
            if entry == "Probability Distribution":
                e["distributions"] = enumerate_distributions(rec, page, Image)
        except Exception as ex:
            e["error"] = str(ex)
            print("\n== %s\n   ERROR %s" % (entry, ex))
        report["entries"][entry] = e
        page.close()

    os.makedirs(DOCS, exist_ok=True)
    json.dump(report, open(MAP_OUT, "w", encoding="utf-8"), indent=1)
    print("\nwrote %s" % MAP_OUT)
    print("wrote %d screenshot(s) into docs/probe_shots\\" % (len(WIZARD_ENTRIES) + 1))
    return 0


def enumerate_distributions(rec, page, Image):
    """List every distribution the builder offers -- binomial, Poisson, normal,
    geometric... Chapter 5 needs two of them, later chapters need more."""
    got = {"how": None, "options": []}
    sel = page.locator("select").first
    if sel.count():
        got["how"] = "native <select>"
        got["options"] = page.evaluate(
            "()=>[...document.querySelector('select').options].map(o=>o.label||o.text)")
        got["select_cls"] = page.evaluate(
            "()=>document.querySelector('select').className")
    else:
        # a styled control: click it and read whatever list appears
        ctl = None
        for loc in (page.locator("[role=combobox]"),
                    page.locator("[class*=dropdown]"),
                    page.locator("[aria-haspopup]")):
            if loc.count():
                ctl = loc.first
                break
        if ctl is None:
            got["how"] = "NOT FOUND -- see the screenshot"
            return got
        got["how"] = "styled control: " + (ctl.get_attribute("class") or "")[:80]
        rec.click_el(ctl)
        page.wait_for_timeout(600)
        got["options"] = page.evaluate(
            r"""() => {
              const vis = (el) => { const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0; };
              const o = [];
              for (const el of document.querySelectorAll(
                    '[role=option],li,[class*=option],[class*=item]'))
                if (vis(el)) {
                  const t = (el.innerText || '').trim();
                  if (t && t.length < 60 && !o.includes(t)) o.push(t);
                }
              return o.slice(0, 40);
            }""")
        page.screenshot(path=os.path.join(SHOTS, "01b_distribution_dropdown.png"))
    print("   distributions (%s): %s" % (got["how"], got["options"]))
    return got


SMOKE = [("distmenu",    lambda r, p: D.dist_open(r, p)),
         ("distpick",    lambda r, p: D.dist_pick(r, p, "Binomial distribution")),
         ("distparam",   lambda r, p: D.dist_params(r, p, ["15", "0.1"])),
         ("distcreate",  lambda r, p: D.dist_create(r, p)),
         ("distregion",  lambda r, p: D.dist_region(r, p, "Inner")),
         ("distbounds",  lambda r, p: D.dist_bounds(r, p, ["1", "2"])),
         ("distsummary", lambda r, p: D.dist_summary(r, p))]


def smoke(b, Image):
    """The binomial path, verb by verb. n=15, p=0.1, Inner 1..2 -> 0.6101."""
    report = {"api": "v1.11", "steps": [], "dom": {}}
    page = new_page(b)
    rec = D.Recorder(page, Image)
    for name, fn in SMOKE:
        try:
            fn(rec, page)
            report["steps"].append({"verb": name, "ok": True})
            print("PASS  %s" % name)
        except Exception as e:
            report["steps"].append({"verb": name, "ok": False, "error": str(e)})
            print("FAIL  %-12s %s" % (name, e))
            break
        if name in ("distmenu", "distcreate"):
            report["dom"][name] = page.evaluate(DUMP_JS)
    report["dom"]["final"] = page.evaluate(DUMP_JS)
    report["api_ver"] = D.API_VER
    report["sections"] = page.evaluate(
        """() => [...document.querySelectorAll('.dcg-inference-footer_section-title')]
                  .map(e => e.innerText.trim())""")
    print("sections on the distribution (API %s): %s"
          % (D.API_VER, report["sections"] or "none"))
    report["state"] = page.evaluate(
        "()=>Calc.getState().expressions.list.map(e=>e.latex||e.type)")
    shot = "_probe_dist%s.png" % ("_" + API if API else "")
    page.screenshot(path=os.path.join(HERE, shot))
    page.close()
    os.makedirs(DOCS, exist_ok=True)
    json.dump(report, open(SMOKE_OUT, "w", encoding="utf-8"), indent=1)
    print("\nstate:", report["state"])
    print("wrote %s and %s" % (SMOKE_OUT, shot))
    return 0 if all(s["ok"] for s in report["steps"]) else 1


def main():
    try:
        from playwright.sync_api import sync_playwright
        from PIL import Image
    except ImportError:
        sys.exit("Run: pip install playwright pillow ; python -m playwright install chromium")
    if API:
        D.set_api_version(API)
        print("harness API: %s (default is v1.11)" % API)
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=not HEADED)
        rc = survey(b, Image) if SURVEY else smoke(b, Image)
        b.close()
    try:
        os.remove(os.path.join(HERE, "_probe_dist.html"))
    except OSError:
        pass
    return rc


if __name__ == "__main__":
    sys.exit(main())
