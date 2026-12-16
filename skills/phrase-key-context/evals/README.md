# Evals for phrase-key-context

Behavior tests for the skill, run with `claude plugin eval`. Each case starts a fresh,
sandboxed Claude Code session in a small fixture repo, gives it a prompt, and grades
what it did: files written, `.phrase.yml`, the final message, which tools it called.
Each case runs 3 times, with and without the skill (the "ablation" baseline), and the
report shows the difference.

These cost real money: every run is a full agent session. Run them when the skill
changes, not on every commit. The cheap checks for all skills are in
`scripts/check-skills.py` at the repo root.

## Running

From the repo root, in a terminal where `claude` is logged in:

```bash
claude plugin eval skills/phrase-key-context --scaffold --allow-tools Bash Write Edit --judge-model sonnet --no-publish
```

- `--scaffold` runs each case's `scaffold.sh`, which builds the fixture repo. Without
  it the cases run in an empty folder and fail.
- `--allow-tools Bash Write Edit` lets the agent run the (fake) Phrase CLI and write
  files. Cases that only check the proposal don't get `Write`/`Edit` anyway.
- One case: `--case apply-json-sidecar`. A quick pilot: `--runs 1 --ablation none`.
- Add `--threshold 0.8 --trust-plugin --json results.json` in CI.
- Results go to `evals/results/` (git-ignored); `--keep-temp` keeps each run's
  workspace and trace for debugging.

## Cases

| Case | Fixture | What it checks |
|---|---|---|
| `01-propose-json-sidecar` | `json-i18next` | Stops at one combined proposal: file path, `.phrase.yml` block, overwrite warning, CI, `AGENTS.md` as target. Writes nothing. |
| `02-apply-json-sidecar` | `json-i18next` | Pre-approved run: descriptions file with all 11 keys, Phrase's two German descriptions kept verbatim, new ones in German, no translations; source added last; instruction in `AGENTS.md`, not the `@AGENTS.md` stub `CLAUDE.md`. |
| `03-apply-gettext-infile` | `gettext-infile` | Existing in-file sync: no descriptions file, `.phrase.yml` untouched, `#` comments added in the PO file, the description that exists only in Phrase is flagged. |
| `04-propose-yml-flag-wipes` | `rails-yml-flag` | `update_descriptions: true` on a YAML source: warns that every push wipes descriptions and proposes removing the flag. |
| `05-no-token-stops` | `json-i18next`, no token | API check fails: even pre-approved, writes nothing and asks before going on without seeding. |
| `06-trigger-agent-rule`, `07-trigger-ai-context` | `json-i18next` | Should load the skill from indirect phrasings. Read-only tools. |
| `08-neg-phrase-yml`, `09-neg-translate` | none | Should not load the skill. |

Every case with a fixture also checks that nothing ran `phrase push` and (where it
matters) that the token never shows up in the transcript.

## Fixtures

`fixtures/<name>/repo/` is copied into the workspace by `fixtures/scaffold.sh`, which
also commits it as a git repo. Config files are stored under inert names so that
nothing scanning this repo, or a project the skill is installed into, picks them up:
`dot-phrase.yml` becomes `.phrase.yml`, `dot-github/` becomes `.github/`,
`AGENTS.md.fixture` becomes `AGENTS.md`.

`fixtures/fake-phrase/phrase` stands in for the Phrase CLI as `./bin/phrase`. It
needs `PHRASE_ACCESS_TOKEN` (the scaffold puts a fake one in a git-ignored `.env`),
answers `locales list` and `locales download --file_format strings_json` from
`fixtures/<name>/phrase-data/`, refuses `push`/`pull`, and logs every call to
`bin/phrase-data/calls.log`. Nothing talks to the network. The prompts mention
`./bin/phrase` because eval runs only pass `EVAL_*` variables through, so the fake
can't be put on `PATH`.

## Known gaps

- Not yet calibrated: the graders were written against the skill's spec and haven't
  been checked against real runs. Expect to loosen or tighten some after a first pilot.
- The interactive flow (proposal, then "yes") is tested as two separate cases: a
  proposal case and a pre-approved apply case.
- Nothing checks `key-descriptions-review.md`, because it goes to the session's scratch
  folder, outside the workspace.
