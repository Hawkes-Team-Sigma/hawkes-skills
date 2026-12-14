#!/usr/bin/env python3
r"""Display check of OT widgets: every tool panel at 740, 375 and 320 px and at 200% zoom.

    python display_check.py <run folder> 11.2.1 [11.2.2 ...]
    python display_check.py <run folder> --file <widget.html> [...]

Run by the main session after prep_ot_walk.py and before Phase A (OT walk 11.2.1 T3).
Reads the frozen copies under <run folder>/widgets/ when they exist, else the live files.
For each widget and width it opens every panel (#ottab-<k>) and records:
  - horizontal overflow (page scrollWidth > clientWidth, and the first elements past the edge)
  - notes (div.warn) that are not at the top of the panel (an Important! note is a p.warn
    and is placed by check_ot_drift.py enotepos, so it is not counted here; walk 4.6 T1)
  - method toggles (.mttab) shown, which one is selected, which view (.mtview) is shown
  - Desmos video size and its control buttons
  - console errors on load
  - Tab order: the first 8 stops after the panel's tab chip
and saves a screenshot of each panel to <run folder>/walk/<ex>/display/<k>_<width>.png.
200% zoom = a 370 px CSS viewport at device scale 2 (what a 740 px frame shows at 200%).
Writes <run folder>/walk/<ex>/display/display.md and .json; reviewers read these for
checks 7 and 14 and report only what they show (never "looks fine" without them).
Needs Playwright with Edge (channel="msedge").
"""
import glob, json, os, pathlib, re, sys

TOOLS = ("xl", "ds", "mt", "r", "rg", "sp", "jmp", "hk")
OT = r"C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies"
SIZES = [("740", 740, 1), ("375", 375, 1), ("320", 320, 1), ("zoom200", 370, 2)]

JS = r"""(k)=>{const p=document.getElementById('otpan-'+k); if(!p) return null;
 const d=document.documentElement;
 const over=[...p.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();
   return r.width&&(r.right>d.clientWidth+1||r.left<-1)}).map(e=>e.tagName.toLowerCase()+(e.className?'.'+String(e.className).split(' ')[0]:'')).slice(0,5);
 const warnsBelow=[...p.querySelectorAll('div.warn')].filter(w=>!w.classList.contains('top')).length;
 const tabs=[...p.querySelectorAll('.mttab')].map(t=>t.textContent.trim()+(t.getAttribute('aria-selected')==='true'?'*':''));
 const shown=[...p.querySelectorAll('.mtview')].filter(v=>getComputedStyle(v).display!=='none').map(v=>v.getAttribute('data-mtview'));
 const v=p.querySelector('video');
 const imgs=[...p.querySelectorAll('img')].filter(i=>i.offsetParent).map(i=>Math.round(i.getBoundingClientRect().width));
 return {scrollW:d.scrollWidth, clientW:d.clientWidth, overflow:over, warnsBelow, toggles:tabs, shown,
   video: v?[v.clientWidth,v.clientHeight]:null,
   vctl:[...p.querySelectorAll('.vctl button')].map(b=>b.textContent.trim()),
   imgWidths:imgs, hidden:p.getAttribute('aria-hidden')}}"""

ACTIVE = r"""()=>{const a=document.activeElement; if(!a) return '';
 const t=(a.getAttribute('aria-label')||a.textContent||'').trim().replace(/\s+/g,' ').slice(0,30);
 return a.tagName.toLowerCase()+(a.id?'#'+a.id:'')+' '+t}"""


def find_widget(run, ex):
    frozen = glob.glob(os.path.join(run, "widgets", "Example_%s_other_technologies*.html" % ex))
    if frozen:
        return frozen[0]
    ch = "ch%02d" % int(ex.split(".")[0])
    live = glob.glob(os.path.join(OT, ch, "Example_%s_other_technologies*.html" % ex))
    return live[0] if live else None


def problems(r, size):
    out = []
    if r is None:
        return ["panel missing"]
    if r["scrollW"] > r["clientW"] + 1:
        out.append("page scrolls sideways (%d > %d)" % (r["scrollW"], r["clientW"]))
    if r["overflow"]:
        out.append("past the edge: " + ", ".join(r["overflow"]))
    if r["warnsBelow"]:
        out.append("%d note(s) not at the top" % r["warnsBelow"])
    if r["toggles"] and not any(t.endswith("*") for t in r["toggles"]):
        out.append("no toggle selected")
    if r["toggles"] and len(r["shown"]) != 1:
        out.append("views shown: %s" % (r["shown"] or "none"))
    return out


def run_one(pw, path, outdir):
    from_uri = pathlib.Path(path).resolve().as_uri()
    res = {}
    b = pw.chromium.launch(channel="msedge")
    for name, w, scale in SIZES:
        ctx = b.new_context(viewport={"width": w, "height": 1400}, device_scale_factor=scale)
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m, errs=errs: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e, errs=errs: errs.append(str(e)))
        pg.goto(from_uri)
        pg.wait_for_timeout(1200)
        for k in TOOLS:
            tab = pg.locator("#ottab-" + k)
            if not tab.count():
                continue
            tab.click()
            pg.wait_for_timeout(400)
            r = pg.evaluate(JS, k)
            order = []
            if name in ("740", "320"):
                tab.focus()
                for _ in range(8):
                    pg.keyboard.press("Tab")
                    order.append(pg.evaluate(ACTIVE))
                tab.click()
                pg.wait_for_timeout(200)
            pan = pg.locator("#otpan-" + k)
            if pan.count():
                pan.screenshot(path=str(outdir / ("%s_%s.png" % (k, name))))
            res["%s@%s" % (k, name)] = {"measure": r, "problems": problems(r, name), "tab_order": order}
        res["errors@" + name] = errs
        ctx.close()
    b.close()
    return res


def write_report(ex, path, res, outdir):
    (outdir / "display.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    L = ["# Display check, Example %s" % ex, "", "Widget: `%s`" % path,
         "Sizes: 740, 375, 320 px and 200% zoom (370 px CSS at scale 2). Screenshots: `<tool>_<size>.png` here.", ""]
    L += ["| Tool | Size | Problems | Toggles (selected *) | Shown view |", "|---|---|---|---|---|"]
    n = 0
    for key, v in res.items():
        if key.startswith("errors@"):
            continue
        k, size = key.split("@")
        m = v["measure"] or {}
        if v["problems"]:
            n += 1
        L.append("| %s | %s | %s | %s | %s |" % (k, size, "; ".join(v["problems"]) or "none",
                 " / ".join(m.get("toggles") or []) or "-", ", ".join(m.get("shown") or []) or "-"))
    L += ["", "## Console errors", ""]
    for key, v in res.items():
        if key.startswith("errors@"):
            L.append("- %s: %s" % (key[7:], "; ".join(v) if v else "none"))
    L += ["", "## Tab order (8 stops after each tool chip)", ""]
    for key, v in res.items():
        if not key.startswith("errors@") and v["tab_order"]:
            L.append("- **%s**: %s" % (key, " -> ".join(v["tab_order"])))
    (outdir / "display.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return n


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    run = os.path.abspath(argv[1])
    items = []
    args = argv[2:]
    i = 0
    while i < len(args):
        if args[i] == "--file":
            p = args[i + 1]
            m = re.search(r"Example_([\d.]+)_", os.path.basename(p))
            items.append((m.group(1) if m else os.path.basename(p), p))
            i += 2
        else:
            p = find_widget(run, args[i])
            if not p:
                print("no widget for", args[i])
            else:
                items.append((args[i], p))
            i += 1
    from playwright.sync_api import sync_playwright
    total = 0
    with sync_playwright() as pw:
        for ex, path in items:
            outdir = pathlib.Path(run) / "walk" / ex / "display"
            outdir.mkdir(parents=True, exist_ok=True)
            n = write_report(ex, path, run_one(pw, path, outdir), outdir)
            total += n
            print("%s: %d panel/size row(s) with problems -> %s" % (ex, n, outdir / "display.md"))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
