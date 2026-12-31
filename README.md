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

A partir da versão 2.1.292 do Claude Code, dá para fazer num passo só:
`claude plugin install lucas-skills --marketplace lucasrmagalhaes/claude-code-plugins`.

Se instalou pelo terminal, abra uma sessão nova ou rode `/reload-plugins` na que
está aberta. As skills, o agent e os comandos ficam
com o prefixo do plugin, por exemplo `/lucas-skills:revisar-pr`.

Requisitos: as skills de PR usam o [GitHub CLI](https://cli.github.com)
(`gh`) autenticado e o `git`. As de vault esperam que a sessão esteja aberta
na raiz do vault.

Para receber uma versão nova (a atualização automática vem desligada em
marketplaces de terceiros) e para remover:

```bash
claude plugin marketplace update lucas-claude-plugins
claude plugin update lucas-skills@lucas-claude-plugins
claude plugin uninstall lucas-skills@lucas-claude-plugins
```

## Exemplo de uso do lucas-skills

Você está na branch `entrega`, já publicada, e pede ao Claude Code:

```text
/lucas-skills:abrir-pr
```

A skill escreve título e descrição, simula com o script do plugin e só cria a
PR depois do seu "pode". A simulação:

```bash
bash abrir-pr.sh --titulo "corrige o total do carrinho" --descricao-arquivo descricao.md --simular
```

```text
Commits que entram (origin/main..origin/entrega):
<commit> corrige o total do carrinho
Simulação. Comando que seria executado:
gh pr create --base main --head entrega --title corrige\ o\ total\ do\ carrinho --body-file descricao.md --assignee @me
```

Esta é a saída real do script num repositório de teste, com o `gh` simulado; só
o hash virou `<commit>`. O teste `tests/test_abrir_pr.py` confere que ela
continua igual.

Outro exemplo, este **ilustrativo** (o formato é o da skill, o conteúdo é
inventado e não veio de uma execução):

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

## O que cada item pode fazer

| Item | Lê | Grava na máquina | Envia para fora |
|---|---|---|---|
| `revisar-pr`, agent `revisor-pr` | PR e repositório pelo `gh` | clone numa pasta temporária | a skill, só com o seu ok: comentário, aprovação ou merge; o agent, nada |
| `abrir-pr` | commits, PRs e regras do repositório | título e descrição em arquivos temporários | com o seu ok: push e abertura da PR |
| `ingerir-fonte` | a fonte indicada e o vault | `Bruto/`, síntese, índice e log | nada |
| `manter-wiki` | o vault | log; correções, depois do seu ok | nada |
| `checar-contradicoes` | o vault | tabela de contradições e log; correções, com o seu ok | nada |
| `notas-de-estudo` | a obra, no navegador em que você entrou | notas, índice e flashcards no vault | nada |
| `model-effort-router` | só o seu pedido | nada | nada |

Nas skills de vault, commit e push acontecem só se você pedir.

O plugin não tem hooks nem servidores MCP e não pré-autoriza ferramentas: cada
comando passa pelas permissões da sua sessão. Os "só com o seu ok" são
instruções para o Claude, não uma trava técnica.

Se você usa um modo que não pergunta e quer uma trava contra merge, aprovação e
push forçado, negue os comandos no seu `settings.json`:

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

- **Por que `gh api`:** é por ele que a `revisar-pr` aprova a PR e publica
  comentário inline. Negar só `gh pr review` deixaria esse caminho aberto.
- **O custo:** `gh api` também serve para ler. Com a regra, a skill não lê os
  comentários inline nem as regras da branch, e você aprova e faz o merge pelo
  site. Diff, descrição e comentários gerais continuam funcionando.
- **O que escapa:** a regra compara o texto do comando. `git push origin main
  --force`, `git push origin +main` e `git -C pasta push -f` não casam, e
  `gh pr comment` continua liberado. Ela reduz o risco, não o elimina: proteja a
  branch principal também no GitHub.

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
| `revisor-pr` | Investigação de uma PR instruída a só ler: devolve o relatório e rascunhos, sem comentar, aprovar nem fazer merge. Tem acesso ao Bash, então a garantia é a das suas permissões. |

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
python3 -m unittest discover -s tests -t .
```

Os testes não usam rede nem IA: criam repositórios git temporários e um `gh`
simulado. Precisam de Python 3 com `pyyaml`, `git`, `bash` 4.4 ou mais novo e
`jq`.
Para rodar em partes: `python3 -m unittest tests.test_abrir_pr` (e
`tests.test_trechos`, `tests.test_scripts`, `tests.test_manifestos`).

Mudou o plugin? Aumente `version` no `plugin.json` e no `marketplace.json`: sem
isso, quem já instalou não recebe a mudança.

## Licença

[MIT](LICENSE)
