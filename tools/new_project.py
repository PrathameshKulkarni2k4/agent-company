#!/usr/bin/env python3
"""Scaffold projects/<name>/charter.md and org.md from projects/_template/.

Run:  python3 tools/new_project.py --name my-game
      python3 tools/new_project.py --name my-game --title "My Game" --force
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "projects", "_template")
FILES = ("charter.md", "org.md")


def main():
    parser = argparse.ArgumentParser(description="Scaffold a new project from the template.")
    parser.add_argument("--name", required=True, help="folder name under projects/")
    parser.add_argument("--title", help="display title (default: the name, title-cased)")
    parser.add_argument("--force", action="store_true", help="overwrite existing files")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.name):
        print("error: name must be kebab-case (a-z, 0-9, '-')", file=sys.stderr)
        return 2
    title = args.title or args.name.replace("-", " ").title()

    target = os.path.join(ROOT, "projects", args.name)
    existing = [f for f in FILES if os.path.isfile(os.path.join(target, f))]
    if existing and not args.force:
        print("error: projects/%s already has %s. Use --force to overwrite."
              % (args.name, ", ".join(existing)), file=sys.stderr)
        return 1

    os.makedirs(target, exist_ok=True)
    for filename in FILES:
        source = os.path.join(TEMPLATE, filename)
        if not os.path.isfile(source):
            print("error: missing template %s" % os.path.relpath(source, ROOT), file=sys.stderr)
            return 2
        with open(source, encoding="utf-8") as handle:
            body = handle.read().replace("<name>", title)
        with open(os.path.join(target, filename), "w", encoding="utf-8") as handle:
            handle.write(body)
        print("wrote projects/%s/%s" % (args.name, filename))

    print("")
    print("Next: fill projects/%s/charter.md, then write the org chart (CEO)." % args.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
