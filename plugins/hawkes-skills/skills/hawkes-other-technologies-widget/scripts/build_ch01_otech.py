#!/usr/bin/env python3
"""
build_ch01_otech.py -- the chapter 1 Other Technologies widgets (BEG4).

    python build_ch01_otech.py

ONE EXAMPLE SO FAR: 1.3.3, "a simple random sample of 10 retail stores from the 325
retail stores". The stores are numbered 1 to 325 and the book's TI method is
randIntNoRep(1,325,10): 10 DIFFERENT IDs. Started 2026-10-29.

WHAT IS DIFFERENT ABOUT THIS EXAMPLE
------------------------------------
1. There is no answer to round. The result is a random list, so every panel's
   Result line says what the student gets (10 different IDs from 1 to 325), and each
   picture's description names the IDs that picture shows. The rounding auditor has
   no formula to recompute here; this widget is outside its scope.
2. NO REPEATS is the whole point. Several tools' everyday random-integer functions
   (Excel RANDBETWEEN, Minitab Integer, JMP Random Integer, Rguroo Uniform) can draw
   the same ID twice, which is not a simple random sample of 10 stores. Every panel
   uses a method that samples WITHOUT replacement; the Function Finder's generic
   Random Samples cards are not copied for that reason.
3. The panel uses the procedure the example's own steps describe: number the
   population, let technology pick the IDs, match the IDs to the stores.

The page shell (chips, panels, Sources, script) is chapter 4's renderer, reused as
it stands: ot_a11y.tablist() adds the whole accessibility layer on the way out.
"""
import base64
import io
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import ot_a11y                    # noqa: E402
import ot_sources as SRC          # noqa: E402
from ot_spoken import say_code    # noqa: E402  (formulas spelled out for a screen reader)
import build_ch04_otech as B4     # noqa: E402  (shots, toggle, video, script)
from hk_availability import hkavail  # noqa: E402

OUT = os.path.abspath(os.path.join(_HERE, "..", "ch01"))

EX = dict(slug="ex_1_3_3", num="1.3.3", lo=1, hi=325, n=10)


def kbd(s):
    return B4.kbd(s)


def esc(s):
    return B4.esc(s)


def result_line():
    return ("Result: %d different store ID numbers from %d to %d. "
            "Each run gives a new sample, so your list will differ."
            % (EX["n"], EX["lo"], EX["hi"]))


# ------------------------------------------------------------------ the panels
# Each returns dict(lead, steps, result, refs) like every other chapter's tools.

def desmos(e):
    """Two methods (author, 2026-10-29), each with its own live recording
    (desmos_live_ch01.csv: ex_1_3_3_m1 and ex_1_3_3 = Method 2). Tested live that day:
    L.random(k) repeats ([1...5].random(5) gave 4, 2, 4, 4, 3) and shuffle never did; a NEW
    line P.random(1) draws one more ID and leaves the earlier lines unchanged. The Desmos
    Random help page says neither, so these are observations, not vendor statements."""
    first = ("In an expression line, enter %s to list the store IDs 1 to %d."
             % (kbd("P=[1...%d]" % e["hi"]), e["hi"]))
    m1 = [first,
          "In the next line, enter %s. Desmos draws %d IDs from P, and an ID can repeat."
          % (kbd("S=P.random(%d)" % e["n"]), e["n"]),
          "If one appears twice, ignore the repeat and generate another number: in a new line "
          "enter %s. The IDs in line 2 stay the same. Repeat until you have %d different IDs."
          % (kbd("N=P.random(1)"), e["n"])]
    m2 = [first,
          "In the next line, enter %s. <b>shuffle</b> puts the IDs in random order and %s "
          "keeps the first %d, so no ID repeats."
          % (kbd("S=shuffle(P)[1...%d]" % e["n"]), kbd("[1...%d]" % e["n"]), e["n"]),
          "To draw a new sample, click the <b>Randomize</b> icon at the top of the expression "
          "list."]
    return dict(
        lead="Method 1 samples with replacement, so an ID can repeat. Method 2 samples "
             "without replacement.",
        blocks=[("Method 1: with replacement (random)", m1),
                ("Method 2: without replacement (shuffle)", m2)],
        result=result_line(), refs=["desmos_random_help"])


def rlang(e):
    """Two methods, as the other tools (author, 2026-10-29). Pictures: r_capture.py with
    r_ch01.csv (slugs ex_1_3_3_m1 / _m2); the console text is saved beside each."""
    c1 = "sample(%d:%d, %d, replace = TRUE)" % (e["lo"], e["hi"], e["n"])
    c2 = "sample(%d:%d, %d)" % (e["lo"], e["hi"], e["n"])
    m1 = ["At the console, type %s and press %s. R prints %d IDs." % (kbd(c1), kbd("Enter"), e["n"]),
          "An ID can repeat. If one appears twice, ignore the repeat and generate another "
          "number with %s, until you have %d different IDs."
          % (kbd("sample(%d:%d, 1)" % (e["lo"], e["hi"])), e["n"])]
    m2 = ["At the console, type %s and press %s. R prints %d different IDs; run it again "
          "for a new sample." % (kbd(c2), kbd("Enter"), e["n"])]
    return dict(
        lead="<b>sample</b> draws without replacement unless you add "
             "<b>replace = TRUE</b>.",
        blocks=[("Method 1: with replacement", m1), ("Method 2: without replacement", m2)],
        result=result_line(), refs=["r_sample"])


def hawkes(e):
    return dict(
        lead=None,
        steps=[
            "In the Hawkes Statistics Calculator, choose <b>Data Tools &rsaquo; Random Samples</b>.",
            "Enter <b>Smallest value</b> = %s, <b>Largest value</b> = %s and "
            "<b>Sample size</b> = %s." % (kbd(str(e["lo"])), kbd(str(e["hi"])), kbd(str(e["n"]))),
            "Leave <b>Values</b> at <b>Whole numbers</b>, <b>Sampling</b> at <b>Without "
            "replacement</b> and <b>Order</b> at <b>In the order drawn</b>.",
            "Click %s and read the %d IDs under <b>Random Sample</b>. Click %s again for a "
            "new sample." % (kbd("Generate"), e["n"], kbd("Generate")),
        ],
        result=result_line(), refs=[])


# Filled once the vendor-documentation check is done (2026-10-29).
def _pending(tool):
    def f(e):
        return dict(lead=None, steps=["(%s steps pending.)" % tool], result=result_line(), refs=[])
    return f


def excel(e):
    """Two methods, author's decision 2026-10-29: students learn sampling WITH
    replacement (RANDBETWEEN plus the book's keep-going rule from the 1.3.3 Note)
    and WITHOUT replacement (TAKE, SORTBY, RANDARRAY)."""
    f1 = "=RANDBETWEEN(%d,%d)" % (e["lo"], e["hi"])
    f2 = "=TAKE(SORTBY(SEQUENCE(%d),RANDARRAY(%d)),%d)" % (e["hi"], e["hi"], e["n"])
    last = 1 + e["n"]
    m1 = [
        "In A1 type %s. In A2 type %s; %d is the smallest ID and %d the largest."
        % (kbd("Store ID"), kbd(f1), e["lo"], e["hi"]),
        "Drag the fill handle of A2 down to A%d for %d IDs." % (last, e["n"]),
        "RANDBETWEEN can repeat an ID. If one appears twice, drag the fill handle down "
        "one more row. Excel then draws new numbers in every cell, so read the list again "
        "from A2, skipping any repeat, until you have %d different IDs." % e["n"],
    ]
    m2 = [
        "In A1 type %s. In A2 type %s and press %s." % (kbd("Store ID"), kbd(f2), kbd("Enter")),
        "SEQUENCE(%d) lists the IDs 1 to %d, SORTBY with RANDARRAY puts them in random "
        "order, and TAKE keeps the first %d, so A2 to A%d fill with %d different IDs."
        % (e["hi"], e["hi"], e["n"], last, e["n"]),
        "Press %s for a new sample." % kbd("F9"),
    ]
    return dict(
        lead="Method 1 samples with replacement, so an ID can repeat. Method 2 samples "
             "without replacement.",
        blocks=[("Method 1: with replacement (RANDBETWEEN)", m1),
                ("Method 2: without replacement (TAKE, SORTBY, RANDARRAY)", m2)],
        result=result_line(), refs=["excel_randbetween", "excel_sortby", "excel_take"])


def minitab(e):
    """Two methods, as Excel (author, 2026-10-29). Both dialogs confirmed by the author
    in Minitab web the same day from her screenshots:
      Method 1  Calc > Random Data, Distribution Integer (Number of rows of data to
                generate, Store in column(s), Minimum value, Maximum value). Her test,
                1 to 5 for 5 rows, gave 4, 5, 1, 5, 4: it repeats.
      Method 2  Calc > Sample From Columns with Sample with replacement UNCHECKED.
                Minitab: 'each row can be in the sample only one time.' In the WEB app
                Sample From Columns sits on the Calc menu itself (probed 2026-10-29,
                minitab_random_map.txt); the desktop help files it under Random Data.
    Method 2 needs the IDs in a column first: Calc > Make Patterned Data > Simple Set
    of Numbers (labels confirmed by the author in Minitab web, 2026-10-29).
    Pictures: minitab_random_ch01.py."""
    m1 = [
        "Choose <b>Calc &rsaquo; Random Data</b> and set <b>Distribution</b> to <b>Integer</b>.",
        "Enter <b>Number of rows of data to generate</b> = %s, <b>Store in column(s)</b> = %s, "
        "<b>Minimum value</b> = %s and <b>Maximum value</b> = %s, then click %s."
        % (kbd(str(e["n"])), kbd("C1"), kbd(str(e["lo"])), kbd(str(e["hi"])), kbd("OK")),
        "If an ID repeats, ignore it and run <b>Random Data</b> again for %s row in the next "
        "empty column (%s, then %s) until you have %d different IDs."
        % (kbd("1"), kbd("C2"), kbd("C3"), e["n"]),
    ]
    m2 = [
        "Choose <b>Calc &rsaquo; Make Patterned Data &rsaquo; Simple Set of Numbers</b>. Enter "
        "<b>Store patterned data in</b> = %s, <b>From first value</b> = %s, <b>To last value</b> = %s "
        "and <b>In steps of</b> = %s, and click %s."
        % (kbd("C1"), kbd(str(e["lo"])), kbd(str(e["hi"])), kbd("1"), kbd("OK")),
        "Choose <b>Calc &rsaquo; Sample From Columns</b>. Enter "
        "<b>Number of rows to sample</b> = %s, <b>From columns</b> = %s and "
        "<b>Store samples in</b> = %s." % (kbd(str(e["n"])), kbd("C1"), kbd("C2")),
        "Leave <b>Sample with replacement</b> unchecked and click %s. C2 lists %d different IDs."
        % (kbd("OK"), e["n"]),
    ]
    return dict(
        lead="Method 1 samples with replacement, so an ID can repeat. Method 2 samples "
             "without replacement.",
        blocks=[("Method 1: with replacement (Integer)", m1),
                ("Method 2: without replacement (Sample From Columns)", m2)],
        result=result_line(), refs=["minitab_sample_columns"])


def id_list_block(e):
    """The store IDs, folded away, one per line, with a Copy button (the chapter 2/3
    'Raw data' block, author 2026-10-29). The text goes in data-copy because the
    chapter 7 widget script this page uses copies that attribute."""
    ids = [str(i) for i in range(e["lo"], e["hi"] + 1)]
    return ('<details class="rawdata"><summary>Open for the %d store IDs</summary>'
            '<div class="rawhd">One ID per line&mdash;paste straight down a column.'
            '<button type="button" class="copybtn" data-copy="%s">Copy %d IDs</button></div>'
            '<pre class="rawvals">%s</pre></details>'
            % (len(ids), "&#10;".join(ids), len(ids), "\n".join(ids)))


def rguroo(e):
    """Random Selection samples from a DATASET, so the IDs are pasted into a new one
    first (worked out live 2026-10-29; see rguroo_auto/rguroo_random_ch01.py: an empty
    grid does not save, Transform cannot add rows, a pasted column does). Both methods
    are the Replace choice in the same dialog. Pictures: rguroo_random_ch01.py."""
    setup = [
        "Choose <b>Data &rsaquo; Data Import &rsaquo; Create New Dataset</b>. Enter "
        "<b>No. of Rows</b> = %s and <b>No. of Columns</b> = %s, and click %s."
        % (kbd(str(e["hi"])), kbd("1"), kbd("Create Dataset")),
        "Copy the store IDs above, click the first cell under <b>Var1</b>, press %s, then "
        "type %s beside <b>Save As...</b> and click it." % (kbd("Ctrl+V"), kbd("StoreIDs")),
        "Choose <b>Probability-Simulation &rsaquo; Probability &rsaquo; Random Selection</b>. "
        "Select <b>Dataset</b> = %s and enter <b>Sample Size</b> = %s."
        % (kbd("StoreIDs"), kbd(str(e["n"]))),
    ]
    m1 = ["Select <b>Replace</b> = <b>With</b> and click <b>Preview</b>. Var1 lists %d IDs."
          % e["n"],
          "If an ID repeats, ignore it: set <b>Sample Size</b> = %s, change the <b>Seed</b> and "
          "click <b>Preview</b> until you have %d different IDs." % (kbd("1"), e["n"])]
    m2 = ["Select <b>Replace</b> = <b>Without</b> and click <b>Preview</b>. Var1 lists %d "
          "different IDs." % e["n"]]
    return dict(
        lead="Random Selection samples from a dataset, so first put the store IDs in one. "
             "Its <b>Replace</b> choice decides whether an ID can repeat.",
        pre=id_list_block(e),
        blocks=[("Set up the store IDs", setup),
                ("Method 1: with replacement", m1),
                ("Method 2: without replacement", m2)],
        result=result_line(), refs=["rguroo_create_dataset", "rguroo_random_selection"])


def spss(e):
    """Two methods, tested and captured live 2026-10-29 (spss_random_test_ch01.py,
    spss_random_ch01.py). IBM lists no random-integer function, so Method 1 truncates
    RV.UNIFORM; Method 2 is Select Cases, which IBM documents as without replacement.
    Both work on the pasted ID column (a paste of 1..325 fills VAR00001, verified)."""
    setup = [
        "Copy the store IDs above, click the first cell in <b>Data View</b> and press %s. In "
        "<b>Variable View</b>, rename <b>VAR00001</b> to %s." % (kbd("Ctrl+V"), kbd("StoreID")),
    ]
    m1 = [
        "Choose <b>Transform &rsaquo; Compute Variable</b>. Enter <b>Target Variable</b> = %s "
        "and <b>Numeric Expression</b> = %s, then click %s. Read the first %d rows of <b>Pick</b>."
        % (kbd("Pick"), kbd("TRUNC(RV.UNIFORM(%d,%d))" % (e["lo"], e["hi"] + 1)), kbd("OK"), e["n"]),
        "If an ID repeats, ignore it and read the next row until you have %d different IDs."
        % e["n"],
    ]
    m2 = [
        "Choose <b>Data &rsaquo; Select Cases</b>, select <b>Random sample of cases</b>, click "
        "<b>Sample...</b>, select <b>Exactly</b> %s cases from the first %s cases, and click %s."
        % (kbd(str(e["n"])), kbd(str(e["hi"])), kbd("Continue")),
        "Under <b>Output</b>, select <b>Copy selected cases to a new dataset</b>, enter "
        "<b>Dataset name</b> = %s, and click %s." % (kbd("StoreSample"), kbd("OK")),
        "StoreSample lists %d different IDs, smallest to largest." % e["n"],
    ]
    return dict(
        lead="Both methods work on a column of the store IDs, so paste the IDs first.",
        pre=id_list_block(e),
        blocks=[("Set up the store IDs", setup),
                ("Method 1: with replacement (Compute Variable)", m1),
                ("Method 2: without replacement (Select Cases)", m2)],
        result=result_line(), refs=["spss_rv_functions", "spss_select_random"])


def jmp(e):
    """Two methods, tested and captured live 2026-10-29 (jmp_random_ch01.py). Checked in
    JMP: Add Rows keeps the IDs already drawn and draws one new one; a pasted column of
    1..325 lands as 325 numeric rows in Column 1."""
    m1 = [
        "Choose <b>File &rsaquo; New &rsaquo; Data Table</b>. Choose <b>Rows &rsaquo; Add "
        "Rows</b>, enter %s, and click %s." % (kbd(str(e["n"])), kbd("OK")),
        "Select <b>Column 1</b> and choose <b>Cols &rsaquo; Column Info</b>. Enter <b>Column "
        "Name</b> = %s, choose <b>Column Properties &rsaquo; Formula</b>, enter %s in the "
        "formula editor, and click %s twice."
        % (kbd("Store ID"), kbd("Random Integer(%d, %d)" % (e["lo"], e["hi"])), kbd("OK")),
        "If an ID repeats, ignore it: <b>Rows &rsaquo; Add Rows</b> %s adds one new ID and keeps "
        "the others. Repeat until you have %d different IDs." % (kbd("1"), e["n"]),
    ]
    m2 = [
        "In a new data table, copy the store IDs above, click the first cell of <b>Column 1</b> "
        "and press %s." % kbd("Ctrl+V"),
        "Choose <b>Tables &rsaquo; Subset</b>. Under <b>Rows</b>, select <b>Random - sample "
        "size</b>, enter %s, and click %s." % (kbd(str(e["n"])), kbd("OK")),
        "Read the %d different IDs in the new <b>Subset</b> table (the window's Preview is a "
        "separate draw)." % e["n"],
    ]
    return dict(
        lead="Method 1 samples with replacement, so an ID can repeat. Method 2 samples "
             "without replacement.",
        pre=id_list_block(e),
        blocks=[("Method 1: with replacement (Random Integer)", m1),
                ("Method 2: without replacement (Subset)", m2)],
        result=result_line(), refs=["jmp_random_integer", "jmp_subset"])



TOOLS = [("xl", "Excel", "#217346", excel),
         ("ds", "Desmos", "#2f9e44", desmos),
         ("mt", "Minitab", "#4b2e83", minitab),
         ("r", "R", "#276DC3", rlang),
         ("rg", "Rguroo", "#6f42c1", rguroo),
         ("sp", "SPSS", "#1f5fa6", spss),
         ("jmp", "JMP", "#e36c0a", jmp),
         ("hk", "Hawkes", "#b8121b", hawkes)]


# ------------------------------------------------------------ picture descriptions
# The IDs on each picture, read from that tool's capture log, so a description
# always names the numbers the picture shows (never a value on no picture).
def _ids_from_log(name):
    p = os.path.join(_HERE, name)
    if not os.path.exists(p):
        return None
    rows = json.load(io.open(p, encoding="utf-8"))
    for r in rows:
        if r.get("slug") == EX["slug"] and r.get("ok"):
            return r.get("ids")
    return None


def _list(ids):
    return ", ".join(str(x) for x in ids)


def _xl_ids(method):
    p = os.path.join(_HERE, "excel_random_ch01_log.json")
    if not os.path.exists(p):
        return None
    for r in json.load(io.open(p, encoding="utf-8")):
        if r.get("method") == method and r.get("ok"):
            return r.get("ids")
    return None


def _mt_frames(slug):
    """The four Minitab pictures (minitab_random_ch01.py), each described from the
    capture log so the description names the IDs on that picture."""
    p = os.path.join(_HERE, "minitab_random_ch01_log.json")
    if not os.path.exists(p):
        return None
    log = {r["method"]: r for r in json.load(io.open(p, encoding="utf-8")) if r.get("ok")}
    if set(log) != {"m1", "m2"}:
        return None
    d = B4.SHOTS["mt"]
    m1 = log["m1"]["ids"]
    extra = "" if len(m1) == 1 else (" Further columns hold the extra numbers %s."
                                     % _list(i for c in m1[1:] for i in c))
    spec = [
        ("Method 1 dialog", "m1_dialog",
         "Minitab Random Data dialog: Number of rows of data to generate 10, Store in column(s) "
         "C1, Distribution Integer, Minimum value 1, Maximum value 325."),
        ("Method 1 output", "m1_output",
         "Minitab worksheet: C1 lists %s.%s" % (_list(m1[0]), extra)),
        ("Method 2 dialog", "m2_dialog",
         "Minitab Sample From Columns dialog: Number of rows to sample 10, From columns C1, "
         "Store samples in C2, Sample with replacement unchecked."),
        ("Method 2 output", "m2_output",
         "Minitab worksheet: C1 lists the store IDs 1, 2, 3 and on; C2 lists the sample %s."
         % _list(log["m2"]["ids"])),
    ]
    out = []
    for lab, f, alt in spec:
        src = B4.b64(os.path.join(d, "%s_%s.png" % (slug, f)))
        if not src:
            return None
        out.append((lab, src, alt))
    return out


def _rg_frames(slug):
    """The four Rguroo pictures (rguroo_auto/rguroo_random_ch01.py), described from its log."""
    p = os.path.join(_HERE, "rguroo_random_ch01_log.json")
    if not os.path.exists(p):
        return None
    log = {r["method"]: r for r in json.load(io.open(p, encoding="utf-8")) if r.get("ok")}
    if set(log) != {"m1", "m2"}:
        return None
    d = B4.SHOTS["rg"]
    spec = []
    for m, rep in (("m1", "With"), ("m2", "Without")):
        n = "Method %s" % m[1]
        spec.append(("%s dialog" % n, "%s_dialog" % m,
                     "Rguroo Dataset Random Selection dialog: Dataset StoreIDs, Sample Size 10, "
                     "Replications 1, Seed %s, Replace %s." % (log[m]["seed"], rep)))
        spec.append(("%s output" % n, "%s_output" % m,
                     "Rguroo output: Var1 lists %s." % _list(log[m]["ids"])))
    out = []
    for lab, f, alt in spec:
        src = B4.b64(os.path.join(d, "%s_%s.png" % (slug, f)))
        if not src:
            return None
        out.append((lab, src, alt))
    return out


def _sp_frames(slug):
    """The five SPSS pictures (spss_random_ch01.py), described from its log."""
    p = os.path.join(_HERE, "spss_random_ch01_log.json")
    if not os.path.exists(p):
        return None
    log = {r["method"]: r for r in json.load(io.open(p, encoding="utf-8")) if r.get("ok")}
    if set(log) != {"m1", "m2"}:
        return None
    m1 = log["m1"]["ids"]
    spec = [
        ("Method 1 dialog", "m1_dialog",
         "SPSS Compute Variable dialog. Target Variable is Pick, and Numeric Expression is "
         "%s. StoreID is in the variable list." % say_code("TRUNC(RV.UNIFORM(1,326))")),
        ("Method 1 output", "m1_output",
         "SPSS Data Editor: StoreID lists 1 to 10 in the first ten rows, and Pick lists %s."
         % _list(m1)),
        ("Method 2 sample size", "m2_sample",
         "SPSS Select Cases, Random Sample dialog. Exactly is selected: 10 cases from the "
         "first 325 cases."),
        ("Method 2 dialog", "m2_dialog",
         "SPSS Select Cases dialog. Random sample of cases is selected, 10 from the first 325 "
         "cases. Under Output, Copy selected cases to a new dataset, with Dataset name "
         "StoreSample."),
        ("Method 2 output", "m2_output",
         "SPSS Data Editor for the new dataset StoreSample: StoreID lists %s."
         % _list(log["m2"]["ids"])),
    ]
    out = []
    for lab, f, alt in spec:
        src = B4.b64(os.path.join(B4.SHOTS["sp"], "%s_%s.png" % (slug, f)))
        if not src:
            return None
        out.append((lab, src, alt))
    return out


def _jmp_frames(slug):
    """The four JMP pictures (jmp_random_ch01.py), described from its log."""
    p = os.path.join(_HERE, "jmp_random_ch01_log.json")
    if not os.path.exists(p):
        return None
    log = {r["method"]: r for r in json.load(io.open(p, encoding="utf-8")) if r.get("ok")}
    if set(log) != {"m1", "m2"}:
        return None
    m1 = log["m1"]["ids"]
    dup = sorted(set(x for x in m1 if m1.count(x) > 1))
    spec = [
        ("Method 1 formula", "m1_colinfo",
         "JMP Column Info for Store ID in the table Random IDs. Under Column Properties, the "
         "Formula is %s." % say_code("Random Integer(1, 325)")),
        ("Method 1 table", "m1_table",
         "JMP data table Random IDs, 10 rows: Store ID lists %s.%s"
         % (_list(m1), (" %s appears twice." % _list(dup)) if dup else "")),
        ("Method 2 dialog", "m2_dialog",
         "JMP Subset window. Under Rows, Random, sample size is selected with 10. Output table "
         "name is Subset of Stores."),
        ("Method 2 table", "m2_output",
         "JMP data table Subset of Stores, 10 rows: Store ID lists %s." % _list(log["m2"]["ids"])),
    ]
    out = []
    for lab, f, alt in spec:
        src = B4.b64(os.path.join(B4.SHOTS["jmp"], "%s_%s.png" % (slug, f)))
        if not src:
            return None
        out.append((lab, src, alt))
    return out


def alt_for(k):
    if k == "hk":
        ids = _ids_from_log("hawkes_stattool_ch01_log.json")
        if ids:
            return ("Hawkes Random Samples screen. Values is Whole numbers, Smallest value 1, "
                    "Largest value 325, Sample size 10, Sampling Without replacement, Order In "
                    "the order drawn. The Sample column lists %s." % _list(ids))
    return None


# What each Desmos recording shows, read off its last frame (desmos_live_shots/*.png). The
# values belong to these two recordings: the build stops if either is re-recorded until
# the names below are updated and the hashes replaced.
DS_HASH = {"m1": "b5369b711c6b1be26c22ac52e12b48f4", "m2": "6408eac551372a272ed93a626a9b7935"}
DS_NAMES = {
    "m1": ("Desmos session, Method 1. Line 1 types %s, the list 1 to 325. Line 2 types %s, and "
           "Desmos lists 39, 249, 277, 264, 83, 112, 98, 220, 97, 122. Line 3 types %s, which "
           "draws one more ID, 231, to use if an ID repeats."
           % (say_code("P = [1 to 325]"), say_code("S = P.random(10)"), say_code("N = P.random(1)"))),
    "m2": ("Desmos session, Method 2. Line 1 types %s, the list 1 to 325. Line 2 types %s, and "
           "Desmos lists 10 different IDs: 249, 194, 321, 324, 180, 62, 121, 112, 129, 156."
           % (say_code("P = [1 to 325]"), say_code("S = shuffle(P)[1 to 10]"))),
}


def _check_ds_recordings(slug):
    import hashlib
    for key, f in (("m1", slug + "_m1.mp4"), ("m2", slug + ".mp4")):
        p = os.path.join(_HERE, "desmos_live_video", f)
        if os.path.exists(p) and hashlib.md5(open(p, "rb").read()).hexdigest() != DS_HASH[key]:
            raise RuntimeError("%s was re-recorded: update DS_NAMES (values read off its last "
                               "frame) and DS_HASH in build_ch01_otech.py" % f)


def shot_html(k, lbl, slug):
    if k == "ds":
        # Two recordings behind the Method 1 / Method 2 toggle; ds_video_html makes each
        # (it also stops the build if an mp4 exists without its base64 sidecar).
        _check_ds_recordings(slug)
        v1, v2 = B4.ds_video_html(slug + "_m1"), B4.ds_video_html(slug)
        if not (v1 and v2):
            return v2 or v1
        def view(html, key, shown, cap):
            html = html.replace('<div class="shot">',
                                '<div class="shot mtview" data-mtview="%s"%s>'
                                % (key, "" if shown else ' style="display:none"'), 1)
            # Each video gets its own name, saying what is typed and what Desmos shows.
            name = DS_NAMES[key]
            html = html.replace('aria-label="Desmos live session"', 'aria-label="%s"' % name)
            return html.replace("Desmos live session &middot; click to enlarge", cap)
        return ('<div class="mtwrap"><div class="mttoggle" role="tablist">'
                '<button class="mttab" data-mt="m1" aria-selected="true">Method 1</button>'
                '<button class="mttab" data-mt="m2" aria-selected="false">Method 2</button></div>'
                + view(v1, "m1", True, "Desmos &middot; Method 1 (random) &middot; click to enlarge")
                + view(v2, "m2", False, "Desmos &middot; Method 2 (shuffle) &middot; click to enlarge")
                + '</div>')
    if k in ("mt", "rg", "sp", "jmp"):
        frames = {"mt": _mt_frames, "rg": _rg_frames, "sp": _sp_frames,
                  "jmp": _jmp_frames}[k](slug)
        if frames:
            tabs = "".join('<button class="mttab" data-mt="f%d" aria-selected="%s">%s</button>'
                           % (i, "true" if i == 0 else "false", lab)
                           for i, (lab, _s, _a) in enumerate(frames))
            views = "".join('<div class="shot mtview" data-mtview="f%d"%s><img src="%s" alt="%s" '
                            'style="display:block"><span class="cap">%s &middot; %s</span></div>'
                            % (i, "" if i == 0 else ' style="display:none"', src, esc(alt), lbl, lab)
                            for i, (lab, src, alt) in enumerate(frames))
            return ('<div class="mtwrap"><div class="mttoggle" role="tablist">%s</div>%s</div>'
                    % (tabs, views))
    if k == "r":
        shots, alts = [], []
        for m, cmd in (("m1", "sample(1:325, 10, replace = TRUE)"), ("m2", "sample(1:325, 10)")):
            src = B4.b64(os.path.join(B4.SHOTS["r"], "%s_%s.png" % (slug, m)))
            txt = os.path.join(B4.SHOTS["r"], "%s_%s.console.txt" % (slug, m))
            if not (src and os.path.exists(txt)):
                shots = None
                break
            printed = " ".join(io.open(txt, encoding="utf-8").read().split("[1]", 1)[-1].split())
            shots.append(src)
            alts.append("RStudio console. The command %s, and R prints %s."
                        % (say_code(cmd), printed.replace(" ", ", ")))
        if shots:
            return B4.M2_TOGGLE % ("Method 1", "Method 2", shots[0], esc(alts[0]),
                                   "R &middot; Method 1 (replace = TRUE)",
                                   shots[1], esc(alts[1]), "R &middot; Method 2")
    if k == "xl":
        one = B4.b64(os.path.join(B4.SHOTS["xl"], slug + ".png"))
        two = B4.b64(os.path.join(B4.SHOTS["xl"], slug + "_m2.png"))
        i1, i2 = _xl_ids(1), _xl_ids(2)
        if one and two and i1 and i2:
            a1 = ("Excel worksheet. Cell A1 holds Store ID. Cell A2 holds the formula %s, shown "
                  "in the formula bar, filled down to A%d. Column A lists %s."
                  % (say_code("=RANDBETWEEN(1,325)"), 1 + len(i1), _list(i1)))
            a2 = ("Excel worksheet. Cell A1 holds Store ID. Cell A2 holds the formula %s, shown "
                  "in the formula bar. It fills A2 to A11 with %s."
                  % (say_code("=TAKE(SORTBY(SEQUENCE(325),RANDARRAY(325)),10)"), _list(i2)))
            return B4.M2_TOGGLE % ("Method 1", "Method 2", one, esc(a1),
                                   "Excel &middot; Method 1 (RANDBETWEEN)",
                                   two, esc(a2),
                                   "Excel &middot; Method 2 (TAKE, SORTBY, RANDARRAY)")
    single, dlg, out = B4.shots_for(k, slug)
    if dlg and out:
        return B4.TOGGLE % ("Dialog", "Output", dlg, lbl, "dialog",
                            "%s dialog" % lbl, out, lbl, "output", "%s output" % lbl)
    if single:
        alt = alt_for(k) or ("%s screenshot" % lbl)
        return ('<div class="shot"><img src="%s" alt="%s" style="display:block">'
                '<span class="cap">%s</span></div>' % (single, esc(alt), lbl))
    return ""


def build(e):
    slug = e["slug"]
    chips = "".join(
        '\n    <button class="chip" role="tab" data-k="%s" aria-selected="%s">%s</button>'
        % (k, "true" if i == 0 else "false", lbl)
        for i, (k, lbl, _c, _f) in enumerate(TOOLS))
    SRC.reset()
    pans = []
    for i, (k, lbl, color, fn) in enumerate(TOOLS):
        c = fn(e)
        for _r in (c.get("refs") or []):
            SRC.CITE(_r)
        hidden = "false" if i == 0 else "true"
        if c.get("blocks"):
            body_steps = "".join(
                '\n          <p class="mhead">%s</p>\n          <ol class="steps">%s\n          </ol>'
                % (head, "".join("\n            <li>%s</li>" % x for x in items))
                for head, items in c["blocks"])
        else:
            body_steps = ('\n          <ol class="steps">%s\n          </ol>'
                          % "".join("\n            <li>%s</li>" % x for x in c["steps"]))
        pans.append('\n    <div class="pan" data-k="%s" aria-hidden="%s">'
                    '\n      <div class="card">'
                    '<span class="badge" style="background:%s">%s &middot; random sample</span>'
                    '\n        <div class="body">'
                    '\n          <div class="steps-col">%s%s'
                    '%s'
                    '\n          <span class="result">%s</span>'
                    '\n          </div>%s'
                    '\n        </div></div>\n    </div>'
                    % (k, hidden, color, lbl, hkavail(k),
                       (('\n          <p class="lead">%s</p>' % c["lead"])
                        if c.get("lead") and not c.get("blocks") else "")
                       + (c.get("pre") or ""),
                       body_steps, c["result"], shot_html(k, lbl, slug)))
    panels = "".join(pans)
    src = SRC.SOURCES_BLOCK()
    if src:
        panels += "\n    " + src
    sr = ("Step-by-step instructions in several technologies for selecting a simple random "
          "sample of %d store ID numbers from %d to %d, with no ID chosen twice."
          % (e["n"], e["lo"], e["hi"]))
    title = "Example %s: Random Sample&mdash;Other Technologies" % e["num"]
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<style>
%s
</style>
</head>
<body>
<div id="hw-otech">
  <h4 class="sr-only" style="position:absolute;width:1px;height:1px;overflow:hidden;\
clip:rect(0 0 0 0)">%s</h4>
  <div class="bar" role="tablist" aria-label="Other technologies">
    %s
  </div>
  <div class="panels">%s
  </div>
</div>
<script>
%s
</script>
</body>
</html>
""" % (title, B4.CSS, sr, chips, panels, enlarge_fill(B4.SCRIPT))


# PICTURES ARE NEVER STRETCHED (author, 2026-10-29). The shared rule sets every picture to
# width:100% up to 500px, so a narrow capture was scaled UP: Rguroo's 120x246 list came out
# 500x1023, blurry, and the panel ran to 1695px. Here a picture shows at its own size or
# smaller, never larger, and a tall one is capped so the widget stays near 700-800px; the
# click-to-enlarge view still shows it full size.
FIT_CSS = ("\n#hw-otech .shot img{width:auto;max-width:min(100%,500px);max-height:220px;"
           "object-fit:contain}"
           "\n#hw-otech .shot video{width:auto!important;max-width:100%!important;"
           "max-height:220px}\n")


def enlarge_fill(script):
    """The click-to-enlarge view FILLS the window (author, 2026-10-29). The shared script
    shows the picture at its own size, so a narrow list opened as a small image in a big
    empty window, the opposite of what enlarging is for. Here the picture is scaled to fit
    the window, keeping its shape, in both the new tab and the in-frame fallback."""
    a = "img{max-width:100%;max-height:100vh}"
    b = "img{width:96vw;height:92vh;object-fit:contain}"
    c = 'oi.style.cssText="max-width:94%;max-height:86%;'
    d = 'oi.style.cssText="width:94%;height:86%;object-fit:contain;'
    if a not in script or c not in script:
        raise RuntimeError("enlarge_fill: the widget script no longer has the expected styles")
    return script.replace(a, b).replace(c, d)


def main():
    B4.load_script()
    os.makedirs(OUT, exist_ok=True)
    name = "Example_%s_other_technologies_inline.html" % EX["num"]
    with io.open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(ot_a11y.tablist(build(EX)))
    print("built", name)


if __name__ == "__main__":
    main()
