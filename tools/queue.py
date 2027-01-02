#!/usr/bin/env python3
"""Read, check and move a project's plan queue.

Run:  python3 tools/queue.py projects/shatranj/plan-queue.md                 the state of the queue
      python3 tools/queue.py projects/shatranj/plan-queue.md --check         exit 1 on a broken queue
      python3 tools/queue.py projects/shatranj/plan-queue.md --next [--all]  the item(s) a worker may take
      python3 tools/queue.py <queue> --claim A11 --worker worker-3 [--branch fix/a11]
      python3 tools/queue.py <queue> --renew A11                             bump a long claim
      python3 tools/queue.py <queue> --run-check A11                         run the item's check, print the --done line
      python3 tools/queue.py <queue> --done A11 --evidence "tests 194/194, build ok" --commit <sha>
      python3 tools/queue.py <queue> --fail A11 --reason "the check failed: 3 tests red"
      python3 tools/queue.py <queue> --block A11 --reason "..." | --unblock A11 | --release A11
      python3 tools/queue.py <queue> --version

The item format and the rules are in docs/plan-queue.md.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

VERSION = "1.1"
EM = "\u2014"
SEP = " \u00b7 "  # the separator between fields: space, middle dot, space
MARK = {" ": "open", "x": "done", "X": "done", "~": "claimed", "!": "blocked"}
STATE_MARK = {"open": " ", "done": "x", "claimed": "~", "blocked": "!"}
FIELDS = ("check", "files", "needs", "claimed", "branch", "attempts", "done", "commit", "blocked")
STALE_MINUTES = 120
MAX_ATTEMPTS = 2
ITEM_RE = re.compile(
    r"^- \[(?P<mark>[ xX~!])\] \*\*(?P<id>[A-Za-z0-9][A-Za-z0-9.]*)\s+(?P<title>[^*]+?)\*\*\s*(?:%s\s*(?P<fields>.*))?$" % EM
)


def parse_fields(text):
    """Split 'key: value · key: value' into a dict and a list of errors."""
    fields, errors = {}, []
    text = (text or "").strip()
    if not text:
        return fields, errors
    for part in text.split(SEP):
        if ":" not in part:
            errors.append("field without a name: %r" % part.strip())
            continue
        key, value = part.split(":", 1)
        key, value = key.strip().lower(), value.strip()
        if key not in FIELDS:
            errors.append("unknown field %r" % key)
            continue
        if key in fields:
            errors.append("field %r written twice" % key)
            continue
        fields[key] = value
    return fields, errors


def file_list(value):
    return [p.strip() for p in (value or "").split(",") if p.strip()]


def norm_path(path):
    path = path.strip().replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path


def shared_files(left, right):
    """Paths the two file lists share. A folder path ending in / covers every file under it."""
    a = [norm_path(p) for p in file_list(left)]
    b = [norm_path(p) for p in file_list(right)]
    shared = []
    for one in a:
        for two in b:
            if one == two or (one.endswith("/") and two.startswith(one)) or (
                two.endswith("/") and one.startswith(two)
            ):
                if one not in shared:
                    shared.append(one)
    return shared


def parse_time(value):
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def stamp_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def clean(value):
    """A field value may not carry the field separator."""
    return (value or "").replace(SEP, ", ").strip()


def id_list(value):
    return [i.strip() for i in (value or "").split(",") if i.strip()]


class Queue:
    def __init__(self, path):
        self.path = path
        with open(path, encoding="utf-8") as handle:
            self.text = handle.read()
        self.lines = self.text.splitlines()
        self.items = []
        self.queue_heading = None
        self.build_heading = None
        self._parse()

    def _parse(self):
        """Items are every '- [ ]' / '- [x]' / '- [~]' / '- [!]' line in the file, whatever section
        it sits under (a queue groups its items by theme). Fenced code blocks are skipped."""
        fenced = False
        for index, line in enumerate(self.lines):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            if line.startswith("## ") and line[3:].strip().lower().startswith("the build environment"):
                self.build_heading = index
            if line.startswith("## ") and line[3:].strip().lower() == "the queue":
                self.queue_heading = index
            if line.startswith("- ["):
                match = ITEM_RE.match(line)
                if not match:
                    self.items.append(
                        {"line": index, "id": "line %d" % (index + 1), "bad": line, "errors": []}
                    )
                else:
                    fields, errors = parse_fields(match.group("fields"))
                    self.items.append(
                        {
                            "line": index,
                            "id": match.group("id"),
                            "title": match.group("title").strip(),
                            "state": MARK[match.group("mark")],
                            "fields": fields,
                            "errors": errors,
                        }
                    )

    def check(self, now=None):
        errors, warnings = [], []
        now = now or datetime.now(timezone.utc)
        if self.build_heading is None:
            errors.append("no '## The build environment' section")
        seen = {}
        for item in self.items:
            if "bad" in item:
                errors.append("line %d: item line does not match the format" % (item["line"] + 1))
                continue
            label = item["id"]
            for error in item["errors"]:
                errors.append("%s: %s" % (label, error))
            if label in seen:
                errors.append(
                    "%s: duplicate id (lines %d and %d)" % (label, seen[label] + 1, item["line"] + 1)
                )
            seen[label] = item["line"]
        known = {i["id"] for i in self.items if "bad" not in i}
        done = {i["id"] for i in self.items if i.get("state") == "done"}

        for item in self.items:
            if "bad" in item:
                continue
            label = item["id"]
            fields, state = item["fields"], item["state"]
            if state in ("open", "claimed"):
                if not fields.get("check"):
                    errors.append("%s: %s item has no check:" % (label, state))
                if not file_list(fields.get("files", "")):
                    errors.append("%s: %s item has no files:" % (label, state))
            for need in id_list(fields.get("needs", "")):
                if need not in known:
                    errors.append("%s: needs %s, which is not an item in this queue" % (label, need))
                elif need == label:
                    errors.append("%s: needs itself" % label)
            if fields.get("attempts"):
                if not fields["attempts"].isdigit() or int(fields["attempts"]) < 1:
                    errors.append("%s: attempts: must be a positive number" % label)
            if state == "claimed":
                if not fields.get("claimed"):
                    errors.append("%s: claimed item has no claimed: <worker> <time>" % label)
                else:
                    worker, _, when = fields["claimed"].partition(" ")
                    stamp = parse_time(when.strip())
                    if not worker.strip() or stamp is None:
                        errors.append(
                            "%s: claimed: must read '<worker> YYYY-MM-DDTHH:MMZ'" % label
                        )
                    elif (now - stamp).total_seconds() > STALE_MINUTES * 60:
                        warnings.append(
                            "%s: claim is stale — held by %s since %s"
                            % (label, worker.strip(), when.strip())
                        )
                if not fields.get("branch"):
                    errors.append("%s: claimed item has no branch:" % label)
                if fields.get("done") or fields.get("blocked"):
                    errors.append("%s: claimed item carries a done: or blocked: field" % label)
            if state == "done":
                if not fields.get("done"):
                    errors.append("%s: done item has no done: field" % label)
                elif not fields.get("commit"):
                    warnings.append("%s: done item names no commit:" % label)
                if fields.get("claimed") or fields.get("branch"):
                    errors.append("%s: done item still carries claimed: or branch:" % label)
            if state == "blocked" and not fields.get("blocked"):
                errors.append("%s: blocked item has no blocked: field" % label)
            if state == "open" and (
                fields.get("claimed")
                or fields.get("branch")
                or fields.get("done")
                or fields.get("commit")
                or fields.get("blocked")
            ):
                errors.append(
                    "%s: open item carries a claimed:, branch:, done:, commit: or blocked: field"
                    % label
                )
            if fields.get("needs"):
                for need in id_list(fields["needs"]):
                    if need in done or need == label:
                        pass
                    elif need in known:
                        warnings.append("%s: waits on %s, which is not done yet" % (label, need))

        claimed = [i for i in self.items if i.get("state") == "claimed"]
        for a in range(len(claimed)):
            for b in range(a + 1, len(claimed)):
                shared = shared_files(
                    claimed[a]["fields"].get("files", ""), claimed[b]["fields"].get("files", "")
                )
                if shared:
                    errors.append(
                        "%s and %s both claim %s"
                        % (claimed[a]["id"], claimed[b]["id"], ", ".join(shared))
                    )
        return errors, warnings

    def claimed_files(self):
        """The file lists of every claimed item, as one list of strings."""
        return " , ".join(
            i["fields"].get("files", "") for i in self.items if i.get("state") == "claimed"
        )

    def is_claimable(self, item):
        if item.get("state") != "open":
            return False
        done = {i["id"] for i in self.items if i.get("state") == "done"}
        for need in id_list(item["fields"].get("needs", "")):
            if need not in done:
                return False
        return not shared_files(item["fields"].get("files", ""), self.claimed_files())

    def claimable_items(self):
        return [item for item in self.items if self.is_claimable(item)]

    def parallel_wave(self):
        """The items that can be claimed together right now: claimable, and no two share a file."""
        chosen, held = [], self.claimed_files()
        for item in self.items:
            if not self.is_claimable(item):
                continue
            files = item["fields"].get("files", "")
            if shared_files(files, held):
                continue
            chosen.append(item)
            held = held + " , " + files
        return chosen

    def next_item(self):
        for item in self.items:
            if self.is_claimable(item):
                return item
        return None

    def find(self, item_id):
        for item in self.items:
            if item.get("id") == item_id:
                return item
        return None

    def headline(self, item):
        parts = []
        for key in FIELDS:
            if item["fields"].get(key):
                parts.append("%s: %s" % (key, item["fields"][key]))
        return "- [%s] **%s %s** %s %s" % (
            STATE_MARK[item["state"]],
            item["id"],
            item["title"],
            EM,
            SEP.join(parts),
        )

    def save(self):
        for item in self.items:
            if "bad" in item:
                continue
            self.lines[item["line"]] = self.headline(item)
        text = "\n".join(self.lines) + "\n"
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write(text)
        self.restamp(text)

    def restamp(self, text):
        """A mirror has queue-sync.json beside it: keep its hash current when this tool edits the file.
        A hand edit still fails tools/sync_queue.py --check."""
        stamp_path = os.path.join(os.path.dirname(os.path.abspath(self.path)), "queue-sync.json")
        if not os.path.isfile(stamp_path):
            return
        try:
            with open(stamp_path, encoding="utf-8") as handle:
                stamp = json.load(handle)
        except (OSError, ValueError):
            return
        stamp["sha256"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        stamp["edited"] = stamp_now()
        with open(stamp_path, "w", encoding="utf-8") as handle:
            json.dump(stamp, handle, indent=2)
            handle.write("\n")


def state_line(queue):
    counts = {"open": 0, "claimed": 0, "blocked": 0, "done": 0}
    for item in queue.items:
        if "bad" not in item:
            counts[item["state"]] += 1
    return "%d item(s): %d open, %d claimed, %d blocked, %d done" % (
        sum(counts.values()),
        counts["open"],
        counts["claimed"],
        counts["blocked"],
        counts["done"],
    )


def git_short_sha(folder):
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=folder, capture_output=True, text=True, timeout=20,
        )
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def run_check(item, cwd, timeout, queue_path):
    """Run the item's check: command and print its output. Returns the exit code."""
    value = item["fields"].get("check", "").strip()
    if value.startswith("manual:"):
        print("manual check — look at: %s" % value[len("manual:"):].strip())
        return 0
    command = value.strip("`").strip()
    if not command:
        print("error: the item has no check command", file=sys.stderr)
        return 2
    print("check: %s" % command)
    print("cwd:   %s" % cwd)
    try:
        result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True,
                                timeout=timeout)
    except subprocess.TimeoutExpired:
        print("exit:  timeout after %d s" % timeout)
        return 1
    except OSError as error:
        print("exit:  could not run: %s" % error)
        return 1
    output = (result.stdout + result.stderr).strip().splitlines()
    for line in output[-25:]:
        print("  %s" % line)
    print("exit:  %d" % result.returncode)
    if result.returncode == 0:
        sha = git_short_sha(cwd) or "<sha>"
        print("")
        print("next:  python3 tools/queue.py %s --done %s --evidence \"<the count from above>\" --commit %s"
              % (queue_path, item["id"], sha))
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description="Read, check and move a project's plan queue.")
    parser.add_argument("queue", help="path to plan-queue.md")
    parser.add_argument("--check", action="store_true", help="exit 1 if the queue is broken")
    parser.add_argument("--next", action="store_true", help="print the first item a worker may take")
    parser.add_argument("--all", action="store_true",
                        help="with --next: the set of items that can be claimed together (no two share a file)")
    parser.add_argument("--claim", metavar="ID", help="claim an open item")
    parser.add_argument("--worker", help="the worker claiming the item")
    parser.add_argument("--branch", help="the branch the work will be on (default: item/<id>)")
    parser.add_argument("--renew", metavar="ID", help="bump the claim time of a claimed item")
    parser.add_argument("--run-check", metavar="ID", help="run the item's check and print the result")
    parser.add_argument("--cwd", help="folder to run the check in (default: the current folder)")
    parser.add_argument("--timeout", type=int, default=300, help="seconds for --run-check")
    parser.add_argument("--done", metavar="ID", help="tick an item after its check passed")
    parser.add_argument("--evidence", help="the check's result, e.g. 'tests 194/194, build ok'")
    parser.add_argument("--commit", help="the commit the result is in")
    parser.add_argument("--fail", metavar="ID", help="count a failed attempt on an item")
    parser.add_argument("--block", metavar="ID", help="block an item")
    parser.add_argument("--unblock", metavar="ID", help="clear a blocked item (the owner's call)")
    parser.add_argument("--reason", help="why it failed or is blocked, and who can clear it")
    parser.add_argument("--release", metavar="ID", help="release a claim")
    parser.add_argument("--version", action="store_true", help="print the tool version")
    args = parser.parse_args()

    if args.version:
        print("queue.py %s" % VERSION)
        return 0

    try:
        queue = Queue(args.queue)
    except OSError as error:
        print("error: %s" % error, file=sys.stderr)
        return 2
    errors, warnings = queue.check()

    if args.check:
        for item in queue.items:
            if "bad" in item:
                print("FAIL %s" % item["bad"].strip())
            else:
                print("ok   %-5s %-7s %s" % (item["id"], item["state"], item["title"]))
        for error in errors:
            print("FAIL %s" % error)
        for warning in warnings:
            print("warn %s" % warning)
        print("")
        print("queue.py %s — %s, %d error(s), %d warning(s)"
              % (VERSION, state_line(queue), len(errors), len(warnings)))
        return 1 if errors else 0

    if args.next:
        items = queue.parallel_wave() if args.all else [queue.next_item()]
        items = [i for i in items if i is not None]
        if not items:
            print("no open item can be claimed")
            return 1
        for item in items:
            print("%s %s" % (item["id"], item["title"]))
            print("  check: %s" % item["fields"].get("check", ""))
            print("  files: %s" % item["fields"].get("files", ""))
            if item["fields"].get("needs"):
                print("  needs: %s" % item["fields"]["needs"])
        return 0

    if args.claim:
        item = queue.find(args.claim)
        if item is None:
            print("error: no item %s" % args.claim, file=sys.stderr)
            return 2
        if item["state"] != "open":
            print("error: %s is %s, not open" % (args.claim, item["state"]), file=sys.stderr)
            return 1
        if not args.worker:
            print("error: --claim needs --worker <name>", file=sys.stderr)
            return 2
        shared = shared_files(item["fields"].get("files", ""), queue.claimed_files())
        if shared:
            print(
                "error: %s shares %s with a claimed item" % (args.claim, ", ".join(shared)),
                file=sys.stderr,
            )
            return 1
        if not queue.is_claimable(item):
            print("error: %s still needs %s" % (args.claim, item["fields"].get("needs", "")),
                  file=sys.stderr)
            return 1
        item["state"] = "claimed"
        item["fields"]["claimed"] = "%s %s" % (clean(args.worker), stamp_now())
        item["fields"]["branch"] = clean(args.branch) or "item/%s" % args.claim.lower()
        queue.save()
        print("claimed %s for %s on %s — push this before the first line of work"
              % (args.claim, args.worker, item["fields"]["branch"]))
        return 0

    if args.renew:
        item = queue.find(args.renew)
        if item is None:
            print("error: no item %s" % args.renew, file=sys.stderr)
            return 2
        if item["state"] != "claimed":
            print("error: %s is %s, not claimed" % (args.renew, item["state"]), file=sys.stderr)
            return 1
        worker = item["fields"].get("claimed", "?").split(" ")[0]
        item["fields"]["claimed"] = "%s %s" % (worker, stamp_now())
        queue.save()
        print("renewed %s — held by %s until %s" % (args.renew, worker, stamp_now()))
        return 0

    if args.run_check:
        item = queue.find(args.run_check)
        if item is None:
            print("error: no item %s" % args.run_check, file=sys.stderr)
            return 2
        return run_check(item, args.cwd or os.getcwd(), args.timeout, args.queue)

    if args.done:
        item = queue.find(args.done)
        if item is None:
            print("error: no item %s" % args.done, file=sys.stderr)
            return 2
        if item["state"] not in ("claimed", "open"):
            print("error: %s is %s" % (args.done, item["state"]), file=sys.stderr)
            return 1
        if item["state"] == "open":
            print("note: %s was never claimed" % args.done)
        if not args.evidence or not args.commit:
            print("error: --done needs --evidence and --commit", file=sys.stderr)
            return 2
        item["state"] = "done"
        item["fields"].pop("claimed", None)
        item["fields"].pop("branch", None)
        item["fields"]["done"] = clean(args.evidence)
        item["fields"]["commit"] = clean(args.commit)
        queue.save()
        print("ticked %s — %s" % (args.done, args.evidence))
        return 0

    if args.fail:
        item = queue.find(args.fail)
        if item is None:
            print("error: no item %s" % args.fail, file=sys.stderr)
            return 2
        if not args.reason:
            print("error: --fail needs --reason", file=sys.stderr)
            return 2
        tries = int(item["fields"].get("attempts", "0") or 0) + 1
        item["fields"]["attempts"] = str(tries)
        item["fields"].pop("claimed", None)
        item["fields"].pop("branch", None)
        if tries >= MAX_ATTEMPTS:
            item["state"] = "blocked"
            item["fields"]["blocked"] = clean(args.reason)
            queue.save()
            print("blocked %s after %d failed attempt(s) — %s" % (args.fail, tries, args.reason))
        else:
            item["state"] = "open"
            queue.save()
            print("attempt %d failed on %s — back to open; one more failure blocks it" % (tries, args.fail))
        return 0

    if args.block:
        item = queue.find(args.block)
        if item is None:
            print("error: no item %s" % args.block, file=sys.stderr)
            return 2
        if not args.reason:
            print("error: --block needs --reason", file=sys.stderr)
            return 2
        item["state"] = "blocked"
        item["fields"].pop("claimed", None)
        item["fields"].pop("branch", None)
        item["fields"]["blocked"] = clean(args.reason)
        queue.save()
        print("blocked %s — %s" % (args.block, args.reason))
        return 0

    if args.unblock:
        item = queue.find(args.unblock)
        if item is None:
            print("error: no item %s" % args.unblock, file=sys.stderr)
            return 2
        if item["state"] != "blocked":
            print("error: %s is %s, not blocked" % (args.unblock, item["state"]), file=sys.stderr)
            return 1
        item["state"] = "open"
        item["fields"].pop("blocked", None)
        item["fields"].pop("attempts", None)
        queue.save()
        print("unblocked %s — back to open, two fresh attempts" % args.unblock)
        return 0

    if args.release:
        item = queue.find(args.release)
        if item is None:
            print("error: no item %s" % args.release, file=sys.stderr)
            return 2
        if item["state"] != "claimed":
            print("error: %s is %s, not claimed" % (args.release, item["state"]), file=sys.stderr)
            return 1
        item["state"] = "open"
        item["fields"].pop("claimed", None)
        item["fields"].pop("branch", None)
        queue.save()
        print("released %s — back to open" % args.release)
        return 0

    for item in queue.items:
        if "bad" in item:
            print("FAIL %s" % item["bad"].strip())
            continue
        print("%-7s %-5s %s" % (item["state"], item["id"], item["title"]))
    for error in errors:
        print("FAIL %s" % error)
    for warning in warnings:
        print("warn %s" % warning)
    print("")
    print(state_line(queue))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
