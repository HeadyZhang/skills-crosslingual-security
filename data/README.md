# Dataset description

## `skills_metadata.json`

Metadata for 3,656 real-world Agent Skills collected from public registries.

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `file` | string | Local filename (anonymized) |
| `repo` | string | GitHub repository (`owner/name`) |
| `path` | string | Path within the repository |
| `language` | string | Detected primary language (EN, ZH, JA, ES, KO, PT, DE, FR) |
| `lines` | int | Number of lines in the `SKILL.md` file |
| `source` | string | Collection source (`github_search`, `antigravity`, `claude_code`, etc.) |
| `sha256` | string | SHA-256 hash for deduplication |
| `stars` | int | Stars on the source repository at collection time |

### Collection methodology

- **Community registries** (1,414 Skills): curated lists from `agentskill.sh` and similar directories.
- **Platform repositories** (208 Skills): official agent platform repos (Claude Code, Antigravity, OpenClaw).
- **GitHub code search** (2,034 Skills): queries for public `SKILL.md` files, including 166 from targeted non-English queries.

### Language detection

Primary language detected using `langdetect` with CJK Unicode block correction. Manual verification was performed for the top-5 languages.

### Known limitations

- 23% of Japanese entries lack YAML frontmatter and may be non-Skill files included via filename matching.
- Portuguese and German samples are small (n=51 and n=26 respectively).
- Collection source and language are partially confounded for Portuguese (75% from one registry).

## `language_distribution.csv`

Per-language Skill counts and corpus percentages.
