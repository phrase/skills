# Where to find a key's context

Look for how the key is **used**, not only where it is defined. Prefer the most specific evidence.

## Find the call sites

Search for the key name in code, excluding locale files and `node_modules/`, `vendor/`, `.git/`, `dist/`, `build/`, `target/`, `Pods/`, `.dart_tool/`. The pattern depends on the i18n library:

| Library / platform | Typical usage to search for |
|---|---|
| i18next, react-i18next | `t("key")`, `t('key')`, `<Trans i18nKey="key">`, `useTranslation` namespaces |
| react-intl | `formatMessage({ id: "key" })`, `<FormattedMessage id="key">` |
| vue-i18n | `$t("key")`, `t("key")`, `v-t="'key'"` |
| Rails | `t(".key")` (lazy lookup: the key is relative to the view path), `I18n.t("a.b.c")` |
| Angular | `{{ 'key' \| translate }}`, `translate.instant("key")` |
| Android | `@string/key`, `R.string.key`, `getString(R.string.key)` |
| iOS / macOS | `NSLocalizedString("key", ...)`, `String(localized: ...)`, `Text("key")` |
| Flutter | `AppLocalizations.of(context).key`, `context.l10n.key` |
| gettext / PO | the source text is the key: `_("text")`, `gettext("text")` |
| Laravel / Symfony | `__('file.key')`, `trans('key')`, `{{ 'key'\|trans }}` |

Check the project's own wrapper functions too (`translate(...)`, `i18n.t(...)`). If the key is built dynamically (`t("status." + state)`), find the possible values from the code and describe the family.

Lazy-lookup systems (Rails `t(".title")`) need the file path to resolve the full key: map the view path to the key prefix before searching.

## Read around the call site

- The element it renders into: button, heading, label, tooltip, toast, error, placeholder, `aria-label`.
- Conditions: shown on error, empty state, only for admins, only for plurals.
- Neighboring strings in the same view or component, and the keys next to it in the locale file. They show the feature and tell you what the string is next to.
- Code comments and component or story names.
- The placeholders: find what is passed in (`t("greeting", { name: user.firstName })`).
- Character limits or layout constraints, if the code truncates or sets a width.

## Other sources (only if the user has them)

- **Screenshots:** if the user has screenshots or a design file for the screen, use them for where the string sits. Don't ask for screenshots of every page; usage in code is the main source.
- **Style guide or glossary:** use it to keep terminology consistent in descriptions. Don't put style rules inside a description.
- **Existing descriptions in the project:** match their level of detail and tone, and use them to learn product terms.

## When there is nothing

No call site and no meaningful key name → skip the key and list it. A wrong description is worse than none.
