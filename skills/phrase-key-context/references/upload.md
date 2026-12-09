# Descriptions-only upload

How the upload behaves. In normal use the pipeline does it from `.phrase.yml` (see `phrase-yml.md`); this file is the reference for what it does, how to read its summary, and how to do a one-off manual upload.

Facts below come from the implementation of STRINGS-5058 (strings-app PR 20025, strings-formats PR 563). If the project's Phrase Strings version predates it, the `descriptions_only` parameter is not accepted. Check the API response and the upload summary rather than assuming it worked.

## Options

| Option | Effect |
|---|---|
| `descriptions_only` | Updates only the description of keys that already exist. Forces description updates on and all other update options off; other flags can't override it. |
| `keep_existing_descriptions` | Never overwrite a description that is already set; only keys with an empty description are updated. The skill sets it by default; the user may choose to leave it off so that the repo wins. |

- **Formats:** `csv` and `txt` only. Any other `file_format` is rejected with a 422 that names `descriptions_only`.
- **Never changed:** keys, translations, locales, tags, plural flags, and any other key attribute. Unknown keys are not created; they are counted as ignored in the upload summary.
- **Empty descriptions** never clear an existing description.
- **Permissions:** like any description update, it needs the rights of an advanced upload. With limited access rights nothing is updated.

## CSV layout

Plain two columns: key name first, description second. No translation column, no `locale_mapping`.

Example with made-up keys, using standard CSV quoting:

```csv
cart.checkout,"Button on the cart page that starts payment. Verb, not noun."
nav.home,Navigation link to the start page of the app; not a house.
inbox.unread_count,"Badge in the inbox header. {count} is the number of unread messages."
```

Rules:

- UTF-8, comma separated, double-quote any field with a comma, quote, or line break (double the quote character inside).
- No header row by default. If you add one, set `format_options[first_content_row]=2`.
- A row with only a key and no description is allowed and does nothing.
- One row per key. Plural forms are not merged in this mode: each row is a literal key name.
- If the key is not in column 1 or the description not in column 2, set `format_options[key_index]` and `format_options[comment_index]` (1-based). Defaults: description in column 2, or column 1 if the key is in column 2.
- A CSV **downloaded** from Phrase Strings is `key_name,<locale>,comment`: the description is column **3**. When reusing such a file, either reduce it to two columns first or set `format_options[comment_index]=3`.

## One-off manual upload

Only when the user asks for it (for example to refresh a description that already has a value, or to test before configuring the pipeline). For a refresh, leave out `keep_existing_descriptions` and confirm first: name the project, the branch, and how many existing descriptions would be replaced.

### Through the API

```sh
curl -sS -X POST "https://api.phrase.com/v2/projects/<PROJECT_ID>/uploads" \
  -H "Authorization: token $PHRASE_ACCESS_TOKEN" \
  -F file=@key-descriptions.csv \
  -F file_format=csv \
  -F descriptions_only=true \
  -F keep_existing_descriptions=true
```

- Use the US datacenter host (`https://api.us.app.phrase.com/v2`) if the project is on it.
- Add `-F branch=<name>` only if the project uses branches and the user confirmed the branch.
- A locale is not required for CSV in this mode. If the API asks for one, pass the project's source locale as `locale_id`.
- The token comes from the environment variable. Don't write it into the command you show the user.
- The response contains an upload ID and a summary. Fetch the upload (`GET .../uploads/<UPLOAD_ID>`) until it is finished, then read the summary.


### Through the Phrase Strings app

For users without a token, or who want to see a preview first:

1. Project → **Upload**, choose the CSV file, format **CSV**.
2. Tick **Descriptions-only file**. Tick **Keep existing descriptions** (recommended).
3. Proceed to **Preview**: select the key column and the description column.
4. Import.

## The upload summary

Check these, and report the numbers faithfully:

- Description updates: should match the number of keys you expected to change.
- Keys ignored (`translation_keys_ignored`): keys in the CSV that are not in the project. A large number usually means wrong key names or the wrong project or branch.
- Keys created and translations created: must be **0** in this mode. If not, stop and tell the user.

## Undo

There is no one-step undo. Before uploading, download the current project keys CSV (`key_name,<locale>,comment`) and keep it. To revert, build a two-column CSV from the old descriptions and upload it with `descriptions_only` and **without** `keep_existing_descriptions`, after confirming with the user. Keys that had no description before cannot be blanked this way (empty descriptions don't overwrite); clear those in the app.
