#!/usr/bin/env python3
"""
a11y_sronly_convert.py -- migrate QB content from the retired role="img" +
aria-label pattern to the official house pattern.

Official source: "Question Builder Accessibility Support" (Hawkes accessibility
team) + the format reply of 2026-08-13. See
references/ACCESSIBILITY_MARKUP_STANDARDS.md section 0 and 4b.

  inline   <span role="img" aria-label="X">V</span>
        -> <span aria-hidden="true">V</span><span class="sr-only">X</span>

  svg      <svg ... role="img" aria-label="DESC">PATHS</svg>
        -> <svg ... role="img" aria-labelledby="dN tN"><title id="tN">SHORT</title>
           <g aria-hidden="true">PATHS</g></svg><div class="sr-only" id="dN">DESC</div>

Operates on the RAW file text so JSON escaping (\") and existing formatting are
preserved byte-for-byte outside the rewritten spans.

Usage:
    python a11y_sronly_convert.py --root <dir> [--apply] [--report out.csv]

Without --apply it is a dry run: nothing is written, counts are printed.
With --apply each changed file is backed up to <name>.pre_sronly.bak first.
"""

import argparse
import csv
import os
import re
import sys

# ---------------------------------------------------------------- quote token
# HTML inside a JSON string carries \" ; the same HTML in an .html file carries ".
Q = r'\\{0,2}"'          # matches "  or  \"  or  \\"


def q(s):
    """Render a quote the same way the surrounding text does."""
    return s


# ------------------------------------------------------------------ short title
_SPLITS = [" with ", " from ", " of the ", ": ", ". ", ", "]


def short_title(desc, limit=60):
    """Derive a short <title> from the full description."""
    d = desc.strip()
    if len(d) <= limit:
        return d.rstrip(".")
    best = None
    for sep in _SPLITS:
        i = d.find(sep)
        if i >= 4 and (best is None or i < best):
            best = i
    if best is not None:
        return d[:best].rstrip(" ,.:;")
    return d[:limit].rsplit(" ", 1)[0].rstrip(" ,.:;")


# ------------------------------------------------------------------- patterns
SVG_RE = re.compile(
    r'<svg\b(?P<attrs>[^>]*?)>(?P<body>.*?)</svg>',
    re.I | re.S,
)
# Innermost-only: the body may not contain another opening tag of the same name.
# Applied repeatedly so nested wrappers (a styled <span> around a labelled one)
# are unwrapped from the inside out.
INLINE_RE = re.compile(
    r'<(?P<tag>span|code)\b(?P<attrs>[^>]*?)>'
    r'(?P<body>(?:(?!<(?P=tag)\b)(?!</(?P=tag)>).)*)'
    r'</(?P=tag)>',
    re.I | re.S,
)
ROLE_IMG_RE = re.compile(r'\s*role=' + Q + r'img' + Q, re.I)
ARIA_LABEL_RE = re.compile(r'\s*aria-label=(?P<q>' + Q + r')(?P<val>.*?)(?P=q)', re.I | re.S)
STYLE_TAG_RE = re.compile(r'</style>', re.I)
TITLE_TAG_RE = re.compile(r'</title>', re.I)


def detect_quote(text):
    """Return the quote token this file uses inside HTML attributes."""
    return '\\"' if '=\\"' in text else '"'


class Converter:
    def __init__(self, quote):
        self.qt = quote
        self.n = 0
        self.svg_count = 0
        self.inline_count = 0
        self.skipped = []

    def _ids(self):
        self.n += 1
        return f"a11yDesc{self.n}", f"a11yTitle{self.n}"

    # ---------------------------------------------------------------- svg
    def convert_svg(self, m):
        attrs, body = m.group("attrs"), m.group("body")
        lab = ARIA_LABEL_RE.search(attrs)
        if not lab:
            return m.group(0)
        desc = lab.group("val")
        if "aria-labelledby" in attrs.lower():
            return m.group(0)

        did, tid = self._ids()
        Qt = self.qt

        # An authored <title> is kept and reused rather than duplicated -- but it
        # must carry the id that aria-labelledby points at, or the reference
        # dangles and the figure ends up unnamed.
        existing = re.search(r'<title\b(?P<a>[^>]*)>', body, re.I)
        if existing:
            has_id = re.search(r'\bid=(?P<q>' + Q + r')(?P<v>.*?)(?P=q)',
                               existing.group("a"), re.I | re.S)
            if has_id:
                tid = has_id.group("v")          # adopt the authored id
            else:
                body = (body[:existing.start()]
                        + f"<title id={Qt}{tid}{Qt}{existing.group('a')}>"
                        + body[existing.end():])
            title = ""
            pos = TITLE_TAG_RE.search(body)
            cut = pos.end() if pos else 0
        else:
            title = f"<title id={Qt}{tid}{Qt}>{short_title(desc)}</title>"
            pos = STYLE_TAG_RE.search(body)
            cut = pos.end() if pos else 0

        new_attrs = ARIA_LABEL_RE.sub("", attrs)
        new_attrs = ROLE_IMG_RE.sub("", new_attrs).rstrip()
        new_attrs += f" role={Qt}img{Qt} aria-labelledby={Qt}{did} {tid}{Qt}"

        head, tail = body[:cut], body[cut:]
        new_body = f"{head}{title}<g aria-hidden={Qt}true{Qt}>{tail}</g>"

        self.svg_count += 1
        return (f"<svg{new_attrs}>{new_body}</svg>"
                f"<div class={Qt}sr-only{Qt} id={Qt}{did}{Qt}>{desc}</div>")

    # ------------------------------------------------------------- inline
    def convert_inline(self, m):
        tag, attrs, body = m.group("tag").lower(), m.group("attrs"), m.group("body")
        if not ROLE_IMG_RE.search(attrs):
            return m.group(0)
        lab = ARIA_LABEL_RE.search(attrs)
        if not lab:
            return m.group(0)
        spoken = lab.group("val")

        keep = ARIA_LABEL_RE.sub("", ROLE_IMG_RE.sub("", attrs)).rstrip()
        Qt = self.qt
        visual = body if tag == "span" else f"<code{keep}>{body}</code>"
        carrier_attrs = keep if tag == "span" else ""

        self.inline_count += 1
        return (f"<span{carrier_attrs} aria-hidden={Qt}true{Qt}>{visual}</span>"
                f"<span class={Qt}sr-only{Qt}>{spoken}</span>")


def convert_text(text, max_passes=12):
    conv = Converter(detect_quote(text))
    out = SVG_RE.sub(conv.convert_svg, text)
    # Repeat until stable: INLINE_RE matches innermost elements only, so a
    # labelled span wrapped in a styled span is reached on the following pass.
    for _ in range(max_passes):
        nxt = INLINE_RE.sub(conv.convert_inline, out)
        if nxt == out:
            break
        out = nxt
    else:
        conv.skipped.append(("inline", "did not converge in %d passes" % max_passes))
    return out, conv


# ------------------------------------------------------------------- driver
SKIP_DIRS = {"__pycache__", ".git", "node_modules"}
SKIP_NAME = re.compile(r'(\.bak$|\.pre_sronly\.bak|_backup|\.bak_hist|index\.html$)', re.I)


def walk(root, exts=(".json",)):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(exts):
                continue
            p = os.path.join(dirpath, fn)
            if SKIP_NAME.search(p):
                continue
            yield p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--report")
    ap.add_argument("--ext", default=".json")
    args = ap.parse_args()

    rows = []
    tot_svg = tot_inline = 0
    for path in walk(args.root, tuple(args.ext.split(","))):
        try:
            text = open(path, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        if "aria-label" not in text:
            continue
        out, conv = convert_text(text)
        if conv.svg_count or conv.inline_count:
            rel = os.path.relpath(path, args.root)
            rows.append((rel, conv.svg_count, conv.inline_count,
                         len(conv.skipped), len(text), len(out)))
            tot_svg += conv.svg_count
            tot_inline += conv.inline_count
            if args.apply:
                with open(path + ".pre_sronly.bak", "w", encoding="utf-8") as f:
                    f.write(text)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(out)

    rows.sort(key=lambda r: -(r[1] + r[2]))
    mode = "APPLIED" if args.apply else "DRY RUN"
    print(f"[{mode}] files changed: {len(rows)}  svg: {tot_svg}  inline: {tot_inline}")
    for r in rows[:80]:
        print(f"  svg={r[1]:>5}  inline={r[2]:>4}  skip={r[3]:>3}  {r[0]}")

    if args.report:
        with open(args.report, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["file", "svg_converted", "inline_converted",
                        "skipped_nested", "bytes_before", "bytes_after"])
            w.writerows(rows)
        print(f"report -> {args.report}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
