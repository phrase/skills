---
name: phrase-key-context
description: Generate key context (descriptions) for Phrase Strings translation keys from how they are used in the codebase, write them to a descriptions-only CSV, and upload it without touching translations. TRIGGER when the user wants to add, generate, fill in, or improve key descriptions or key context, describe undescribed keys in bulk, give translators or AI translation more context, or push descriptions to Phrase Strings. DO NOT TRIGGER for creating a .phrase.yml (use phrase-strings-config) or for translation Rules and style guides.
---

# phrase-key-context

Writes a short description for each translation key from how the key is used in the code, then uploads those descriptions to a Phrase Strings project. Translators, reviewers, and AI translation read the description; a short UI string like "Close" or "Home" is ambiguous without it.

**Behavior model:** find keys → gather context → draft → write a reviewable CSV → confirm → upload. Everything before the upload is local and reversible. The upload changes project data, so it only runs after the user confirms (see [Confirm before uploading](#confirm-before-uploading)).

## References (load on demand)

- [`references/description-guidelines.md`](./references/description-guidelines.md) — what a good description contains, what to leave out, good and bad examples, handling opaque keys, plurals, and long strings.
- [`references/upload.md`](./references/upload.md) — the descriptions-only upload: options, CSV layout, API call, upload form fallback, the upload summary, and what it never changes.
- [`references/context-sources.md`](./references/context-sources.md) — where to look for a key's context: usage patterns per i18n library, surrounding code, neighboring keys, screenshots, style guide.

## What the upload does (and does not do)

The descriptions-only upload is a global upload option, `descriptions_only`, plus a modifier, `keep_existing_descriptions`. It is available for CSV and TXT files only.

- It updates **only the description** of keys that **already exist** in the project.
- It never creates or changes keys, translations, locales, tags, or plural flags. Unknown keys are ignored and reported in the upload summary.
- An empty description never overwrites an existing one.
- With `keep_existing_descriptions`, a key that already has a description is never changed. This is the default for this skill.

Not available yet, so don't promise or document it: `phrase push` / `.phrase.yml` support for descriptions-only uploads, and a marker that flags a description as machine-derived (generated descriptions look identical to human-written ones in the product). Until then the review step in this skill is the only guard against wrong descriptions.

## Workflow

### Step 1 — Establish the key set

Ask for the Phrase project (ID or name) only if you can't find it. Look for an existing `.phrase.yml` at the repo root: it gives `project_id`, `file_format`, and the source locale file. If there is none and the user wants one, hand over to `phrase-strings-config`.

Pick the key set from one of these, in this order:

1. **Phrase project keys (preferred).** The upload can only update keys that exist in the project, so start from what the project holds. Download the source locale as CSV; it has the columns `key_name,<locale>,comment`, so the existing description is in **column 3**:
   ```sh
   export PHRASE_ACCESS_TOKEN=<your-token>   # from app.phrase.com → Profile → OAuth Access Tokens
   phrase locales download <SOURCE_LOCALE_ID> --project_id <PROJECT_ID> --file_format csv > keys.csv
   ```
   Check `phrase locales download --help` for the exact flags of the installed CLI version. Keys with an empty third column are the candidates.
2. **Local source locale file** (use `phrase-strings-config` detection rules). Use this when the user has no token or wants to describe keys before they are pushed. Keys not yet in the project will be ignored by the upload, so tell the user to push them first.

Never put the token in a file, a command line you echo back, or the CSV. Use the environment variable only.

Default scope is keys **without a description**. Only include keys that already have a description if the user explicitly asks to refresh them, and then warn that upload keeps existing descriptions unless `keep_existing_descriptions` is turned off (see Step 5).

### Step 2 — Scope and size check

Count the candidate keys, then tell the user the number in one line before doing the work. Large projects:

- Work in batches of about 50 keys, grouped by file or feature so the context you read once is reused.
- Skip keys with no usage in the code, and list them separately instead of inventing a description (they may be dead keys, or used dynamically).
- Offer a sample first (for example 20 keys) when there are more than about 300 candidates, so the user can judge the quality before the full run.

### Step 3 — Gather context for each key

Follow [`references/context-sources.md`](./references/context-sources.md). In short, for each key:

1. Find where it is used in code (the call site, not just the locale file).
2. Read the surrounding component or template: what element it renders into (button, heading, tooltip, error), when it is shown, and the conditions around it.
3. Read the code comments, neighboring keys in the same namespace, and the key name itself.
4. Check the source text and placeholders (`%{count}`, `{name}`) to explain what they stand for.
5. If the project has screenshots, a style guide, or product docs the user pointed to, use them. Don't go looking for ones that are not there.

Use only what you actually found. If a key has no usable usage and an opaque name (a hash, a numeric id), do not guess: put it on the skipped list with the reason.

### Step 4 — Draft descriptions

Follow [`references/description-guidelines.md`](./references/description-guidelines.md). The rule that matters most: **a description says what the translator cannot see in the string** (where it appears, what it does, what a placeholder is, why a word is ambiguous). It does not restate the string. "Button label" for the key `cart.checkout` is a restatement; "Button on the cart page that starts payment. Verb, not noun." is context.

Keep each description to one or two sentences, in the source language of the project, plain text with no markup.

### Step 5 — Write the descriptions file

Write two files in a scratch folder, not in the user's source tree unless they ask:

- `key-descriptions.csv` — the file that will be uploaded. Two columns, `key_name,comment`, no header row. Quote every field that contains a comma, quote, or newline (standard CSV, double quotes doubled). One row per key, no duplicates, UTF-8.
- `key-descriptions-review.md` — a table for the user (key, description, where it was used) plus the skipped keys and the reason for each. The review file is where the user checks your work; the CSV is for Phrase.

Show the user a sample of the table in chat and a count (`N described, M skipped`). If the user wants descriptions written into source files too (for formats that carry comments, like `.strings`, Android XML, or PO), do that only on request and only as a separate, explicit step.

For the exact CSV rules and examples see [`references/upload.md`](./references/upload.md).

### Confirm before uploading

An upload changes the project. **Do not upload until the user has seen the review file and said yes**, and state all of this in one message before asking:

- **Project:** name and ID, and the **branch** if the project uses branches.
- **Number of keys** that will receive a description, and that the descriptions were machine-generated from the code and have **not** been human-reviewed.
- **What happens to existing descriptions:** by default `keep_existing_descriptions` is on, so keys that already have a description are left alone.
- **What will not change:** translations, keys, tags, locales, plural flags.
- **Unknown keys** will be ignored, not created.
- **Not marked as machine-derived** in the product yet, and there is no one-step undo: reverting means uploading old descriptions again, so keep the downloaded `keys.csv` as a backup.

Do not turn off `keep_existing_descriptions` unless the user asked to overwrite existing descriptions, and then ask once more, naming how many existing descriptions would be replaced.

If the user has no token, or the project is a production project and they are unsure, offer the manual path instead: they upload the CSV themselves through the upload form (see `references/upload.md`).

### Step 6 — Upload

Run the descriptions-only upload as described in [`references/upload.md`](./references/upload.md) (API call, or the upload form for the user to do themselves). Do not use `phrase push` for this yet: the CLI and `.phrase.yml` have no descriptions-only option.

### Step 7 — Verify and report

Read the upload summary and report it faithfully: how many keys were updated, how many unknown keys were ignored (list them), and anything that failed. If the summary shows unexpected numbers, say so and stop; do not retry blindly. Spot-check two or three keys in the project to confirm the descriptions landed, then report:

- keys described, keys skipped (and why), keys ignored by the upload,
- where the CSV and review file are,
- that the descriptions are unreviewed machine output and should be skimmed in Phrase Strings.

## Update mode

Run the skill again later to cover new keys: download the keys CSV again (Step 1), and describe only keys whose description is empty. Keep the default `keep_existing_descriptions`. To refresh a description whose usage changed, the user has to ask for that key by name, and the upload then needs `keep_existing_descriptions` off for that file only.

## Rules

- Never invent facts. If you can't tell what a key is for, skip it and say so.
- Never overwrite a human-written description by default.
- Never include customer data, real user names, emails, or secrets that appear in code or test fixtures in a description. Describe the role ("the user's display name"), not an example from real data.
- Never upload without the confirmation above. A previous "yes" does not cover a later upload with different keys or a different project.
- Don't document or use CLI flags for descriptions-only uploads: they do not exist yet.
