#!/usr/bin/env python3
"""One run of the queue watchdog: say what is wrong, and with --apply fix it.

Run:  python3 tools/watchdog.py docs/plan-queue.md               dry run: what it would do
      python3 tools/watchdog.py docs/plan-queue.md --apply       release a stale claim, or claim the next item
      python3 tools/watchdog.py docs/plan-queue.md --apply --worker watchdog

Exit codes: 0 the chain is healthy or finished; 1 the chain was stalled.

The rules it follows are in docs/plan-queue.md, "The watchdog". It reads the queue first, never the
last commit alone: a commit that ticks nothing does not make the chain healthy.
"""
import argparse
import importlib.util
import os
import subprocess
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("plan_queue", os.path.join(HERE, "queue.py"))
plan_queue = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(plan_queue)


def git(repo, *args):
    try:
        out = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def last_commit_epoch(repo, ref):
    out = git(repo, "log", "-1", "--format=%ct", ref)
    return int(out) if out and out.isdigit() else None


def main():
    parser = argparse.ArgumentParser(description="One run of the queue watchdog.")
    parser.add_argument("queue", help="path to plan-queue.md")
    parser.add_argument("--apply", action="store_true", help="change the queue file")
    parser.add_argument("--worker", default="watchdog", help="the name a claim is written under")
    parser.add_argument("--stale", type=int, default=120, help="minutes before a claim is stale")
    parser.add_argument("--idle", type=int, default=45, help="minutes without a commit before the chain is stalled")
    parser.add_argument("--repo", default=os.getcwd(), help="the git repo the queue lives in")
    args = parser.parse_args()

    try:
        queue = plan_queue.Queue(args.queue)
    except OSError as error:
        print("error: %s" % error, file=sys.stderr)
        return 2
    errors, _ = queue.check()
    if errors:
        print("the queue is broken — fix it before the chain restarts:")
        for error in errors[:10]:
            print("  FAIL %s" % error)
        return 1

    now = datetime.now(timezone.utc)
    claimed = [i for i in queue.items if i.get("state") == "claimed"]

    stale = []
    for item in claimed:
        worker, _, when = item["fields"].get("claimed", "").partition(" ")
        stamp = plan_queue.parse_time(when.strip())
        branch = item["fields"].get("branch", "")
        last = None
        if branch:
            last = last_commit_epoch(args.repo, "origin/" + branch)
            if last is None:
                last = last_commit_epoch(args.repo, branch)
        if last and stamp and datetime.fromtimestamp(last, timezone.utc) > stamp:
            continue  # the worker pushed since claiming: the claim is alive
        if stamp and (now - stamp).total_seconds() > args.stale * 60:
            stale.append((item, worker, when.strip()))

    if stale:
        for item, worker, when in stale:
            print("stale claim: %s held by %s since %s" % (item["id"], worker, when))
            if args.apply:
                item["state"] = "open"
                item["fields"].pop("claimed", None)
                item["fields"].pop("branch", None)
        if args.apply:
            queue.save()
            print("released %d claim(s) — the next worker can take them" % len(stale))
        else:
            print("dry run: run again with --apply to release them")
        return 1

    if claimed:
        print("healthy: claimed %s" % ", ".join(i["id"] for i in claimed))
        return 0

    left = [i for i in queue.items if "bad" not in i and i.get("state") in ("open", "blocked")]
    if not left:
        print("finished: every item is done — report to the owner and delete this cron")
        return 0

    last = last_commit_epoch(args.repo, "HEAD")
    idle = (now - datetime.fromtimestamp(last, timezone.utc)).total_seconds() / 60 if last else None
    if idle is not None and idle < args.idle:
        print("healthy: no claim, last commit %d min ago (idle limit %d min)" % (idle, args.idle))
        return 0

    item = queue.next_item()
    if item is None:
        print("stalled, but no open item can be claimed: its files are held, or its needs: are not done")
        return 1
    print("stalled: no claim and the last commit is %s min old — claiming %s"
          % (round(idle) if idle is not None else "?", item["id"]))
    if args.apply:
        item["state"] = "claimed"
        item["fields"]["claimed"] = "%s %s" % (args.worker, plan_queue.stamp_now())
        item["fields"]["branch"] = "item/%s" % item["id"].lower()
        queue.save()
        print("claimed %s for %s on %s — brief a worker on it now"
              % (item["id"], args.worker, item["fields"]["branch"]))
    else:
        print("dry run: run again with --apply to claim it")
    return 1


if __name__ == "__main__":
    sys.exit(main())
