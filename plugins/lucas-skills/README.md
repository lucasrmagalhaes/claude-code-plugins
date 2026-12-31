# lucas-skills

Plugin do Claude Code com skills, um agent e comandos, em português do
Brasil, para revisar e abrir pull requests no GitHub com o `gh`, manter um
vault Obsidian como "LLM wiki" (ingerir fontes, fazer lint e achar
contradições), transformar cursos e livros em notas de estudo com revisão de
fidelidade e flashcards, e escolher modelo, esforço e delegação para uma
tarefa.

## Instalação

```text
/plugin marketplace add lucasrmagalhaes/claude-code-plugins
/plugin install lucas-skills@lucas-claude-plugins
```

## Conteúdo

- Skills: `revisar-pr`, `abrir-pr`, `ingerir-fonte`, `manter-wiki`,
  `checar-contradicoes`, `notas-de-estudo`, `model-effort-router`.
- Agent: `revisor-pr` (instruído a só ler; tem acesso ao Bash).
- Comandos: `/lucas-skills:ingerir`, `/lucas-skills:lint-wiki`,
  `/lucas-skills:contradicoes`.

Requisitos: `gh` autenticado e `git` para as skills de PR; sessão aberta na
raiz do vault para as skills de notas.

Veja o [README do repositório](../../README.md) para a descrição de cada item,
um exemplo com saída e o que cada um pode ler, gravar e enviar.
Licença MIT.
