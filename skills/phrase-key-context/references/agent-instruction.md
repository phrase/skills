# Agent instruction for new keys

A short instruction that makes coding agents add a description whenever they add or change a translation key. Install it where the project's agents read their instructions. Fill in the placeholders from what you found in the repo and in the Phrase download.

## Snippet: descriptions file

Use this one when the descriptions live in a separate Strings JSON file ([`sidecar-file.md`](./sidecar-file.md)).

```markdown
## Translation key descriptions

When you add, change, or remove a translation key, update `<DESCRIPTIONS_FILE>`
in the same change. It has one entry for every key in the source locale file.

- One entry per key, on one line, sorted by key:
  `"key.name": {"key": {"description": "..."}}`. Valid JSON, UTF-8. Add nothing
  else to an entry: no translations, no tags.
- Key name: <KEY_NAME_RULE>. Plural keys: <PLURAL_RULE>.
- Write the description from how the key is used in the code you just wrote or
  read, not from the text of the string. Say where and when it appears, what kind
  of text it is (button, heading, error, tooltip), what placeholders stand for,
  and any ambiguity ("Close" as a verb, not "near"). One or two sentences,
  written in <DESCRIPTION_LANGUAGE>.
- Don't restate the string. Don't include real names, emails, or other real data.
- If you can't tell what the key is for, still add the entry and leave the
  description empty (`""`). Don't guess.
- Remove the entry when you remove the key.
- Don't change the description of an existing key unless its meaning changed.
- This file is pushed to Phrase Strings by <SYNC_NOTE> and replaces the
  descriptions there. Edit descriptions here, not in Phrase.
```

Placeholders:

- `<DESCRIPTIONS_FILE>`: the path chosen in `sidecar-file.md`.
- `<KEY_NAME_RULE>`: the rule for the detected format from the table in `sidecar-file.md`, for example "the dotted path without the locale root".
- `<PLURAL_RULE>`: how plural keys are named **in the Phrase download** (for example "one entry per suffix, `cart.item_count_one` and `cart.item_count_other`", or "one entry under the base name"). Fill it only after the key comparison in Step 5; if there are no plural keys, write "none in this project".
- `<DESCRIPTION_LANGUAGE>`: the language of the existing descriptions, as detected in Step 5 and confirmed by the user (for example "German, like the existing descriptions"). If the project has no descriptions yet, the source language of the strings.
- `<SYNC_NOTE>`: the sync mechanism found in preflight: "the CI pipeline (`phrase push`)" or "Strings Repo Sync on merge".

## Snippet: descriptions in the source locale file

Use this one only when the project already syncs descriptions in the source locale file ([`in-file-descriptions.md`](./in-file-descriptions.md)).

```markdown
## Translation key descriptions

When you add or change a key in `<SOURCE_LOCALE_FILE>`, give it a description
in the same change: <IN_FILE_PLACE>.

- Write the description from how the key is used in the code you just wrote or
  read, not from the text of the string. Say where and when it appears, what kind
  of text it is (button, heading, error, tooltip), what placeholders stand for,
  and any ambiguity ("Close" as a verb, not "near"). One line, one or two
  sentences, written in <DESCRIPTION_LANGUAGE>.
- Don't restate the string. Don't include real names, emails, or other real data.
- If you can't tell what the key is for, add no description. Don't guess.
- Don't change the description of an existing key unless its meaning changed,
  and never delete one: a key without a description here loses its description
  in Phrase on the next push.
- Descriptions are pushed to Phrase Strings by <SYNC_NOTE> and replace the
  descriptions there. Edit descriptions here, not in Phrase.
```

Placeholders: `<SOURCE_LOCALE_FILE>` is the source locale file (or pattern); `<IN_FILE_PLACE>` is the place from the table in `in-file-descriptions.md`, written out for this format (for example "an XML comment `<!-- ... -->` on the line directly above the `<string>` element"). `<DESCRIPTION_LANGUAGE>` and `<SYNC_NOTE>` as above. Key names and plurals need no rule here: the description sits next to the key.

Keep the snippets this short. Agents follow short rules more reliably, and details live in the skill and its references.

## Choosing the file

Real repos often have a large root file plus files it imports or links to. Pick the target like this, and name it and the insertion point in the proposal (Step 2):

1. **Read the instruction files at the repo root** (`AGENTS.md`, `CLAUDE.md`, the tool files in the table below) and follow what they import or link to (`@path`, "see docs/agents/i18n.md", a rules folder such as `.claude/rules/`), up to two levels deep. Don't read the whole repo.
2. **Look for a more specific file** that already covers the locale files: a per-package `AGENTS.md`/`CLAUDE.md` next to them in a monorepo, a topic file about i18n or localization, or a rule scoped to the locale paths.
3. **Choose in this order:**
   1. an existing section or file about i18n/localization/translations: add the snippet there;
   2. the most specific instruction file that applies to the code using the keys (the package's own file in a monorepo);
   3. the file the other tool files import, usually `AGENTS.md`;
   4. the root file.
   A file that only points elsewhere (for example `CLAUDE.md` containing just `@AGENTS.md`) is never the target; use the file it points to.
4. **Choose the place inside the file:** at the end of the i18n section if there is one, otherwise as its own section at the end of the file or after the last related section. Don't reorder, reformat, or rewrite what is already there. If the file already has guidance about translation keys, add the rule next to it and don't repeat what it says.
5. **Several tools, one source:** if more than one tool file exists and they don't share content, write the rule once in the file the others import. Only if one doesn't import anything and is in use by the team, add a one-line pointer to it, and say so in the proposal. Don't copy the snippet into several files.
6. If you can't decide between two files, name both in the proposal and recommend one; the user picks.

## Where to install it

Defaults when nothing more specific was found by *Choosing the file*; add to an existing file instead of creating another:

| Tool | File |
|---|---|
| Codex, and most agents | `AGENTS.md` |
| Claude Code | `CLAUDE.md` (or `AGENTS.md` if `CLAUDE.md` imports it with `@AGENTS.md`) |
| Cursor | `.cursor/rules/key-descriptions.mdc` with `alwaysApply: true`, or `.cursorrules` |
| GitHub Copilot | `.github/copilot-instructions.md` |

If none exists, create `AGENTS.md`. For repos with more than one tool, put it in `AGENTS.md` and make sure the other files point to it.

## Checking it works

After installing, ask an agent in the repo to add a new key (for example a button label in a view) and confirm that the change includes the description (an entry in the descriptions file, or the comment next to the key in-file), in the right format, with a description that is not a restatement (or an empty one if the usage was unclear). Try it with two different formats if the repo has more than one.

## Enforcing instead of advising

An instruction is advice. If keys still arrive without descriptions, or a hand edit breaks the JSON, a CI check or a pre-commit hook can enforce it: the file is valid JSON (`jq empty`), has no `translations`, and has an entry for every key in the source locale file (an empty entry counts). Because the file lists every key, this check is simple. It is not part of the skill yet; suggest it to the user only if they ask how to enforce it.
