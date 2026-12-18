# Agent Instructions

## Skill Structure
```
skills/<skill-name>/SKILL.md
```

## Creating/Updating Skills

- Frontmatter `---` must be the **first line** of SKILL.md — no comments before it
- `name` field must match the directory name exactly
- `description` includes trigger keywords — this is how agents discover the skill
- Keep SKILL.md under 500 lines; move reference material to `references/`

### Registration Checklist
1. Create `skills/<skill-name>/SKILL.md`
2. Add to `README.md` Available Skills table (alphabetical)
3. Run `scripts/check-skills.py` (frontmatter, name, line count, links, README entry)

## Testing
- `scripts/check-skills.py` runs the static checks for every skill; no model calls.
- Behavior evals live in `skills/<skill-name>/evals/` and run with `claude plugin eval`. See `skills/phrase-key-context/evals/README.md`.

## References
- [Agent Skills Spec](https://agentskills.io/specification)
