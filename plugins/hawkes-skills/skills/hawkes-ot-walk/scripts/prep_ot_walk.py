#!/usr/bin/env python3
r"""Freeze Other Technologies widgets and split them into one folder per tool, so every
reviewer works from the same material.

    python prep_ot_walk.py RUN_FOLDER 11.2.1 9.2.2 ...      # examples
    python prep_ot_walk.py RUN_FOLDER ch11                   # a whole chapter

Writes, under RUN_FOLDER:
  widgets/<file>.html            frozen copies + SHA256.txt + SOURCE.txt (beg-evaluation commit)
  walk/<ex>/<tool>/panel.md       what the student reads, in order: badge, Be aware notes,
                                  lead, steps (numbered, sub-steps lettered), Result line,
                                  data block, then every picture with its toggle label,
                                  alt text and caption; the tool's Sources lines; plus the
                                  spoken (sr-only) twins
  walk/<ex>/<tool>/img_<n>.png    every picture of the panel, decoded
  walk/<ex>/<tool>/panel.html     the panel's own HTML (pictures replaced by img_<n>.png)
  walk/<ex>/versions.md           the tool-version manifest rows for these panels
                                  (tool_manifest.json); where the manifest says "unknown",
                                  the version a capture/probe log of that chapter prints
  walk/INDEX.md                   list of examples x tools with picture counts

Nothing in beg-evaluation is changed.
"""
import base64
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import lxml.html

OT = r"C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies"
MANIFEST = os.path.join(OT, "_build", "tool_manifest.json")
TOOLS = {"xl": "Excel", "ds": "Desmos", "mt": "Minitab", "r": "R", "rg": "Rguroo",
         "sp": "SPSS", "jmp": "JMP", "hk": "Hawkes"}


def has_class(c):
    return 'contains(concat(" ", normalize-space(@class), " "), " %s ")' % c


def text_of(el, spoken=False):
    """Visible text (spoken=False drops sr-only) or spoken text (drops aria-hidden)."""
    el = lxml.html.fromstring(lxml.html.tostring(el, encoding="unicode", with_tail=False))
    xp = './/*[@aria-hidden="true"]' if spoken else './/*[%s]' % has_class("sr-only")
    for x in el.xpath(xp):
        x.drop_tree()
    if spoken:
        for im in el.xpath('.//img'):
            sp = lxml.html.Element("span")
            sp.text = " [image: %s] " % (im.get("alt") or "NO ALT")
            sp.tail = im.tail
            im.getparent().replace(im, sp)
    # Block elements end with a space in BOTH modes, so a method heading and its first
    # sub-step do not run together ("Rejection Region MethodIn ...", OT walk 11.2.1 T2).
    for b in el.xpath('.//li|.//p|.//div|.//button|.//h5|.//ol|.//ul|.//span[%s]' % has_class("cap")):
        b.tail = " " + (b.tail or "")
        if b.tag in ("ol", "ul"):   # "<b>Rejection Region Method</b><ol>": space before the list too
            prev = b.getprevious()
            if prev is not None:
                prev.tail = (prev.tail or "") + " "
            else:
                b.getparent().text = (b.getparent().text or "") + " "
    for k in el.xpath('.//kbd'):
        k.text = "[" + (k.text_content() or "") + "]"
        for c in list(k):
            k.remove(c)
    return re.sub(r"\s+", " ", el.text_content()).strip()


def sources_for(doc, name):
    """The widget's shared Sources block (details.qsrc, after the panels): this tool's lines."""
    out = []
    for li in doc.xpath('//details[%s]//li' % has_class("qsrc")):
        b = li.xpath('./b')
        # the whole name, not a prefix: "R" must not pick up the Rguroo line (OT walk 11.1 T3)
        if b and (b[0].text_content() or "").strip() == name:
            links = [a.get("href") for a in li.xpath('.//a') if a.get("href")]
            out.append(text_of(li) + ("  \n   links: " + ", ".join(links) if links else ""))
    return out


LOG_HINTS = {   # tool -> (file-name keyword, version pattern); capture and probe logs in _build
    "r": ("r_", r'R version (\d+\.\d+\.\d+)'),
    "jmp": ("jmp", r'JMP[^\n]{0,30}?(\d{2}\.\d+\.\d+)'),
    "sp": ("spss", r'(?:IBM SPSS Statistics|SPSS Statistics|SPSS)[^\n]{0,12}?(\d{2}\.\d+\.\d+[\.\d()]*)'),
    "mt": ("minitab", r'Minitab[^\n]{0,20}?(\d{2}\.\d+\.\d+)'),
    "xl": ("excel", r'(Version \d{4} \(Build [\d.]+\)|\d{4}-build-[\d.]+)'),
}


PIC_HINTS = {"r": r"\bR (\d+\.\d+\.\d+)\b"}   # the RStudio console header ("R 4.6.2 . ~/")


def picture_version(k, pan):
    """OT walk 1.3 I5 (2026-12-05): the version printed in the panel's own pictures, read from the
    OCR text check_result_vs_picture.py already cached (.ocr_cache.json); runs no OCR itself."""
    if k not in PIC_HINTS:
        return ""
    try:
        cache = json.load(open(os.path.join(OT, "_build", ".ocr_cache.json"), encoding="utf-8"))
    except Exception:
        return ""
    found = []
    for img in pan.xpath('.//img'):
        m = re.match(r"data:image/\w+;base64,(.*)", img.get("src", ""), re.S)
        if m:
            t = cache.get(hashlib.sha1(base64.b64decode(m.group(1))).hexdigest(), "")
            found += re.findall(PIC_HINTS[k], t)
    return ", ".join(dict.fromkeys(found))


def log_version(k, ex):
    """Newest version string a capture/probe log of this tool and chapter prints, or ''."""
    if k not in LOG_HINTS:
        return ""
    key, pat = LOG_HINTS[k]
    ch = "ch%02d" % int(ex.split(".")[0])
    slug = "ex_" + ex.replace(".", "_")
    best = (0, "")
    for f in glob.glob(os.path.join(OT, "_build", "*")):
        n = os.path.basename(f).lower()
        if not (n.endswith((".txt", ".log")) and key in n) or os.path.getsize(f) > 5_000_000:
            continue
        t = open(f, encoding="utf-8", errors="replace").read()
        if ch not in n and slug not in t:
            continue
        found = [g for m in re.finditer(pat, t) for g in m.groups() if g]
        if found and os.path.getmtime(f) > best[0]:
            best = (os.path.getmtime(f), "%s (%s)" % (", ".join(dict.fromkeys(found)), os.path.basename(f)))
    return best[1]


def find_widgets(args):
    files = []
    for a in args:
        if re.fullmatch(r"ch\d\d", a):
            files += sorted(glob.glob(os.path.join(OT, a, "*.html")))
        else:
            ch = "ch%02d" % int(a.split(".")[0])
            hit = glob.glob(os.path.join(OT, ch, "Example_%s_other_technologies*.html" % a))
            if not hit:
                sys.exit("no widget for example %s in %s" % (a, ch))
            files += hit
    return files


def steps_md(ol, depth=0):
    out = []
    items = ol.xpath('./li')
    for i, li in enumerate(items, 1):
        sub = li.xpath('./ol')
        li2 = lxml.html.fromstring(lxml.html.tostring(li, encoding="unicode", with_tail=False))
        for x in li2.xpath('./ol'):
            x.drop_tree()
        mark = ("%d." % i) if depth == 0 else ("%s." % (chr(96 + i) if i <= 26 else "z%d" % (i - 26)))   # 11.4 panels have more than 16 sub-steps
        out.append("%s%s %s" % ("    " * depth, mark, text_of(li2)))
        for s in sub:
            out += steps_md(s, depth + 1)
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    run = os.path.abspath(sys.argv[1])
    files = find_widgets(sys.argv[2:])
    os.makedirs(os.path.join(run, "widgets"), exist_ok=True)
    manifest = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}
    commit = subprocess.run(["git", "-C", OT, "log", "-1", "--format=%H %cs %s"],
                            capture_output=True, text=True).stdout.strip()
    sha_lines, index = [], ["| Example | " + " | ".join(TOOLS.values()) + " |",
                            "|---|" + "---|" * len(TOOLS)]
    for f in files:
        base = os.path.basename(f)
        shutil.copy2(f, os.path.join(run, "widgets", base))
        raw = open(f, "rb").read()
        sha_lines.append("%s  %s" % (hashlib.sha256(raw).hexdigest(), base))
        ex = re.sub(r"_other_technologies.*", "", base).replace("Example_", "")
        doc = lxml.html.fromstring(raw.decode("utf-8"))
        row = ["| " + ex]
        vers = ["# Tool versions behind the pictures, Example %s" % ex, "",
                "| Tool | Pictures last changed | Tool version at capture | Source |", "|---|---|---|---|"]
        for k, name in TOOLS.items():
            pans = doc.xpath('//div[@role="tabpanel" and @data-k="%s"]' % k)
            if not pans:
                row.append("-")
                continue
            pan = pans[0]
            d = os.path.join(run, "walk", ex, k)
            os.makedirs(d, exist_ok=True)
            md = ["# %s panel, Example %s" % (name, ex), ""]
            for b in pan.xpath('.//h5[%s]' % has_class("badge")):
                md.append("**Badge:** " + text_of(b))
            for w in pan.xpath('.//*[%s]' % has_class("warn")):
                md.append("**Note box (%s):** %s" % (w.get("class"), text_of(w)))
            for p in pan.xpath('.//p[%s]' % has_class("lead")):
                md.append("**Lead:** " + text_of(p))
            for x in pan.xpath('.//*[%s or %s]' % (has_class("mnote"), has_class("mhdr"))):
                md.append("**Method note:** " + text_of(x))
            md += ["", "## Steps", ""]
            for ol in pan.xpath('.//ol[%s]' % has_class("steps")):
                md += steps_md(ol)
            md += ["", "## Result", ""]
            md += [text_of(r) for r in pan.xpath('.//*[%s]' % has_class("result"))]
            data = pan.xpath('.//*[%s]' % has_class("rawdata"))
            if data:
                md += ["", "## Data block (as Copy Data puts it on the clipboard)", "", "```"]
                md += [x.text_content().strip() for x in data]
                md += ["```"]
            md += ["", "## Pictures", ""]
            toggles = [text_of(b) for b in pan.xpath('.//button[%s]' % has_class("mttab"))]
            imgs = pan.xpath('.//img')
            for n, im in enumerate(imgs, 1):
                src = im.get("src", "")
                m = re.match(r"data:image/(\w+);base64,(.*)", src, re.S)
                fn = "img_%d.%s" % (n, (m.group(1) if m else "png").replace("jpeg", "jpg"))
                if m:
                    open(os.path.join(d, fn), "wb").write(base64.b64decode(m.group(2)))
                    im.set("src", fn)
                cap = im.getparent().xpath('.//*[%s]' % has_class("cap"))
                md.append("%d. `%s`%s  \n   alt: %s  \n   caption: %s" % (
                    n, fn, (" (toggle: %s)" % toggles[n - 1]) if n <= len(toggles) else "",
                    im.get("alt", "(none)"), text_of(cap[0]) if cap else "(none)"))
            for vn, v in enumerate(pan.xpath('.//video'), 1):
                for s in v.xpath('.//source') + [v]:
                    m = re.match(r"data:video/(\w+);base64,(.*)", s.get("src", ""), re.S)
                    if m:
                        fn = "video_%d.%s" % (vn, m.group(1))
                        open(os.path.join(d, fn), "wb").write(base64.b64decode(m.group(2)))
                        s.set("src", fn)
                        md.append("Video file: `%s` (open it in the browser and pause to read each "
                                  "value; no frame extractor is installed)" % fn)
                        break
                md.append("Video label: %s" % (v.get("aria-label") or v.get("title") or "(no label)"))
            src = sources_for(doc, name)
            md += ["", "## Sources (this tool's lines of the widget's Sources block)", ""]
            md += ["- " + x for x in src] if src else ["(none for this tool)"]
            md += ["", "## Spoken text (what a screen reader reads, in order)", "", text_of(pan, spoken=True)]
            open(os.path.join(d, "panel.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
            open(os.path.join(d, "panel.html"), "w", encoding="utf-8").write(
                lxml.html.tostring(pan, encoding="unicode"))
            row.append("%d pic%s" % (len(imgs), "s" if len(imgs) != 1 else "") + (" + video" if pan.xpath('.//video') else ""))
            m = manifest.get("panels", {}).get("%s|%s" % (ex, k), {})
            ver, srcv = m.get("tool_version", "unknown"), m.get("source", "")
            if ver.startswith("unknown") and picture_version(k, pan):
                ver, srcv = picture_version(k, pan) + " (picture header)", "OCR cache"
            if ver.startswith("unknown"):
                hint = log_version(k, ex)
                if hint:
                    ver, srcv = hint.split(" (")[0] + " (capture log)", "log " + hint.split(" (", 1)[1].rstrip(")")
            vers.append("| %s | %s | %s | %s |" % (name, m.get("pictures_changed", "not in manifest"), ver, srcv))
        cur = manifest.get("current", {})
        if cur:
            vers += ["", "Current tool versions (tool_manifest.py current, %s):" % manifest.get("current_checked", "?"), ""]
            vers += ["- %s: %s" % (TOOLS.get(t, t), v) for t, v in cur.items()]
        open(os.path.join(run, "walk", ex, "versions.md"), "w", encoding="utf-8").write("\n".join(vers) + "\n")
        index.append(" | ".join(row) + " |")
    open(os.path.join(run, "widgets", "SHA256.txt"), "w").write("\n".join(sha_lines) + "\n")
    open(os.path.join(run, "widgets", "SOURCE.txt"), "w").write("beg-evaluation " + commit + "\n")
    open(os.path.join(run, "walk", "INDEX.md"), "w", encoding="utf-8").write("\n".join(index) + "\n")
    print("froze %d widget(s) into %s" % (len(files), run))


if __name__ == "__main__":
    main()
