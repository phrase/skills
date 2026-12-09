---
name: phrase-key-context
description: Set up automatic key context (descriptions) for Phrase Strings. Keeps key descriptions in a file in the repo, syncs them to Phrase Strings during normal CI/CD through the Phrase CLI or Strings Repo Sync (configured in .phrase.yml), and makes coding agents add a description whenever they add a translation key. Also generates descriptions for existing undescribed keys from how they are used in the code. TRIGGER when the user wants key descriptions or key context generated, synced, or kept up to date, wants agents to describe new keys, or wants to give translators or AI translation more context. DO NOT TRIGGER for creating a base .phrase.yml (use phrase-strings-config) or for translation Rules and style guides.
---

# phrase-key-context

Makes key descriptions a normal part of the development workflow instead of a one-time job. Translators, reviewers, and AI translation read the description; a short UI string like "Close" or "Home" is ambiguous without it.

The skill sets up three things, so that no one has to remember them:

1. **A descriptions file in the repo** (a sidecar CSV, `key_name,comment`), reviewed in pull requests like any other change.
2. **Description sync in standard CI/CD.** The file is a second push source in `.phrase.yml`, so the push that already syncs your source strings (`phrase push` in CI, or Strings Repo Sync) also syncs the descriptions, without touching translations.
3. **An agent instruction** in `AGENTS.md` / `CLAUDE.md` / Cursor rules that tells coding agents to add a description whenever they add or change a translation key.

It also **backfills** descriptions for keys that already exist, drafted from their usage in the code.

The skill never uploads to Phrase itself. The upload happens in the pipeline, after a pull request is reviewed and merged.

**Behavior model:** check → propose → write. Inspect the repo, show one combined proposal, then make the edits. Don't ask questions you can answer by reading the repo.

## References (load on demand)

- [`references/phrase-yml.md`](./references/phrase-yml.md) — the `.phrase.yml` push source for descriptions, the support check, CLI vs Repo Sync, CI steps, and first-run verification.
- [`references/sidecar-file.md`](./references/sidecar-file.md) — where the file lives, CSV layout, and how to write key names per i18n format.
- [`references/agent-instruction.md`](./references/agent-instruction.md) — the ready-to-paste instruction for coding agents and where to install it per tool.
- [`references/description-guidelines.md`](./references/description-guidelines.md) — what a good description contains and leaves out, with examples.
- [`references/context-sources.md`](./references/context-sources.md) — where to look for a key's context, per i18n library.
- [`references/upload.md`](./references/upload.md) — how the descriptions-only upload behaves, its summary, and a manual one-off upload.

## What the descriptions-only upload does

Two global upload options, available for CSV and TXT files only:

- `descriptions_only` updates **only the description** of keys that **already exist** in the project. It never creates or changes keys, translations, locales, tags, or plural flags. Unknown keys are ignored and reported in the upload summary. Empty descriptions never overwrite existing ones.
- `keep_existing_descriptions` never overwrites a description that is already set. This skill always sets it, so pushing the whole file on every CI run is safe: described keys are left alone, new ones are filled in. It also means a human edit in Phrase is never overwritten.

Machine-derived descriptions are **not marked** as such in Phrase yet (a separate feature). The pull request review of the descriptions file is the guard against wrong descriptions.

## Workflow

### Step 1 — Preflight

1. **`.phrase.yml` must exist** at the repo root. If it doesn't, run `phrase-strings-config` first, then come back.
2. **Find out how pushes happen.** Look at the repo's CI config (`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`, `.circleci/`, `bitbucket-pipelines.yml`, `azure-pipelines.yml`, and so on) for a `phrase push` step. If there is none, ask once: is the project synced through **Strings Repo Sync** (Phrase pushes on merge, no CI step needed), or should a CI step be added?
3. **Check that the installed tooling supports the options.** The CLI and Repo Sync need to accept `descriptions_only` and `keep_existing_descriptions` as push params. See *Support check* in [`references/phrase-yml.md`](./references/phrase-yml.md). **If support is not confirmed, stop before writing any config.** A tool that does not know the options may run a normal upload of the descriptions file, which can create keys and overwrite translations. Tell the user what is missing and offer to do only the backfill (Step 5), which is safe either way.
4. **Check for an existing descriptions file or agent instruction** from an earlier run, and extend instead of duplicating.

### Step 2 — One combined proposal

Show one message with everything you intend to change, then ask for a single yes:

- the descriptions file path (default `i18n/key-descriptions.csv`, or next to the source locale files; see [`references/sidecar-file.md`](./references/sidecar-file.md)),
- the `.phrase.yml` block you will add (as an `Edit`, not a rewrite),
- the CI change (a step to add or edit, or "none: Repo Sync pushes on merge"),
- the file where the agent instruction goes (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/`),
- how many existing keys lack a description and whether to backfill now.

State plainly what the pipeline will do from then on: it pushes the descriptions file after the source files on every run, updates only the description of keys that already exist and have none, and changes nothing else.

### Step 3 — Declare the push source in `.phrase.yml`

Add the descriptions file as an additional push source, after the existing source(s). Use `Edit` to splice it in. See the block and the rules in [`references/phrase-yml.md`](./references/phrase-yml.md).

Do not set `update_descriptions` on the existing translation sources: a locale file usually has no descriptions, and an empty one would wipe human-written descriptions in Phrase.

### Step 4 — Make CI sync it

- **CLI in CI:** `phrase push` pushes every source in `.phrase.yml`, so an existing push step already syncs the descriptions once the source is declared. Check that the step runs `phrase push --wait` (so the key upload is processed before the descriptions upload), runs on the default branch, and has `PHRASE_ACCESS_TOKEN` from the CI secret store. Edit the step if not.
- **No push step yet:** add one for the user's CI system. Examples are in `references/phrase-yml.md`. Never write the token into the file.
- **Repo Sync:** no CI change. Repo Sync reads the same `.phrase.yml` on merge.

### Step 5 — Install the agent instruction

Insert the snippet from [`references/agent-instruction.md`](./references/agent-instruction.md) into the project's agent instruction file, with the descriptions file path and the key naming rule for the detected format filled in. If the file already has a section for it, update that section. Keep the text short; don't paraphrase it into something longer.

### Step 6 — Backfill existing keys

Skip if the user declined. Otherwise draft descriptions for keys that have none.

1. **Key set.** Prefer the Phrase project's own keys, so the descriptions match keys that exist there. With a token, download the source locale as CSV (`key_name,<locale>,comment`, the existing description is in **column 3**):
   ```sh
   export PHRASE_ACCESS_TOKEN=<your-token>   # from app.phrase.com → Profile → OAuth Access Tokens
   phrase locales download <SOURCE_LOCALE_ID> --project_id <PROJECT_ID> --file_format csv > keys.csv
   ```
   Check `phrase locales download --help` for the flags of the installed CLI. Candidates are rows with an empty third column. Without a token, use the local source locale file (detection rules in `phrase-strings-config`). Keys not yet in the project are ignored by the upload until they are pushed; the next CI run picks them up.
2. **Size.** Tell the user the number of candidate keys. Work in batches of about 50, grouped by file or feature. Skip keys with no usage in code and list them. Offer a sample of about 20 first when there are more than about 300 candidates.
3. **Context and drafting.** Follow [`references/context-sources.md`](./references/context-sources.md) and [`references/description-guidelines.md`](./references/description-guidelines.md). A description says what the translator cannot see in the string; it does not restate it. If a key has no usable usage and an opaque name, skip it instead of guessing.
4. **Write** the rows into the descriptions file (existing rows are kept, no duplicates) and a review table (`key-descriptions-review.md` in the scratch folder, not the repo) with the key, the description, where it is used, and the skipped keys with reasons.
5. **Show** a sample and the counts (`N described, M skipped`). The user reviews the diff in the pull request. Do not push to Phrase.

### Step 7 — Report

Say what changed in the repo (files, config block, CI step, agent instruction), what the pipeline will do on the next run, and what the user should check after the first push (the upload summary, see *First run* in `references/phrase-yml.md`). Mention that descriptions are unreviewed machine output until someone skims them in Phrase Strings.

## Ongoing: adding keys with an agent

Once the instruction is installed, whenever an agent adds or changes a translation key it also adds a row to the descriptions file, written from how the key is used. The row travels in the same pull request as the key, and the next pipeline run pushes it. When this skill is invoked on a repo that already has the setup, check that the instruction is still present and that recent keys have rows; backfill only the missing ones.

## Rules

- Never invent facts. If you can't tell what a key is for, skip it and say so.
- Never overwrite a human-written description. Never remove `keep_existing_descriptions` from the config. If the user wants to refresh a description, tell them to edit it in Phrase, or to run a one-off manual upload (`references/upload.md`).
- Never write a push source that uses `descriptions_only` unless the support check passed.
- Never put the access token in `.phrase.yml`, CI files, or the descriptions file.
- Never include customer data, real user names, emails, or secrets from code or fixtures in a description. Describe the role ("the user's display name"), not an example from real data.
- Never push to Phrase or run `phrase push` from this skill. A one-off manual upload is the user's decision (see `references/upload.md`).
