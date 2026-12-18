# Phrase Skills

Agent skills for Phrase, following the [Agent Skills](https://agentskills.io) open format.

## Installation

### Claude Code

```bash
claude plugin marketplace add phrase/skills
claude plugin install phrase-skills@phrase-skills
```

Restart Claude Code after installation. Skills activate automatically when relevant.

**Update:**

```bash
claude plugin marketplace update phrase-skills
claude plugin update phrase-skills@phrase-skills
```

Or run `/plugin` to open the plugin manager.

### Codex

```bash
codex plugin marketplace add phrase/skills
```

Run `/plugins` in Codex and toggle `phrase-skills` with Space to enable. Restart Codex. Skills activate automatically when relevant.

**Update:**

```bash
codex plugin marketplace upgrade phrase-skills
```

### Skills Package (skills.sh)

```bash
npx skills add phrase/skills
```

## Available Skills

| Skill | Description |
|-------|-------------|
| [phrase-key-context](skills/phrase-key-context/SKILL.md) | Make key descriptions part of your workflow: keeps them in a file in the repo (or reuses an existing in-file description sync), syncs them to Phrase Strings through your existing CI/CD via `.phrase.yml` (CLI or Repo Sync; it reports on CI but doesn't edit it unasked), and has coding agents add a description for every new key. Also drafts descriptions for existing keys from code usage. Talks to Phrase through the Phrase MCP server when it's connected (no token needed), otherwise through the Phrase CLI and an access token. |
| [phrase-rule-extractor](skills/phrase-rule-extractor/SKILL.md) | Derive translation Rules that also work as Phrase AI checks from your source files and reference translations. Writes the Rules and a TBX file for your Term Base, then tests and improves the Rules. |
| [phrase-strings-config](skills/phrase-strings-config/SKILL.md) | Generate a `.phrase.yml` config file for the Phrase CLI and Strings Repo Sync. Detects i18n format and locale file paths. |
| [style-guide-content-groups](skills/style-guide-content-groups/SKILL.md) | Split one style guide into per-content-group style guides (a shared Universal guide plus one per group), with an optional optimized preview of the rules a platform will extract. Detects hidden content groups, consolidates under language conventions, and separates terminology. |

### Install individual skill

```bash
npx skills add phrase/skills:<skill>
```

Replace `<skill>` with the skill name from the table above.
