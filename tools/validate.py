#!/usr/bin/env python3
"""Check every agents/<dept>/<role>/SKILL.md is well formed.

Run:  python3 tools/validate.py
Exit 1 if any role file fails a check.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, "agents")
REQUIRED_KEYS = ("name", "description", "allowed-tools")
REQUIRED_SECTIONS = (
    "What this role owns",
    "How the role works",
    "The brief it expects",
    "What it delivers",
    "Checklist before delivery",
)
MAX_DESCRIPTION = 400  # characters, exclusive
MIN_CHECKLIST_ITEMS = 3


def parse_frontmatter(text):
    """Return (fields, body). fields is None when the frontmatter is malformed."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None, text
    fields = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            return None, text
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip("\"'")
    return fields, "\n".join(lines[end + 1:])


def sections(body):
    """Map heading text -> list of lines under it (up to the next heading)."""
    out, current = {}, None
    for line in body.splitlines():
        match = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if match:
            current = match.group(2)
            out.setdefault(current, [])
        elif current is not None:
            out[current].append(line)
    return out


def checklist_count(lines):
    return sum(1 for line in lines if re.match(r"^\s*[-*]\s*\[[ xX]\]", line))


def check_role(path, role_dir):
    """Return a list of failure strings (empty when the role file is good)."""
    errors = []
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    fields, body = parse_frontmatter(text)
    if fields is None:
        return ["no YAML frontmatter delimited by --- lines"]

    for key in REQUIRED_KEYS:
        if not fields.get(key):
            errors.append("frontmatter: missing '%s'" % key)
    if fields.get("name") and fields["name"] != role_dir:
        errors.append("name '%s' does not match folder '%s'" % (fields["name"], role_dir))
    description = fields.get("description", "")
    if description and len(description) >= MAX_DESCRIPTION:
        errors.append(
            "description is %d characters (must be under %d)"
            % (len(description), MAX_DESCRIPTION)
        )

    found = sections(body)
    for name in REQUIRED_SECTIONS:
        if name not in found:
            errors.append("missing section '## %s'" % name)
    checklist = found.get("Checklist before delivery")
    if checklist is not None:
        count = checklist_count(checklist)
        if count < MIN_CHECKLIST_ITEMS:
            errors.append(
                "checklist has %d item(s), needs at least %d"
                % (count, MIN_CHECKLIST_ITEMS)
            )
    return errors


def role_paths():
    """Yield (path, role_dir) for every agents/<dept>/<role>/SKILL.md, sorted."""
    if not os.path.isdir(AGENTS):
        return
    for dept in sorted(os.listdir(AGENTS)):
        dept_dir = os.path.join(AGENTS, dept)
        if not os.path.isdir(dept_dir):
            continue
        for role in sorted(os.listdir(dept_dir)):
            path = os.path.join(dept_dir, role, "SKILL.md")
            if os.path.isfile(path):
                yield path, role


def main():
    failures = 0
    checked = 0
    for path, role in role_paths():
        checked += 1
        errors = check_role(path, role)
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        if errors:
            failures += 1
            print("FAIL %s" % rel)
            for error in errors:
                print("       - %s" % error)
        else:
            print("ok   %s" % rel)

    if checked == 0:
        print("FAIL no role files found under agents/<dept>/<role>/SKILL.md")
        return 1
    print("")
    print("%d role file(s) checked, %d ok, %d failed" % (checked, checked - failures, failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
