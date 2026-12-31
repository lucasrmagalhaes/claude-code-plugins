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

From Claude Code 2.1.292 on, you can do it in one step:
`claude plugin install lucas-skills --marketplace lucasrmagalhaes/claude-code-plugins`.

If you installed from the terminal, start a new session or run `/reload-plugins`
in the open one. Skills, the agent and commands are
namespaced with the plugin name, e.g. `/lucas-skills:revisar-pr`.

Requirements: the PR skills use an authenticated
[GitHub CLI](https://cli.github.com) (`gh`) and `git`. The vault skills
expect the session to be opened at the vault root.

To get a new version (auto-update is off by default for third-party
marketplaces) and to uninstall:

```bash
claude plugin marketplace update lucas-claude-plugins
claude plugin update lucas-skills@lucas-claude-plugins
claude plugin uninstall lucas-skills@lucas-claude-plugins
```

## lucas-skills usage example

You are on the already pushed `entrega` branch and ask Claude Code:

```text
/lucas-skills:abrir-pr
```

The skill writes the title and description, does a dry run with the plugin's
script and only creates the PR after your approval. The dry run:

```bash
bash abrir-pr.sh --titulo "corrige o total do carrinho" --descricao-arquivo descricao.md --simular
```

```text
Commits que entram (origin/main..origin/entrega):
<commit> corrige o total do carrinho
Simulação. Comando que seria executado:
gh pr create --base main --head entrega --title corrige\ o\ total\ do\ carrinho --body-file descricao.md --assignee @me
```

This is the script's real output in a test repository with a simulated `gh`;
only the hash became `<commit>`. `tests/test_abrir_pr.py` checks that it stays
the same.

Another example, this one **illustrative** (the format is the skill's, the
content is made up and did not come from a run):

```text
/lucas-skills:revisar-pr https://github.com/acme/loja-web/pull/123
```

```text
PR #123 "Desconto no carrinho", de ana, desconto -> main, commit 1a2b3c4d5e6f
Recomendação: não aprovar (1 bloqueador)
P0: nenhum
P1: app/Cart.php:48 cobra o desconto duas vezes quando há cupom.
    Reprodução: carrinho de 100,00 com cupom de 10% fecha em 81,00.
P2: nenhum
P3: nenhum
Limites: os testes não rodaram, porque a PR vem de um fork.
Nada foi publicado. Posso comentar o P1 na linha 48?
```

## What each item can do

| Item | Reads | Writes locally | Sends out |
|---|---|---|---|
| `revisar-pr`, `revisor-pr` agent | PR and repository through `gh` | clone in a temporary folder | the skill, only with your approval: comment, approval or merge; the agent, nothing |
| `abrir-pr` | the repository's commits, PRs and rules | title and description in temporary files | with your approval: push and PR creation |
| `ingerir-fonte` | the given source and the vault | `Bruto/`, synthesis, index and log | nothing |
| `manter-wiki` | the vault | log; fixes, after your approval | nothing |
| `checar-contradicoes` | the vault | contradiction table and log; fixes, with your approval | nothing |
| `notas-de-estudo` | the work, in the browser you logged into | notes, index and flashcards in the vault | nothing |
| `model-effort-router` | only your request | nothing | nothing |

In the vault skills, commit and push only happen if you ask.

The plugin has no hooks or MCP servers and pre-approves no tools: every command
goes through your session's permissions. "Only with your approval" is an
instruction to Claude, not a technical lock.

If you use a mode that does not ask and want a lock against merges, approvals and
force pushes, deny the commands in your `settings.json`:

```json
{
  "permissions": {
    "deny": [
      "Bash(gh pr merge *)",
      "Bash(gh pr review *)",
      "Bash(gh api *)",
      "Bash(git push --force *)",
      "Bash(git push -f *)"
    ]
  }
}
```

- **Why `gh api`:** it is how `revisar-pr` approves the PR and posts inline
  comments. Denying only `gh pr review` would leave that path open.
- **The cost:** `gh api` is also used for reading. With the rule, the skill cannot
  read inline comments or branch rules, and you approve and merge on the
  website. Diff, description and general comments keep working.
- **What slips through:** the rule compares the command text. `git push origin main
  --force`, `git push origin +main` and `git -C folder push -f` do not match, and
  `gh pr comment` stays allowed. It lowers the risk, it does not remove it: also
  protect the main branch on GitHub.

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
| `revisor-pr` | PR investigation instructed to only read: returns the report and drafts, without commenting, approving or merging. It has Bash access, so the guarantee is your permissions. |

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
python3 -m unittest discover -s tests -t .
```

The tests use no network and no AI: they create temporary git repositories and
a simulated `gh`. They need Python 3 with `pyyaml`, `git`, `bash` 4.4 or newer
and `jq`.

Changed the plugin? Bump `version` in `plugin.json` and `marketplace.json`:
otherwise existing users do not get the change.

## License

[MIT](LICENSE)
