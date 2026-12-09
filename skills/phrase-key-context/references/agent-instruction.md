# Agent instruction for new keys

A short instruction that makes coding agents add a description whenever they add or change a translation key. Install it where the project's agents read their instructions. Fill in the two placeholders from what you found in the repo.

## Snippet

```markdown
## Translation key descriptions

When you add or change a translation key, add or update its description in
`<DESCRIPTIONS_FILE>` in the same change.

- One row per key: `key_name,description` (CSV, no header, UTF-8, quote fields
  containing commas or quotes, keep the file sorted by key).
- Key name: <KEY_NAME_RULE>.
- Write the description from how the key is used in the code you just wrote or
  read, not from the text of the string. Say where and when it appears, what kind
  of text it is (button, heading, error, tooltip), what placeholders stand for,
  and any ambiguity ("Close" as a verb, not "near"). One or two sentences.
- Don't restate the string. Don't include real names, emails, or other real data.
- If you can't tell what the key is for, ask instead of guessing.
- Don't change the description of an existing key unless its meaning changed.
  The pipeline pushes this file to Phrase Strings; descriptions already set in
  Phrase are never overwritten.
```

Placeholders:

- `<DESCRIPTIONS_FILE>`: the path chosen in `sidecar-file.md`.
- `<KEY_NAME_RULE>`: the rule for the detected format from the table in `sidecar-file.md`, for example "the dotted path without the locale root".

Keep the snippet this short. Agents follow short rules more reliably, and details live in the skill and its references.

## Where to install it

Use the first that the project already has; add to it instead of creating another:

| Tool | File |
|---|---|
| Codex, and most agents | `AGENTS.md` |
| Claude Code | `CLAUDE.md` (or `AGENTS.md` if `CLAUDE.md` imports it with `@AGENTS.md`) |
| Cursor | `.cursor/rules/key-descriptions.mdc` with `alwaysApply: true`, or `.cursorrules` |
| GitHub Copilot | `.github/copilot-instructions.md` |

If none exists, create `AGENTS.md`. For repos with more than one tool, put it in `AGENTS.md` and make sure the other files point to it.

## Checking it works

After installing, ask an agent in the repo to add a new key (for example a button label in a view) and confirm that the change includes a row in the descriptions file, in the right format, with a description that is not a restatement. Try it with two different formats if the repo has more than one.

## Enforcing instead of advising

An instruction is advice. If keys still arrive without descriptions, a CI check or a pre-commit hook that compares the keys in the source locale file with the rows of the descriptions file can enforce it. This is not part of the skill yet; suggest it to the user only if they ask how to enforce it.
