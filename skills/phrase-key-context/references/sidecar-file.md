# The descriptions file

A CSV in the repo with one row per translation key used in the code: `key_name,comment`. It is the single place where descriptions live (the repo is the source of truth), so agents, reviewers, and the pipeline all see the same thing. Keys whose description is unknown stay in the file with an empty description.

## Location and name

Default: `i18n/key-descriptions.csv`. Prefer a folder that already holds the locale files, next to the source locale file, if the project has one (for example `src/locales/key-descriptions.csv`). Don't place it where a `pull` target or a wildcard push source would pick it up as a locale file.

## Layout

```csv
cart.checkout,"Button on the cart page that starts payment. Verb, not noun."
nav.home,Navigation link to the start page of the app; not a house.
inbox.unread_count,"Badge in the inbox header. {count} is the number of unread messages."
```

- UTF-8, comma separated, **no header row**, two columns: key name, description.
- Quote any field containing a comma, a quote, or a line break; double the quote character inside.
- One row per key found in the code, no duplicates. Keep rows sorted by key so diffs stay small.
- Empty descriptions are allowed (`cart.coupon_hint,`). They mean "key exists, description not written yet". The upload ignores them, and they never clear a description in Phrase.
- Remove the row when the key is removed from the code.
- Rows seeded from Phrase are kept verbatim; generated rows follow the description guidelines.
- A third column can be added later (for example a reviewed flag) without breaking the upload, because the description column is configurable.
- Only CSV and TXT work with the descriptions-only options.

## Key names

The key name must match the key name **in the Phrase project**, because the upload only updates keys that already exist. Check the key names of a few existing keys in Phrase (or in a downloaded CSV) and follow the same pattern:

| Source format | Key name in Phrase |
|---|---|
| Nested JSON / YAML (i18next, Rails, vue-i18n) | the dotted path, without the locale root (`cart.checkout`, not `en.cart.checkout`) |
| Flat JSON | the key as written |
| Android XML | the `name` attribute (`cart_checkout`) |
| iOS `.strings` / Strings Catalog | the key as written |
| Flutter ARB | the key as written, without the `@` metadata entries |
| PO / gettext | the msgid |
| Properties | the key as written |

If the source push uses `translation_key_prefix`, the keys in Phrase carry that prefix. Use the prefixed names in the descriptions file. If the first push reports many ignored keys, the names don't match: compare them with the project's key names.

Plural keys: describe each key row the way Phrase lists it. In descriptions-only uploads, rows are never merged into one plural key.

## Review

Descriptions are reviewed in the pull request that adds them. Reviewers should check that each description says something the string doesn't, and that none contains real data. Machine-derived descriptions are not marked in Phrase Strings yet, so this review is the only check.
