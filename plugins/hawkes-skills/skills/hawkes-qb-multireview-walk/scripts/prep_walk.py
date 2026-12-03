"""Build the shared walk material for a multi-reviewer walk of Hawkes QB writer JSONs (read-only on the questions).

  python prep_walk.py OUT_DIR WRITER.json|FOLDER|GLOB [more ...] [--qb-source C:\\...\\QB-source] [--no-shots]

OUT_DIR gets:
  questions/<file>            frozen copies + questions/SHA256.txt (the review is tied to these bytes)
  tags.md                     name, objectiveId, objective, field, difficulty, versions, parts per question
  student_view/<name>.txt     EVERY version filled the way Learn's server fills it: stem, part question, answer
                              control, key, each choice / free-response wrong answer WITH its Explain Error,
                              the general error explanation, Hint, Step-By-Step, Solution
  student_view/<name>.json    the same as HTML (MathML intact), in the Learn-view scrape shape
  preview/<name>_all.html     Learn-look page, every version (Learn CSS, MathJax 4.1.0, Learn's page scripts)
  preview/<name>_v1.html      version 1 only
  shots/<name>_v1.png/.txt    full-page screenshot of version 1 with Hint/Solution opened + its innerText
                              (innerText carries the assistive MathML twin: what a screen reader gets)

Needs QB-source/tools/learn_viewer (writer_preview.py, build_learn_view.py) and, for shots, playwright + Chrome.
Pilot: BEG4 7.1, 2026-12-03 (QB-source Claude outputs/QB_multireview_pilot_7_1_2026-12-03).
"""
import argparse, glob, hashlib, html, json, os, re, shutil, sys

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("writer", nargs="+")
ap.add_argument("--qb-source", default=os.environ.get("HAWKES_QB_SOURCE", r"C:\Users\hassaf\GitHub\QB-source"))
ap.add_argument("--no-shots", action="store_true")
a = ap.parse_args()

sys.path.insert(0, os.path.join(a.qb_source, "tools", "learn_viewer"))
import writer_preview as wp  # noqa: E402
import build_learn_view  # noqa: E402

files = [p for p in wp.expand(a.writer) if p.lower().endswith(".json")]
if not files:
    sys.exit("No writer files found.")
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
shutil.rmtree(os.path.join(OUT, "_tmp"), ignore_errors=True)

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
