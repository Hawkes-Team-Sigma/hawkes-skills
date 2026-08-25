r"""Find out HOW Desmos represents a histogram's Count / Relative / Density mode.

WHY THIS EXISTS
---------------
BEG4 2.3.2 is 2.3.1 with the Relative option on. It sat parked as zz_ with the
note "THE VOCABULARY CANNOT REACH THE OPTION" because Relative is a click on the
expression line and nobody had a selector for the toggle.

The obvious fix was to set it in state instead of clicking. That failed: after
typing histogram(L,2) the expression object carries only

    ['type', 'id', 'color', 'latex']

and an added `histogramMode` key is silently dropped by setState. So either the
property has a different name, or it only materialises once the option has been
touched, or v1.11 does not expose it at all.

Rather than guess a fourth name, this probe asks the ONE question that settles
it: what changes in the state when a human clicks the toggle?

Per CAPTURE_PLAYBOOK.md: probe once, write the answer down, never re-derive.

USAGE
    python probe_histmode.py            # v1.11, the recording default
    python probe_histmode.py --api v1.12

A browser opens with histogram(L,2) already entered. Click the expression line's
settings and switch it to Relative, then come back to the console and press
Enter. The script prints what changed.
"""
import json, os, sys

API_KEY = os.environ.get("DESMOS_API_KEY", "dcb31709b452b1cf9dc26972add0fda6")
API_VER = "v1.11"
if "--api" in sys.argv:
    API_VER = sys.argv[sys.argv.index("--api") + 1]

# SINGLE braces: this template is filled with str.replace, NOT str.format.
# Written first with {{ }} escapes out of format-habit, which left literal
# doubled braces in the page -- invalid JS, so window.Calc was never assigned and
# the probe timed out for 30s on wait_for_function with no clue why.
HTML = """<!doctype html><html><head><meta charset="utf-8">
<script src="https://www.desmos.com/api/__VER__/calculator.js?apiKey=__KEY__"></script>
<style>html,body,#c{margin:0;padding:0;width:100%;height:100%}</style>
</head><body><div id="c"></div><script>
var Calc = Desmos.GraphingCalculator(document.getElementById('c'));
Calc.setExpression({id:'L', latex:'L=[1.95,1.95,1.95,3.95,3.95,3.95,5.95,5.95,'
  + '5.95,5.95,7.95,7.95,9.95,9.95,9.95,9.95,11.95,11.95]'});
Calc.setExpression({id:'H', latex:'\\\\operatorname{histogram}(L,2)'});
window.Calc = Calc;
window.addEventListener('error', function(e){
  document.title = 'PAGE ERROR: ' + e.message; });
</script></body></html>"""


def dump(page, label):
    st = page.evaluate("()=>Calc.getState()")
    ex = [e for e in st["expressions"]["list"] if "histogram" in (e.get("latex") or "")]
    print("\n--- %s ---" % label)
    print("histogram expression object:")
    print(json.dumps(ex[0] if ex else None, indent=2, sort_keys=True))
    return ex[0] if ex else {}


def main():
    from playwright.sync_api import sync_playwright
    import tempfile
    stage = tempfile.mkdtemp(prefix="probe_hist_")
    path = os.path.join(stage, "probe.html")
    open(path, "w", encoding="utf-8").write(
        HTML.replace("__VER__", API_VER).replace("__KEY__", API_KEY))

    with sync_playwright() as p:
        b = p.chromium.launch(headless=False)
        page = b.new_page(viewport={"width": 1180, "height": 620})
        page.on("console", lambda m: print("  [page %s] %s" % (m.type, m.text)))
        page.on("pageerror", lambda e: print("  [page error] %s" % e))
        page.goto("file:///" + path.replace("\\", "/"), wait_until="domcontentloaded")
        try:
            page.wait_for_function("()=>!!(window.Calc && Calc.getState)",
                                   timeout=30000)
        except Exception:
            sys.exit("Calculator never loaded. Page title says: %r\n"
                     "If that names a PAGE ERROR the harness JS is broken; if it "
                     "is blank the Desmos script did not fetch (offline, or a "
                     "bad --api version)." % page.title())
        page.wait_for_timeout(1500)

        before = dump(page, "BEFORE (Count, as typed)")

        print("\n" + "=" * 68)
        print("  In the browser: open the histogram expression's options and")
        print("  switch it to RELATIVE. Then come back here and press Enter.")
        print("=" * 68)
        input()

        after = dump(page, "AFTER (you clicked Relative)")

        print("\n--- WHAT CHANGED ---")
        keys = set(before) | set(after)
        diff = {k: (before.get(k), after.get(k))
                for k in sorted(keys) if before.get(k) != after.get(k)}
        if diff:
            for k, (b0, a0) in diff.items():
                print("  %s :  %r  ->  %r" % (k, b0, a0))
            print("\nUse that key/value in the histmode action in "
                  "desmos_live_shots.py, and WRITE IT INTO the docstring so the "
                  "next person does not probe again.")
        else:
            print("  NOTHING in the expression object changed.")
            print("  The mode is then not part of expression state in %s -- it "
                  "lives in the UI only." % API_VER)
            print("  Next things to try, in order:")
            print("    1. re-run with --api v1.12 (newer builds expose more)")
            print("    2. check whether the latex itself changed (printed above)")
            print("    3. if neither: re-park 2.3.2 and say in the panel that the")
            print("       toggle cannot be automated, rather than shipping a")
            print("       Count histogram labelled Relative.")

        print("\nFull state written to probe_histmode_after.json")
        open("probe_histmode_after.json", "w", encoding="utf-8").write(
            json.dumps(page.evaluate("()=>Calc.getState()"), indent=2))
        b.close()


if __name__ == "__main__":
    main()
