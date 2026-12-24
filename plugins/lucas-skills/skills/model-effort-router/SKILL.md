---
name: model-effort-router
description: >-
  Recomenda modelo, esforço e estratégia de execução para uma tarefa em Codex ou
  Claude Code. Use quando o usuário pedir qual modelo usar, quanto esforço,
  roteamento ou como dividir uma demanda. Não use para configurar APIs/SDKs nem
  delegue trabalho somente porque o usuário pediu uma recomendação de modelo.
---

# Roteador de Modelo e Esforço

Dá uma recomendação rápida e justificada de **(1) tier de modelo, (2) reasoning
effort e (3) estratégia de delegação** para uma tarefa concreta. A ideia é gastar
capacidade onde ela rende — modelo forte e esforço alto custam tempo e dinheiro, e
desperdiçá-los em trabalho mecânico é tão ruim quanto subdimensionar um problema
difícil e receber uma resposta errada.

O **line-up atual** de modelos (nomes, IDs, preços) muda com o tempo. Esta skill
trata do **raciocínio durável** de como rotear; para os modelos vigentes e seus IDs
exatos, consulte a documentação oficial do provedor e o catálogo disponível na sessão. No Codex, use `openai-docs` quando disponível; no Claude Code, use os recursos oficiais Anthropic disponíveis. Não dependa de uma skill ausente.

## Como usar

1. Leia a descrição da tarefa. Se faltar algo decisivo (stakes, volume, prazo),
   pergunte em uma linha — senão, assuma o caso comum e siga.
2. Avalie a tarefa nos eixos abaixo.
3. Mapeie para tier + esforço + delegação.
4. Devolva a recomendação no formato do fim deste arquivo, com 1–3 frases de porquê.

## Os eixos da tarefa

Pontue mentalmente (não precisa expor tudo):

- **Dificuldade / novidade** — caminho claro e batido, ou ambíguo/aberto/novo que
  exige raciocínio genuíno? *Esse é o eixo mais importante.*
- **Investigação vs execução** — diagnosticar/depurar/projetar (pensamento pesado)
  ou implementar um plano já definido (mecânico)?
- **Stakes / custo do erro** — errar é caro (segurança, migração de dados, produção,
  dinheiro, algo difícil de reverter) ou barato (rascunho, descartável)?
- **Volume / paralelismo** — uma unidade ou muitas independentes que dá pra fanout?
- **Latência / custo** — interativo e "preciso agora", ou batch? Há restrição de
  orçamento?
- **Tamanho de contexto** — precisa segurar muito contexto de uma vez?

## Escolha do modelo (tier)

Pense por **tier de capacidade**, não pelo nome do mês. (IDs e esforços atuais devem ser confirmados no provedor e na sessão.)

- **Frontier** — raciocínio difícil, ambiguidade, depuração de falhas
  confusas, arquitetura/design, alto risco, ou quando o caminho **não** está claro.
  É onde o modelo forte se paga: o gargalo é pensar certo, não digitar.
- **Balanceado** — o cavalo de batalha. Implementação bem
  especificada, a maior parte de código, transformações mecânicas-porém-não-triviais,
  quando o **plano já está claro**. Melhor relação custo/qualidade para o trabalho do
  dia a dia.
- **Rápido** — tarefas simples, de alto volume e bem definidas:
  classificação, formatação, extração simples, edições óbvias, roteamento. Barato e
  rápido; some em cima de trabalho que não precisa pensar.
- **Especializado** — modelo com nicho próprio; escolha quando
  a tarefa casar com a especialidade dela. Confirme o posicionamento atual em
  documentação oficial do provedor antes de recomendar.

Regra de bolso: **escolha o tier pela capacidade que a tarefa exige; depois ajuste o
esforço pela quantidade de pensamento daquela instância.** Um modelo balanceado com
esforço alto vence um modelo forte com esforço baixo em muitas tarefas de raciocínio
de dificuldade média — mas em problemas genuinamente difíceis, o tier forte ganha.

## Escolha do esforço (reasoning effort)

- **low** — mecânico/determinístico, velocidade importa, a resposta é quase um
  lookup. Ex.: aplicar um template já provado, renomear, formatar.
- **medium** — padrão. Implementação/análise normal com um plano razoável.
- **high** — raciocínio multi-passo, depuração, trade-offs de design, correção que
  precisa de cuidado.
- **xhigh / max** — os problemas mais difíceis, verificação profunda, checagem
  adversarial. Caro e lento — use com parcimônia, onde errar é inaceitável.

Esforço e modelo são alavancas separadas: dá pra subir esforço sem trocar de tier, e
muitas vezes é o ajuste mais barato. Quando em dúvida entre dois tiers, tente o mais
barato com esforço um degrau acima antes de escalar o tier.

## Delegação

Recomendar uma estratégia não autoriza executar subagentes. Siga as regras de delegação do agente e a autorização da tarefa.

- **Inline (sem subagent)** — trabalho sequencial, com estado, que depende do
  contexto atual da conversa; ou interação curta. A maior parte das respostas.
- **Subagent (ferramenta disponível no agente)** — uma sub-tarefa autocontida que você quer feita e
  resumida (pesquisa, varredura ampla de código, uma implementação contida),
  especialmente **em paralelo** quando há unidades independentes. **Case o
  modelo/esforço do subagent com a sub-tarefa**: modelo rápido para fanout mecânico,
  modelo forte + esforço alto para a verificação difícil. Padrão poderoso: orquestrar
  no tier forte e delegar o mecânico em massa para o balanceado/rápido.
- **Workflow (multi-agente determinístico)** — muitas unidades, orquestração com
  loops/fan-out/verificação, escala que um contexto não segura. Só quando a delegação estiver autorizada pelas instruções aplicáveis.

Heurística de delegação: **delegue quando a sub-tarefa é separável e você só quer a
conclusão, não o passo a passo no contexto principal.** Se a verificação é o
gargalo (um app/estado compartilhado, ordem importa), mantenha sequencial — fanout
não acelera o que é inerentemente serial.

## Formato da recomendação

Responda curto e direto:

```
Modelo:    <tier> (ex.: Opus; confirme o ID atual na documentação do provedor)
Esforço:   <low | medium | high | xhigh>
Delegação: <inline | subagents: N × tier | workflow>
Porquê:    <1–3 frases ligando os traços da tarefa à escolha>
Fallback:  <opcional: "se X, suba para <tier>/<esforço>">
```

Se a tarefa tiver fases com perfis diferentes (ex.: investigar → depois replicar em
massa), recomende **por fase**, não um único valor.

## Atalhos (heurísticas rápidas)

| Situação                                                    | Modelo     | Esforço      | Delegação |
|-------------------------------------------------------------|------------|--------------|-----------|
| Não sei por onde começar / requisito ambíguo                | Frontier   | high         | inline    |
| Plano claro, código normal                                  | Balanceado | medium       | inline    |
| Depurar falha confusa / comportamento inesperado            | Frontier   | high–xhigh   | inline    |
| Alto risco (segurança, migração, dinheiro, irreversível)    | Frontier   | high         | inline + passe de verificação adversarial |
| Massa mecânica (renomear/formatar/aplicar template em N)    | Rápido/Bal.| low          | subagents (1 por unidade) |
| Muitas unidades independentes para cobrir                   | conforme dificuldade de cada uma | medium | subagents/workflow |
| Pergunta conversacional / fato rápido                       | Balanceado | low–medium   | inline    |
| Escrita/tom criativo                                        | o tier que o provedor indica para escrita | medium | inline |

## Exemplo

**Tarefa:** "Consertar a suíte E2E que quebrou depois de um refactor grande e depois
replicar a correção em 6 entidades parecidas."

```
Fase 1 — investigar/destravar (achar a causa de cada falha):
  Modelo: Frontier · Esforço: high · Delegação: inline
  Porquê: causa-raiz é desconhecida (rotas, seletores, auth, assets); o valor está
  no diagnóstico, não na digitação.

Fase 2 — replicar o template já provado nas 6 entidades:
  Modelo: Balanceado · Esforço: low–medium · Delegação: subagents (1 por entidade)
  Porquê: o "como" já está definido; unidades independentes → fanout paralelo, com o
  Frontier orquestrando e revisando.
```

## Anti-padrões

- Usar Frontier + xhigh em tudo "por garantia": queima tempo/custo e raramente muda
  o resultado em tarefas mecânicas.
- Usar o tier rápido em depuração ou design: perde os detalhes sutis e te faz
  retrabalhar.
- Fanout de trabalho serial: paralelizar o que depende de estado compartilhado não
  acelera — só adiciona coordenação.
- Recomendar um ID de modelo de memória: o line-up muda; ancore no tier e confirme o
  ID em documentação oficial do provedor.
