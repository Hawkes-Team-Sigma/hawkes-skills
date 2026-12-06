"""Prep checks for a multi-reviewer walk that need the files' git history or a cross-file read (BEG4 Ch2 walk
T-8, Hala 2026-12-05 'Yes, plus all C'). Called by prep_walk.py; also runs alone:

  python walk_history.py WRITER.json|FOLDER [...] [--qb-source C:\\...\\QB-source]

1. HISTORY. A file is listed when
   a. its history has a revert or a deletion (a commit subject with "revert", or a D status), and the file
      came back afterwards: the walk must check that the return was approved. 2.2.TB8 was reverted by Hala
      (3f450263, 2026-08-26) and put back by "Tidy the project" (8c3ab376, 2026-09-25) with no approval; no
      walk caught it until 2026-12-05;
   b. its last content commit carries no approval (no "Hala ... 'quoted words'", "approved", "Elite <date>").
      Tooling-only commits (library rebuild, objective sync, tidy-ups, [skip ci]) are not content commits and
      are skipped; a tidy-up that ADDS the file is never skipped.
2. GEE FILLER. A general error explanation that opens "The answer you submitted is incorrect." and goes on to
   a list or a table: the filler goes before a list or table (CW6, the 2026-09-28 bank-wide note), and stays
   only on the short fallback (RULES mc-gee-short-fallback). 2.3.CQ1 and 2.2.CQ1_elite (CA1) were found this way.

Writes nothing; returns Markdown lines. Read-only on the repository.
"""
import argparse, glob, json, os, re, subprocess

APPROVED = re.compile(r"\bHala\b[^\n]{0,80}?['\u2018\u2019\"]|\bapproved\b|\bElite\b[^\n]{0,12}20\d\d-\d\d-\d\d|\bsign-?off\b", re.I)
TOOLING = re.compile(r"\[skip ci\]|Rebuild library|sync objectives|Tidy the project|New LOD \(", re.I)
REVERT = re.compile(r"\brevert", re.I)
FILLER = re.compile(r"The answer you submitted is incorrect\.?", re.I)


def history(path, repo):
    """[(sha, date, subject, status)] newest first, following renames."""
    rel = os.path.relpath(os.path.abspath(path), repo)
    if rel.startswith(".."):
        return []
    r = subprocess.run(["git", "-C", repo, "log", "--follow", "--format=@@%h\t%ad\t%s", "--date=short",
                        "--name-status", "--", rel], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out, cur = [], None
    for line in r.stdout.splitlines():
        if line.startswith("@@"):
            sha, date, subj = (line[2:].split("\t", 2) + ["", ""])[:3]
            cur = [sha, date, subj, ""]
            out.append(cur)
        elif line.strip() and cur is not None and not cur[3]:
            cur[3] = line.split("\t", 1)[0][:1]          # A, M, D, R
    return [tuple(c) for c in out]


def history_findings(path, repo):
    H = history(path, repo)
    out = []
    if not H:
        return out
    for i, (sha, date, subj, st) in enumerate(H):
        if st == "D":
            back = [h for h in H[:i] if h[3] == "A"]
            if back:
                b = back[-1]
                ok = bool(APPROVED.search(b[2])) and not TOOLING.search(b[2])
                out.append("CAME BACK after a deletion: deleted in %s %s \"%s\"; added again in %s %s \"%s\"%s" % (
                    sha, date, subj[:70], b[0], b[1], b[2][:70],
                    "" if ok else "  <-- NO APPROVAL in that commit: check the return was approved"))
            break
    reverts = [h for h in H if REVERT.search(h[2]) and h[3] != "D"]
    if reverts:
        sha, date, subj, _ = reverts[0]
        out.append("revert in history: %s %s \"%s\" (check that what it took out has not come back)" % (sha, date, subj[:90]))
    content = [h for h in H if not (TOOLING.search(h[2]) and h[3] != "A")]
    if content and not APPROVED.search(content[0][2]):
        sha, date, subj, _ = content[0]
        out.append("last content commit carries no approval: %s %s \"%s\"" % (sha, date, subj[:100]))
    return out


def gee_filler(path):
    """[(part, text start)] of general error explanations with the filler before a list or a table."""
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return []
    out = []
    for i, st in enumerate(d.get("steps") or [], 1):
        for k, lab in (("explainError", "Part %d general error explanation" % i),):
            t = (st or {}).get(k) or ""
            m = FILLER.search(t)
            if m and re.search(r"<(?:ul|ol|table)\b", t[m.end():]):
                out.append((lab, re.sub(r"<[^>]+>", " ", t)[:90].strip()))
        for j, sb in enumerate(st.get("stepByStep") or [] if isinstance(st, dict) else [], 1):
            t = (sb or {}).get("explainError") or "" if isinstance(sb, dict) else ""
            m = FILLER.search(t)
            if m and re.search(r"<(?:ul|ol|table)\b", t[m.end():]):
                out.append(("Part %d SBS %d general error explanation" % (i, j), re.sub(r"<[^>]+>", " ", t)[:90].strip()))
    return out


def report(files, repo):
    lines = ["# Prep checks: history and GEE filler (walk_history.py, BEG4 Ch2 walk T-8)", ""]
    nh = ng = 0
    lines += ["## Files whose history needs a look (revert/deletion and return; last content commit without approval)", ""]
    for p in files:
        for f in history_findings(p, repo):
            lines.append("- %s: %s" % (os.path.basename(p), f))
            nh += 1
    if not nh:
        lines.append("- none")
    lines += ["", "## General error explanations with the filler before a list or a table (CW6)", ""]
    for p in files:
        for lab, t in gee_filler(p):
            lines.append("- %s %s: \"%s ...\"" % (os.path.basename(p), lab, t))
            ng += 1
    if not ng:
        lines.append("- none")
    return lines, nh, ng


def expand(args):
    out = []
    for a in args:
        if os.path.isdir(a):
            out += sorted(glob.glob(os.path.join(a, "*.json")))
        else:
            out += sorted(glob.glob(a)) or [a]
    return [p for p in out if p.lower().endswith(".json")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("writer", nargs="+")
    ap.add_argument("--qb-source", default=os.environ.get("HAWKES_QB_SOURCE", r"C:\Users\hassaf\GitHub\QB-source"))
    a = ap.parse_args()
    lines, nh, ng = report(expand(a.writer), a.qb_source)
    print("\n".join(lines))
