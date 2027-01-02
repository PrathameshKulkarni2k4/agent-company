#!/usr/bin/env python3
"""Copy a project's driving queue into the mirror in this repo, and stamp its hash.

Run:  python3 tools/sync_queue.py --project shatranj --from ../shatranj/docs/plan-queue.md
      python3 tools/sync_queue.py --check      exit 1 if a mirror was edited after its sync

The driving copy is <project repo>/docs/plan-queue.md. The mirror is projects/<name>/plan-queue.md.
The stamp, projects/<name>/queue-sync.json, records the source, the commit it came from and the
sha256 of the text, so CI can tell a hand-edited mirror from a synced one.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECTS = os.path.join(ROOT, "projects")
STAMP = "queue-sync.json"


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def git_commit(folder):
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=folder, capture_output=True, text=True, timeout=20,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() or None


def sync(project, source):
    if not os.path.isfile(source):
        print("error: no queue at %s" % source, file=sys.stderr)
        return 2
    with open(source, encoding="utf-8") as handle:
        text = handle.read()
    folder = os.path.join(PROJECTS, project)
    if not os.path.isdir(folder):
        print("error: no project folder projects/%s — make the charter first" % project,
              file=sys.stderr)
        return 2
    mirror = os.path.join(folder, "plan-queue.md")
    with open(mirror, "w", encoding="utf-8") as handle:
        handle.write(text)
    stamp = {
        "source": os.path.relpath(os.path.abspath(source), ROOT).replace(os.sep, "/"),
        "commit": git_commit(os.path.dirname(os.path.abspath(source))),
        "sha256": digest(text),
    }
    with open(os.path.join(folder, STAMP), "w", encoding="utf-8") as handle:
        json.dump(stamp, handle, indent=2)
        handle.write("\n")
    print("synced projects/%s/plan-queue.md from %s (%d bytes, sha256 %s)"
          % (project, stamp["source"], len(text), stamp["sha256"][:12]))
    return 0


def check():
    failures = 0
    for project in sorted(os.listdir(PROJECTS)):
        if project.startswith("_"):
            continue
        mirror = os.path.join(PROJECTS, project, "plan-queue.md")
        if not os.path.isfile(mirror):
            continue
        stamp_path = os.path.join(PROJECTS, project, STAMP)
        if not os.path.isfile(stamp_path):
            print("warn projects/%s/plan-queue.md: never synced — run tools/sync_queue.py" % project)
            continue
        try:
            with open(stamp_path, encoding="utf-8") as handle:
                stamp = json.load(handle)
            with open(mirror, encoding="utf-8") as handle:
                current = digest(handle.read())
        except (OSError, ValueError) as error:
            print("FAIL projects/%s: %s" % (project, error))
            failures += 1
            continue
        if current != stamp.get("sha256"):
            print("FAIL projects/%s/plan-queue.md changed after the sync — run tools/sync_queue.py"
                  % project)
            failures += 1
        else:
            print("ok   projects/%s: synced from %s at %s"
                  % (project, stamp.get("source"), stamp.get("commit")))
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description="Sync a project's driving queue into the mirror.")
    parser.add_argument("--project", help="folder under projects/")
    parser.add_argument("--from", dest="source", help="path to the driving docs/plan-queue.md")
    parser.add_argument("--check", action="store_true", help="verify the mirrors against their stamps")
    args = parser.parse_args()
    if args.check:
        return check()
    if not args.project or not args.source:
        parser.error("give --project and --from, or --check")
    return sync(args.project, args.source)


if __name__ == "__main__":
    sys.exit(main())
