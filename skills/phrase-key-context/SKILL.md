---
name: phrase-key-context
description: Set up automatic key context (descriptions) for Phrase Strings. Keeps key descriptions in a Strings JSON file in the repo (or reuses descriptions the source locale file already syncs as comments), syncs them to Phrase Strings through the existing CI/CD (Phrase CLI or Strings Repo Sync, configured in .phrase.yml), and makes coding agents add a description whenever they add a translation key. Also generates descriptions for existing undescribed keys from how they are used in the code. TRIGGER when the user wants key descriptions or key context generated, synced, or kept up to date, wants agents to describe new keys, or wants to give translators or AI translation more context. DO NOT TRIGGER for creating a base .phrase.yml (use phrase-strings-config) or for translation Rules and style guides.
---

# phrase-key-context

Makes key descriptions a normal part of the development workflow instead of a one-time job. Translators, reviewers, and AI translation read the description; a short UI string like "Close" or "Home" is ambiguous without it.

The skill sets up three things:

1. **A descriptions file in the repo**: a key-only Strings JSON file with one entry per key in the source locale file(s), reviewed in pull requests. The repo is the source of truth for descriptions.
   **Exception:** if the project already syncs descriptions as comments in the source locale file, keep that and add no descriptions file. Never turn on such a sync yourself. See [`references/in-file-descriptions.md`](./references/in-file-descriptions.md).
2. **Sync through the existing CI/CD**: the file is a second push source in `.phrase.yml`, so the push that already syncs the source strings (`phrase push` in CI, or Strings Repo Sync) also syncs the descriptions. The skill checks CI and reports; it edits CI files only if the user asks.
3. **An agent instruction** in `AGENTS.md` / `CLAUDE.md` / Cursor rules: add a description whenever you add or change a translation key.

It **seeds** the file with the descriptions Phrase already has, then **backfills** the rest from how the keys are used in the code. Keys with no usable context stay empty.

**Behavior model:** check → propose → write. Inspect the repo, show one combined proposal, then make the edits. Don't ask what you can find out by reading the repo. The skill uploads nothing; the pipeline does, after review and merge.

## References (load on demand)

- [`references/phrase-yml.md`](./references/phrase-yml.md) — the push source, CLI vs Repo Sync, CI steps, first-run checks.
- [`references/sidecar-file.md`](./references/sidecar-file.md) — the descriptions file: location, layout, key names per format, plural keys.
- [`references/in-file-descriptions.md`](./references/in-file-descriptions.md) — recognizing and working with an existing in-file description sync.
- [`references/agent-instruction.md`](./references/agent-instruction.md) — the snippet for coding agents and which file it goes in.
- [`references/description-guidelines.md`](./references/description-guidelines.md) — what a good description says, with examples.
- [`references/context-sources.md`](./references/context-sources.md) — where to find a key's context, per i18n library.
- [`references/upload.md`](./references/upload.md) — upload behavior in detail, the upload summary, a one-off manual upload.
- [`references/phrase-mcp.md`](./references/phrase-mcp.md) — reaching Phrase through the Phrase MCP server instead of the CLI and a token.

## How the upload behaves

A Strings JSON file in which **no key has translations**, pushed with `update_descriptions: true`, is a descriptions-only upload. It updates **only the descriptions of keys that already exist**, ignores unknown keys, never lets an empty description clear one, and **overwrites** a description in Phrase whenever the file's non-empty text differs. So **the repo wins**: edits made in Phrase are lost on the next push, which is why the file is seeded from Phrase first. There is no option to keep Phrase's descriptions yet; don't promise one.

**One key with translations turns it into a regular upload** that creates keys and translations. The file must never contain translations. Details: [`references/upload.md`](./references/upload.md).

## Workflow

### Step 1 — Preflight (read only)

1. **`.phrase.yml` must exist** at the repo root. If not, run `phrase-strings-config` first.
2. **How pushes happen:** look in CI config (`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`, `.circleci/`, `bitbucket-pipelines.yml`, `azure-pipelines.yml`, …) for `phrase push`. If there is none, ask once whether the project uses **Strings Repo Sync** or something else.
3. **Earlier runs:** look for an existing descriptions file or agent instruction, and extend instead of duplicating.
4. **Phrase access:** if the Phrase MCP server is connected (tools ending in `strings_search_api` and `strings_read_api`), use it and skip the token: preflight per [`references/phrase-mcp.md`](./references/phrase-mcp.md). Otherwise use the CLI:
   - **Token:** look for `PHRASE_ACCESS_TOKEN` in the environment, then in `.env` / `.env.local`, reading only that variable. Before reading a `.env`, check `git check-ignore .env` and warn if it isn't ignored. Never print the token or put it in a command, file, or message.
   - **API:** run `phrase locales list --project_id <PROJECT_ID>` (plus `--host <URL>` off the default EU host).
5. **API and ids:** the locales list proves that access works and that the project exists, and gives the **source locale ID**. If it fails, say so in the proposal: without it there is no seeding, and the setup stops before Step 3 unless the user agrees in plain words to go on without seeding.
6. **Count the keys** in the source locale file(s) (detection rules in `phrase-strings-config`).
7. **Existing in-file sync:** if the source locale's push source already has `update_descriptions: true`, check its format in [`references/in-file-descriptions.md`](./references/in-file-descriptions.md). A format that carries descriptions: use the in-file sync, no descriptions file. A format that doesn't: every push wipes the descriptions in Phrase; say so and propose removing the flag, since the descriptions file takes over.
8. **Agent instruction file:** find the file and the place in it, per *Choosing the file* in [`references/agent-instruction.md`](./references/agent-instruction.md).

### Step 2 — One combined proposal

Show everything you intend to change in one message and ask for a single yes:

- the descriptions file path (default `i18n/key-descriptions.json`, or next to the source locale files), or, with an existing in-file sync, that descriptions stay in the source locale file and `.phrase.yml` doesn't change;
- the `.phrase.yml` block to add;
- what CI does today and whether it will pick up the file;
- the agent instruction file and the place in it;
- what preflight found: how Phrase is reached (the MCP server, or where the token came from, never its value), that the API answers, the project and source locale ID;
- the number of keys, and that you will seed from Phrase, compare key names, then backfill;
- the description language (a guess until seeding; Step 5 confirms it).

State what the pipeline will do from then on: push the descriptions file after the source files on every run, updating only descriptions of existing keys and nothing else. **Say that the file's descriptions replace the ones in Phrase, so edits made in Phrase are lost on the next push**, and get an explicit yes to that.

### Step 3 — Declare the push source in `.phrase.yml`

Skip with an existing in-file sync. Otherwise only if the API check passed or the user agreed to go on without seeding. `Edit` the descriptions file in as the **last** push source; the block and its rules are in [`references/phrase-yml.md`](./references/phrase-yml.md). Never add `update_descriptions` to the translation sources. If Step 5 stops before the file is written, remove the block again and say so: a source pointing to a missing file makes `phrase push` fail.

### Step 4 — Check that CI will sync it (read only)

- **CLI in CI:** `phrase push` pushes every source, so an existing step picks up the file. Check that it runs `phrase push --wait`, on the default branch, with `PHRASE_ACCESS_TOKEN` from the CI secret store, and list what's missing.
- **No push step:** say that nothing syncs until one is added.
- **Repo Sync:** nothing to check; it reads the same `.phrase.yml` on merge.

Change CI only if the user asks, after showing the exact edit (examples in `references/phrase-yml.md`).

### Step 5 — Seed, compare, and backfill

The file has **one entry for every key in the source locale file(s)**, including empty ones. Never overwrite text that is already there. With an existing in-file sync, follow *Working with an existing in-file sync* in [`references/in-file-descriptions.md`](./references/in-file-descriptions.md) instead of passes 2 and 5.

1. **Key set:** the keys in the source locale file(s). Also find the keys the code uses: used in code but missing from the locale file → report only; in the locale file but unused → keep the entry, list as possibly unused. Keys only in Phrase get no entry. **Dynamic keys** (`t("status." + state)`): resolve them from enums, comments, or the download; list the ones you can't.
2. **Seed from Phrase:** download the source locale and copy every non-empty description verbatim, **and nothing else** (the download also has translations and tags). With the MCP server, download it per *Seeding* in [`references/phrase-mcp.md`](./references/phrase-mcp.md); with the CLI:
   ```sh
   # PHRASE_ACCESS_TOKEN is already in the environment; never put its value in a command
   phrase locales download --project_id <PROJECT_ID> --id <SOURCE_LOCALE_ID> --file_format strings_json --include_empty_translations > <SCRATCH>/keys.json
   jq empty <SCRATCH>/keys.json && echo valid
   ```
   - `--id` is the locale flag in CLI 2.78 (check `--help`); add `--host <URL>` off the default host. If a CLI update notice breaks the JSON, remove it and retry. Compare the key count with the locale file to confirm `--include_empty_translations` worked.
   - `<SCRATCH>` is the session's scratch folder, outside the repo: the download holds every source translation and must never be committed. Delete it afterwards. The `jq` reduction is in [`references/sidecar-file.md`](./references/sidecar-file.md).
   - **Without working access to the API, stop:** the first push would overwrite Phrase's descriptions, human-written ones included. Go on only if the user confirms in plain words.
3. **Compare key names** (ignored keys are the most likely silent failure) and report:
   - in the key set, not in Phrase: entries stay; ignored until the key exists in Phrase;
   - in Phrase, not in the key set: no entry; possibly unused;
   - naming differences, especially plurals: use the names exactly as the download lists them, and derive the plural rule from it (*Plural keys* in `sidecar-file.md`).
4. **Description language:** if most seeded descriptions share a language, use it for new ones even if the strings are in another (`Existing descriptions are in German; new ones will be too`). Otherwise use the source language. The user can override.
5. **Backfill** the empty entries from the code, per [`references/context-sources.md`](./references/context-sources.md) and [`references/description-guidelines.md`](./references/description-guidelines.md). Give the count first; work in batches of about 50 by file or feature; above about 300, offer a sample of 20 first. Say what the translator can't see in the string, don't restate it, and leave the entry empty rather than guess.

Write the file sorted by key, one entry per line, no duplicates, no translations, and check it with `jq empty`.

**Required output:** `key-descriptions-review.md` in the scratch folder (not the repo): key, description, where it's used, and the empty keys with the reason. Show the counts (`N seeded, M generated, K left empty`) and a sample.

### Step 6 — Install the agent instruction

Insert the snippet from [`references/agent-instruction.md`](./references/agent-instruction.md) (the in-file one for an existing in-file sync) at the place named in the proposal, with the placeholders filled in from Steps 1 and 5. Update an existing section instead of adding a second. Don't reformat what's there or lengthen the snippet.

### Step 7 — Report

Report what changed (files, `.phrase.yml`, instruction), the Step 5 counts and key comparison, what CI does with the file and what's missing (offer to make that change), and what to check after the first push (*First run* in `references/phrase-yml.md`). Say the descriptions are unreviewed machine output until someone skims them, and that Phrase edits get replaced on the next push.

End by saying nothing was uploaded: the descriptions go to Phrase with the next `phrase push` (by the user, CI, or Repo Sync). Don't ask whether to upload. In one sentence, mention that the user can run `phrase push` or ask for a one-off upload ([`references/upload.md`](./references/upload.md); through the MCP server it needs write access); if they do, confirm project, branch, and key count first, then report the summary faithfully.

## Later runs

Once installed, agents add an entry (or, in-file, a comment) with each new key, written from its usage or empty if unclear, and remove it with the key, in the same pull request. On a repo that already has the setup, check the instruction is still there, then fill in only keys without an entry and empty entries.

## Rules

- Never invent facts; leave a description empty when unsure.
- Never overwrite text already in the descriptions file or regenerate a seeded entry.
- Only `key.description` goes in the descriptions file: no translations, tags, or other attributes.
- `update_descriptions: true` goes only on the descriptions file's source. Never turn on an in-file sync.
- Never create or edit CI files unless asked, and only after showing the change.
- Never put the token in `.phrase.yml`, CI files, the descriptions file, or any output.
- Never show or store a download link, upload URL, or file handle from the Phrase MCP server: they work without a sign-in.
- Never change descriptions in Phrase through the MCP server's write tool (for example a key update): they go through the descriptions file and the pipeline.
- No real names, emails, customer data, or secrets in descriptions; describe the role ("the user's display name").
- Never run `phrase push` or upload, except a one-off upload the user asked for and confirmed.
