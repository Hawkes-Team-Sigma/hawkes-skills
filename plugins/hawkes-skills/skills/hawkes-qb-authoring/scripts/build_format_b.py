#!/usr/bin/env python3
"""Stamp fresh UUIDs into all id-typed fields of a Format B writer-input JSON.

Made-up id strings cause 400 Bad Request in the Hawkes QB editor, so every
id-typed field must be a real UUID. Run this on a draft to guarantee that.

Stamps: questionId, variables[].id, visuals[].graphId, expressions[].id.
Leaves an existing valid UUID in place unless --force is passed.

Usage:
    python build_format_b.py draft.json            # in place, keep valid UUIDs
    python build_format_b.py draft.json -o out.json
    python build_format_b.py draft.json --force    # regenerate every id
"""
import argparse
import json
import re
import sys
import uuid

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I
)


def is_uuid(v):
    return isinstance(v, str) and bool(UUID_RE.match(v))


def stamp(obj, key, force):
    """Set obj[key] to a fresh UUID unless it already holds a valid one."""
    if force or not is_uuid(obj.get(key)):
        obj[key] = str(uuid.uuid4())
        return 1
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("-o", "--output", help="output path (default: in place)")
    ap.add_argument("--force", action="store_true",
                    help="regenerate every id even if already a valid UUID")
    args = ap.parse_args()

    with open(args.path) as f:
        data = json.load(f)

    if isinstance(data, list):
        sys.exit("ERROR: this is an array (Format A?). Format B is a single "
                 "object {...}. Refusing to stamp.")

    n = 0
    n += stamp(data, "questionId", args.force)
    for v in data.get("variables", []) or []:
        if isinstance(v, dict):
            n += stamp(v, "id", args.force)
    for vis in data.get("visuals", []) or []:
        if isinstance(vis, dict):
            n += stamp(vis, "graphId", args.force)
    for e in data.get("expressions", []) or []:
        if isinstance(e, dict):
            n += stamp(e, "id", args.force)

    out = args.output or args.path
    with open(out, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Stamped {n} UUID(s) -> {out}")


if __name__ == "__main__":
    main()
