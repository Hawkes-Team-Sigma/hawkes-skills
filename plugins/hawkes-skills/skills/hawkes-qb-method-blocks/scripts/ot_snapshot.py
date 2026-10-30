# -*- coding: utf-8 -*-
"""ot_snapshot.py — freeze the Other-Technologies widgets into a JSON.

OT is the SOURCE OF TRUTH for technology instructions: it is the only one of the
three sources backed by actual screenshots of the tool and by answers captured
from it. The Function Finder must describe what OT shows; QB questions must match
both. This script makes OT machine-readable so that can be checked, rather than
read by hand one chapter at a time.

Why it EXECUTES the builders instead of parsing them
----------------------------------------------------
The builders are not uniform. ``build_ch6_otech.py`` has a flat ``EX`` list with a
rounding guard that asserts each ``res``; ``build_ch5_1_otech.py`` imports the ch3
builder as a module and swaps in its own tool functions. A source parser would
need an adapter per builder and would still miss anything computed at runtime.
Executing them and reading the resulting ``EX`` / ``TOOLS`` gets the real values,
including whatever the tool function derives on the fly — the same HTML a student
sees.

Each builder ends with a top-level ``for e in EX:`` loop that writes the HTML into
``../chNN/``. We truncate at that final loop so importing produces no files.

    python scripts/ot_snapshot.py                       # every builder found
    python scripts/ot_snapshot.py --ch 3 6              # just these chapters
    python scripts/ot_snapshot.py --out ot_snapshot.json
    python scripts/ot_snapshot.py --show 6.2.10a        # dump one example

Snapshot shape
--------------
{
  "generated": "...", "builders": {...},
  "examples": {
    "6.2.10a": {
      "chapter": "6", "slug": "ex_6_2_10a", "op": "sL",
      "res": "0.9265", "inputs": {"v": "1.45"},
      "prompt": "...", "label": "...",
      "tools": {
        "xl": {"label": "Excel", "documented": true,
               "steps": ["...", "..."], "values": ["0.9265"],
               "media": ["png"], "text": "flattened panel text"},
        "jmp": {"documented": false, "note": "no operations in this view"}
      }}}}
"""
from __future__ import annotations

import argparse
import datetime
import glob
import html as _html
import json
import os
import re
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
DEFAULT_OUT = os.path.join(SKILL, "references", "ot_snapshot.json")

OT_BUILD_DIRS = [
    "beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build",
    "BEG/BEG4/learn-screen/Other_Technologies/_build",
]

# A panel that deliberately documents nothing for this operation. OT says so in
# prose; that is a real fact about the tool, not a gap in the data, and the
# reconciler must not read it as "OT and FF agree".
ABSENT_MARKERS = (
    "no operations in this view",
    "not documented",
    "does not have",
    "no built-in",
    "not available",
)


def find_build_dir(start: str | None = None) -> str:
    node = os.path.abspath(start or os.getcwd())
    for _ in range(8):
        for rel in OT_BUILD_DIRS:
            p = os.path.join(node, rel)
            if os.path.isdir(p):
                return p
        parent = os.path.dirname(node)
        if parent == node:
            break
        node = parent
    raise SystemExit(
        "ot_snapshot: could not find the Other_Technologies/_build directory.\n"
        "Run from inside the repo, or pass --build-dir."
    )


def _truncate_write_loop(src: str) -> tuple[str, str]:
    """Split off the trailing ``for e in EX:`` loop that writes the HTML files.

    Returns (kept, removed). Cutting it means the module can be executed for its
    data with no filesystem side effects — but the loop is not always PURELY a
    write loop: ch5.1's calls ``derive(e)`` first, which injects the ev/var/sd/mu
    keys its tool functions then read. So the removed text is returned too, and
    the caller re-applies any per-example preparation from it.
    """
    lines = src.splitlines(keepends=True)
    cut = None
    for i, line in enumerate(lines):
        if re.match(r"^for\s+e\s+in\s+EX\s*:", line):
            cut = i
    if cut is None:
        return src, ""
    return "".join(lines[:cut]), "".join(lines[cut:])


def prepare_fns(removed_src: str, mod: types.ModuleType) -> list:
    """Module-level functions the write loop applied to each example, e.g.
    ``derive(e)``. Without these the example dict is missing computed keys and
    the tool functions raise KeyError."""
    out = []
    for name in dict.fromkeys(re.findall(r"^\s+(\w+)\(\s*e\s*\)\s*$", removed_src, re.M)):
        fn = getattr(mod, name, None)
        if callable(fn):
            out.append(fn)
    return out


class _NullWriter:
    def write(self, *_a, **_k): return 0
    def writelines(self, *_a, **_k): return None
    def close(self): return None
    def __enter__(self): return self
    def __exit__(self, *_a): return False


class _no_writes:
    """Neutralise file WRITES while a builder executes; reads pass through.

    Truncating the trailing ``for e in EX:`` loop is not enough on its own:
    ``build_ch5_1_otech.py`` re-executes the ch3 builder through importlib
    (its own comment calls the rebuild "harmless"), and that copy still has its
    write loop. A snapshot must never regenerate the artefacts it is measuring —
    that would quietly make OT agree with itself.
    """
    def __enter__(self):
        import builtins
        self._open = builtins.open

        def guarded(file, mode="r", *a, **k):
            if any(c in str(mode) for c in ("w", "a", "x", "+")):
                return _NullWriter()
            return self._open(file, mode, *a, **k)

        builtins.open = guarded
        return self

    def __exit__(self, *_a):
        import builtins
        builtins.open = self._open
        return False


def load_builder(path: str, build_dir: str) -> types.ModuleType:
    """Execute a builder for its data. Returns the module object."""
    name = os.path.splitext(os.path.basename(path))[0]
    if name in sys.modules:
        return sys.modules[name]

    src, removed = _truncate_write_loop(open(path, encoding="utf-8").read())
    mod = types.ModuleType(name)
    mod.__file__ = path
    mod.__dict__["__name__"] = name
    sys.modules[name] = mod          # so a sibling builder importing this one reuses it

    cwd = os.getcwd()
    sys.path.insert(0, build_dir)
    os.chdir(build_dir)              # builders read style_block.css / shots relatively
    try:
        with _no_writes():
            exec(compile(src, path, "exec"), mod.__dict__)
        mod.__dict__["_ot_removed_loop"] = removed
    finally:
        os.chdir(cwd)
        if sys.path and sys.path[0] == build_dir:
            sys.path.pop(0)
    return mod


# The examples list is named differently per builder: EX (ch3, ch5.1, ch5, ch6,
# ch7), EXAMPLES (ch9, assembled from CSV specs), SPECS (ch4, ch8). Rather than
# maintain that mapping, look for the shape.
_EXAMPLE_NAMES = ("EX", "EXAMPLES", "SPECS", "EXS")


def discover_examples(mod: types.ModuleType):
    for n in _EXAMPLE_NAMES:
        v = getattr(mod, n, None)
        if isinstance(v, list) and v and isinstance(v[0], dict):
            return n, v
    for n, v in vars(mod).items():
        if n.startswith("_"):
            continue
        if (isinstance(v, list) and v and isinstance(v[0], dict)
                and ({"slug", "num", "label"} & set(v[0]))):
            return n, v
    return None, []


def discover_tools(mod: types.ModuleType, probe: dict | None = None):
    """(key, label, fn) triples.

    ch5.1 defines no TOOLS of its own — it loads the ch3 builder as a module and
    assigns ``b.TOOLS = [...]`` with its own step functions. Its namespace holds
    several modules that expose a TOOLS list, and taking the first one yields the
    ch3 functions, which then raise KeyError on ch5.1's examples.

    So when there is more than one candidate, pick empirically: run each against a
    real example and keep the list that throws least. The right TOOLS is the one
    that can actually render this builder's data.
    """
    own = getattr(mod, "TOOLS", None)
    if isinstance(own, list) and own and callable(own[0][-1]):
        return own

    cands = []
    for name, val in vars(mod).items():
        if isinstance(val, types.ModuleType):
            t = getattr(val, "TOOLS", None)
            if isinstance(t, list) and t and callable(t[0][-1]):
                cands.append((name, t))
    if not cands:
        return []
    if len(cands) == 1 or probe is None:
        return cands[-1][1]          # last assigned wins; ch5.1 patches b.TOOLS late

    def failures(tools):
        n = 0
        for entry in tools:
            try:
                r = entry[-1](probe)
                if not isinstance(r, dict):
                    n += 1
            except Exception:
                n += 1
        return n

    return min(cands, key=lambda c: failures(c[1]))[1]


# --------------------------------------------------------------- panel parsing
#
# A tool function returns a DICT, not HTML — the builders keep the content
# structured and render it later. Uniform across ch3 and ch6:
#
#   lead        str    what the tool does
#   steps       [str]  the instructions, syntax inline in <span class="kbd"|"mono">
#   result      str    "Result: P(z < 1.45) ≈ 0.9265" — the displayed answer
#   verify      bool   answer was checked against the tool
#   video       str    live-session recording
#   unavailable bool + note str   this tool documents nothing for this operation
#
# So there is no HTML scraping to do; read the fields.

def _text(h) -> str:
    if not isinstance(h, str):
        return ""
    h = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


def _syntax(h: str) -> list[str]:
    """The commands a student types, from the kbd/mono spans.

    This is the field that matters most downstream: it is what gets compared
    against the Function Finder's `syn` and against a QB card's monospace column.
    """
    out = []
    for m in re.finditer(r'<span class="(?:kbd|mono)"[^>]*>(.*?)</span>', h or "", re.S | re.I):
        t = _text(m.group(1))
        if t:
            out.append(t)
    return out


_NUM = re.compile(r'-?\d+(?:\.\d+)?(?:e[+-]?\d+)?', re.I)


def _result_value(result: str) -> list[str]:
    """Numbers in the result line. The last is normally the answer
    ("Result: P(z < 1.45) ≈ 0.9265" -> 1.45 and 0.9265), so callers should
    prefer the tail, but keep them all — an interval result carries both bounds."""
    return _NUM.findall(_text(result))


# Where each tool's captures live, relative to the _build dir. Checked directly
# rather than inferred from the panel: the ch3 builder embeds its screenshots at
# RENDER time via _b64(), so the panel dict carries no trace of them and a
# panel-only check reports ch3 as having no evidence when it has 183 captures.
TOOL_SHOT_DIRS = {
    "xl":  ["excel_shots"],
    "r":   ["r_shots"],
    "rg":  ["rguroo_shots"],
    "sp":  ["spss_shots"],
    "mt":  ["minitab_shots"],
    "ds":  ["desmos_shots", "desmos_expr_shots", "desmos_graph_shots",
            "desmos_live_shots", "desmos_live_video", "desmos_finder_shots"],
    # JMP was [] because no capture pipeline existed. One does now: every shot
    # is generated by JSL (jmp_shots_capture.py -> jmp_ch03.jsl), which builds
    # the table, runs the platform, and saves BOTH the report and the pre-filled
    # launch dialog via Save Picture. No GUI automation is involved.
    "jmp": ["jmp_shots"],
    "hk":  [],
}

# Evidence tier, and what the reconciler is allowed to do with it.
#   A  capturable today, screenshot-backed        -> safe to auto-align QB
#   B  captured under a licence that has lapsed   -> trust existing shots, no new ones
#   C  never captured                             -> report only, never auto-align
#
# jmp moved C -> A on 2026-08-04. It was tier C on the stated grounds that it had
# "never been captured", which was true until a JSL capture pipeline existed. It
# is now screenshot-backed exactly like xl/r/rg/sp, and the captures caught three
# real errors in the ch3 panels that vendor-doc reasoning had missed (the mode
# workaround, the undocumented sigma conversion, a stray box plot). Note the tier
# is per TOOL, but evidence is per tool+example: _evidence() still returns
# 'vendor-doc' for any JMP example with no shot on disk, so chapters 4-9 stay
# honest until they are captured too.
TOOL_TIER = {"xl": "A", "ds": "A", "r": "A", "rg": "A", "sp": "A",
             "mt": "B", "jmp": "A", "hk": "C"}

_SHOT_INDEX: dict[str, set] = {}


def _shot_index(build_dir: str, tool: str) -> set:
    key = tool
    if key not in _SHOT_INDEX:
        names = set()
        for d in TOOL_SHOT_DIRS.get(tool, []):
            p = os.path.join(build_dir, d)
            if os.path.isdir(p):
                names |= {os.path.splitext(f)[0].split(".")[0] for f in os.listdir(p)}
        _SHOT_INDEX[key] = names
    return _SHOT_INDEX[key]


def _evidence(build_dir: str, tool: str, slug: str) -> tuple[str, list[str]]:
    """('screenshot'|'vendor-doc', [matching capture names]) for this tool+example."""
    if not slug:
        return ("vendor-doc", [])
    idx = _shot_index(build_dir, tool)
    hits = sorted(n for n in idx if n == slug or n.startswith(slug + "_"))
    return ("screenshot" if hits else "vendor-doc", hits[:6])


def lesson_and_num(e: dict, chapter: str) -> tuple[str, str]:
    """(lesson, example number) e.g. ("6.2", "6.2.10a").

    ch3/5/6/7 carry ``num`` directly. ch4/8/9 build their examples from CSV specs
    and carry only a ``slug`` — ``ex_4_4_2a`` — so derive it from that rather than
    leaving 62 of 127 examples unjoinable to the Function Finder.
    """
    num = str(e.get("num") or "").strip()
    if re.match(r"^\d+\.\d+", num):
        m = re.match(r"^(\d+)\.(\d+)", num)
        return "%s.%s" % (m.group(1), m.group(2)), num
    slug = str(e.get("slug") or "")
    m = re.match(r"^ex_(\d+)_(\d+)_(.+)$", slug)
    if m:
        return "%s.%s" % (m.group(1), m.group(2)), "%s.%s.%s" % (m.group(1), m.group(2), m.group(3))
    return (chapter or "?"), (num or slug or "?")


def _media_of(panel: dict) -> list[str]:
    media = []
    if panel.get("video"):
        media.append("video")
    blob = " ".join(str(v) for v in panel.values())
    for m in re.finditer(r'\.(png|jpg|jpeg|gif|mp4|webm)\b', blob, re.I):
        media.append(m.group(1).lower())
    return sorted(set(media))


def snapshot_builder(mod: types.ModuleType, chapter: str, build_dir: str = "") -> dict:
    src_name, ex_list = discover_examples(mod)
    tools = discover_tools(mod, probe=ex_list[0] if ex_list else None)
    if not ex_list or not tools:
        return {}
    prep = prepare_fns(getattr(mod, "_ot_removed_loop", ""), mod)
    out = {}
    for e in ex_list:
        for fn in prep:                 # e.g. ch5.1's derive(e)
            try:
                fn(e)
            except Exception:
                pass
        lesson, num = lesson_and_num(e, chapter)
        rec = {
            "chapter": chapter,
            "lesson": lesson,
            "slug": e.get("slug"),
            "op": e.get("op"),
            "res": e.get("res"),
            "dp": e.get("dp"),
            "label": _text(str(e.get("label") or "")),
            "prompt": _text(str(e.get("prompt") or "")),
            "inputs": {k: v for k, v in e.items()
                       if k not in ("num", "slug", "op", "res", "dp", "label", "prompt")
                       and isinstance(v, (str, int, float, list))},
            "tools": {},
        }
        for entry in tools:
            key, label, fn = entry[0], entry[1], entry[-1]
            try:
                panel = fn(e)
            except Exception as exc:
                rec["tools"][key] = {"label": label, "documented": False,
                                     "tier": TOOL_TIER.get(key, "C"), "evidence": "none",
                                     "reason": "builder raised %s: %s" % (type(exc).__name__, exc)}
                continue
            if not isinstance(panel, dict):
                rec["tools"][key] = {"label": label, "documented": False,
                                     "tier": TOOL_TIER.get(key, "C"), "evidence": "none",
                                     "reason": "panel is %s, expected dict" % type(panel).__name__}
                continue

            note = _text(panel.get("note", ""))
            absent = bool(panel.get("unavailable")) or any(
                mk in note.lower() for mk in ABSENT_MARKERS)
            if absent:
                # A deliberate gap is a FACT about the tool, not missing data.
                ev, hits = _evidence(build_dir, key, e.get("slug"))
                rec["tools"][key] = {"label": label, "documented": False,
                                     "tier": TOOL_TIER.get(key, "C"),
                                     "evidence": ev, "captures": hits,
                                     "reason": note or "marked unavailable"}
                continue

            steps = [_text(s) for s in (panel.get("steps") or [])]
            syntax = []
            for s in (panel.get("steps") or []):
                syntax += _syntax(s)
            syntax += _syntax(panel.get("lead", ""))
            result = _text(panel.get("result", ""))

            ev, hits = _evidence(build_dir, key, e.get("slug"))
            rec["tools"][key] = {
                "label": label,
                "documented": True,
                "tier": TOOL_TIER.get(key, "C"),
                "evidence": ev,
                "captures": hits,
                "lead": _text(panel.get("lead", "")),
                "steps": steps,
                "syntax": syntax,
                "result": result,
                "values": _result_value(result),
                "verified": bool(panel.get("verify")),
                "media": _media_of(panel),
            }
        out[num] = rec
    return out


# ------------------------------------------------------------- the published pages
# The builders' EX lists carry one shared, book-rounded answer ("res": 0.63), and a
# panel's "result" is built from it. The per-tool Result lines the student reads
# (Excel 0.630144572, Desmos 0.630144572002, Minitab 0.630145, ..., Hawkes 0.630145)
# and the Hawkes pictures are added when the page is written, so they exist only in
# the published HTML (../chNN/Example_<num>_other_technologies_inline.html, the same
# file Content.Interactives ships). Read them from there: the page is what is live,
# and it is what a card must match (2026-10-29: the snapshot said "z-value ≈ 0.63"
# for every tool and "no Hawkes capture" while the live page showed both).
_PANE = re.compile(r'<div class="pan" id="otpan-(\w+)"')


def _page_path(build_dir: str, chapter: str, num: str) -> str:
    try:
        ch = "ch%02d" % int(chapter)
    except ValueError:
        return ""
    return os.path.join(os.path.dirname(build_dir.rstrip("/\\")), ch,
                        "Example_%s_other_technologies_inline.html" % num)


def _page_panes(path: str) -> dict:
    """{tool: {"result", "values", "media"}} read from a published page."""
    with open(path, encoding="utf-8") as fh:
        s = fh.read()
    s = re.sub(r'data:[^"\')]+', "DATA", s)            # drop embedded media payloads
    starts = [(m.start(), m.group(1)) for m in _PANE.finditer(s)]
    out = {}
    for k, (i, tool) in enumerate(starts):
        j = starts[k + 1][0] if k + 1 < len(starts) else len(s)
        pane = s[i:j]
        rm = re.search(r'<span class="result">(.*?)</span><span class="sr-only">', pane, re.S)
        result = _text(rm.group(1)) if rm else ""
        media = []
        if re.search(r"<img\b", pane, re.I):
            media.append("image")
        if re.search(r"<video\b", pane, re.I):
            media.append("video")
        out[tool] = {"result": result, "values": _result_value(result), "media": media}
    return out


# ------------------------------------------------- chapters read from the page
# Chapter 8 is PATCHED IN PLACE (hawkes-other-technologies-widget, "Chapters 4 and 8
# are PATCHED IN PLACE", 1.59.3): the builder's panels are only the first pass, and
# apply_result_overrides / ch08_fixes / ch08_minn / spoken_pass then rewrite the
# published HTML. So the builder's tool functions do not describe what a student
# sees, and calling them was worse than stale: build_ch08_otech's EX is the JMP
# capture table (dicts with op/spec/res, no "function" key), discover_examples took
# it ahead of SPECS, and every non-JMP tool raised KeyError: 'function' (139 false
# OT-ABSENT on 2026-10-30). It also produced the retired 8.1.6a/8.1.6b split, where
# OT ships one Example_8.1.6, and missed the four minimum-sample-size pages.
#
# For these chapters the pages ARE the panels: one example per published page, the
# lead, steps, typed syntax and Result taken from the HTML. The builder supplies only
# what the page does not carry (the spec rows' slug, function and answer).
PAGE_SOURCE_CHAPTERS = {"8"}

_SR_ONLY = re.compile(r'<span class="sr-only">.*?</span>', re.S)


def _page_text(h: str) -> str:
    """Visible text: the spoken twins (sr-only) dropped so a formula is not read twice."""
    return _text(_SR_ONLY.sub("", h or ""))


def _page_syntax(h: str) -> list[str]:
    """What the student types: <kbd class="kbd">, <span class="mono"> and a
    <pre class="mono"> block (SPSS syntax) on the page.
    A kbd may nest a twin (<span aria-hidden>formula</span><span sr-only>words</span>),
    so match the kbd element whole and drop the twin before flattening."""
    out = []
    for m in re.finditer(r'<kbd class="kbd"[^>]*>(.*?)</kbd>|<span class="mono"[^>]*>(.*?)</span>'
                         r'|<pre class="mono"[^>]*>(.*?)</pre>', h or "", re.S | re.I):
        t = _page_text(next(g for g in m.groups() if g is not None))
        if t:
            out.append(t)
    return out


def _page_pane_full(pane: str) -> dict:
    lead = re.search(r'<p class="lead">(.*?)</p>', pane, re.S)
    ol = re.search(r'<ol class="steps">(.*?)</ol>', pane, re.S)
    steps_html = re.findall(r'<li>(.*?)</li>', ol.group(1), re.S) if ol else []
    rm = re.search(r'<span class="result">(.*?)</span>\s*</div>', pane, re.S)
    warn = re.search(r'<div class="warn[^"]*"[^>]*>(.*?)</div>', pane, re.S)
    media = []
    if re.search(r"<img\b", pane, re.I):
        media.append("image")
    if re.search(r"<video\b", pane, re.I):
        media.append("video")
    syntax = []
    for s in steps_html:
        syntax += _page_syntax(s)
    syntax += _page_syntax(lead.group(1) if lead else "")
    return {"lead": _page_text(lead.group(1)) if lead else "",
            "steps": [_page_text(s) for s in steps_html],
            "syntax": syntax,
            "result": _page_text(rm.group(1)) if rm else "",
            "warn": _page_text(warn.group(1)) if warn else "",
            "text": _page_text(pane),
            "media": media}


def snapshot_pages(mod: types.ModuleType, chapter: str, build_dir: str) -> dict:
    """One record per published page of a page-source chapter."""
    ch_dir = os.path.join(os.path.dirname(build_dir.rstrip("/\\")), "ch%02d" % int(chapter))
    pages = sorted(glob.glob(os.path.join(ch_dir, "Example_*_other_technologies_inline.html")))
    labels = {entry[0]: entry[1] for entry in discover_tools(mod, probe=None)}

    # The spec rows, grouped the way the builder groups them into pages
    # (main(): group_specs(SPECS + MINN.rows())).
    rows = list(getattr(mod, "SPECS", None) or [])
    minn = getattr(mod, "MINN", None)
    if minn is not None and callable(getattr(minn, "rows", None)):
        try:
            rows += list(minn.rows())
        except Exception:
            pass
    by_num = {}
    grp, gnum = getattr(mod, "group_specs", None), getattr(mod, "group_num", None)
    if rows and callable(grp) and callable(gnum):
        try:
            for g in grp(rows):
                by_num[gnum(g)] = g
        except Exception:
            by_num = {}
    ans = getattr(mod, "answer", None)

    out = {}
    for path in pages:
        num = re.match(r"Example_(.+?)_other_technologies_inline\.html$",
                       os.path.basename(path)).group(1)
        group = by_num.get(num, [])
        slugs = [r.get("slug") for r in group if r.get("slug")]
        slug = "ex_" + num.replace(".", "_")
        head = group[0] if group else {}
        with open(path, encoding="utf-8") as fh:
            s = re.sub(r'data:[^"\')]+', "DATA", fh.read())
        starts = [(m.start(), m.group(1)) for m in _PANE.finditer(s)]
        e = {"chapter": chapter, "lesson": lesson_and_num({"num": num}, chapter)[0],
             "slug": slug, "slugs": slugs,
             "op": (head.get("function") or "").strip().lower() or None,
             "res": None, "dp": None, "label": "", "prompt": "",
             "inputs": {"params": head.get("params", "")} if head else {},
             "page": os.path.relpath(path, os.path.dirname(build_dir.rstrip("/\\"))),
             "source": "page", "tools": {}}
        if group and callable(ans):
            try:
                e["res"] = ", ".join(str(ans(r)) for r in group)
            except Exception:
                pass
        for k, (i, tool) in enumerate(starts):
            j = starts[k + 1][0] if k + 1 < len(starts) else len(s)
            p = _page_pane_full(s[i:j])
            ev, hits = "vendor-doc", []
            for sl in (slugs or [slug]):
                ev1, h1 = _evidence(build_dir, tool, sl)
                hits += h1
                if ev1 == "screenshot":
                    ev = ev1
            if ev == "vendor-doc" and p["media"]:
                ev = "screenshot" if "image" in p["media"] else "recording"
            base = {"label": labels.get(tool, tool), "tier": TOOL_TIER.get(tool, "C"),
                    "evidence": ev, "captures": hits[:6]}
            if not p["steps"]:
                # No numbered steps: the pane is an "unavailable" note or a lone
                # Be aware! box. Either way the tool documents nothing here.
                e["tools"][tool] = {**base, "documented": False,
                                    "reason": (p["warn"] or p["lead"] or p["text"])[:300]
                                    or "no steps on the page"}
                continue
            e["tools"][tool] = {**base, "documented": True,
                                "lead": p["lead"], "steps": p["steps"],
                                "syntax": p["syntax"], "result": p["result"],
                                "values": _result_value(p["result"]),
                                "warn": p["warn"], "verified": bool(p["media"]),
                                "media": p["media"]}
        out[num] = e
    return out


def overlay_pages(examples: dict, build_dir: str) -> tuple[int, int]:
    """Replace each documented tool's result/values with the published page's, and
    record the page's pictures. Returns (pages read, panes updated)."""
    pages = panes = 0
    for num, rec in examples.items():
        if rec.get("source") == "page":       # already read whole from the page
            pages += 1
            continue
        path = _page_path(build_dir, rec.get("chapter", ""), num)
        if not path or not os.path.isfile(path):
            continue
        pages += 1
        live = _page_panes(path)
        rec["page"] = os.path.relpath(path, os.path.dirname(build_dir.rstrip("/\\")))
        for tool, t in rec.get("tools", {}).items():
            p = live.get(tool)
            if not p or not t.get("documented"):
                continue
            if p["result"]:
                t["builder_result"] = t.get("result", "")
                t["result"], t["values"] = p["result"], p["values"]
            if p["media"]:
                t["media"] = sorted(set(t.get("media", [])) | set(p["media"]))
                if t.get("evidence") == "vendor-doc":
                    t["evidence"] = "screenshot" if "image" in p["media"] else "recording"
            panes += 1
    return pages, panes


def main(argv=None):
    for _stream in (sys.stdout, sys.stderr):           # cp1252 consoles (Windows)
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--build-dir")
    ap.add_argument("--ch", nargs="*", help="chapter numbers, e.g. --ch 3 6")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--show", help="print one example and exit")
    args = ap.parse_args(argv)

    bdir = args.build_dir or find_build_dir()
    builders = sorted(glob.glob(os.path.join(bdir, "build_ch*_otech.py")))

    def chapter_of(path):
        m = re.search(r"build_ch0?(\d+)", os.path.basename(path))
        return m.group(1) if m else "?"

    if args.ch:
        want = {c.lstrip("0") for c in args.ch}
        builders = [b for b in builders if chapter_of(b) in want]
    if not builders:
        raise SystemExit("ot_snapshot: no builders matched.")

    examples, meta = {}, {}
    for path in builders:
        ch = chapter_of(path)
        name = os.path.basename(path)
        try:
            mod = load_builder(path, bdir)
            got = (snapshot_pages(mod, ch, bdir) if ch in PAGE_SOURCE_CHAPTERS
                   else snapshot_builder(mod, ch, bdir))
        except Exception as exc:
            meta[name] = {"chapter": ch, "status": "FAILED",
                          "error": "%s: %s" % (type(exc).__name__, exc)}
            print("  !! %-28s %s: %s" % (name, type(exc).__name__, exc))
            continue
        meta[name] = {"chapter": ch, "status": "ok", "examples": len(got),
                      "tools": [t[0] for t in discover_tools(mod, probe=None)]}
        examples.update(got)
        print("  ok %-28s ch%-3s %2d example(s), %d tool(s)"
              % (name, ch, len(got), len(discover_tools(mod, probe=None))))

    pages, panes = overlay_pages(examples, bdir)
    print("  pages: %d published page(s) read, %d tool pane(s) taken from the page" % (pages, panes))

    snap = {"generated": datetime.date.today().isoformat(),
            "build_dir": bdir, "builders": meta, "pages_read": pages,
            "example_count": len(examples), "examples": examples}

    if args.show:
        rec = examples.get(args.show)
        print(json.dumps(rec, indent=2, ensure_ascii=False) if rec
              else "no example %r (have %d)" % (args.show, len(examples)))
        return 0

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(snap, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("ot_snapshot: wrote %s (%d examples from %d builder(s))"
          % (args.out, len(examples), len(builders)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
