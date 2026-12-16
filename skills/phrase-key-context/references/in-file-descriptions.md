# Existing in-file description sync

Some Phrase Strings formats carry a description for each key inside the locale file, as a comment or a field. A project **already syncs descriptions in-file** when both hold:

- the source locale's push source in `.phrase.yml` has `update_descriptions: true`, and
- its format is in the table below.

Then the descriptions already live in the source locale file and go to Phrase with every source push. Keep that setup: add no descriptions file and change nothing in `.phrase.yml`.

The skill never turns in-file sync on itself. Phrase regenerates the file on download (`phrase pull`, Repo Sync exports) and can drop comments that aren't descriptions, and with `update_descriptions: true` an empty description wipes the one in Phrase ("Empty descriptions overwrite existing descriptions", upload API docs). A project without the flag gets the descriptions file instead.

## Formats that carry descriptions

| Format | `file_format` | Where the description goes |
|---|---|---|
| gettext PO / POT | `gettext`, `gettext_template` | `#` comment line directly above `msgid` |
| Android XML | `xml` | `<!-- ... -->` comment directly above `<string>` |
| iOS Strings | `strings` | `/* ... */` comment directly above the key |
| Apple Strings Catalog | `strings_catalog` | `"comment"` field of the string entry |
| Flutter ARB | `arb` | `"description"` in the `"@key"` object |
| Chrome JSON | `json` | `"description"` next to `"message"` |
| XLIFF 1.2 / Symfony XLIFF | `xlf`, `symfony_xliff` | `<note>` inside `<trans-unit>` |
| Java properties | `properties` | `#` comment line directly above the key |
| CSV / XLSX | `csv`, `xlsx` | the column set with `comment_index` / `comment_column` |

From the per-format pages in the Phrase help center (*Description support: Yes*). If the format isn't listed, check its page before treating the flag as an in-file sync.

## Working with an existing in-file sync

Every push sets each key's description from the file, so Phrase already mirrors the file's comments. In Step 5 of `SKILL.md`:

- **Seed check instead of seeding.** Download the source locale as in Step 5 and list keys that have a description in Phrase but none in the file (edited in Phrase since the last push). The next push wipes those: show them and offer to copy them into the file verbatim.
- **Backfill** keys without a description by adding one in the place the table names. Change nothing else: no keys, strings, ordering, indentation, or other comments. Follow the file's comment style, keep each description on one line, and escape what the format needs (`*/`, `-->`, `"`).
- If the file uses comments for other things (section headers, translator notes), say so: the comment directly above a key is imported as its description. Don't move or rewrite them; ask the user.
- Validate the file after editing (`jq empty` for JSON formats; `msgfmt --check` for PO if available; an XML parser for XML formats).

Install the in-file snippet from [`agent-instruction.md`](./agent-instruction.md).
