#!/usr/bin/env python3
"""
sync_one.py - gated QB-source sync with a HARD AI-review gate.

Pipeline:
    scrape/convert -> save -> validate -> [AI REVIEW gate] -> iteration xlsx -> commit -> (you push)

The AI review is performed by the agent (the `qb-question-review` skill - no API
key; "you are the reviewer"). A pure script can't produce that verdict, so this
orchestrator ENFORCES the gate with a review-marker file: the xlsx/commit stage
refuses to run until an 'approved' marker exists.

Stages
------
  prep    <input.json> --target <repo_writer.json>
            Convert (if it's a raw scrape) -> save to target -> validate_format_b.
            On a clean validation, writes <target>.review.json {status: awaiting-review}.
            STOPS here. Does NOT generate the xlsx and does NOT commit.

  approve <repo_writer.json> [--reviewer NAME] [--notes "..."]
            Run this ONLY after a PASSING qb-question-review. Flips the marker to
            'approved' - this is the gate key.

  finish  <repo_writer.json>
            HARD GATE: aborts unless the marker says 'approved'.
            Re-validates, generates the iteration xlsx, rebuilds the library page,
            and commits. Does NOT push - prints the push command for you to run.

Examples
--------
  python3 sync_one.py prep  hawkes_qb_x.json --target ".../json writer/Chapter 6/BEG_4e_6_2_28_writer.json"
  #   ... agent runs qb-question-review on the question ...
  python3 sync_one.py approve ".../BEG_4e_6_2_28_writer.json" --reviewer Claude --notes "stats+tutor pass"
  python3 sync_one.py finish  ".../BEG_4e_6_2_28_writer.json"
"""
import sys, os, json, argparse, subprocess, datetime, shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd, cwd=None):
    print("  $", " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, cwd=cwd)


def find_validator():
    for rel in ("../../hawkes-beg-authoring-rules/scripts/validate_format_b.py",
                "../../hawkes-qb-authoring/scripts/validate_format_b.py"):
        p = os.path.normpath(os.path.join(HERE, rel))
        if os.path.exists(p):
            return p
    return None


def marker_path(target):
    return target + ".review.json"


def is_raw_scrape(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return False
    if isinstance(d, list):
        return True
    return ("_writerMode" not in d) and ("_collector" in d or "_editUrl" in d or d.get("iterations"))


def validate(target):
    v = find_validator()
    if not v:
        print("!! validate_format_b.py not found - install hawkes-beg-authoring-rules "
              "(or hawkes-qb-authoring) alongside this skill.")
        return False
    return subprocess.run([sys.executable, v, target]).returncode == 0


def find_repo_root(target):
    d = os.path.dirname(os.path.abspath(target))
    while d and d != os.path.dirname(d):
        if os.path.exists(os.path.join(d, "build_library.py")):
            return d
        d = os.path.dirname(d)
    return None


def cmd_prep(a):
    inp, target = a.input, a.target
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    if is_raw_scrape(inp):
        print(">> raw scrape detected -> converting with scrape_to_writer.py")
        if run([sys.executable, os.path.join(HERE, "scrape_to_writer.py"), inp, target]).returncode != 0:
            sys.exit("convert failed")
    else:
        print(">> input already looks like writer Format B -> copying to target")
        if os.path.abspath(inp) != os.path.abspath(target):
            shutil.copyfile(inp, target)
    print(">> validating", target)
    if not validate(target):
        if os.path.exists(marker_path(target)):
            os.remove(marker_path(target))   # keep the gate closed
        sys.exit("\nXX VALIDATION FAILED - fix the errors above and re-run prep. (no marker written)")
    json.dump({"status": "awaiting-review", "validated": True,
               "ts": datetime.datetime.now().isoformat(timespec="seconds")},
              open(marker_path(target), "w"), indent=1)
    print("\nOK validation passed.")
    print(">> NEXT: run the AI review (qb-question-review skill) on this question.")
    print('   On PASS:  python3 sync_one.py approve "%s"' % target)
    print("   On FAIL:  fix the JSON and re-run prep.  (no xlsx, no commit yet)")


def cmd_approve(a):
    mp = marker_path(a.target)
    if not os.path.exists(mp):
        sys.exit("No prep marker - run prep first.")
    m = json.load(open(mp))
    m.update({"status": "approved", "reviewer": a.reviewer, "notes": a.notes,
              "approved_ts": datetime.datetime.now().isoformat(timespec="seconds")})
    json.dump(m, open(mp, "w"), indent=1)
    print("OK AI review APPROVED for", a.target, "-> you may run finish.")


def cmd_finish(a):
    target = a.target
    mp = marker_path(target)
    if not os.path.exists(mp):
        sys.exit("XX GATE: no review marker - run prep + AI review + approve first.")
    m = json.load(open(mp))
    if m.get("status") != "approved":
        sys.exit("XX GATE: AI review not approved (status=%r). Run the review and 'approve' first."
                 % m.get("status"))
    print(">> gate OK (approved by %s). Re-validating..." % m.get("reviewer"))
    if not validate(target):
        sys.exit("XX re-validation failed.")
    print(">> generating iteration xlsx")
    if run([sys.executable, os.path.join(HERE, "json_to_iteration.py"), target]).returncode != 0:
        sys.exit("iteration xlsx failed")
    root = find_repo_root(target)
    if not root:
        sys.exit("Could not find the QB-source root (build_library.py) above the target.")
    print(">> rebuilding library page")
    run([sys.executable, "build_library.py"], cwd=root)
    try:
        name = json.load(open(target)).get("name", "question")
    except Exception:
        name = "question"
    print(">> committing in", root)
    run(["git", "add", "-A"], cwd=root)
    run(["git", "commit", "-m", "Sync %s (AI-reviewed, gated)" % name], cwd=root)
    print("\nOK committed. NOTHING IS PUSHED YET (push is the irreversible step).")
    print('   Review the diff, then:  cd "%s" && git push' % root)


def main():
    ap = argparse.ArgumentParser(description="Gated QB-source sync with a hard AI-review gate.")
    sub = ap.add_subparsers(dest="stage", required=True)
    p = sub.add_parser("prep"); p.add_argument("input"); p.add_argument("--target", required=True); p.set_defaults(fn=cmd_prep)
    p = sub.add_parser("approve"); p.add_argument("target"); p.add_argument("--reviewer", default="Claude"); p.add_argument("--notes", default=""); p.set_defaults(fn=cmd_approve)
    p = sub.add_parser("finish"); p.add_argument("target"); p.set_defaults(fn=cmd_finish)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
