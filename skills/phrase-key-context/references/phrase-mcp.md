# Phrase MCP server

How the skill reaches Phrase when the hosted Phrase MCP server is connected (`https://mcp.eu.phrase.com` or `https://mcp.us.phrase.com`). The server signs the user in with OAuth, so this path needs no access token. When the server isn't connected, use the Phrase CLI and token as described in `SKILL.md`.

Only the skill's own Phrase calls go through the server: preflight, seeding, and a one-off upload the user asked for. The sync itself stays in CI or Repo Sync, from `.phrase.yml`.

## Is it connected?

The server has no tool per task. It offers generic tools, and their names start with whatever the user called the server (for example `mcp__phrase__strings_read_api`). Match on the ending:

| Tool | Use |
|---|---|
| `ping` | Checks the connection and reports what the sign-in allows. |
| `strings_search_api` | Finds the API operation (method and path) for a keyword query. |
| `strings_read_api` | Runs one read request. |
| `strings_write_api` | Runs one write request. Listed only with write access. |
| `request_upload_url` | Gets a URL to upload a file to. Listed only with write access. |

If `strings_search_api` and `strings_read_api` are there and `ping` works, use this path. Otherwise use the CLI. Without write access, preflight and seeding still work; only a one-off upload needs it.

**Find operations by searching.** Use `strings_search_api` with a plain query ("list locales of a project", "download a locale") and pass the exact method and path it returns, with the IDs filled in. Never type a path from memory or change one. Paths go without `/v2`.

## Preflight

1. Call `ping`. If it fails, say so and use the CLI path.
2. Search for the operation that lists a project's locales and run it with `strings_read_api`, with the project ID from `.phrase.yml`. This shows that access works and that the project exists. It also gives the **source locale ID** (the locale marked `default`).

If it fails, the result is the same as a failed `phrase locales list`: no seeding, and the setup stops before Step 3 unless the user agrees in plain words to go on without seeding.

## Seeding

1. Search for the operation that downloads a locale and run it with `strings_read_api`: the source locale ID, `file_format=strings_json` and `include_empty_translations=true` as query parameters (add `branch` only if the project uses branches and the user confirmed it).
2. A locale download always comes back as a **link**, not as file content, however small it is. Fetch it straight into the scratch folder:
   ```sh
   curl -sSf -o <SCRATCH>/keys.json '<LINK>'
   jq empty <SCRATCH>/keys.json && echo valid
   ```
3. From here it's the same as on the CLI path: compare the key count, reduce the download (see `sidecar-file.md`), and delete it afterwards.

**The link is a secret.** Anyone who has it can download the file, translations included, for about an hour, with no sign-in. Don't show it to the user, don't write it into a file, and don't repeat it in a message. The download goes into the scratch folder only, never into the repo or the chat.

## One-off upload

Only when the user asks for it, after confirming the project, branch, and number of keys (see `upload.md`). It needs write access: if `request_upload_url` or `strings_write_api` is missing, say that the sign-in only allows reading, and offer the CLI or the Strings app.

1. Call `request_upload_url` with the descriptions file's name and `application/json`.
2. `PUT` the file to the returned URL right away. The URL works once and expires after a few minutes; if it has, ask for a new one.
   ```sh
   curl -sSf -X PUT -H 'Content-Type: application/json' --data-binary @<DESCRIPTIONS_FILE> '<UPLOAD_URL>'
   ```
   The response is `{"file_handle": "..."}`. Like the download link, don't show the upload URL or the handle.
3. Search for the operation that uploads a file to a project, and run it with `strings_write_api`: `file_handle` from step 2, and in `body` the form fields
   ```json
   {"file_format": "strings_json", "locale_id": "<SOURCE_LOCALE_ID>", "update_descriptions": true}
   ```
   plus `"branch": "<name>"` if the user confirmed one. Nothing else: no `update_translations` or other update options.
4. The upload is processed in the background. Search for the operation that shows one upload, and run it with `strings_read_api` until its state is finished. Then read and report the summary (*The upload summary* in `upload.md`).

## Never

- Never change descriptions in Phrase through `strings_write_api`, for example by updating a key. Descriptions go through the descriptions file and the pipeline; a direct write skips the review in the pull request, and the next push overwrites it anyway.
- Never use `strings_write_api` for anything but the one-off upload the user asked for.
- Never show or store a download link, an upload URL, or a file handle.
