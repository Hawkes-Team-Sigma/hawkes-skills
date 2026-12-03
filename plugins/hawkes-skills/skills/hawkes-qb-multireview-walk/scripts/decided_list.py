"""Write DECIDED.md: everything already decided about the questions under review, for every reviewer and the merger.

  python decided_list.py OUT_DIR WRITER.json|FOLDER|GLOB [more ...] [--repo C:\\...\\QB-source] [--notes-glob "Claude outputs/BEG4_Ch7_*"]
                       [--thread THREAD_FOLDER]

In the 7.1 pilot most dropped findings were things a reviewer did not know had been decided. One shared list fixes that:
  1. every commit message that touched each question file (full text: they record Hala's and Elite's rulings),
  2. the settled rulings (hawkes-beg-authoring-rules/scripts/settled_rules.py output),
  3. earlier walk / gate / Elite-note folders for the same chapter (paths only; reviewers open what applies).
With --thread (a THn folder): also the commit history of the guides, the workbook and the _build builders/arc, and
every earlier "Claude outputs/THn_*" folder (TH10 pilot: lanes re-raised what TH10_review had settled).
"""
import argparse, glob, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("writer", nargs="+")
ap.add_argument("--repo", default=os.environ.get("HAWKES_QB_SOURCE", r"C:\Users\hassaf\GitHub\QB-source"))
ap.add_argument("--notes-glob", action="append", default=[], help="folders of earlier walks/gates/notes, relative to --repo")
ap.add_argument("--thread", help="thread folder (BEG4/json writer/Threads/THn)")
a = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
SETTLED = os.path.normpath(os.path.join(HERE, "..", "..", "hawkes-beg-authoring-rules", "scripts", "settled_rules.py"))

files = []
for w in a.writer:
    if os.path.isdir(w):
        files += sorted(glob.glob(os.path.join(w, "*.json")))
    else:
        files += sorted(glob.glob(w)) or [w]
files = [f for f in files if not os.path.basename(f).startswith("_")]

out = ["# Already decided (never re-raise; a finding that reverses one of these is dropped)", ""]
for f in files:
    rel = os.path.relpath(os.path.abspath(f), a.repo).replace("\\", "/")
    log = subprocess.run(["git", "-C", a.repo, "log", "--follow", "--date=short", "--format=- %h %ad %s%n%b", "--", rel],
                         capture_output=True, text=True, encoding="utf-8").stdout.strip()
    out += ["## %s" % os.path.basename(f), log or "(no history)", ""]

if a.thread:
    import re
    TD = os.path.abspath(a.thread)
    th = re.search(r"TH\d+", os.path.basename(TD.rstrip("\\/")))
    if th:
        a.notes_glob.append("Claude outputs/%s_*" % th.group(0))
    extra = sorted(glob.glob(os.path.join(TD, "*.docx")) + glob.glob(os.path.join(TD, "*.xlsx")) +
                   glob.glob(os.path.join(TD, "_build", "*.py")) + glob.glob(os.path.join(TD, "_build", "*.md")))
    out += ["## Thread guides, workbook and builders (commits not already listed above)", ""]
    seen = set(re.findall(r"^- ([0-9a-f]{7,}) ", "\n".join(out), flags=re.M))
    for f in extra:
        rel = os.path.relpath(f, a.repo).replace("\\", "/")
        log = subprocess.run(["git", "-C", a.repo, "log", "--date=short", "--format=- %h %ad %s", "--", rel],  # no --follow: builders are copied from other threads
                             capture_output=True, text=True, encoding="utf-8").stdout.strip()
        new = [l for l in log.splitlines() if l.split(" ")[1] not in seen] if log else []
        seen.update(l.split(" ")[1] for l in new)
        if new:
            out += ["### %s" % os.path.basename(f)] + new + [""]

out += ["## Settled rulings (settled_rules.py)", ""]
if os.path.exists(SETTLED):
    sys.path.insert(0, os.path.dirname(SETTLED))
    try:
        import settled_rules
        for rule in settled_rules.RULES:
            out.append("- **%s**: %s (%s)" % (rule.get("id"), rule.get("rule", ""), rule.get("source", "")))
    except Exception as e:
        out.append("(could not read settled_rules.RULES: %s)" % e)
    r = subprocess.run([sys.executable, SETTLED], capture_output=True, text=True, encoding="utf-8", cwd=a.repo)
    last = [l for l in r.stdout.splitlines() if l.strip()]
    out += ["", "Check run: " + (last[-1] if last else "no output, exit %d" % r.returncode), ""]
else:
    out += ["(settled_rules.py not found at %s)" % SETTLED, ""]

out += ["## Earlier walks, gates and notes for these questions", ""]
for g in a.notes_glob:
    for p in sorted(glob.glob(os.path.join(a.repo, g))):
        out.append("- " + p)
out += ["", "Also: Hala's standing rules in the memory folder (index MEMORY.md) and the tracker notes (settled-rules-list memory)."]

os.makedirs(a.out, exist_ok=True)
open(os.path.join(a.out, "DECIDED.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("wrote", os.path.join(a.out, "DECIDED.md"), "for", len(files), "questions")
