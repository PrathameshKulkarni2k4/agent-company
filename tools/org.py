#!/usr/bin/env python3
"""Regenerate ORG.md from the role files so the chart can never drift.

Run:  python3 tools/org.py            rewrite ORG.md
      python3 tools/org.py --check    exit 1 if ORG.md is out of date
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, "agents")
ORG = os.path.join(ROOT, "ORG.md")

DEPT_ORDER = ["leadership", "design", "engineering", "art", "audio", "quality", "writing"]
DEPT_TITLES = {
    "leadership": "Leadership and management",
    "design": "Design",
    "engineering": "Engineering",
    "art": "Art",
    "audio": "Audio",
    "quality": "Quality",
    "writing": "Writing",
}

HEADER = """# The org chart

Every department the company has, and the roles in it. A project activates only the roles it needs;
the rest stay on the bench.

Generated from the role files by `tools/org.py`. Do not edit by hand: run
`python3 tools/org.py` after adding, renaming or retiring a role.
"""

FOOTER = """## Adding a department or a role

See [docs/hiring.md](docs/hiring.md). A role is one folder with one `SKILL.md`; nothing else in the
company has to change for it to exist. Then run `python3 tools/org.py` to update this chart.
"""


def read_role(path, role_dir):
    """Return {title, owns} from a role file, with sensible fallbacks."""
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    title = role_dir.replace("-", " ").title()
    owns = ""
    in_owns = False
    for line in text.splitlines():
        if line.startswith("# ") and not in_owns and title == role_dir.replace("-", " ").title():
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            in_owns = line[3:].strip() == "What this role owns"
            continue
        if in_owns and not owns and line.lstrip().startswith(("-", "*")):
            owns = line.lstrip()[1:].strip()
    return title, owns or "—"


def existing_order():
    """Role order as it appears in the current ORG.md, so regeneration does not churn."""
    order = {}
    if not os.path.isfile(ORG):
        return order
    with open(ORG, encoding="utf-8") as handle:
        for line in handle:
            match = re.match(r"^\|\s*[^|]*\|\s*\[`agents/[^/]+/([^/]+)/SKILL\.md`\]", line)
            if match:
                order[match.group(1)] = len(order)
    return order


def build():
    departments = {}
    for dept in sorted(os.listdir(AGENTS)):
        dept_dir = os.path.join(AGENTS, dept)
        if not os.path.isdir(dept_dir):
            continue
        roles = []
        for role in sorted(os.listdir(dept_dir)):
            path = os.path.join(dept_dir, role, "SKILL.md")
            if os.path.isfile(path):
                title, owns = read_role(path, role)
                roles.append((role, title, owns))
        if roles:
            departments[dept] = roles

    known = existing_order()

    def dept_key(dept):
        if dept in DEPT_ORDER:
            return (0, DEPT_ORDER.index(dept), dept)
        return (1, 0, dept)

    parts = [HEADER]
    for dept in sorted(departments, key=dept_key):
        title = DEPT_TITLES.get(dept, dept.replace("-", " ").title())
        roles = sorted(
            departments[dept],
            key=lambda r: (known.get(r[0], len(known)), r[0]),
        )
        parts.append("\n## %s\n" % title)
        parts.append("| Role | File | What it owns |")
        parts.append("|---|---|---|")
        for role, role_title, owns in roles:
            parts.append(
                "| %s | [`agents/%s/%s/SKILL.md`](agents/%s/%s/SKILL.md) | %s |"
                % (role_title, dept, role, dept, role, owns)
            )
        parts.append("")
    parts.append("\n" + FOOTER)
    return "\n".join(parts).replace("\n\n\n", "\n\n").rstrip() + "\n"


def main():
    check = "--check" in sys.argv[1:]
    generated = build()
    current = ""
    if os.path.isfile(ORG):
        with open(ORG, encoding="utf-8") as handle:
            current = handle.read()

    if check:
        if current == generated:
            print("ok   ORG.md is up to date with the role files")
            return 0
        print("FAIL ORG.md is out of date. Run: python3 tools/org.py")
        return 1

    if current == generated:
        print("ok   ORG.md is already up to date")
        return 0
    with open(ORG, "w", encoding="utf-8") as handle:
        handle.write(generated)
    print("wrote ORG.md (%d role(s))" % generated.count("/SKILL.md`]("))
    return 0


if __name__ == "__main__":
    sys.exit(main())
