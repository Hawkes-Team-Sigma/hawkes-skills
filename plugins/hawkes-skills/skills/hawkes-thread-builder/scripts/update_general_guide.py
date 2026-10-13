#!/usr/bin/env python3
"""Update one thread's entry in the general Threads Instructor Guide (.docx).

The general guide, BEG_4e_Threaded_Datasets_Instructor_Guide.docx, is edited by
hand and lives on SharePoint; the repo copy must match the newest SharePoint copy.
So this script never rebuilds the guide. It edits the existing file in place,
for the threads you name, from the same data the trackers use:

  * Threads/_build/datasets2.json   name, emoji, status, secs, count, chrange (and,
                                    with --refresh-text, field, src, why)
  * Threads/THn/_build/thn_gaise_map.json   each lesson's main GAISE stage
                                    (falls back to datasets2 "gaise" words)
  * beg4_toc.json                   the BEG4 lesson titles

What it changes for each thread:
  1. the heading: "n.  <emoji> <name> (built | in progress | planned)"
  2. the lesson list: one line per lesson, "<stage icon> <bold number> <BEG4 title>"
     (stage icons only once the thread is built or mapped)
  3. the at-a-glance table row: lessons "k (built)" or "k", chapters; the Total row
     is re-summed. The row's SharePoint folder link is kept as it is.
  4. with --refresh-text: the Field, Source and "Why it works" lines.
Everything else in the guide (Part I, comments, other threads) is left alone.

    python update_general_guide.py GUIDE.docx --threads "<QB-source>/BEG4/json writer/Threads" \\
        --toc "<QB-source>/beg4_toc.json" --thread 7 [--thread 8 ...] [--refresh-text] [--out NEW.docx] [--dry-run]

--dry-run prints what would change and writes nothing. Always start from the newest
SharePoint copy (ask the author for it); render the result and look at it before saving.
"""
import argparse, copy, json, os, re, sys
import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

STAGE_IDS = ["context", "gathering", "investigation", "analysis", "communicating"]
ICON = {"context": "🔎", "gathering": "🗂️", "investigation": "📊", "analysis": "🧮", "communicating": "🎯"}
# lesson words in datasets2 "gaise" -> stage (same table as the BEG4 Showcase)
WORD = {"formulate": "context", "collect": "gathering", "prepare": "gathering", "source": "gathering",
        "display": "investigation", "summarize": "investigation", "organize": "investigation",
        "center": "investigation", "spread": "investigation", "measure": "investigation", "detect": "investigation",
        "compare": "analysis", "probability": "analysis", "combine": "analysis", "model": "analysis",
        "compute": "analysis", "estimate": "analysis", "aggregate": "analysis", "errors": "analysis",
        "analyze": "analysis", "present": "communicating", "decide": "communicating",
        "interpret": "communicating", "conclude": "communicating"}
STATUS = {"built": "built", "in_progress": "in progress", "planned": "planned"}
EMOJI_FONT = "Segoe UI Emoji"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def run(text, bold=False, emoji=False):
    r = OxmlElement("w:r"); rp = OxmlElement("w:rPr"); r.append(rp)
    if emoji:
        rf = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:eastAsia", "w:hAnsi", "w:cs"): rf.set(qn(a), EMOJI_FONT)
        rp.append(rf)
    if bold: rp.append(OxmlElement("w:b"))
    t = OxmlElement("w:t"); t.text = text; t.set(XML_SPACE, "preserve"); r.append(t)
    return r


def clear_runs(p_el):
    """Remove text runs and bookmarks, keep pPr and any hyperlink wrapper (emptied)."""
    for r in list(p_el.iter(qn("w:r"))): r.getparent().remove(r)
    for b in list(p_el.iter(qn("w:bookmarkStart"))) + list(p_el.iter(qn("w:bookmarkEnd"))):
        b.getparent().remove(b)


def secs_key(s):
    return [int(x) for x in str(s).split(".")]


def lesson_titles(toc_path):
    t = json.load(open(toc_path, encoding="utf-8"))
    cols = t["columns"]; out = {}
    for r in t["rows"]:
        row = dict(zip(cols, r)) if isinstance(r, list) else r
        pre, name = str(row.get("Lesson Prefix", "")), re.sub(r"\s+", " ", str(row.get("LessonName") or "")).strip()
        if re.fullmatch(r"\d+\.\d+", pre) and name and pre not in out: out[pre] = name
    return out


def stages_for(n, t, threads_dir):
    mp = os.path.join(threads_dir, f"TH{n}", "_build", f"th{n}_gaise_map.json")
    st = {}
    if os.path.isfile(mp):
        for k, q in (json.load(open(mp, encoding="utf-8")).get("questions") or {}).items():
            m = re.search(r"BEG_4e_(\d+)_(\d+)_TH\d+", k)
            if m and q.get("main") in ICON: st[f"{m.group(1)}.{m.group(2)}"] = q["main"]
        return st, True
    for g in t.get("gaise") or []:
        sec, _, word = str(g).partition(" ")
        sid = WORD.get(word.strip().lower())
        if sid: st[sec] = sid
    return st, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guide"); ap.add_argument("--threads", required=True); ap.add_argument("--toc", required=True)
    ap.add_argument("--thread", type=int, action="append", required=True)
    ap.add_argument("--refresh-text", action="store_true"); ap.add_argument("--out"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    plan = {t["n"]: t for t in json.load(open(os.path.join(a.threads, "_build", "datasets2.json"), encoding="utf-8"))}
    titles = lesson_titles(a.toc)
    d = docx.Document(a.guide); body = d.element.body
    P = lambda e: docx.text.paragraph.Paragraph(e, d)
    changes = []

    def heading(n):
        for e in body:
            if e.tag == qn("w:p") and P(e).style.name.startswith("Heading") and re.match(rf"{n}\.\s", P(e).text):
                return e
        return None

    for n in a.thread:
        t = plan.get(n)
        if not t: sys.exit(f"TH{n} is not in datasets2.json")
        h = heading(n)
        if h is None: sys.exit(f"TH{n}: no heading starting '{n}.' in the guide (add the thread's entry by hand first)")
        status = (t.get("status") or ("built" if t.get("built") else "planned")).lower()
        built = status == "built"
        secs = sorted([str(s) for s in t.get("secs") or []], key=secs_key)
        stage, mapped = stages_for(n, t, a.threads)
        use_icons = built or mapped

        # 1. heading: keep the guide's own title (it may be longer than the tracker's
        # short name) unless --refresh-text; set the status and the spacing
        m_h = re.match(rf"{n}\.\s+([^\sA-Za-z0-9\"“'(]+)\s*(.*?)\s*(\((?:built|planned|in progress)\))?\s*$", P(h).text)
        cur_title = (m_h.group(2) if m_h else "").strip()
        title = t["name"] if (a.refresh_text or not cur_title) else cur_title
        new_h = f"{n}.  {t.get('emoji', '')} {title} ({STATUS.get(status, status)})"
        if P(h).text != new_h:
            changes.append(f"TH{n} heading: {P(h).text!r} -> {new_h!r}")
            link = h.find(qn("w:hyperlink")); clear_runs(h); tgt = link if link is not None else h
            for r in (run(f"{n}.  "), run(t.get("emoji", ""), emoji=True), run(f" {title} ({STATUS.get(status, status)})")):
                tgt.append(r)

        # walk the thread's block: label lines, then the lesson lines
        block = []
        e = h.getnext()
        while e is not None and e.tag == qn("w:p") and P(e).style.name == "List Paragraph":
            block.append(e); e = e.getnext()
        lab = {re.match(r"(Field|Source|Interactive|Why it works|Lessons):", P(x).text).group(1): x
               for x in block if re.match(r"(Field|Source|Interactive|Why it works|Lessons):", P(x).text)}
        if "Lessons" not in lab: sys.exit(f"TH{n}: no 'Lessons:' line under the heading")
        old_lessons = block[block.index(lab["Lessons"]) + 1:]

        # 4. optional text refresh
        if a.refresh_text:
            for key, val in (("Field", t.get("field")), ("Why it works", t.get("why"))):
                if val and key in lab and P(lab[key]).text != f"{key}: {val}":
                    changes.append(f"TH{n} {key}: refreshed from datasets2.json")
                    x = lab[key]; clear_runs(x); x.append(run(f"{key}: ", bold=True)); x.append(run(val))
            src = (t.get("src") or "").strip()
            if src and "Source" in lab and src.replace("https://", "").replace("www.", "") not in P(lab["Source"]).text.replace("www.", ""):
                changes.append(f"TH{n} Source: {src}")
                x = lab["Source"]
                for hl in list(x.findall(qn("w:hyperlink"))): x.remove(hl)
                clear_runs(x); x.append(run("Source: ", bold=True))
                from docx.opc.constants import RELATIONSHIP_TYPE as RT
                hl = OxmlElement("w:hyperlink"); hl.set(qn("r:id"), d.part.relate_to(src, RT.HYPERLINK, is_external=True))
                lr = run(src.replace("https://", "")); st = OxmlElement("w:rStyle"); st.set(qn("w:val"), "Hyperlink")
                lr.find(qn("w:rPr")).insert(0, st); hl.append(lr); x.append(hl)

        # 2. lesson list
        want = []
        for s in secs:
            ttl = titles.get(s, "")
            if not ttl: changes.append(f"TH{n} {s}: no BEG4 title in the TOC (line left without a title)")
            want.append((ICON.get(stage.get(s)) if use_icons else None, s, ttl))
        have = [P(x).text.strip() for x in old_lessons]
        new_txt = [f"{ic or ''}{' ' if ic else ''}{s} {ttl}".strip() for ic, s, ttl in want]
        if have != new_txt:
            changes.append(f"TH{n} lessons:\n    was: " + "\n         ".join(have) + "\n    now: " + "\n         ".join(new_txt))
            tmpl = old_lessons[0] if old_lessons else lab["Lessons"]
            anchor = lab["Lessons"]
            for ic, s, ttl in want:
                p = copy.deepcopy(tmpl); clear_runs(p)
                for hl in list(p.findall(qn("w:hyperlink"))): p.remove(hl)
                if ic: p.append(run(ic, emoji=True)); p.append(run(" "))
                p.append(run(s, bold=True)); p.append(run(f" {ttl}"))
                anchor.addnext(p); anchor = p
            for x in old_lessons: x.getparent().remove(x)

        # 3. at-a-glance row
        g = next((docx.table.Table(x, d) for x in body if x.tag == qn("w:tbl")
                  and docx.table.Table(x, d).rows[0].cells[0].text.strip() == "#"), None)
        if g is None: sys.exit("no at-a-glance table (first cell '#')")
        hdr = [c.text.strip() for c in g.rows[0].cells]
        li, ci = hdr.index("Lessons"), hdr.index("Chapters")
        row = next((r for r in g.rows[1:] if r.cells[0].text.strip() == str(n)), None)
        if row is None: sys.exit(f"TH{n}: no row {n} in the at-a-glance table")
        count = len(secs) if secs else int(t.get("count") or 0)
        for idx, val in ((li, f"{count} (built)" if built else str(count)), (ci, t.get("chrange") or row.cells[ci].text)):
            c = row.cells[idx]
            if c.text.strip() != val:
                changes.append(f"TH{n} table {hdr[idx]}: {c.text.strip()!r} -> {val!r}")
                rs = c.paragraphs[0].runs
                if rs:
                    rs[0].text = val
                    for r in rs[1:]: r.text = ""
                else: c.paragraphs[0].add_run(val)
        tot = next((r for r in g.rows if r.cells[1].text.strip() == "Total"), None)
        if tot is not None:
            s = sum(int(m.group()) for r in g.rows[1:] if r.cells[0].text.strip().isdigit()
                    for m in [re.match(r"\d+", r.cells[li].text.strip())] if m)
            if tot.cells[li].text.strip() != str(s):
                changes.append(f"Total lessons: {tot.cells[li].text.strip()} -> {s}")
                rs = tot.cells[li].paragraphs[0].runs; rs[0].text = str(s)
                for r in rs[1:]: r.text = ""

    print("\n".join(changes) if changes else "no changes")
    if not a.dry_run and changes:
        out = a.out or a.guide
        d.save(out); print("saved", out)


if __name__ == "__main__":
    main()
