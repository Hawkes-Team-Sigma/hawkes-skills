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


# --- tag preservation -------------------------------------------------------
# QB has nowhere to store the pipeline tags, so NO scrape ever carries them
# back -- neither a raw Format A scrape nor a "Scrape current -> Writer (B)"
# file. scrape_to_writer.py restores them on the convert path; the writer path
# used to be a bare shutil.copyfile, which silently destroyed them (verified:
# objectiveId 'DP-40-R-09' -> None). Both paths now go through _restore_tags.
try:
    sys.path.insert(0, HERE)
    from scrape_to_writer import PRESERVE, _load_tags, _git_head_tags
except Exception:                                            # stand-alone fallback
    PRESERVE = ("objectiveId", "objective", "field", "realData", "dataSource")

    def _load_tags(path):
        try:
            j = json.load(open(path, encoding="utf-8"))
            j = j[0] if isinstance(j, list) else j
            return j if isinstance(j, dict) else {}
        except Exception:
            return {}

    def _git_head_tags(dst):
        d = os.path.dirname(os.path.abspath(dst)) or "."
        try:
            top = subprocess.check_output(["git", "-C", d, "rev-parse", "--show-toplevel"],
                                          text=True, stderr=subprocess.DEVNULL).strip()
            rel = os.path.relpath(os.path.abspath(dst), top).replace(os.sep, "/")
            blob = subprocess.check_output(["git", "-C", top, "show", "HEAD:%s" % rel],
                                           text=True, stderr=subprocess.DEVNULL)
            j = json.loads(blob)
            j = j[0] if isinstance(j, list) else j
            return j if isinstance(j, dict) else {}
        except Exception:
            return {}


def _restore_tags(payload, target):
    """Carry the repo-only tags onto `payload`: prefer the working file, then
    fall back to the last committed version. Returns (payload, restored, missing)."""
    working = _load_tags(target) if os.path.exists(target) else {}
    committed = _git_head_tags(target)
    restored = []
    for k in PRESERVE:
        if str(payload.get(k) or "").strip():
            continue                                   # scrape already has it
        v = working.get(k)
        if v in (None, ""):
            v = committed.get(k)
        if v not in (None, ""):
            payload[k] = v
            restored.append(k)
    missing = [k for k in ("objectiveId", "field") if not str(payload.get(k) or "").strip()]
    return payload, restored, missing


def _backup(target):
    """Snapshot the target before it is overwritten, so a bad sync is never
    unrecoverable (git HEAD only helps if the file was committed)."""
    if not os.path.exists(target):
        return None
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = "%s.bak_presync_%s" % (target, ts)
    shutil.copyfile(target, bak)
    return bak


def cmd_prep(a):
    inp, target = a.input, a.target
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    bak = _backup(target)
    if bak:
        print(">> backed up existing target -> %s" % os.path.basename(bak))

    if is_raw_scrape(inp):
        print(">> raw scrape detected -> converting with scrape_to_writer.py")
        # scrape_to_writer writes straight to target and restores tags itself.
        if run([sys.executable, os.path.join(HERE, "scrape_to_writer.py"), inp, target]).returncode != 0:
            sys.exit("convert failed")
        staged = target
    else:
        print(">> input already looks like writer Format B -> staging + restoring tags")
        try:
            payload = json.load(open(inp, encoding="utf-8"))
        except Exception as e:
            sys.exit("could not read %s: %s" % (inp, e))
        if isinstance(payload, list):
            payload = payload[0]
        payload, restored, missing = _restore_tags(payload, target)
        if restored:
            print("   restored from repo: %s" % ", ".join(restored))
        if missing:
            print("   !! WARNING: no %s available to restore -- re-tag it "
                  "(hawkes-qb-objectives)." % ", ".join(missing))
        # Stage to a sidecar and only promote AFTER validation, so a failing
        # scrape can never leave the repo file clobbered.
        staged = target + ".staged"
        with open(staged, "w", encoding="utf-8") as f:
            f.write(json.dumps(payload, indent=2, ensure_ascii=False))

    print(">> validating", staged)
    if not validate(staged):
        if os.path.exists(marker_path(target)):
            os.remove(marker_path(target))   # keep the gate closed
        if staged != target:
            print("\n   target left UNCHANGED. Failing candidate kept at:\n     %s" % staged)
        elif bak:
            print("\n   restore the previous version with:\n     copy \"%s\" \"%s\"" % (bak, target))
        sys.exit("\nXX VALIDATION FAILED - fix the errors above and re-run prep. (no marker written)")
    if staged != target:
        os.replace(staged, target)
        print(">> promoted staged file -> %s" % os.path.basename(target))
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
    if run([sys.executable, "build_library.py"], cwd=root).returncode != 0:
        sys.exit("XX build_library.py failed - index.html was NOT rebuilt. Nothing committed.")
    try:
        name = json.load(open(target)).get("name", "question")
    except Exception:
        name = "question"
    print(">> committing in", root)

    # Check git's exit code. Silently ignoring it is how a stale .git/index.lock
    # once let 'finish' print "OK committed" on a commit that never happened.
    if run(["git", "add", "-A"], cwd=root).returncode != 0:
        sys.exit("XX 'git add -A' FAILED - NOTHING WAS COMMITTED.\n"
                 "   A stale lock is the usual cause: delete %s and re-run finish."
                 % os.path.join(root, ".git", "index.lock"))

    r = subprocess.run(["git", "commit", "-m", "Sync %s (AI-reviewed, gated)" % name],
                       cwd=root, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    print(out.rstrip())
    if r.returncode != 0:
        if "nothing to commit" in out or "nothing added to commit" in out:
            print("\n!! NOTHING TO COMMIT - the working tree already matches HEAD.")
            print("   The sync made no change to any tracked file. Not an error, but")
            print("   do NOT report this question as synced without checking why.")
            return
        sys.exit("XX 'git commit' FAILED (exit %d) - NOTHING WAS COMMITTED.\n"
                 "   If this is a stale lock, delete %s and re-run finish."
                 % (r.returncode, os.path.join(root, ".git", "index.lock")))

    # Only reachable when git actually committed.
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
