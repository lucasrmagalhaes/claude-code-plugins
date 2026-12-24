# claude-code-plugins

[English](README.en.md)

Marketplace de plugins do [Claude Code](https://code.claude.com) de Lucas
Magalhães. Hoje ele tem um plugin, `lucas-skills`, com skills, um agent e
comandos para:

- revisar pull requests do GitHub verificando cada hipótese no código real;
- abrir pull requests no GitHub com título e descrição a partir do histórico;
- manter um vault Obsidian (ou qualquer repositório de notas em Markdown)
  como "LLM wiki": ingerir fontes, fazer a faxina e achar contradições;
- transformar cursos e livros em notas de estudo com revisão de fidelidade e
  flashcards;
- escolher modelo, esforço e estratégia de delegação para uma tarefa.

O conteúdo das skills está em português do Brasil.

## Instalação

No Claude Code:

```text
/plugin marketplace add lucasrmagalhaes/claude-code-plugins
/plugin install lucas-skills@lucas-claude-plugins
```

Pelo terminal:

```bash
claude plugin marketplace add lucasrmagalhaes/claude-code-plugins
claude plugin install lucas-skills@lucas-claude-plugins
```

Nas versões do CLI que têm a opção `--marketplace`, dá para fazer num passo
só: `claude plugin install lucas-skills --marketplace lucasrmagalhaes/claude-code-plugins`.

Reinicie a sessão depois de instalar. As skills, o agent e os comandos ficam
com o prefixo do plugin, por exemplo `/lucas-skills:revisar-pr`.

Requisitos: as skills de PR usam o [GitHub CLI](https://cli.github.com)
(`gh`) autenticado e o `git`. As de vault esperam que a sessão esteja aberta
na raiz do vault.

## Skills

| Skill | O que faz |
|---|---|
| `revisar-pr` | Code review de uma PR do GitHub: checkout isolado, cada hipótese verificada no código, severidade P0 a P3 e relatório com arquivo e linha; só publica com o seu ok. |
| `abrir-pr` | Abre a PR da branch atual com `gh`: título pelo padrão do histórico, descrição para o revisor, detecção de branch empilhada e sugestão de revisor. |
| `ingerir-fonte` | Ingere artigo, PDF, transcrição ou texto colado no vault: original imutável em `Bruto/`, síntese com `sources`, índice e log. |
| `manter-wiki` | Lint do vault: links quebrados, órfãs, frontmatter faltando, sínteses desatualizadas e índice. |
| `checar-contradicoes` | Acha notas que se contradizem, numa passada barata por metadados e numa análise semântica por assunto. |
| `notas-de-estudo` | Transforma curso ou livro em notas por capítulo, com tabela de cobertura, revisão de fidelidade, flashcards (Spaced Repetition) e consolidação em conceitos. |
| `model-effort-router` | Recomenda tier de modelo, esforço de raciocínio e delegação para uma tarefa, com o porquê. |

## Agent

| Agent | O que faz |
|---|---|
| `revisor-pr` | Investigação somente leitura de uma PR: devolve o relatório e rascunhos, sem comentar, aprovar nem fazer merge. |

## Comandos

| Comando | O que faz |
|---|---|
| `/lucas-skills:ingerir [fonte]` | Atalho para a skill `ingerir-fonte`. |
| `/lucas-skills:lint-wiki [pasta]` | Atalho para a skill `manter-wiki`. |
| `/lucas-skills:contradicoes [assunto]` | Atalho para a skill `checar-contradicoes`. |

As skills também podem ser chamadas diretamente como comando, por exemplo
`/lucas-skills:revisar-pr https://github.com/acme/loja-web/pull/123`.

## Extra: status line de exemplo

[`examples/statusline.sh`](examples/statusline.sh) mostra modelo, uso do
contexto, limites de 5 horas e de 7 dias e custo da sessão. Precisa do `jq`.
Para usar, copie o script para `~/.claude/statusline.sh`, torne-o executável
e aponte o `statusLine` do seu `~/.claude/settings.json` para ele:

```json
{
  "statusLine": { "type": "command", "command": "~/.claude/statusline.sh", "padding": 0 }
}
```

## Sobre o conteúdo

Este material foi generalizado a partir de fluxos de trabalho pessoais.
Referências a empresas, projetos, pessoas, sistemas internos, credenciais e
caminhos de máquina foram removidas ou trocadas por exemplos fictícios (como
`acme/loja-web` e a PR #123). Uma varredura de privacidade roda no CI
([`scripts/privacy-scan.sh`](scripts/privacy-scan.sh)) sobre os arquivos e o
histórico do git. O script só traz padrões genéricos (e-mail, IP, caminhos de
usuário, tokens); a lista de termos específicos fica fora do repositório, no
secret `PRIVACY_SCAN_TERMS` do GitHub ou num arquivo local
`.privacy-terms.local` (ignorado pelo git), com um padrão ERE por linha.

## Desenvolvimento

```bash
claude plugin validate --strict .
claude plugin validate --strict plugins/lucas-skills
bash scripts/privacy-scan.sh --historico
python3 scripts/check-frontmatter.py
shellcheck $(git ls-files '*.sh')
```

## Licença

[MIT](LICENSE)
