#!/usr/bin/env python3
"""Assemble a worker brief from a role file plus a project.

Run:  python3 tools/brief.py --role gameplay-engineer --project overtime --out brief.md
      python3 tools/brief.py --role agents/art/vfx-artist/SKILL.md --project overtime
      python3 tools/brief.py --role ui-engineer --project shatranj --item A7
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLOTS = ("THE WORK", "THE SPEC", "READ FIRST", "CONSTRAINTS", "DO NOT")


def find_role(value):
    """Resolve a role name or a path to its SKILL.md, or return None."""
    candidate = value if os.path.isabs(value) else os.path.join(ROOT, value)
    if os.path.isfile(candidate):
        return os.path.relpath(candidate, ROOT).replace(os.sep, "/")
    agents = os.path.join(ROOT, "agents")
    for dept in sorted(os.listdir(agents)) if os.path.isdir(agents) else []:
        path = os.path.join(agents, dept, value, "SKILL.md")
        if os.path.isfile(path):
            return os.path.relpath(path, ROOT).replace(os.sep, "/")
    return None


def section(text, heading):
    """Body of a '## heading' section as a stripped string, or ''."""
    lines, out, inside = text.splitlines(), [], False
    for line in lines:
        if line.startswith("## "):
            inside = line[3:].strip().lower() == heading.lower()
            continue
        if inside:
            out.append(line)
    return "\n".join(out).strip()


def charter_summary(text):
    """A short, readable digest of the charter: goal, scope, constraints."""
    title = text.splitlines()[0].lstrip("# ").strip() if text else "charter"
    fields = dict(re.findall(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|$", text, re.M))
    parts = []
    for key in ("Owner", "Deadline", "Stack"):
        if fields.get(key):
            parts.append("- **%s:** %s" % (key, fields[key]))
    goal = section(text, "The goal")
    if goal:
        parts.append("\n**The goal**\n\n%s" % goal)
    for heading, label in (("Not in scope", "Not in scope"), ("Constraints", "Constraints")):
        body = section(text, heading)
        if body:
            parts.append("\n**%s**\n\n%s" % (label, body))
    return "%s\n\n%s" % ("**" + title.replace("Project charter — ", "") + "**", "\n".join(parts))


ITEM_RE = (
    r"^- \[[ xX~!]\] \*\*(%s)\s+([^*]+?)\*\*\s*(?:\u2014\s*(.*))?$"
)


def queue_item(project, item_id):
    """The item's title, fields and description from the project's plan-queue.md, or None."""
    path = os.path.join(ROOT, "projects", project, "plan-queue.md")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    for index, line in enumerate(lines):
        match = re.match(ITEM_RE % re.escape(item_id), line)
        if not match:
            continue
        desc = []
        for following in lines[index + 1:]:
            if not following.startswith("      "):
                break
            desc.append(following.strip())
        return {
            "id": item_id,
            "title": match.group(2).strip(),
            "fields": (match.group(3) or "").strip(),
            "description": " ".join(desc),
        }
    return None


def build(role_rel, role_text, project, charter_text, milestone, item=None):
    name = os.path.basename(os.path.dirname(role_rel))
    title = next(
        (l[2:].strip() for l in role_text.splitlines() if l.startswith("# ")),
        name.replace("-", " ").title(),
    )
    lines = [
        "# Brief — %s" % title,
        "",
        "- **Role:** `%s`" % role_rel,
        "- **Project:** %s" % project,
        "- **Milestone:** %s"
        % (
            milestone
            or (item["title"] if item else "<fill in: what must exist when this is done>")
        ),
        "",
        "---",
        "",
        "## THE ROLE FILE",
        "",
        "`%s` — pasted in full. It is the whole job description." % role_rel,
        "",
        "````markdown",
        role_text.rstrip(),
        "````",
        "",
        "---",
        "",
        "## THE PROJECT CHARTER (summary)",
        "",
        charter_summary(charter_text),
        "",
        "---",
        "",
    ]
    if item:
        lines += [
            "## THE QUEUE ITEM",
            "",
            "**%s %s** \u2014 %s" % (item["id"], item["title"], item["fields"]),
            "",
            item["description"],
            "",
            "---",
            "",
        ]
    lines += [
        "## THE WORK",
        "",
        "- <fill in: the files to add or change, and what each one must do>",
        "",
    ]
    for slot in SLOTS:
        if slot == "THE WORK":
            continue
        lines += ["## %s" % slot, "", "- <fill in>", ""]
    lines += [
        "## DELIVER",
        "",
        "- the changed files, zipped (without node_modules)",
        "- the test and build output, pasted",
        "- a list of every file added or changed and why",
        "- anything you could not do, said plainly",
        "- the report block from `docs/report-template.md`: DONE, CHANGED, CHECKED, NOT CHECKED, then OPEN and NEXT",
    ]
    if item and "check:" in item["fields"]:
        lines += ["- the item's check passes: %s" % item["fields"].split("check:", 1)[1].split("\u00b7")[0].strip()]
    lines += [
        "",
        "---",
        "",
        "The role file above is the contract. Where this brief and the role file disagree, say so in your report.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Assemble a worker brief from a role file.")
    parser.add_argument("--role", required=True, help="role name (e.g. gameplay-engineer) or path")
    parser.add_argument("--project", required=True, help="project name under projects/")
    parser.add_argument("--out", help="write the brief here instead of stdout")
    parser.add_argument("--milestone", help="one line: what must exist when this is done")
    parser.add_argument("--item", help="a queue item id (e.g. A7) to pull from the project's plan-queue.md")
    args = parser.parse_args()

    role_rel = find_role(args.role)
    if not role_rel:
        print("error: no role file for '%s'" % args.role, file=sys.stderr)
        return 2
    charter = os.path.join(ROOT, "projects", args.project, "charter.md")
    if not os.path.isfile(charter):
        print("error: no charter at projects/%s/charter.md" % args.project, file=sys.stderr)
        return 2

    with open(os.path.join(ROOT, role_rel), encoding="utf-8") as handle:
        role_text = handle.read()
    with open(charter, encoding="utf-8") as handle:
        charter_text = handle.read()

    item = None
    if args.item:
        item = queue_item(args.project, args.item)
        if item is None:
            print("error: no item %s in projects/%s/plan-queue.md" % (args.item, args.project),
                  file=sys.stderr)
            return 2

    brief = build(role_rel, role_text, args.project, charter_text, args.milestone, item)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(brief)
        print("wrote %s (%d lines) for %s on %s" % (
            args.out, brief.count("\n") + 1, args.role, args.project))
    else:
        print(brief, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
