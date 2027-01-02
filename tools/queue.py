#!/usr/bin/env python3
"""Read, check and move a project's plan queue.

Run:  python3 tools/queue.py projects/shatranj/plan-queue.md                 the state of the queue
      python3 tools/queue.py projects/shatranj/plan-queue.md --check         exit 1 on a broken queue
      python3 tools/queue.py projects/shatranj/plan-queue.md --next          the first item a worker may take
      python3 tools/queue.py <queue> --claim A7 --worker worker-3
      python3 tools/queue.py <queue> --done A7 --evidence "tests 31/31, build ok" --commit c510dc3
      python3 tools/queue.py <queue> --block A7 --reason "the hash format needs the owner"
      python3 tools/queue.py <queue> --release A7

The item format and the rules are in docs/plan-queue.md.
"""
import argparse
import re
import sys
from datetime import datetime, timezone

EM = "\u2014"
SEP = " \u00b7 "  # the separator between fields: space, middle dot, space
MARK = {" ": "open", "x": "done", "X": "done", "~": "claimed", "!": "blocked"}
STATE_MARK = {"open": " ", "done": "x", "claimed": "~", "blocked": "!"}
FIELDS = ("check", "files", "claimed", "done", "commit", "blocked")
STALE_MINUTES = 120
ITEM_RE = re.compile(
    r"^- \[(?P<mark>[ xX~!])\] \*\*(?P<id>[A-Za-z0-9]+)\s+(?P<title>[^*]+?)\*\*\s*(?:%s\s*(?P<fields>.*))?$" % EM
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


def parse_time(value):
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def clean(value):
    """A field value may not carry the field separator."""
    return (value or "").replace(SEP, ", ").strip()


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
        start = None
        for index, line in enumerate(self.lines):
            if not line.startswith("## "):
                continue
            name = line[3:].strip().lower()
            if name == "the queue" and start is None:
                start = index + 1
            elif name.startswith("the build environment"):
                self.build_heading = index
        self.queue_heading = start
        if start is None:
            return
        index = start
        while index < len(self.lines):
            line = self.lines[index]
            if line.startswith("## "):
                break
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
            index += 1

    def check(self, now=None):
        errors, warnings = [], []
        now = now or datetime.now(timezone.utc)
        if self.queue_heading is None:
            errors.append("no '## The queue' section")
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
            fields, state = item["fields"], item["state"]
            if state in ("open", "claimed"):
                if not fields.get("check"):
                    errors.append("%s: %s item has no check:" % (label, state))
                if not file_list(fields.get("files", "")):
                    errors.append("%s: %s item has no files:" % (label, state))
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
                if fields.get("done") or fields.get("blocked"):
                    errors.append("%s: claimed item carries a done: or blocked: field" % label)
            if state == "done":
                if not fields.get("done"):
                    errors.append("%s: done item has no done: field" % label)
                elif not fields.get("commit"):
                    warnings.append("%s: done item names no commit:" % label)
            if state == "blocked" and not fields.get("blocked"):
                errors.append("%s: blocked item has no blocked: field" % label)
            if state == "open" and (fields.get("claimed") or fields.get("done") or fields.get("blocked")):
                errors.append("%s: open item carries a claimed:, done: or blocked: field" % label)

        claimed = [i for i in self.items if i.get("state") == "claimed"]
        for a in range(len(claimed)):
            for b in range(a + 1, len(claimed)):
                shared = set(file_list(claimed[a]["fields"].get("files", ""))) & set(
                    file_list(claimed[b]["fields"].get("files", ""))
                )
                if shared:
                    errors.append(
                        "%s and %s both claim %s"
                        % (claimed[a]["id"], claimed[b]["id"], ", ".join(sorted(shared)))
                    )
        return errors, warnings

    def claimed_files(self):
        files = set()
        for item in self.items:
            if item.get("state") == "claimed":
                files |= set(file_list(item["fields"].get("files", "")))
        return files

    def next_item(self):
        held = self.claimed_files()
        for item in self.items:
            if item.get("state") == "open":
                if not (set(file_list(item["fields"].get("files", ""))) & held):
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
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(self.lines) + "\n")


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


def main():
    parser = argparse.ArgumentParser(description="Read, check and move a project's plan queue.")
    parser.add_argument("queue", help="path to plan-queue.md")
    parser.add_argument("--check", action="store_true", help="exit 1 if the queue is broken")
    parser.add_argument("--next", action="store_true", help="print the first item a worker may take")
    parser.add_argument("--claim", metavar="ID", help="claim an open item")
    parser.add_argument("--worker", help="the worker claiming the item")
    parser.add_argument("--done", metavar="ID", help="tick an item after its check passed")
    parser.add_argument("--evidence", help="the check's result, e.g. 'tests 31/31, build ok'")
    parser.add_argument("--commit", help="the commit the result is in")
    parser.add_argument("--block", metavar="ID", help="block an item")
    parser.add_argument("--reason", help="why it is blocked, and who can clear it")
    parser.add_argument("--release", metavar="ID", help="release a claim")
    args = parser.parse_args()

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
        print("%s, %d error(s), %d warning(s)" % (state_line(queue), len(errors), len(warnings)))
        return 1 if errors else 0

    if args.next:
        item = queue.next_item()
        if item is None:
            print("no open item can be claimed")
            return 1
        print("%s %s" % (item["id"], item["title"]))
        print("  check: %s" % item["fields"].get("check", ""))
        print("  files: %s" % item["fields"].get("files", ""))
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
        shared = set(file_list(item["fields"].get("files", ""))) & queue.claimed_files()
        if shared:
            print(
                "error: %s shares %s with a claimed item" % (args.claim, ", ".join(sorted(shared))),
                file=sys.stderr,
            )
            return 1
        item["state"] = "claimed"
        item["fields"]["claimed"] = "%s %s" % (
            clean(args.worker),
            datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        )
        queue.save()
        print("claimed %s for %s — push this before the first line of work" % (args.claim, args.worker))
        return 0

    if args.done:
        item = queue.find(args.done)
        if item is None:
            print("error: no item %s" % args.done, file=sys.stderr)
            return 2
        if item["state"] not in ("claimed", "open"):
            print("error: %s is %s" % (args.done, item["state"]), file=sys.stderr)
            return 1
        if not args.evidence or not args.commit:
            print("error: --done needs --evidence and --commit", file=sys.stderr)
            return 2
        item["state"] = "done"
        item["fields"].pop("claimed", None)
        item["fields"]["done"] = clean(args.evidence)
        item["fields"]["commit"] = clean(args.commit)
        queue.save()
        print("ticked %s — %s" % (args.done, args.evidence))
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
        item["fields"]["blocked"] = clean(args.reason)
        queue.save()
        print("blocked %s — %s" % (args.block, args.reason))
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
