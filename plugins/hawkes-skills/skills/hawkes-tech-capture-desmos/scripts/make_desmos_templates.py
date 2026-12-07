r"""Build the ch2 Desmos CONSTRUCTION templates and hand them to you to save.

WHY
---
Three ch2 panels have no Desmos video because Desmos has no primitive for them:

    2.2.2  pie              no pie chart; no polar sector primitive
    2.2.5  clustered bars   two histograms OVERLAY; no offset/dodge control
    2.2.6  stacked bars     both bars draw from zero; no stacking control

All three statements are true of the BUILT-IN functions and stay true. But the
same was true of the stem-and-leaf, and a stem-and-leaf template got built
anyway. A bar is a polygon; a pie slice is a disc with an angle restriction.

WHY A SCRIPT INSTEAD OF "TYPE THESE IN"
---------------------------------------
Building the stem-and-leaf template by hand cost an evening: subscripts have to
be escaped with right-arrow, pasted LaTeX behaves differently from typed LaTeX,
and one paste landed in a folder title. Typing three more templates by hand is
the same evening three times.

This opens desmos.com in YOUR logged-in browser, pushes the whole graph in with
Calc.setState, and stops. You look at it and click Save. No typing, and the
expression list is identical every time.

USAGE
    python make_desmos_templates.py cluster
    python make_desmos_templates.py stack
    python make_desmos_templates.py pie
    python make_desmos_templates.py all      one after another

First run opens a login page - sign in to Desmos once and the profile is kept in
.desmos_profile\ (gitignored, same pattern as .posit_profile and
.minitab_profile).

AFTER SAVING each one, put its URL hash in TEMPLATE_LINKS at the bottom of this
file and in the panel text in build_ch02_otech.py, the way jhewb6grwq is wired
into the stem-and-leaf panels.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(HERE, ".desmos_profile")

# PLACEHOLDER DATA, NOT THE EXAMPLE'S.
#
# These first shipped preloaded with 2.2.5/2.2.6's freshmen-vs-sophomore counts
# and 2.2.2's housing counts, on the reasoning that a reader could then check the
# picture against the book. That is backwards: the panel sends a STUDENT to the
# template to build the chart the example asks for, so the template was handing
# them the finished answer before they touched anything.
#
# The placeholders use THREE categories where every one of those examples has
# four, so the opening picture cannot be mistaken for the answer, and pasting the
# real data visibly changes the chart -- which is also what makes the recordings
# worth watching.
#
# The stem-and-leaf template (jhewb6grwq) was never affected: its sample data
# belongs to no ch2 example.
# Generic names too: "Freshmen"/"Sophomores" ARE the example's groups,
# so a legend carrying them is as much of a giveaway as the counts were.
FRESH = [5, 8, 4]
SOPH = [7, 3, 6]
HOUSING = [5, 3, 2]


def folder(title):
    return {"type": "folder", "title": title}


def expr(latex, **kw):
    e = {"type": "expression", "latex": latex}
    e.update(kw)
    return e


def label(latex, text, **kw):
    # pointOpacity is a STRING. Desmos parses these style fields as latex, so a
    # numeric 0 raises "parse can only be called with strings" and aborts the
    # whole setState -- see the note on swatch().
    return expr(latex, label=text, showLabel=True, hidden=False,
                pointOpacity="0", **kw)


def note(text):
    return {"type": "text", "text": text}


def swatch(latex, text, color):
    """A legend entry: a visible dot in the series colour, labelled.

    Dr. Ali Everett's stacked template (0a5cvt705b) carries a legend and it is
    the one thing it has that a bare pair of polygons does not -- with two
    series and no legend a reader cannot tell which colour is which. Kept.
    """
    # pointSize as the NUMBER 18 is what silently broke the cluster and stack
    # templates: Desmos parses pointSize/pointOpacity/lineWidth as latex, so it
    # called parse(18) and threw "parse can only be called with strings, got 18
    # of type number". setState aborted, the bars never landed, and the graph
    # just looked blank -- no error anywhere in the UI, only in the console.
    # The pie has no legend dots, which is the only reason it escaped and sent
    # us hunting a rendering problem that did not exist.
    return expr(latex, label=text, showLabel=True, hidden=False,
                color=color, pointSize="18", labelOrientation="right")


def L(values):
    return r"\left[" + ",".join(str(v) for v in values) + r"\right]"


# ---------------------------------------------------------------- cluster ---
# A clustered bar is FOUR CORNERS, and Desmos's polygon BROADCASTS over lists:
# give it list-valued corners and it draws one polygon per element. So an entire
# series of bars is ONE expression, and it re-sizes itself to however many
# categories are pasted in. This is the whole trick, and it is why the panel's
# "Desmos cannot cluster" is true of histogram() and false of the calculator.
CLUSTER = [
    folder("data - paste your counts here"),
    expr(r"C=" + L(list(range(1, len(FRESH) + 1)))),
    expr(r"F_{1}=" + L(FRESH)),
    expr(r"F_{2}=" + L(SOPH)),
    folder("settings"),
    expr(r"w=0.35"),
    folder("bars - do not edit"),
    # NOT polygon(). Desmos gave the polygon form no colour swatch and no error
    # and drew nothing -- a plain typed polygon((1,0),(2,0),(2,5),(1,5)) behaved
    # the same way, so it was the primitive, not the data. A bar is a REGION,
    # and a two-sided inequality with a {y} restriction broadcasts over the
    # lists exactly as wanted. This is the form Dr. Ali Everett's stacked
    # template (0a5cvt705b) uses, and that one demonstrably renders.
    expr(r"C-w\le x\le C\left\{0\le y\le F_{1}\right\}", color="#2d70b3"),
    expr(r"C\le x\le C+w\left\{0\le y\le F_{2}\right\}", color="#388c46"),
    folder("labels"),
    label(r"\left(C-\frac{w}{2},F_{1}\right)", r"${F_1}"),
    label(r"\left(C+\frac{w}{2},F_{2}\right)", r"${F_2}"),
    folder("legend - rename these to your two groups"),
    # LEGEND HEIGHT IS DERIVED, NOT FIXED. A hard-coded y was sized against the
    # placeholder counts, so the moment the example's real (much larger) data
    # was pasted the bars grew straight through it. Anchoring to the tallest bar
    # keeps the legend clear for any dataset - which is the same self-sizing
    # principle the stem-and-leaf template runs on.
    swatch(r"\left(0.2,1.18\max\left(\operatorname{join}\left(F_{1},F_{2}\right)\right)\right)", "Group 1", "#2d70b3"),
    swatch(r"\left(0.2,1.06\max\left(\operatorname{join}\left(F_{1},F_{2}\right)\right)\right)", "Group 2", "#388c46"),
    note("C is one position per category. F_1 and F_2 are the two groups' "
         "counts, in the same order. Paste over them and the bars re-size "
         "themselves - there is nothing else to set. Category names go on as "
         "labelled points if you want them; w is the bar width."),
]

# ------------------------------------------------------------------ stack ---
# Same trick. The only difference is where the second bar STARTS: at F_1 rather
# than at 0, which is exactly the thing histogram() cannot be told to do.
STACK = [
    folder("data - paste your counts here"),
    expr(r"C=" + L(list(range(1, len(FRESH) + 1)))),
    expr(r"F_{1}=" + L(FRESH)),
    expr(r"F_{2}=" + L(SOPH)),
    folder("settings"),
    expr(r"w=0.4"),
    folder("bars - do not edit"),
    # Regions, not polygons -- see the note in CLUSTER. The second bar's y
    # restriction starts at F_1 instead of 0; that IS the stacking.
    expr(r"C-w\le x\le C+w\left\{0\le y\le F_{1}\right\}", color="#2d70b3"),
    expr(r"C-w\le x\le C+w\left\{F_{1}\le y\le F_{1}+F_{2}\right\}",
         color="#388c46"),
    folder("labels"),
    label(r"\left(C,\frac{F_{1}}{2}\right)", r"${F_1}"),
    label(r"\left(C,F_{1}+\frac{F_{2}}{2}\right)", r"${F_2}"),
    label(r"\left(C,F_{1}+F_{2}\right)", r"${F_1+F_2}"),
    folder("legend - rename these to your two groups"),
    # LEGEND HEIGHT IS DERIVED, NOT FIXED. A hard-coded y was sized against the
    # placeholder counts, so the moment the example's real (much larger) data
    # was pasted the bars grew straight through it. Anchoring to the tallest bar
    # keeps the legend clear for any dataset - which is the same self-sizing
    # principle the stem-and-leaf template runs on.
    swatch(r"\left(0.2,1.12\max\left(F_{1}+F_{2}\right)\right)", "Group 1", "#2d70b3"),
    swatch(r"\left(0.2,1.03\max\left(F_{1}+F_{2}\right)\right)", "Group 2", "#388c46"),
    note("Same data cells as the clustered template, so one dataset drives "
         "both. The ONLY difference is that the second bar starts at F_1 "
         "instead of at 0 - which is precisely what histogram() cannot be "
         "told to do, and why this needs building at all. The top label is "
         "the group total."),
]

# -------------------------------------------------------------------- pie ---
# A slice is the unit disc with an ANGLE RESTRICTION - no polygon, no sector
# primitive, no list of boundary points.
#
#   A(k) is the cumulative angle after k categories, so slice k spans
#   A(k-1) to A(k). arctan(y,x) is Desmos's two-argument arctangent and returns
#   -pi..pi, so it is wrapped with mod(.,2pi) to match A's 0..2pi.
#
# One expression per slice, which is the same shape as the stem-and-leaf
# template's L_1..L_20: a fixed pool of rows, and the ones past the end of the
# data are simply undefined and draw nothing.
PIE_SLICES = 10
PIE = [
    folder("data - paste your counts here"),
    expr(r"C=" + L(HOUSING)),
    folder("workings - do not edit"),
    expr(r"n=\operatorname{total}\left(C\right)"),
    expr(r"A\left(k\right)=\left\{k<1:0,2\pi\frac{\operatorname{total}"
         r"\left(C\left[1...k\right]\right)}{n}\right\}"),
    expr(r"g\left(x,y\right)=\operatorname{mod}\left(\arctan\left(y,x\right),2\pi\right)"),
    folder("slices"),
]
_PIE_COLORS = ["#c74440", "#2d70b3", "#388c46", "#6042a6", "#fa7e19",
               "#000000", "#c74440", "#2d70b3", "#388c46", "#6042a6"]
for k in range(1, PIE_SLICES + 1):
    PIE.append(expr(
        r"x^{2}+y^{2}\le1\left\{g\left(x,y\right)\ge A\left(%d\right)\right\}"
        r"\left\{g\left(x,y\right)<A\left(%d\right)\right\}" % (k - 1, k),
        color=_PIE_COLORS[k - 1]))
# A label's ${...} takes a DEFINED VARIABLE, not an arbitrary expression:
# ${100C[1]/n} shipped as the literal text "${100C[1]/n}%" on the graph. Each
# slice's percentage therefore gets its own named variable first.
PIE.append(folder("percentages - do not edit"))
for k in range(1, PIE_SLICES + 1):
    PIE.append(expr(r"p_{%d}=\frac{100C\left[%d\right]}{n}" % (k, k)))
PIE.append(folder("percentage labels"))
for k in range(1, PIE_SLICES + 1):
    mid = (r"\frac{A\left(%d\right)+A\left(%d\right)}{2}" % (k - 1, k))
    # Colour the label to MATCH ITS SLICE. Without an explicit colour Desmos
    # assigns from its own cycle in expression order, so the labels came out
    # offset from the wedges they name -- a red "25%" sitting on the blue slice.
    PIE.append(label(
        r"\left(0.62\cos\left(%s\right),0.62\sin\left(%s\right)\right)" % (mid, mid),
        r"${p_%d}%%" % k, color=_PIE_COLORS[k - 1]))

TEMPLATES = {"cluster": ("Clustered bar graph", CLUSTER, (-0.5, 4.5, -1.5, 12)),
             "stack":   ("Stacked bar graph",   STACK,   (-0.5, 4.5, -2, 16)),
             "pie":     ("Pie chart",           PIE,     (-1.4, 1.4, -1.2, 1.2))}


def state_for(name):
    title, items, vp = TEMPLATES[name]
    lst, fid = [], None
    for i, it in enumerate(items):
        it = dict(it)
        it["id"] = str(i + 1)
        if it["type"] == "folder":
            fid = it["id"]
        elif fid:
            it["folderId"] = fid
        lst.append(it)
    x0, x1, y0, y1 = vp
    return {"version": 11,
            "graph": {"viewport": {"xmin": x0, "xmax": x1,
                                   "ymin": y0, "ymax": y1}},
            "expressions": {"list": lst}}, title


def open_one(ctx, name):
    state, title = state_for(name)
    page = ctx.new_page()
    page.on("pageerror", lambda e: print("   [page error]", e))
    page.goto("https://www.desmos.com/calculator", wait_until="domcontentloaded")
    page.wait_for_function("()=>!!(window.Calc&&Calc.setState)", timeout=60000)
    page.wait_for_timeout(1200)
    page.evaluate("st=>Calc.setState(st,{allowUndo:false})", state)
    page.wait_for_timeout(1200)
    landed = page.evaluate(
        "()=>Calc.getExpressions().map(e=>e.latex||'').filter(s=>s).length")
    print("\n  %-8s %-24s %d expressions landed" % (name, title, landed))
    print("           Look at the graph. If it is right, click SAVE and name it")
    print("           '%s'. Then paste its URL back." % title)
    return page


def emit(which):
    """Write each template as a paste-into-the-console snippet.

    WHY THIS EXISTS: signing in to Desmos THROUGH GOOGLE fails in the automated
    browser -- Google refuses OAuth from an automation-controlled Chromium
    ("this browser or app may not be secure"). That is Google's check, not
    Desmos's, and there is no flag that satisfies it.

    So skip the automated browser for saving. desmos.com/calculator exposes its
    calculator as `Calc` on the page, so the whole graph can be pushed in from
    the browser you are ALREADY signed in to, with one paste.
    """
    out = []
    for name in which:
        state, title = state_for(name)
        p = os.path.join(HERE, "desmos_template_%s.js" % name)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write("// %s -- paste into the console on "
                     "https://www.desmos.com/calculator\n" % title)
            fh.write("// Then click Save and name it '%s'.\n" % title)
            fh.write("Calc.setState(%s, {allowUndo:false});\n"
                     % json.dumps(state))
        out.append((name, title, p))
        print("  %-8s -> %s" % (name, os.path.basename(p)))
    print("""
  HOW TO USE, per template:
    1. open https://www.desmos.com/calculator in YOUR normal browser
       (the one you are signed in to)
    2. press F12, click Console
    3. if it warns about pasting, type   allow pasting   and press Enter
    4. paste the whole contents of the .js file, press Enter
    5. the graph appears -- check it, then click Save
""")
    return out


def main():
    which = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not which:
        # No arguments means ALL, not "print the usage and quit". The bat is
        # double-clicked and passes nothing, so exiting with the docstring made
        # a normal run look like a failure.
        which = ["all"]
        print("no template named -- building all three")
    if which == ["all"]:
        which = ["cluster", "stack", "pie"]
    bad = [w for w in which if w not in TEMPLATES]
    if bad:
        sys.exit("unknown template(s): %s -- choose from %s"
                 % (", ".join(bad), ", ".join(TEMPLATES)))

    # --emit is the DEFAULT now: saving from the automated browser needs a
    # Google sign-in that Google refuses from automation. --open keeps the old
    # behaviour for anyone signed in to Desmos with an email/password account,
    # which is not subject to that check.
    if "--open" not in sys.argv:
        emit(which)
        return

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE, headless=False, viewport={"width": 1280, "height": 760})
        pages = [open_one(ctx, w) for w in which]
        print("\n" + "=" * 70)
        print("  %d tab(s) open. Save each one, then press Enter here to close."
              % len(pages))
        print("=" * 70)
        input()
        ctx.close()


# Fill these in as you save each template, then wire them into the panels in
# build_ch02_otech.py exactly the way jhewb6grwq is wired into the stem panels.
TEMPLATE_LINKS = {
    # Company-account copies the panels link (OT walk 2.2, F68, 2026-12-07);
    # the personal-account originals are retired.
    "stemleaf": "jhewb6grwq",   # 2.3.3 / 2.3.4 / 2.3.5
    "cluster":  "fsdgcqcbux",   # 2.2.5
    "stack":    "z1obo72rvx",   # 2.2.6
    "pie":      "dpkkifdtyf",   # 2.2.2
}

# THE SAVED VIEWPORT IS PART OF THE GRAPH. All three were first saved after
# being panned around during review, so the stacked one opened at y 18..23 with
# its bars running 0..39 - a band across the middle and no baseline. Whoever
# re-saves a template must reset the view first:
#
#   cluster  Calc.setMathBounds({left:-0.5,right:5.5,bottom:-3,top:30})
#   stack    Calc.setMathBounds({left:-0.5,right:5.5,bottom:-4,top:45})
#   pie      Calc.setMathBounds({left:-1.4,right:1.4,bottom:-1.2,top:1.2})
#
# A recording pins its own view with the `bounds` action, so this matters for
# the STUDENT following the link, not for the video.

if __name__ == "__main__":
    main()
