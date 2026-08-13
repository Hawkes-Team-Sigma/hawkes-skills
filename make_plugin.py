#!/usr/bin/env python3
r"""
make_plugin.py -- package the whole plugin as one installable .plugin file.

`make_skill_zips.py` produces one archive per skill, for installing skills
individually. This produces the PLUGIN: every skill plus the plugin manifest in
a single file, which is what you install to get the whole set at once and what
you re-run after changing any skill.

Usage:
    python make_plugin.py                    # plugins/hawkes-skills -> dist/
    python make_plugin.py --plugin hawkes-skills
    python make_plugin.py --out somewhere/

Output: dist/<plugin name>.plugin  (a zip; drag it into Claude and press
"Install plugin"). The version comes from .claude-plugin/plugin.json -- bump it
there before packaging so an installed copy can be told apart from a new one.
"""

import argparse
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {"__pycache__", ".git", "node_modules", ".pytest_cache"}
SKIP_EXT = (".pyc", ".DS_Store", ".pre_sronly.bak")


def pack(plugin_dir, out_dir):
    manifest = os.path.join(plugin_dir, ".claude-plugin", "plugin.json")
    with open(manifest, encoding="utf-8") as f:
        meta = json.load(f)
    name, version = meta["name"], meta.get("version", "0.0.0")

    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, f"{name}.plugin")

    n = skills = 0
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for dirpath, dirnames, filenames in os.walk(plugin_dir):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in sorted(filenames):
                if fn.endswith(SKIP_EXT):
                    continue
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, plugin_dir)
                z.write(full, rel)
                n += 1
                if fn == "SKILL.md":
                    skills += 1

    size = os.path.getsize(target) / 1024.0
    print(f"{name} v{version}  ->  {os.path.relpath(target, HERE)}")
    print(f"  {skills} skill(s), {n} file(s), {size:,.1f} KB")
    return target


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", default="hawkes-skills")
    ap.add_argument("--out", default=os.path.join(HERE, "dist"))
    args = ap.parse_args()

    plugin_dir = os.path.join(HERE, "plugins", args.plugin)
    if not os.path.isdir(plugin_dir):
        sys.exit(f"no such plugin: {plugin_dir}")
    pack(plugin_dir, args.out)
    print('\nInstall: drag the .plugin into Claude and press "Install plugin".')
    print("An already-installed older copy keeps running until you reinstall.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
