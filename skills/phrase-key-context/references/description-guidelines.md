# Writing key descriptions

A key description is read by translators, reviewers, and AI translation. It answers: *what is this string, where does the user see it, and what could go wrong in translation?*

## What to include

Pick what applies, in this order of value:

1. **Where and when it appears.** "Shown on the checkout page after payment fails."
2. **What kind of text it is** when that changes the translation: button (verb, imperative), menu item, heading, tooltip, error message, placeholder, notification, email subject, accessibility label.
3. **What placeholders mean.** "`{count}` is the number of unread messages." "`%{name}` is the project name."
4. **Why a word is ambiguous.** "Close" as in close a dialog (verb), not "near". "Home" is the home page link, not a house.
5. **Constraints the code shows.** Limited space ("fits a 12-character button"), shown next to an icon, appended to another string, always uppercase.
6. **Plural or gender context** when the code branches on it.

## What to leave out

- A restatement of the string or key name. ("Cancel button" for `button.cancel` adds nothing.)
- Implementation detail translators can't use: file paths, component names, function names.
- Speculation. If the code doesn't tell you, don't write it.
- Anything from real data: names, emails, order numbers, account details.
- Instructions about tone or terminology that belong in a style guide or term base.

## Format

- One or two sentences, plain text, in the language of the project's existing descriptions. If there are none yet, the source language of the strings. Never mix languages within the file.
- No markdown, no quotes around the whole description, no trailing "etc.".
- Under about 200 characters where possible. Long descriptions add noise and cost for AI translation.

## Examples (made-up keys)

| Key | Source text | Weak | Good |
|---|---|---|---|
| `cart.checkout` | Checkout | Button label | Button on the cart page that starts payment. Verb, not noun. |
| `nav.home` | Home | Home link | Navigation link to the start page of the app, not a house. |
| `inbox.unread_count` | {count} unread | Unread count | Badge in the inbox header. `{count}` is the number of unread messages. |
| `dialog.close` | Close | Close button | Button that dismisses a dialog. Verb ("close the window"), not "nearby". |
| `errors.session_expired` | Your session has expired | Error message | Error banner shown when the user's login times out. Followed by a "Sign in" button. |
| `profile.save` | Save | Save button | Submits the profile edit form. Appears next to "Cancel". |

## Special cases

- **Opaque keys** (hashes, numeric ids, `str_0042`): describe only if the usage makes the meaning clear. Otherwise skip and list the key in the review file.
- **Plural keys** (`items.one`, `items.other`, or an ICU plural): say what is being counted. How many entries to write and under which names depends on how the Phrase download lists the plural key; follow *Plural keys* in `sidecar-file.md`.
- **Keys used in several places:** describe the shared meaning and note the variants ("Used on the cart page and in the order summary").
- **Keys with no usage found:** don't describe. They may be dead or dynamically built (`t("status." + state)`). Say so in the review file; for dynamic keys, say which code builds them.
- **Strings that are only a placeholder** (`{brand}`, `%s`): say what is substituted.
- **Existing descriptions in a different language than the strings** (for example German descriptions on English strings): keep them as they are and write new ones in that same language. Don't translate or rewrite existing ones. The file replaces the descriptions in Phrase on every push, so a mixed file would leave mixed descriptions there.
