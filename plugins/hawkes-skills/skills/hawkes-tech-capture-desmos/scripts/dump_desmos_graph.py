r"""Print the expression list of ANY saved Desmos graph.

WHY
---
Before a saved graph can be used as a template we have to know its shape: which
variable holds the data a student pastes, what is machinery, whether folders are
collapsed, and whether it sizes itself or has hand-set ranges. That is exactly
what had to be worked out by hand, screenshot by screenshot, for the
stem-and-leaf template.

It is one call: open the graph, read Calc.getState(). Same technique as the
recorder's loadgraph action - fetching saved-work.desmos.com directly is a CORS
wall, driving desmos.com in a real page is not.

USAGE
    python dump_desmos_graph.py 0a5cvt705b
    python dump_desmos_graph.py mdemasecpk --json

Prints, in graph order: folders, every expression's id and latex, which are
sliders, and anything that looks like a paste target (a literal list).
"""
import json, re, sys

HASH_RE = re.compile(r"[0-9a-z]{10}$")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    hashes = []
    for a in args:
        h = a.rstrip("/").rsplit("/", 1)[-1]
        if not HASH_RE.match(h):
            sys.exit("that does not look like a Desmos graph hash: %r" % h)
        hashes.append(h)
    as_json = "--json" in sys.argv
    # Several graphs in ONE run: identifying which saved URL is which template
    # otherwise costs a browser launch each, and the whole point of the dumper
    # is not having to guess.
    for i, h in enumerate(hashes):
        if i:
            print("\n" + "=" * 70)
        dump_one(h, as_json)


def dump_one(h, as_json):

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page(viewport={"width": 1280, "height": 760})
        page.goto("https://www.desmos.com/calculator/" + h,
                  wait_until="domcontentloaded", timeout=60000)
        page.wait_for_function("()=>!!(window.Calc&&Calc.getState)", timeout=60000)
        page.wait_for_timeout(2500)
        st = page.evaluate("()=>Calc.getState()")
        title = page.title()
        b.close()

    if as_json:
        print(json.dumps(st, indent=2))
        return

    lst = st["expressions"]["list"]
    print("\n%s" % title)
    print("https://www.desmos.com/calculator/%s" % h)
    vp = st.get("graph", {}).get("viewport", {})
    if vp:
        print("viewport: x %s..%s   y %s..%s"
              % (vp.get("xmin"), vp.get("xmax"), vp.get("ymin"), vp.get("ymax")))
    print("%d entries\n" % len(lst))

    folders = {e["id"]: e.get("title", "") for e in lst if e.get("type") == "folder"}
    pastable = []
    for e in lst:
        t = e.get("type")
        if t == "folder":
            print("\n[FOLDER] %s%s"
                  % (e.get("title", "(untitled)"),
                     "   (COLLAPSED)" if e.get("collapsed") else ""))
            continue
        if t == "text":
            print("    \"%s\"" % (e.get("text", "")[:70]))
            continue
        if t == "table":
            cols = ", ".join(c.get("latex", "?") for c in e.get("columns", []))
            print("    id=%-4s TABLE  columns: %s" % (e.get("id"), cols))
            continue
        lat = e.get("latex", "")
        marks = []
        if e.get("slider", {}).get("hardMin") or e.get("sliderBounds"):
            marks.append("slider")
        if e.get("vizProps"):
            marks.append("vizProps=%s" % json.dumps(e["vizProps"]))
        # a literal list on the right of "=" is what a student would paste over
        if re.match(r"^[A-Za-z](_\{?\w+\}?)?=\\left\[[-0-9.,\s]+\\right\]$", lat):
            marks.append("<-- PASTE TARGET")
            pastable.append((e.get("id"), lat))
        print("    id=%-4s %s%s"
              % (e.get("id"), lat[:96] + ("..." if len(lat) > 96 else ""),
                 ("   " + " ".join(marks)) if marks else ""))

    print("\n" + "-" * 68)
    if pastable:
        print("Literal data lists (candidate paste targets):")
        for i, lat in pastable:
            print("   id=%-4s %s" % (i, lat[:88]))
        print("\nDrive one with:  setexpr:<name>=\\left[...\\right]")
    else:
        print("No literal list found - the data may live in a TABLE, which the")
        print("recorder fills with additem:table / cell: rather than setexpr.")


if __name__ == "__main__":
    main()
