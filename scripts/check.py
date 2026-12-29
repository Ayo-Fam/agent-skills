#!/usr/bin/env python3
"""Check every skill: frontmatter with a matching name and a description, relative links that resolve, and a current README list.

    python3 scripts/check.py           check
    python3 scripts/check.py --write   rewrite the list in README.md
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START, END = "<!-- SKILLS:START -->", "<!-- SKILLS:END -->"


def frontmatter(path):
    lines = path.read_text().splitlines()
    if lines[:1] != ["---"] or "---" not in lines[1:]:
        return None
    fields = {}
    for line in lines[1:lines.index("---", 1)]:
        match = re.match(r"([A-Za-z-]+):\s*(.*)", line)
        if match:
            fields[match[1]] = match[2].strip().strip("\"'")
    return fields


def skills():
    found, problems = [], []
    for folder in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        entry = folder / "SKILL.md"
        fields = frontmatter(entry) if entry.is_file() else None
        if not fields:
            problems.append(f"{folder.name}: missing SKILL.md or frontmatter")
            continue
        if fields.get("name") != folder.name:
            problems.append(f"{folder.name}: name is {fields.get('name')!r}")
        if not fields.get("description"):
            problems.append(f"{folder.name}: no description")
        found.append((folder.name, fields.get("description", ""), fields.get("disable-model-invocation") == "true"))
    return found, problems


def broken_links():
    problems = []
    for doc in [ROOT / "README.md", *sorted((ROOT / "skills").rglob("*.md"))]:
        text = re.sub(r"```.*?```", "", doc.read_text(), flags=re.S)
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"[a-z]+:|#|<", target) or target in ("url", "URL"):
                continue
            if not (doc.parent / target.split("#")[0]).exists():
                problems.append(f"{doc.relative_to(ROOT)}: broken link {target}")
    return problems


def table(found):
    rows = ["| Skill | What it is for | Invoked |", "| --- | --- | --- |"]
    for name, description, explicit in found:
        rows.append(f"| [`{name}`](skills/{name}/SKILL.md) | {description.replace('|', '/')} | {'by name only' if explicit else 'automatically'} |")
    return f"{START}\n{len(found)} skills.\n\n" + "\n".join(rows) + f"\n{END}"


def main():
    found, problems = skills()
    problems += broken_links()
    readme = ROOT / "README.md"
    text = readme.read_text()
    updated = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: table(found), text, flags=re.S)
    if "--write" in sys.argv:
        readme.write_text(updated)
    elif updated != text:
        problems.append("README.md list is stale: run python3 scripts/check.py --write")
    for problem in problems:
        print(problem)
    print(f"{len(found)} skills, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
