#!/usr/bin/env python3
"""Repair TUTOR_HEADER_STANDARD §1a — rewrite the setup as questionHeader.

Pairs with `tutor_shape_check.py`, which finds these. Multi-step questions only,
for the reason given there: §1a names `questionHeader` as the source and that
field only exists on a multi-step question.

WHAT IT DOES, per tutor field (hint / solution / explainError):

    <opener><br /><br /><setup><divider><body>
                        ^^^^^^^ replaced by questionHeader, apparatus stripped

The opening paraphrase, the GEE's trailing `<br />&nbsp;`, the divider and the
whole body are left exactly as they were.

THE APPARATUS RULE IS NOT OPTIONAL
    `questionHeader` legitimately carries things a tutor field is REQUIRED to
    drop: the `Source:` citation (§8) and the Copy Data button (§4). Copying it
    raw is not a smaller bug than the one being fixed -- on the first run of
    this transform over 6.4 it pushed RD1 and RD2 from 0 errors to 6, one per
    tutor field, by importing their citation. Strip first, and take the `<br />`
    that preceded the stripped block with it or a doubled break is left behind.

WHAT IT REFUSES TO DO
    * a field whose opener is not followed by `<br /><br />` is LEFT ALONE and
      reported. There is no safe way to guess where the author meant the
      paraphrase to end, and §1a's own note says a general opener means the
      transform is inapplicable, not that the question is wrong.
    * it never touches the divider. The divider count per field is asserted
      unchanged before the file is written -- that is the failure that blanked
      CQ7 and CQ9 the last time a spacing pass was automated.

Dry run by default. `--apply` writes, backing each file up once.

    python3 fix_tutor_shape.py "QB-source/BEG4/json writer/Chapter 6"
    python3 fix_tutor_shape.py --apply BEG_4e_6_5_CQ2_compare.json
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from tutor_shape_check import (normalise, source_variants,        # noqa: E402
                                figure_refs, _prose_only)


def _prose(t, figs=()):
    return _prose_only(t, figs)

DIVIDER = re.compile(r"<br\s*/?>\s*\n\s*<br\s*/?>\s*\n")
SEP_PARA = re.compile(r"<br\s*/?>\s*<br\s*/?>")
GEE_TAIL = re.compile(r"(<br\s*/?>\s*&nbsp;\s*)$")
TUTOR = ("hint", "solution", "explainError")

APPARATUS = [
    re.compile(r"(?is)(?:<br\s*/?>\s*)*<small>\s*<em>\s*Source\s*:.*?</em>\s*</small>"),
    re.compile(r"(?is)(?:<br\s*/?>\s*)*<em>\s*Source\s*:.*?</em>"),
    re.compile(r"(?is)(?:<br\s*/?>\s*)*<div[^>]*text-align\s*:\s*right[^>]*>.*?</div>"),
    re.compile(r"(?is)(?:<br\s*/?>\s*)*<button.*?</button>"),
]


def merge_in_place(old, norm_variants, figs=()):
    """Fix the split WITHOUT copying the source — by deleting one break run.

    Strictly better than rewriting the setup from the source whenever it works,
    because it changes nothing except the paragraph break. Copying is lossy by
    construction: it replaces the tutor's text wholesale, so anything the tutor
    has and the source lacks -- a spoken twin, a figure variable -- disappears.
    6.4.RD3 lost three `U.S.` twins that way.

    Tries removing each internal break run in turn and keeps the one that makes
    the setup match a source variant. Returns the repaired string, or None when
    no single deletion does it (then the caller refuses).
    """
    # Compare on PROSE, with figures set aside. A tutor header may legitimately
    # add the figure the stem lacks (§1) -- 6.1.CQ3-CQ8 carry it as a bare
    # @Variable token -- and an exact comparison against the source can then
    # never match, so a file with BOTH the figure and a split was refused for a
    # split that is perfectly safe to repair.
    prose = [_prose(v, figs) for v in norm_variants]
    spans = [m.span() for m in SEP_PARA.finditer(old)]
    hits = []
    for a, b in spans:
        cand = old[:a] + " " + old[b:]
        if normalise(cand) in norm_variants or _prose(normalise(cand), figs) in prose:
            hits.append(cand)
    # exactly one deletion may fix it; several would mean the choice is a guess
    return hits[0] if len(hits) == 1 else None


def _flat(t):
    return re.sub(r"\s+", " ", t.replace("|", " ")).strip()


def _safe_to_copy(src, cur):
    """True when overwriting `cur` with `src` cannot destroy anything.

    Both arrive normalised, so a break run is a `|`; flatten those away and
    compare the prose.

    * identical  -> the only difference is paragraph structure. Lossless.
    * cur inside src -> the tutor is a TRUNCATION: it dropped a sentence the
      statement has. Copying restores it, and removes nothing. This is 6.5.CQ3,
      CQ4 and CQ5, whose headers drop the third sentence of the setup. An
      earlier version refused these too, because it tested "any difference at
      all" instead of asking which DIRECTION the difference runs.
    * anything else -> the tutor holds text the source does not (6.1.CQ7/CQ8
      carry a figure variable). Copying would delete it. Refuse.

    Spoken twins are invisible here by design -- normalise() reduces both sides
    to visible text -- so the caller counts those separately.
    """
    a, b = _flat(src), _flat(cur)
    return a == b or b in a


def setup_from_header(qh):
    for pat in APPARATUS:
        qh = pat.sub("", qh)
    # NOT rstrip("&nbsp;") -- that strips a character SET, which is how an
    # earlier sweep ate the trailing ';' off every GEE list item.
    return re.sub(r"(?:\s|<br\s*/?>|&nbsp;)+$", "", qh)


def fix_file(path, apply=False):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    steps = data.get("steps") or []
    figs = figure_refs(data)
    variants = [setup_from_header(v) for v in source_variants(data)]
    variants = [v for v in variants if v.strip()]
    if not variants:
        return "skip: setup not derivable", 0, []
    norm_variants = [normalise(v) for v in variants]

    before = {(i, f): len(DIVIDER.findall(str(s.get(f) or "")))
              for i, s in enumerate(steps) for f in TUTOR}
    changed, refused = 0, []

    for si, step in enumerate(steps):
        for f in TUTOR:
            v = step.get(f)
            if not isinstance(v, str):
                continue
            m = DIVIDER.search(v)
            if not m:
                continue
            head, sep, body = v.partition(m.group(0))
            parts = SEP_PARA.split(head, 1)
            if len(parts) < 2:
                refused.append(f"steps[{si}].{f}: no '<br /><br />' after the "
                               f"opener — needs an author, not a script")
                continue
            opener, old = parts[0], parts[1]
            tail = GEE_TAIL.search(old)
            tail = tail.group(1) if tail else ""
            norm_old = normalise(old)
            if any(norm_old == normalise(v + tail) for v in variants):
                continue
            # SAFETY: only re-paragraphing is automatable. If the tutor header
            # holds anything the source does not -- a figure variable, a spoken
            # twin the stem never got -- copying the source DELETES it. That is
            # not a smaller bug than the split. 6.4.RD3 lost three sr-only twins
            # this way before the guard existed, and 6.1.CQ7/CQ8 would have lost
            # their figure. Refuse, and let an author decide which side to fix.
            best = min(zip(variants, norm_variants),
                       key=lambda pair: abs(len(pair[1]) - len(norm_old)))
            # A twin is INVISIBLE to _only_reparagraphed, because normalise()
            # reduces both sides to their visible text on purpose. So count them
            # separately: a header with more spoken twins than the source would
            # lose the difference. This is 6.4.RD3, whose header had three
            # `U.S.` twins its statement never got -- the first run of this
            # fixer silently dropped them and only a re-count caught it.
            # PREFERRED: delete the offending break and change nothing else.
            merged = merge_in_place(old, [normalise(v + tail) for v in variants]
                                         + norm_variants, figs)
            if merged is not None:
                step[f] = opener + "<br /><br />" + merged + sep + body
                changed += 1
                continue

            sr = 'class="sr-only"'
            lost_twins = old.count(sr) - best[0].count(sr)
            if lost_twins > 0:
                refused.append(
                    f"steps[{si}].{f}: the tutor header carries {lost_twins} "
                    f"more spoken twin(s) than the source — copying would "
                    f"delete them. Add them to the question statement first")
                continue
            if not _safe_to_copy(best[1], norm_old):
                refused.append(
                    f"steps[{si}].{f}: the tutor header carries content the "
                    f"source does not — fixing it here would delete that. "
                    f"Add it to the question statement instead, or fix by hand")
                continue
            # Write the reading this field was already closest to, so a tutor
            # that correctly omits the ask keeps omitting it (§1a: the ask
            # appears ONCE, in the opening paraphrase).
            step[f] = opener + "<br /><br />" + best[0] + tail + sep + body
            changed += 1

    after = {(i, f): len(DIVIDER.findall(str(s.get(f) or "")))
             for i, s in enumerate(steps) for f in TUTOR}
    moved = [k for k in before if before[k] != after.get(k)]
    if moved:
        return f"ABORT: divider count changed in {moved}", 0, refused

    if changed and apply:
        bak = str(path) + ".bak-tutorshape"
        if not pathlib.Path(bak).exists():
            shutil.copyfile(path, bak)
        pathlib.Path(path).write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return "ok", changed, refused


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--apply", action="store_true", help="write (default: dry run)")
    args = ap.parse_args(argv)

    files = []
    for p in args.paths:
        path = pathlib.Path(p)
        files += (sorted(x for x in path.rglob("*.json") if ".bak" not in x.name)
                  if path.is_dir() else [path])

    total = 0
    for f in files:
        try:
            status, n, refused = fix_file(f, apply=args.apply)
        except Exception as exc:                                    # noqa: BLE001
            print(f"  ERROR {f.name}: {exc}")
            continue
        if n or refused or status.startswith("ABORT"):
            print(f"{f.name}: {status}, {n} field(s) "
                  f"{'rewritten' if args.apply else 'would be rewritten'}")
            for r in refused:
                print(f"    refused  {r}")
        total += n

    print(f"\n{len(files)} file(s) — {total} tutor field(s) "
          f"{'rewritten' if args.apply else 'to rewrite'}"
          f"{'' if args.apply else '   (dry run; pass --apply)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
