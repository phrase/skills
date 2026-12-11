# Descriptions-only upload

How the upload behaves. In normal use the pipeline does it from `.phrase.yml` (see `phrase-yml.md`); this file is the reference for what it does, how to read its summary, and how to do a one-off manual upload.

Facts below come from the implementation of STRINGS-5058 (strings-app and strings-formats pull requests, not merged at the time of writing). If the project's Phrase Strings version predates it, the key-only file is rejected. Check the API response and the upload summary rather than assuming it worked.

## When an upload is descriptions-only

All of these hold:

- **Format:** `strings_json` (Strings JSON).
- **`update_descriptions`** is on. There is no dedicated option. Without it a key-only file imports nothing and the upload fails.
- **No key in the file has translations.** A node is `{"key": {...}}`, with `translations` missing or empty. If any key in the file has a translation, the upload is a regular upload.

## What it does

- Updates only the `description` of keys that **already exist**. Only the description column is written; plural flags, character limits, and other key attributes stay as they are.
- **Never changes or creates** keys, translations, locales, or tags. Tags, metadata, and other attributes in the file are ignored, and so are other update options (`update_translations`, `update_translation_keys`, and so on).
- **Unknown keys** are not created. They are counted as ignored in the upload summary.
- **Empty descriptions** never clear an existing description.
- **Overwrites** an existing description with a different non-empty one. There is no "keep existing" option yet (postponed).
- **Permissions:** like any description update, it needs the rights of an advanced upload. With limited access rights nothing is updated.

## File layout

See [`sidecar-file.md`](./sidecar-file.md). Example with made-up keys:

```json
{
  "cart.checkout": {"key": {"description": "Button on the cart page that starts payment. Verb, not noun."}},
  "nav.home": {"key": {"description": "Navigation link to the start page of the app; not a house."}}
}
```

## One-off manual upload

Only when the user asks for it. The skill does not suggest it as a step; it only mentions that the user can ask. Confirm the project and branch first, and never run it against a production project without an explicit yes. It overwrites descriptions, so confirm first: name the project, the branch, and the number of keys.

### Through the API

```sh
curl -sS -X POST "https://api.phrase.com/v2/projects/<PROJECT_ID>/uploads" \
  -H "Authorization: token $PHRASE_ACCESS_TOKEN" \
  -F file=@key-descriptions.json \
  -F file_format=strings_json \
  -F update_descriptions=true
```

- Use the US datacenter host (`https://api.us.app.phrase.com/v2`) if the project is on it.
- Add `-F branch=<name>` only if the project uses branches and the user confirmed the branch.
- If the API asks for a locale, pass the project's source locale as `locale_id`. (Not verified for key-only files.)
- The token comes from the environment variable. Don't write it into the command you show the user.
- The response contains an upload ID and a summary. Fetch the upload (`GET .../uploads/<UPLOAD_ID>`) until it is finished, then read the summary.

### Through the Phrase Strings app

For users without a token, or who want to see the result first: Project → **Upload**, choose the JSON file, format **Strings JSON**, turn on the option to update descriptions, and import.

## The upload summary

Check these, and report the numbers faithfully:

- Keys updated: the keys whose description changed. It should match the number you expected.
- Keys ignored (`translation_keys_ignored`): keys in the file that are not in the project. A large number usually means wrong key names or the wrong project or branch.
- Keys created and translations created: must be **0**. If not, stop and tell the user, and check that the file has no translations.

## Undo

There is no one-step undo. Before uploading, download the current project keys as Strings JSON and keep it. To revert, reduce the old download to a key-only file (see `sidecar-file.md`) and upload it after confirming with the user. Keys that had no description before cannot be blanked this way (empty descriptions don't overwrite); clear those in the app.
