# claude-code-plugins

[Português](README.md)

A [Claude Code](https://code.claude.com) plugin marketplace by Lucas
Magalhães. It currently ships one plugin, `lucas-skills`, with skills, an
agent and commands to:

- review GitHub pull requests by checking every hypothesis against the real
  code;
- open GitHub pull requests with a title and description derived from the
  history;
- keep an Obsidian vault (or any Markdown notes repository) as an "LLM wiki":
  ingest sources, lint it and find contradictions;
- turn courses and books into study notes with fidelity review and
  flashcards;
- pick the model, reasoning effort and delegation strategy for a task.

The skill content is written in Brazilian Portuguese.

## Installation

In Claude Code:

```text
/plugin marketplace add lucasrmagalhaes/claude-code-plugins
/plugin install lucas-skills@lucas-claude-plugins
```

From the terminal:

```bash
claude plugin marketplace add lucasrmagalhaes/claude-code-plugins
claude plugin install lucas-skills@lucas-claude-plugins
```

CLI versions that support `--marketplace` can do it in one step:
`claude plugin install lucas-skills --marketplace lucasrmagalhaes/claude-code-plugins`.

Restart the session after installing. Skills, the agent and commands are
namespaced with the plugin name, e.g. `/lucas-skills:revisar-pr`.

Requirements: the PR skills use an authenticated
[GitHub CLI](https://cli.github.com) (`gh`) and `git`. The vault skills
expect the session to be opened at the vault root.

## Skills

| Skill | What it does |
|---|---|
| `revisar-pr` | Reviews a GitHub PR: isolated checkout, every hypothesis verified in code, P0 to P3 severity, report with file and line; only posts with your approval. |
| `abrir-pr` | Opens the current branch's PR with `gh`: title following the repo's history, reviewer-oriented description, stacked-branch detection and reviewer suggestion. |
| `ingerir-fonte` | Ingests an article, PDF, transcript or pasted text into the vault: immutable original in `Bruto/`, synthesis note with `sources`, index and log. |
| `manter-wiki` | Lints the vault: broken links, orphans, missing frontmatter, stale syntheses and the index. |
| `checar-contradicoes` | Finds notes that contradict each other, with a cheap metadata pass and a topic-scoped semantic pass. |
| `notas-de-estudo` | Turns a course or book into per-chapter notes with a coverage table, fidelity review, flashcards (Spaced Repetition) and concept consolidation. |
| `model-effort-router` | Recommends model tier, reasoning effort and delegation for a task, with the reasoning. |

## Agent

| Agent | What it does |
|---|---|
| `revisor-pr` | Read-only PR investigation: returns the report and drafts, never comments, approves or merges. |

## Commands

| Command | What it does |
|---|---|
| `/lucas-skills:ingerir [source]` | Shortcut for the `ingerir-fonte` skill. |
| `/lucas-skills:lint-wiki [folder]` | Shortcut for the `manter-wiki` skill. |
| `/lucas-skills:contradicoes [topic]` | Shortcut for the `checar-contradicoes` skill. |

Skills can also be invoked directly as commands, e.g.
`/lucas-skills:revisar-pr https://github.com/acme/loja-web/pull/123`.

## Extra: example status line

[`examples/statusline.sh`](examples/statusline.sh) shows the model, context
usage, 5-hour and 7-day limits and session cost. It needs `jq`. Copy it to
`~/.claude/statusline.sh`, make it executable and point `statusLine` in your
`~/.claude/settings.json` at it:

```json
{
  "statusLine": { "type": "command", "command": "~/.claude/statusline.sh", "padding": 0 }
}
```

## About the content

This material was generalized from personal workflows. References to
companies, projects, people, internal systems, credentials and machine paths
were removed or replaced with fictional examples (such as `acme/loja-web` and
PR #123). A privacy scan runs in CI
([`scripts/privacy-scan.sh`](scripts/privacy-scan.sh)) over the files and the
git history. The script only ships generic patterns (e-mail, IP, user paths,
tokens); the list of specific terms lives outside the repository, in the
`PRIVACY_SCAN_TERMS` GitHub secret or a local `.privacy-terms.local` file
(git-ignored), one ERE pattern per line.

## Development

```bash
claude plugin validate --strict .
claude plugin validate --strict plugins/lucas-skills
bash scripts/privacy-scan.sh --historico
python3 scripts/check-frontmatter.py
shellcheck $(git ls-files '*.sh')
```

## License

[MIT](LICENSE)
