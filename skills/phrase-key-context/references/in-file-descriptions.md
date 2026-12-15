# Descriptions in the source locale file

Some Phrase Strings formats carry a description for each key in the locale file itself. When the source locale file uses one of them, the descriptions go there, next to the string, and **no separate descriptions file is needed**: the push that already uploads the source file also uploads the descriptions, once that source has `update_descriptions: true`.

## Formats that carry descriptions

From the per-format pages in the Phrase help center (*Description support: Yes*):

| Format | `file_format` | Where the description goes |
|---|---|---|
| gettext PO | `gettext` | `#` comment line directly above `msgid` |
| gettext template | `gettext_template` | `#` comment line directly above `msgid` |
| Android XML | `xml` | `<!-- ... -->` comment directly above `<string>` |
| iOS Strings | `strings` | `/* ... */` comment directly above the key |
| Apple Strings Catalog | `strings_catalog` | `"comment"` field of the string entry |
| Flutter ARB | `arb` | `"description"` in the `"@key"` object |
| Chrome JSON | `json` | `"description"` next to `"message"` |
| XLIFF 1.2 | `xlf` | `<note>` inside `<trans-unit>` |
| Symfony XLIFF | `symfony_xliff` | `<note>` inside `<trans-unit>` |
| Java properties | `properties` | `#` comment line directly above the key |
| TMX | `tmx` | `<note>` inside `<tu>` |
| CSV | `csv` | the description column, set with the `comment_index` upload param |
| XLSX | `xlsx` | the description column, set with the `comment_column` upload param |

Formats without descriptions use the separate descriptions file ([`sidecar-file.md`](./sidecar-file.md)): nested and simple JSON, i18next, Angular Translate, go-i18n, Rails and Symfony YAML, PHP arrays, Stringsdict, and RESX. RESX files can hold `<comment>`, but Phrase lists *Description support: No* for RESX, so don't rely on it.

For XLIFF 2, Qt TS, and React-Intl simple JSON the help center doesn't say clearly where a description goes. Use the descriptions file for them, unless a test push on a Phrase branch shows the description arriving in Phrase.

If the format isn't in this table, check its page in the Phrase help center (*Description support*) before choosing. When in doubt, use the descriptions file: it works with every format.

## Choosing the mode

Choose per push source. Use descriptions in the file only when all of these hold:

- the source locale file's format is in the table above;
- the push source covers only the source locale. If it is a pattern (`<locale_name>`, `*`) that also uploads translation files, `update_descriptions` would apply to those files too, and their comments may be missing or out of date. Split the source locale into its own source, or use the descriptions file;
- the repo already keeps comments in that file, or the team is fine adding them there. Ask if unsure.

A repo with several formats can use both modes, one per source.

## Why seeding matters even more here

With `update_descriptions: true`, a regular upload replaces each key's description with what the file has, and **an empty description overwrites the existing one** (API docs: "Empty descriptions overwrite existing descriptions."). So once the flag is on, any key in the source file without a comment loses its description in Phrase on the next push.

That makes the order strict:

1. Seed first (Step 5): copy every non-empty description from the Phrase download into the source file, verbatim, as the format's comment.
2. Only then add `update_descriptions: true` to the source push in `.phrase.yml`, in the same change.

If seeding is not possible, don't turn the flag on. A key the file leaves without a description, while Phrase has none, loses nothing.

If the source push already has `update_descriptions: true`, the sync is already working. Skip the `.phrase.yml` change and only backfill the missing descriptions. Tell the user that any description in Phrase for a key without a comment was already being wiped on each push.

## Writing the descriptions

- Add only the description: a comment line, a `note`, or a `description` field, in the place the table names. Don't change keys, strings, ordering, indentation, or other comments.
- Follow the file's existing style for comments (spacing after `#`, single-line vs block comments). If the file already uses comments for something else (translator notes, section headers), say so in the proposal and ask how to tell them apart; Phrase may import the comment directly above a key as its description.
- A description that spans several lines: prefer one line. Line breaks in comments don't round-trip the same way in every format (iOS Strings renders multi-line comments only with the `multiline_comments` download option).
- Seeded descriptions are copied verbatim, with only the escaping the format needs (`*/` in a `/* */` comment, `-->` in an XML comment, `"` in JSON).
- Keys whose description stays empty get no comment.
- Validate the file after editing (`jq empty` for JSON formats; `msgfmt --check` for PO if available; an XML parser for XML formats).

## `.phrase.yml`

Add `update_descriptions: true` to the params of the source locale's push source, and nothing else:

```yaml
      - file: app/src/main/res/values/strings.xml
        params:
          file_format: xml
          locale_id: "en"
          update_translations: true
          update_descriptions: true
```

Pull targets need no change: a download in a format with descriptions writes them back as comments.

## Agent instruction

Use the in-file snippet in [`agent-instruction.md`](./agent-instruction.md): agents write the description in the source locale file, in the place this table names, next to the key they add.
