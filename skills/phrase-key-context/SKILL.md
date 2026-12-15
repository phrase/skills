---
name: phrase-key-context
description: Set up automatic key context (descriptions) for Phrase Strings. Keeps key descriptions in the repo, in the source locale file when its format carries descriptions (gettext, Android XML, iOS Strings, ARB, XLIFF, and others) or else in a Strings JSON descriptions file, syncs them to Phrase Strings through the existing CI/CD (Phrase CLI or Strings Repo Sync, configured in .phrase.yml), and makes coding agents add a description whenever they add a translation key. Also generates descriptions for existing undescribed keys from how they are used in the code. TRIGGER when the user wants key descriptions or key context generated, synced, or kept up to date, wants agents to describe new keys, or wants to give translators or AI translation more context. DO NOT TRIGGER for creating a base .phrase.yml (use phrase-strings-config) or for translation Rules and style guides.
---

# phrase-key-context

Makes key descriptions a normal part of the development workflow instead of a one-time job. Translators, reviewers, and AI translation read the description; a short UI string like "Close" or "Home" is ambiguous without it.

The skill sets up three things, so that no one has to remember them:

1. **Descriptions in the repo**, reviewed in pull requests like any other change. The repo is the source of truth for descriptions. Where they live depends on the source locale format:
   - **In the source locale file itself**, when its format carries descriptions (gettext, Android XML, iOS Strings, Strings Catalog, ARB, XLIFF 1.2, Java properties, and a few more; see [`references/in-file-descriptions.md`](./references/in-file-descriptions.md)). No extra file: the source push uploads them once it has `update_descriptions: true`.
   - **Otherwise, in a descriptions file** (a key-only Strings JSON file) with one entry per key in the source locale file(s), for formats without descriptions (nested/simple JSON, i18next, YAML, and others).
2. **Description sync through the existing CI/CD.** In-file descriptions go up with the source push. A descriptions file is a second push source in `.phrase.yml`, so the push that already syncs your source strings (`phrase push` in CI, or Strings Repo Sync) also syncs the descriptions, without touching translations. The skill only declares the source. It does not create or edit CI/CD files on its own; it checks them, reports, and changes them only if the user asks.
3. **An agent instruction** in `AGENTS.md` / `CLAUDE.md` / Cursor rules that tells coding agents to add a description whenever they add or change a translation key.

It also **seeds** the file with the descriptions that already exist in Phrase, then **backfills** the keys that have none, drafted from their usage in the code. Some keys may stay empty when the code gives no usable context.

The skill does not upload descriptions itself. The upload happens in the pipeline, after a pull request is reviewed and merged. The one exception is a one-off upload the user asks for and confirms.

**Behavior model:** check → propose → write. Inspect the repo, show one combined proposal, then make the edits. Don't ask questions you can answer by reading the repo.

## References (load on demand)

- [`references/phrase-yml.md`](./references/phrase-yml.md) — the `.phrase.yml` push source for descriptions, CLI vs Repo Sync, CI steps, and first-run verification.
- [`references/in-file-descriptions.md`](./references/in-file-descriptions.md) — formats that carry descriptions in the locale file, where each puts them, choosing the mode, and why seeding comes before `update_descriptions`.
- [`references/sidecar-file.md`](./references/sidecar-file.md) — where the descriptions file lives, its Strings JSON layout, and how to write key names per i18n format.
- [`references/agent-instruction.md`](./references/agent-instruction.md) — the ready-to-paste instruction for coding agents and where to install it per tool.
- [`references/description-guidelines.md`](./references/description-guidelines.md) — what a good description contains and leaves out, with examples.
- [`references/context-sources.md`](./references/context-sources.md) — where to look for a key's context, per i18n library.
- [`references/upload.md`](./references/upload.md) — how the descriptions-only upload behaves, its summary, and a manual one-off upload.

## What the descriptions-only upload does

This section is about the descriptions file. For descriptions in the source locale file, the source push is a regular upload with `update_descriptions: true`: it overwrites each key's description with the file's, **and an empty one wipes the description in Phrase**. See [`references/in-file-descriptions.md`](./references/in-file-descriptions.md).

A **Strings JSON** file in which **no key has translations** is treated by Phrase Strings as a descriptions-only upload, as long as the upload has `update_descriptions` on. There is no dedicated option. Such an upload:

- updates **only the description** of keys that **already exist** in the project, and never creates or changes keys, translations, locales, tags, or plural flags. Unknown keys are ignored and reported in the upload summary;
- never lets an empty description overwrite an existing one, so an entry with an empty description does nothing;
- **overwrites** a description that is already set in Phrase, whenever the file has different non-empty text for that key.

So **the repo wins**: descriptions are edited in the repo, and a description someone edits in Phrase is replaced on the next push of the file. That is why seeding the file from Phrase first (Step 5) matters. An option to keep descriptions that are already set in Phrase is postponed; it doesn't exist yet. Don't promise it.

**One key with translations turns the whole upload into a regular upload** that creates keys and translations. The file must never contain translations (see [`references/sidecar-file.md`](./references/sidecar-file.md)).

Machine-derived descriptions are **not marked** as such in Phrase yet (a separate feature). The pull request review of the descriptions file is the guard against wrong descriptions. When Phrase gets a human-reviewed marker, it can become a field in the file and the overwrite rule can follow it.

## Workflow

### Step 1 — Preflight

1. **`.phrase.yml` must exist** at the repo root. If it doesn't, run `phrase-strings-config` first, then come back.
2. **Find out how pushes happen.** Look at the repo's CI config (`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`, `.circleci/`, `bitbucket-pipelines.yml`, `azure-pipelines.yml`, and so on) for a `phrase push` step. If there is none, ask once whether the project is synced through **Strings Repo Sync** (Phrase pushes on merge, no CI step needed) or in some other way. Read only; this step changes nothing.
3. **Check for an existing descriptions file or agent instruction** from an earlier run, and extend instead of duplicating.
4. **Find the token, and never print it.** Look for `PHRASE_ACCESS_TOKEN` in the environment, then in `.env` / `.env.local`. Read only that variable. Before reading a `.env`, check that git ignores it (`git check-ignore .env`) and warn the user if it doesn't. Never echo the token, put it in a command line you show, or write it to a file.
5. **Check the API and resolve the ids**, so the proposal states facts instead of asking questions. With the token, run `phrase locales list --project_id <PROJECT_ID>` (add `--host <URL>` if the project is not on the default EU host). This confirms the token works and the API answers, that the `project_id` from `.phrase.yml` exists, and gives the **source locale ID** (the default locale, or the one the source push uses). If the call fails (bad token, wrong host, server error), say so in the proposal: seeding is not possible until it works, and the setup stops before Step 3 unless the user agrees in plain words to go on without seeding (see Step 5).
6. **Count the keys** in the source locale file(s) (detection rules in `phrase-strings-config`), so the proposal can give the number.
7. **Choose the mode per source.** Check the source locale format against the table in [`references/in-file-descriptions.md`](./references/in-file-descriptions.md) and the conditions in *Choosing the mode* there: **in-file** descriptions, or the **descriptions file**. Note whether the source push already has `update_descriptions: true` and whether the file already has comments.
8. **Find the file for the agent instruction** and the place in it, following *Choosing the file* in [`references/agent-instruction.md`](./references/agent-instruction.md). Read only; Step 6 writes it.

The push source uses only the long-standing `file_format` and `update_descriptions` params, so the CLI and Repo Sync need no new options; the descriptions-only behavior comes from the key-only Strings JSON file itself.

### Step 2 — One combined proposal

Show one message with everything you intend to change, then ask for a single yes:

- the mode, with the reason: descriptions **in the source locale file** (name the format and where it puts them), or a **descriptions file** with its path (default `i18n/key-descriptions.json`, or next to the source locale files; see [`references/sidecar-file.md`](./references/sidecar-file.md)),
- the `.phrase.yml` change (as an `Edit`, not a rewrite): the descriptions file source block, or `update_descriptions: true` on the source locale's push source,
- what CI does today and whether it will pick up the file (an existing `phrase push` step, or Repo Sync), and that the skill will not edit CI files unless asked,
- the file where the agent instruction goes and the exact place in it (found in preflight; see [`references/agent-instruction.md`](./references/agent-instruction.md)),
- what preflight found: where the token came from (not its value), that the API answers, the project and the source locale ID,
- the language descriptions will be written in (detected from the existing descriptions in Step 5; say it is a guess until seeding is done, and let the user change it),
- how many translation keys the code uses, and that you will seed the file with the descriptions Phrase already has, compare the key names, then backfill the rest.

State plainly what the pipeline will do from then on. With a descriptions file: it pushes the file after the source files on every run and updates only the descriptions of keys that already exist. It changes nothing else: no keys, translations, tags, or locales. In-file: the source push also sets each key's description from the file, and a key without one in the file loses its description in Phrase. **Say that descriptions in the file replace the ones in Phrase, so edits made in Phrase Strings are lost on the next push**, and get the user's yes to that explicitly.

### Step 3 — Declare the push source in `.phrase.yml`

**In-file mode:** don't do anything here yet. Add `update_descriptions: true` to the source locale's push source only after seeding in Step 5 is written, in the same change, and never without seeding (an empty description would wipe the one in Phrase). If the source already has it, leave the file as it is. See [`references/in-file-descriptions.md`](./references/in-file-descriptions.md).

**Descriptions file:** do this only if the API check in preflight passed, or the user agreed in plain words to go on without seeding. Add the descriptions file as an additional push source, after the existing source(s). Use `Edit` to splice it in. If Step 5 stops before the descriptions file is written, remove this block again and say so in the report: a source pointing to a missing file makes `phrase push` fail. See the block and the rules in [`references/phrase-yml.md`](./references/phrase-yml.md).

With a descriptions file, do not set `update_descriptions` on the existing translation sources: a locale file in such a format has no descriptions, and an empty one would wipe human-written descriptions in Phrase.

### Step 4 — Check that CI will sync it

Read only; don't edit CI files in this step. Work out whether the next pipeline run will push the descriptions (the descriptions file, or in-file, the source locale file), and write down the result for the report (Step 7).

- **CLI in CI:** `phrase push` pushes every source in `.phrase.yml`, so an existing push step already syncs the descriptions once the source is declared. Check that the step runs `phrase push --wait` (so the key upload is processed before the descriptions upload), runs on the default branch, and has `PHRASE_ACCESS_TOKEN` from the CI secret store. If something is missing, list it.
- **No push step yet:** say so. The descriptions are not synced until someone adds one.
- **Repo Sync:** nothing to check in CI. Repo Sync reads the same `.phrase.yml` on merge.

If the user asks you to make a CI change, show the exact edit first and apply it only after they agree. Examples are in `references/phrase-yml.md`. Never write the token into the file.

### Step 5 — Seed, compare, and backfill the descriptions

With a descriptions file, the file holds **one entry for every key in the source locale file(s)**, including keys whose description stays empty. In-file, each key in the source locale file gets its description in the format's place, and keys whose description stays empty get none (see *Writing the descriptions* in [`references/in-file-descriptions.md`](./references/in-file-descriptions.md)). Either way, build it in these passes, never overwriting text that is already there.

1. **Key set.** The keys in the source locale file(s) (detection rules in `phrase-strings-config`) are the key set. Then find every key the code uses: keys used in code but missing from the locale file go in the report, not in the file; keys in the locale file that no code uses stay in the file (their description usually stays empty) and are listed as possibly unused. Keys that exist only in Phrase get no entry, so the pipeline never touches them. **Dynamic keys** (`t("status." + state)`): resolve the possible values from comments, enums, or the Phrase download (pass 2), and list the ones you can't resolve in the report instead of guessing.
2. **Seed from Phrase.** With a working token and the ids from preflight, download the source locale as Strings JSON and copy every non-empty description into the matching entry verbatim. The download also carries translations, tags, and other attributes: **keep only the description**.
   ```sh
   # PHRASE_ACCESS_TOKEN is already in the environment from preflight; never put its value in a command
   phrase locales download --project_id <PROJECT_ID> --id <SOURCE_LOCALE_ID> --file_format strings_json --include_empty_translations > <SCRATCH>/keys.json
   jq empty <SCRATCH>/keys.json && echo valid
   ```
   - The CLI takes the locale as `--id` (version 2.78; check `phrase locales download --help` for the installed one). Add `--host <URL>` if the project is not on the default host.
   - Check that the output parses (`jq empty`) before using it. If the CLI prints an update notice to stdout it breaks the JSON; remove those lines and retry.
   - `--include_empty_translations` should make keys with no translation in the source locale appear. Compare the key count with the locale file to confirm, and say in the report if it was needed.
   - `<SCRATCH>` is the session's scratch folder, outside the repo: the download holds every source translation and must never be committed. Delete it when the descriptions are written. [`references/sidecar-file.md`](./references/sidecar-file.md) has a `jq` command that reduces it to a key-only file. Seeded entries are never regenerated.
   **In-file:** write each seeded description into the source locale file. If a key already has a comment there that differs from the description in Phrase, don't pick one: list those keys and ask the user which wins.
   **Without a working token and API, stop** and tell the user why: the first push would overwrite the descriptions in Phrase with whatever the file holds, including human-written ones. Continue without seeding only if the user confirms that in plain words. In-file, never turn on `update_descriptions` without seeding.
3. **Compare the key names.** Silently ignored keys are this setup's most likely failure, so diff the code's key set against the key names in the download and show a short report:
   - **in the key set, not in Phrase:** their entries stay in the file; the upload ignores them until the key exists in Phrase (for example `cart.gift_wrap` before the next source push);
   - **in Phrase, not in the key set:** no entry; may be unused keys;
   - **naming differences**, especially plurals: use the names exactly as the download lists them (see *Plural keys* in `sidecar-file.md`). Derive the plural rule from the download, not from assumptions, and use that rule in the agent instruction (Step 6).
4. **Detect the description language.** From the seeded descriptions, determine the language they are written in. If most are in one language, use it for all new descriptions, even when the source strings are in another one, and tell the user (`Existing descriptions are in German; new ones will be too`). If they are mixed, or there are none, use the source language and say so. The user can override. Use the result as `<DESCRIPTION_LANGUAGE>` in Step 6.
5. **Backfill.** For entries that are still empty, draft a description from the code. Tell the user the number of empty entries first. Work in batches of about 50, grouped by file or feature, and offer a sample of about 20 first when there are more than about 300. Follow [`references/context-sources.md`](./references/context-sources.md) and [`references/description-guidelines.md`](./references/description-guidelines.md). A description says what the translator cannot see in the string; it does not restate it. If a key has no usable usage and an opaque name, leave the entry empty instead of guessing.

Descriptions file: write it sorted by key, no duplicates, no translations, one entry per line, and check that it is valid JSON (`jq empty <file>`). In-file: change nothing but the descriptions, validate the file as *Writing the descriptions* says, and only then add `update_descriptions: true` to the source push (Step 3).

**Required output:** write the review table `key-descriptions-review.md` in the scratch folder (not the repo) with the key, the description, where it is used, and the keys left empty with the reason. Don't finish this step without it. Show the counts (`N seeded from Phrase, M generated, K left empty`) and a sample. The user reviews the diff in the pull request.

### Step 6 — Install the agent instruction

Insert the snippet for the chosen mode (descriptions file or in-file, see [`references/agent-instruction.md`](./references/agent-instruction.md)) into the file and at the place found in preflight and named in the proposal, with the descriptions file path or the source locale file and where its format puts descriptions, the key naming rule, the description language from Step 5, the plural rule from the key comparison in Step 5, and the sync mechanism found in preflight filled in. If the file already has a section for it, update that section. Add to the existing content; never reorganize or reformat it. Keep the text short; don't paraphrase it into something longer.

### Step 7 — Report

Say what changed in the repo (files, config block, agent instruction), the counts from Step 5, the key comparison, what CI does today with the file (from Step 4) and what is missing, with an offer to make that CI change if the user wants it, what the pipeline will do on the next run, and what the user should check after the first push (the upload summary, see *First run* in `references/phrase-yml.md`). Mention that descriptions are unreviewed machine output until someone skims them in Phrase Strings, and that edits made in Phrase are replaced by the file on the next push.

**No upload prompt.** End the report by saying that the descriptions go to Phrase with the next `phrase push` (run by the user, by CI, or by Strings Repo Sync), together with the other sources, and that nothing was uploaded now. Don't ask whether to upload. Mention, in one sentence, that the user can run `phrase push` themselves to try it, or ask you to do a one-off upload (see [`references/upload.md`](./references/upload.md)), and leave it at that. If the user does ask for it, confirm the project, the branch, and the number of keys first, then report the upload summary faithfully.

## Ongoing: adding keys with an agent

Once the instruction is installed, whenever an agent adds a translation key it also adds its description, as an entry in the descriptions file or, in-file, next to the key in the source locale file, with a description written from how the key is used, or empty if the usage doesn't make the meaning clear. When it removes a key, it removes the entry. The entry travels in the same pull request as the key, and the next pipeline run pushes it.

When this skill runs on a repo that already has the setup, check that the instruction is still present, then look for keys in code without an entry and for empty entries, and fill in only those.

## Rules

- Never invent facts. If you can't tell what a key is for, leave the description empty and say so.
- Never overwrite a description that is already in the repo (in the descriptions file or in the source locale file), and never regenerate a seeded one.
- Never put translations, tags, or any other attribute in the descriptions file. Only `key.description`.
- In-file, never change keys, strings, or anything but the descriptions in the source locale file.
- Never set `update_descriptions: true` on a source other than the descriptions file, or, in-file mode, the source locale's own push source after seeding.
- Never create or edit CI/CD files (workflows, pipeline configs) unless the user asks, and only after showing the exact change.
- Never put the access token in `.phrase.yml`, CI files, or the descriptions file.
- Never include customer data, real user names, emails, or secrets from code or fixtures in a description. Describe the role ("the user's display name"), not an example from real data.
- Never push to Phrase or run `phrase push` from this skill. The only exception is a one-off upload the user asked for in this run and confirmed with the project, branch, and key count (see `references/upload.md`).
- Never print the access token, and never read it from a `.env` that git doesn't ignore without warning the user.
