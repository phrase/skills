# `.phrase.yml` and CI for descriptions

Both the Phrase CLI and Strings Repo Sync read `.phrase.yml`, so one config covers both ways of syncing.

## The push source

Add the descriptions file after the existing source(s). `file_format: csv` is required for the descriptions-only options.

```yaml
phrase:
  project_id: "<PROJECT_ID>"
  file_format: i18next
  push:
    sources:
      - file: src/locales/en/translation.json
        params:
          file_format: i18next
          locale_id: "en"
          update_translations: true
      - file: i18n/key-descriptions.csv
        params:
          file_format: csv
          descriptions_only: true
          keep_existing_descriptions: true   # omit only if the user chose "the repo wins"
```

Rules:

- Keep the sidecar source **last**, so the keys exist before their descriptions are pushed.
- No `locale_id`, `locale_mapping`, or translation column: the file has only `key_name,comment`.
- If the project uses a Phrase branch, put the same `branch:` on the sidecar source as on the other sources.
- Don't set `update_descriptions: true` on the translation sources. Empty descriptions there would wipe existing ones.
- Multi-platform repos: one sidecar per platform, or one shared file if the key names are the same.

## Support check

The options above are new. Don't write the source unless one of these confirms them for the user's setup:

- **CLI:** `phrase uploads create --help` lists `--descriptions_only` and `--keep_existing_descriptions`, and the installed version is the one CI uses (`phrase --version`; CI may pin a different one).
- **Schema:** `https://json.schemastore.org/phrase.json` lists `descriptions_only` and `keep_existing_descriptions` under push `params`. This is what editors validate against.
- **Repo Sync:** the Phrase documentation for `.phrase.yml` push params for Repo Sync lists both options, or the user confirms it with Phrase support. Repo Sync passes only the params it knows; an unknown param may be dropped silently, which turns the push into a regular upload.

If none can be confirmed, don't write the push source. Tell the user which piece is missing (the CLI release, the schema, or Repo Sync) and offer the backfill only.

## CLI in CI

`phrase push` uploads every source in `.phrase.yml`, so no extra command is needed. Use:

```sh
phrase push --wait
```

`--wait` blocks until each upload is processed, so the source keys exist before the descriptions upload runs. Run it on the default branch (or on whatever branches already push strings) with `PHRASE_ACCESS_TOKEN` from the CI secret store.

If there is no push step yet, add one in the repo's CI system. The skeleton, for GitHub Actions:

```yaml
name: Sync strings to Phrase
on:
  push:
    branches: [main]
jobs:
  phrase-push:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install Phrase CLI
        run: <install command from the phrase-strings-config skill, references/cli.md>
      - name: Push
        env:
          PHRASE_ACCESS_TOKEN: ${{ secrets.PHRASE_ACCESS_TOKEN }}
        run: phrase push --wait
```

Adapt the trigger and install step to the project; the same two lines (`PHRASE_ACCESS_TOKEN` from the secret store, `phrase push --wait`) apply to any CI system.

## Repo Sync

No CI step. Repo Sync pushes on merge using the same file. The descriptions file must be in the synced repository and branch.

## Re-pushing the whole file on every run

Rows with an empty description do nothing, and rows for keys that are not in the project yet are ignored and reported. So the file can contain every key in the code and be pushed on every run: a new key gets its description on the first run after the key exists in Phrase.

What an existing description in Phrase does next depends on the user's choice:

- **`keep_existing_descriptions: true`:** a row for a key that already has a description in Phrase changes nothing. Editing that row in the repo has no effect; edit it in Phrase, or do a one-off manual upload without the flag (see `upload.md`).
- **Without it ("the repo wins"):** each push overwrites the description in Phrase with the CSV text. Edits made in Phrase are lost on the next push. Only use it after the file was seeded from Phrase.

## First run

Before relying on the pipeline, check it once with a small file (three or four rows) on a Phrase branch or a test project if the user has one:

- the upload summary shows description updates for the expected keys,
- keys created and translations created are **0**,
- keys ignored matches the rows for keys that are not in the project.

If keys or translations were created, stop and remove the sidecar source from `.phrase.yml`: the tool does not support the options.
