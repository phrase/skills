# The descriptions file

A key-only **Strings JSON** file in the repo with one entry per key in the source locale file(s). It is the single place where descriptions live (the repo is the source of truth), so agents, reviewers, and the pipeline all see the same thing. Keys whose description is unknown stay in the file with an empty description.

## Location and name

Default: `i18n/key-descriptions.json`. Prefer a folder that already holds the locale files, next to the source locale file, if the project has one (for example `src/locales/key-descriptions.json`). Don't place it where a `pull` target or a wildcard push source would pick it up as a locale file.

## Layout

```json
{
  "cart.checkout": {"key": {"description": "Button on the cart page that starts payment. Verb, not noun."}},
  "cart.coupon_hint": {"key": {"description": ""}},
  "inbox.unread_count": {"key": {"description": "Badge in the inbox header. {count} is the number of unread messages."}},
  "nav.home": {"key": {"description": "Navigation link to the start page of the app; not a house."}}
}
```

- UTF-8, valid JSON (no trailing commas, no comments).
- **One entry per line**, sorted by key, so diffs and merges stay small and an agent can add a line without reformatting the file.
- The top-level property name is the **key name exactly as Phrase knows it**. The value has a `key` object with a `description`, and **nothing else**.
- **No translations.** Phrase Strings treats the upload as descriptions-only only when no key in the file has translations. One translation anywhere turns it into a regular upload that creates keys and translations. An empty `"translations": []` is allowed but unnecessary; leave it out.
- No tags, `plural`, `max_characters_allowed`, or `metadata`. Phrase ignores them in this mode, and they only add noise to the diff.
- Empty descriptions are allowed (`"description": ""`). They mean "key exists, description not written yet". The upload ignores them, and they never clear a description in Phrase.
- One entry per key in the source locale file(s), no duplicates. Remove the entry when the key is removed.
- Entries seeded from Phrase are kept verbatim; generated entries follow the description guidelines.
- Escape quotes and line breaks the JSON way (`\"`, `\n`).

## Turning a Phrase download into the file

A Strings JSON download from Phrase has translations, tags, and other attributes. This keeps only the description, sorted, one entry per line (needs `jq`). Both files stay in the scratch folder, outside the repo:

```sh
jq -r 'to_entries | sort_by(.key) | map("  " + (.key|tojson) + ": " + ({key:{description:(.value.key.description // "")}}|tojson)) | "{\n" + join(",\n") + "\n}"' <SCRATCH>/keys.json > <SCRATCH>/descriptions-from-phrase.json
```

Use it to read the existing descriptions. Then keep only the keys in the source locale file(s), and add entries for those that Phrase doesn't have yet. Write the result to the descriptions file.

## Key names

The key name must match the key name **in the Phrase project**, because the upload only updates keys that already exist. In the downloaded Strings JSON the top-level property names are the key names Phrase uses. Compare them with the key set after seeding (Step 5 of `SKILL.md`): a name that differs is silently ignored by the upload.

| Source format | Key name in Phrase |
|---|---|
| Nested JSON / YAML (i18next, Rails, vue-i18n) | the dotted path, without the locale root (`cart.checkout`, not `en.cart.checkout`) |
| Flat JSON | the key as written |
| Android XML | the `name` attribute (`cart_checkout`) |
| iOS `.strings` / Strings Catalog | the key as written |
| Flutter ARB | the key as written, without the `@` metadata entries |
| PO / gettext | the msgid |
| Properties | the key as written |

If the source push uses `translation_key_prefix`, the keys in Phrase carry that prefix. Use the prefixed names in the descriptions file. If the first push reports many ignored keys, the names don't match: compare them with the key names in the download.

**Plural keys:** Phrase names plural keys differently depending on the project's format and settings. In one project the download lists `cart.item_count_one` and `cart.item_count_other` as separate keys, in another a plural key appears once under the base name with `"plural": true`. **Don't assume a rule: read it from the download** and write one entry for each key name exactly as the download lists it. Updating a description never changes the plural flag. Only after this check, write the rule into the agent instruction (the `<PLURAL_RULE>` placeholder).

## Review

Descriptions are reviewed in the pull request that adds them. Reviewers should check that each description says something the string doesn't, and that none contains real data. Machine-derived descriptions are not marked in Phrase Strings yet, so this review is the only check.
