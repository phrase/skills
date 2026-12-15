# `.phrase.yml` and CI for descriptions

Both the Phrase CLI and Strings Repo Sync read `.phrase.yml`, so one config covers both ways of syncing.

This page is about the descriptions file. For descriptions in the source locale file, the only change is `update_descriptions: true` on the source locale's push source, after seeding; see [`in-file-descriptions.md`](./in-file-descriptions.md). The CI checks below apply to both.

## The push source

Add the descriptions file after the existing source(s). The format is Strings JSON, whatever the format of the other sources.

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
      - file: i18n/key-descriptions.json
        params:
          file_format: strings_json
          update_descriptions: true
```

Rules:

- Keep the descriptions source **last**, so the keys exist before their descriptions are pushed.
- `file_format: strings_json` and `update_descriptions: true` are both required. Without `update_descriptions` the file is rejected as an upload without content, and nothing changes.
- The file has no locale information, so leave `locale_id` out. If the first push complains about a locale, add the project's source locale as `locale_id`. (This has not been verified against the live API.)
- If the project uses a Phrase branch, put the same `branch:` on this source as on the other sources.
- Don't set `update_descriptions: true` on the translation sources. Empty descriptions there would wipe existing ones.
- Multi-platform repos: one descriptions file per platform, or one shared file if the key names are the same.

`update_descriptions` is an existing upload param, so the CLI and Repo Sync already pass it. The descriptions-only behavior comes from the file itself (key-only Strings JSON).

## CLI in CI

The skill checks CI and reports; it does not edit CI files unless the user asks (and then shows the exact change first).

`phrase push` uploads every source in `.phrase.yml`, so no extra command is needed. Use:

```sh
phrase push --wait
```

`--wait` blocks until each upload is processed, so the source keys exist before the descriptions upload runs. Run it on the default branch (or on whatever branches already push strings) with `PHRASE_ACCESS_TOKEN` from the CI secret store.

If there is no push step and the user asks for one, this is the skeleton for GitHub Actions:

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

Entries with an empty description do nothing, and entries for keys that are not in the project yet are ignored and reported. So the file can contain every key in the source locale file and be pushed on every run: a new key gets its description on the first run after the key exists in Phrase.

For a key that already has a description in Phrase, the file wins: each push overwrites the description with the file's text when they differ. Edits made in Phrase are lost on the next push. That is why the file is seeded from Phrase before the first push.

## First run

Before relying on the pipeline, check it once with a small file (three or four entries) on a Phrase branch or a test project if the user has one:

- the upload summary shows description updates for the expected keys,
- keys created and translations created are **0**,
- keys ignored matches the entries for keys that are not in the project.

If the upload is rejected, check `file_format` and `update_descriptions` on the source and that the file is valid JSON. If keys or translations were created, stop and remove the descriptions source from `.phrase.yml`, then check that the file contains no translations.
