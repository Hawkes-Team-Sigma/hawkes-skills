"""Build the shared walk material for a multi-reviewer walk of Hawkes QB writer JSONs (read-only on the questions).

  python prep_walk.py OUT_DIR WRITER.json|FOLDER|GLOB [more ...] [--qb-source C:\\...\\QB-source] [--no-shots]
                    [--thread THREAD_FOLDER]

OUT_DIR gets:
  questions/<file>            frozen copies + questions/SHA256.txt (the review is tied to these bytes)
  tags.md                     name, objectiveId, objective, field, difficulty, versions, parts per question
  prep_checks.md              walk_history.py (BEG4 Ch2 walk T-8, 2026-12-05): files whose git history has a revert or
                              deletion and a later return, or whose last content commit carries no approval (2.2.TB8
                              came back through "Tidy the project"); general error explanations with "The answer you
                              submitted is incorrect." before a list or a table (CW6). The merger lists each one.
  student_view/<name>.txt     EVERY version filled the way Learn's server fills it: stem, part question, answer
                              control, key, each choice / free-response wrong answer WITH its Explain Error,
                              the general error explanation, Hint, Step-By-Step, Solution
  student_view/<name>.json    the same as HTML (MathML intact), in the Learn-view scrape shape
  preview/<name>_all.html     Learn-look page, every version (Learn CSS, MathJax 4.1.0, Learn's page scripts)
  preview/<name>_v1.html      version 1 only
  shots/<name>_v1.png/.txt    full-page screenshot of version 1 with Hint/Solution opened + its innerText
                              (innerText carries the assistive MathML twin: what a screen reader gets)
  thread/                     --thread only: ORDER.md (lesson order), guides/*.txt (both guides as text, tables kept),
                              the _build arc file(s) and GAISE map, dataset.md (workbook sheets; long record sheets
                              cut to their first rows) and checks.txt (QB-source tools/check_thread_arc.py +
                              hawkes-thread-builder validate_thread.py)

Needs QB-source/tools/learn_viewer (writer_preview.py, build_learn_view.py) and, for shots, playwright + Chrome.
Pilot: BEG4 7.1, 2026-12-03 (QB-source Claude outputs/QB_multireview_pilot_7_1_2026-12-03).
"""
import argparse, glob, hashlib, html, json, os, re, shutil, sys

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("writer", nargs="+")
ap.add_argument("--qb-source", default=os.environ.get("HAWKES_QB_SOURCE", r"C:\Users\hassaf\GitHub\QB-source"))
ap.add_argument("--no-shots", action="store_true")
ap.add_argument("--thread", help="thread folder (BEG4/json writer/Threads/THn): lesson order + thread material")
a = ap.parse_args()

sys.path.insert(0, os.path.join(a.qb_source, "tools", "learn_viewer"))
import writer_preview as wp  # noqa: E402
import build_learn_view  # noqa: E402

files = [p for p in wp.expand(a.writer) if p.lower().endswith(".json")]
if not files:
    sys.exit("No writer files found.")


def lesson_key(path):
    m = re.search(r"_(\d+)_(\d+)_TH\d+", os.path.basename(path))
    return (int(m.group(1)), int(m.group(2))) if m else (999, 999)


if a.thread:
    files.sort(key=lesson_key)
OUT = os.path.abspath(a.out)
for sub in ("questions", "student_view", "preview", "shots", "_tmp"):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)


def strip(h):
    h = re.sub(r"<annotation[^>]*>.*?</annotation>", "", h or "", flags=re.S)
    h = re.sub(r"<(br|/p|/div|/li|/tr|mtr)[^>]*>", "\n", h)
    h = re.sub(r"<(td|th|mtd)[^>]*>", " | ", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h).replace("\u00a0", " ")
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", h)).strip()


def screens_text(block, hk, bk):
    return "\n---\n".join(strip(s.get(hk, "")) + "\n" + strip(s.get(bk, "")) for s in (block or {}).get("screens", []))


def answers_text(d, step, r):
    out = []
    for i, ans in enumerate(step.get("answers", []), 1):
        ok = str(ans.get("isCorrect")).lower() == "true"
        if "text" in ans:
            shown = strip(wp.fill(ans.get("text", ""), d, r))
        else:
            shown = strip(wp.fill_latex(ans.get("value", ""), d, r))
        line = "  %d. [%s, credit %s] %s" % (i, "CORRECT" if ok else "wrong", ans.get("credit", ""), shown)
        ee = strip(wp.fill(ans.get("explainError", ""), d, r))
        if ee:
            line += "\n     Explain Error: " + ee
        out.append(line)
    return "\n".join(out)


shas, pages, tags = [], [], ["| Question | objectiveId | objective | field | difficulty | versions | parts |", "|---|---|---|---|---|---|---|"]
for p in files:
    base = os.path.basename(p)
    name = os.path.splitext(base)[0]
    shutil.copy2(p, os.path.join(OUT, "questions", base))
    shas.append("%s  %s" % (hashlib.sha256(open(p, "rb").read()).hexdigest(), base))
    d = json.load(open(p, encoding="utf-8"))
    rows = wp.n_rows(d)
    tags.append("| %s | %s | %s | %s | %s | %d | %d |" % (d.get("name", name), d.get("objectiveId", ""), d.get("objective", ""),
                                                        d.get("field", ""), d.get("difficulty", ""), rows, len(d.get("steps", []))))
    sc = wp.as_scrape([p])
    json.dump(sc, open(os.path.join(OUT, "student_view", name + ".json"), "w", encoding="utf-8"), indent=1)
    lines = ["%s | objective %s: %s | field %s | difficulty %s" % (d.get("name"), d.get("objectiveId"), d.get("objective"),
                                                                   d.get("field"), d.get("difficulty"))]
    for r, seed in enumerate(sc["pcns"][0]["seeds"]):
        lines.append("=" * 70 + "\nVERSION %d" % (r + 1))
        for st, part in zip(d.get("steps", []), seed["parts"]):
            fp = part["fullPartContent"]
            lines.append("\n## Part %s  [%s]%s" % (part["partNumber"], part["answerTemplateURI"],
                                                   "  settings: " + json.dumps(st.get("metadata", {}), ensure_ascii=False)[:300]))
            if str(part["partNumber"]) == "1":
                lines.append("STEM: " + strip(fp["QuestionDescription"]))
            lines.append("QUESTION: " + strip(fp["PartDescription"]))
            lines.append("KEY: " + strip(part["correctAnswerHTML"]))
            lines.append("ANSWERS:\n" + answers_text(d, st, r))
            gee = strip(wp.fill(st.get("explainError", ""), d, r))
            if gee:
                lines.append("GENERAL ERROR EXPLANATION: " + gee)
            for lab, k, hk, bk in (("HINT", "hint", "hintHeaderHTML", "hintHTML"),
                                   ("STEP-BY-STEP", "sbs", "sbsHeaderHTML", "sbsHTML"),
                                   ("SOLUTION", "solution", "solutionHeaderHTML", "solutionHTML")):
                t = screens_text(part[k], hk, bk)
                if t:
                    lines.append("%s:\n%s" % (lab, t))
    open(os.path.join(OUT, "student_view", name + ".txt"), "w", encoding="utf-8").write("\n".join(lines))
    for nrows, suffix in ((0, "_all"), (1, "_v1")):
        tmp = os.path.join(OUT, "_tmp", name + ".json")
        json.dump(wp.as_scrape([p], nrows), open(tmp, "w", encoding="utf-8"))
        build_learn_view.build(tmp, os.path.join(OUT, "preview", name + suffix + ".html"), set(), 0)
        os.remove(tmp)
    pages.append((name, os.path.join(OUT, "preview", name + "_v1.html")))
    print("prepared", name, rows, "versions")
open(os.path.join(OUT, "questions", "SHA256.txt"), "w").write("\n".join(shas) + "\n")
open(os.path.join(OUT, "tags.md"), "w", encoding="utf-8").write("\n".join(tags) + "\n")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk_history  # noqa: E402
chk, n_hist, n_gee = walk_history.report(files, a.qb_source)
open(os.path.join(OUT, "prep_checks.md"), "w", encoding="utf-8").write("\n".join(chk) + "\n")
print("prep checks: %d history line(s), %d GEE filler line(s) -> prep_checks.md" % (n_hist, n_gee))
shutil.rmtree(os.path.join(OUT, "_tmp"), ignore_errors=True)
# every Hint on its own row for the math reviewer's verdicts (Hala 2026-12-07)
import subprocess  # noqa: E402
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "hint_table.py"), OUT]
               + files + ["--qb-source", a.qb_source], check=True)



def docx_text(path):
    """Paragraphs and table rows of a .docx as plain text (tables as | cells |)."""
    import zipfile
    x = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
    body = x[x.find("<w:body"):]
    out = []
    for m in re.finditer(r"<w:tbl>.*?</w:tbl>|<w:p[ >].*?</w:p>", body, flags=re.S):
        blk = m.group(0)
        if blk.startswith("<w:tbl>"):
            for row in re.findall(r"<w:tr[ >].*?</w:tr>", blk, flags=re.S):
                cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                         for c in re.findall(r"<w:tc>.*?</w:tc>", row, flags=re.S)]
                out.append("| " + " | ".join(cells) + " |")
        else:
            t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<w:(br|tab)/>", " ", blk))).strip()
            if t:
                out.append(t)
    return "\n".join(out)


if a.thread:
    import subprocess
    TD = os.path.abspath(a.thread)
    TO = os.path.join(OUT, "thread")
    os.makedirs(os.path.join(TO, "guides"), exist_ok=True)
    n = re.search(r"TH(\d+)", os.path.basename(TD.rstrip("\\/")))
    n = n.group(1) if n else ""
    order = ["# Lesson order (read the questions in this order; Learn may show practice questions 4 onward in any order)", ""]
    for i, f in enumerate(files, 1):
        k = lesson_key(f)
        d = json.load(open(f, encoding="utf-8"))
        order.append("%d. %d.%d  %s  (%s; stage %s)" % (i, k[0], k[1], d.get("name", ""), os.path.basename(f), d.get("gaise", "")))
    open(os.path.join(TO, "ORDER.md"), "w", encoding="utf-8").write("\n".join(order) + "\n")
    for g in sorted(glob.glob(os.path.join(TD, "*.docx"))):
        open(os.path.join(TO, "guides", os.path.splitext(os.path.basename(g))[0] + ".txt"), "w",
             encoding="utf-8").write(docx_text(g))
    for pat in ("*_ARC.md", "*arc*.json", "*gaise_map.json"):
        for f in glob.glob(os.path.join(TD, "_build", pat)):
            shutil.copy2(f, TO)
    for f in glob.glob(os.path.join(TD, "*GAISE_Map.html")):
        shutil.copy2(f, TO)
    ds = []
    for x in glob.glob(os.path.join(TD, "*Dataset.xlsx")):
        import openpyxl
        wb = openpyxl.load_workbook(x, data_only=False)
        for ws in wb.worksheets:
            limit = 25 if ws.max_row > 200 else ws.max_row
            ds.append("## %s: sheet '%s' (%d rows%s)" % (os.path.basename(x), ws.title, ws.max_row,
                                                        ", first %d shown" % limit if limit < ws.max_row else ""))
            for row in ws.iter_rows(min_row=1, max_row=limit, values_only=True):
                if any(v is not None for v in row):
                    ds.append("| " + " | ".join("" if v is None else str(v) for v in row) + " |")
            ds.append("")
    open(os.path.join(TO, "dataset.md"), "w", encoding="utf-8").write("\n".join(ds) + "\n")
    here = os.path.dirname(os.path.abspath(__file__))
    checks = []
    for cmd in ([sys.executable, os.path.join(a.qb_source, "tools", "check_thread_arc.py"), n],
                [sys.executable, os.path.normpath(os.path.join(here, "..", "..", "hawkes-thread-builder", "scripts",
                                                               "validate_thread.py")), TD]):
        if os.path.exists(cmd[1]):
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=a.qb_source)
            checks += ["$ " + os.path.basename(cmd[1]) + " " + cmd[2], r.stdout.strip(), r.stderr.strip()[-2000:], ""]
    open(os.path.join(TO, "checks.txt"), "w", encoding="utf-8").write("\n".join(checks) + "\n")
    print("thread material ->", TO)

# The voice scan's packets for the voice reviewer (Hala 2026-12-30: "yes, inside every walk"). A thread's guides are in it too.
import subprocess  # noqa: E402
VS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hawkes-voice-scan", "scripts", "voice_scan.py"))
voice = subprocess.run([sys.executable, VS, "scan", "--controls", "--out", os.path.join(OUT, "voice"), "--files",
                        os.path.join(OUT, "questions", "*.json")] + ([os.path.join(os.path.abspath(a.thread), "*.docx")] if a.thread else []),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
print("voice scan ->", os.path.join(OUT, "voice"), "|", (voice.stdout.strip().splitlines() or ["no output"])[-1])
if voice.returncode:
    print("VOICE SCAN FAILED: fix it before the walk\n", voice.stdout[-600:], voice.stderr[-1500:])

if not a.no_shots:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel="chrome")
        pg = br.new_page(viewport={"width": 1100, "height": 1000})
        for name, path in pages:
            pg.goto("file:///" + path.replace("\\", "/"))
            pg.wait_for_timeout(4000)
            try:
                pg.get_by_text("Open all versions").click()
                pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            except Exception as e:
                print("open-all failed", name, e)
            pg.wait_for_timeout(4000)
            h = pg.evaluate("Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")
            pg.set_viewport_size({"width": 1100, "height": min(int(h) + 50, 30000)})
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(OUT, "shots", name + "_v1.png"), full_page=True)
            open(os.path.join(OUT, "shots", name + "_v1.txt"), "w", encoding="utf-8").write(pg.inner_text("body"))
            pg.set_viewport_size({"width": 1100, "height": 1000})
            print("shot", name)
        br.close()
print("done:", len(files), "questions ->", OUT)
sys.exit(1 if voice.returncode else 0)
