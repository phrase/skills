#!/usr/bin/env python3
"""Static checks for every skill in skills/. No model calls, no dependencies.

Checks the rules in AGENTS.md and the Agent Skills spec:
- SKILL.md starts with the frontmatter on line 1, with `name` and `description`
- `name` matches the folder name and the spec's naming rules
- `description` is non-empty and at most 1024 characters
- SKILL.md is under 500 lines
- relative links in the skill's Markdown files point to files that exist
- README.md lists the skill

Usage: scripts/check-skills.py [skill-name ...]
Exits 1 if any check fails.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter(lines):
    if not lines or lines[0].strip() != "---":
        return None
    fields, key = {}, None
    for line in lines[1:]:
        if line.strip() == "---":
            return {k: v.strip() for k, v in fields.items()}
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            key, value = m.group(1), m.group(2).strip()
            # Block scalars (`>`, `|`) continue on the indented lines below.
            fields[key] = "" if value in (">", "|", ">-", "|-") else value.strip('"').strip("'")
        elif key and line.startswith((" ", "\t")):
            fields[key] += " " + line.strip()
    return None


def check_links(skill_dir):
    errors = []
    for md in sorted(skill_dir.rglob("*.md")):
        rel = md.relative_to(skill_dir)
        if rel.parts[0] == "evals":
            continue
        in_fence = False
        for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
            if in_fence:
                continue
            for target in LINK.findall(re.sub(r"`[^`]*`", "", line)):
                if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                    continue
                path = target.split("#", 1)[0]
                if not (md.parent / path).exists():
                    errors.append(f"{rel}:{n}: broken link {target}")
    return errors


def check_skill(skill_dir, readme):
    errors = []
    name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"{name}: SKILL.md missing"]
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    fm = frontmatter(lines)
    if fm is None:
        errors.append(f"{name}: SKILL.md must start with '---' frontmatter on line 1")
        fm = {}
    if fm.get("name") != name:
        errors.append(f"{name}: frontmatter name {fm.get('name')!r} must equal the folder name")
    if not NAME.match(name) or len(name) > 64:
        errors.append(f"{name}: name must be lowercase letters, digits and single hyphens, at most 64 characters")
    desc = fm.get("description", "")
    if not desc:
        errors.append(f"{name}: description is missing")
    elif len(desc) > 1024:
        errors.append(f"{name}: description is {len(desc)} characters (max 1024)")
    if len(lines) >= 500:
        errors.append(f"{name}: SKILL.md has {len(lines)} lines (keep it under 500)")
    errors += [f"{name}: {e}" for e in check_links(skill_dir)]
    if f"(skills/{name}/SKILL.md)" not in readme:
        errors.append(f"{name}: not listed in the README.md Available Skills table")
    return errors


def main(argv):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    dirs = [SKILLS / a for a in argv] if argv else sorted(p for p in SKILLS.iterdir() if p.is_dir())
    errors = []
    for d in dirs:
        errors += check_skill(d, readme)
    for e in errors:
        print(f"FAIL {e}")
    print(f"{len(dirs)} skill(s) checked, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
