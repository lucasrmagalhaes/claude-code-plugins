# Formato das notas de estudo

Troque `<...>` pelos valores reais. Datas em `AAAA-MM-DD`. Se o vault já tem
um formato para notas de estudo, siga o dele e use este só para o que faltar.

## Índice da obra

O índice é o manifesto da retomada. Toda sessão começa por ele e termina
atualizando-o.

```markdown
---
tags: [estudo, curso, <plataforma>, <tema>, indice]
curso: <Título>
plataforma: <Plataforma>
fonte: <URL do catálogo ou do livro>
repositorio: <URL do código oficial, se houver>
aulas: <total de itens de estudo, sem provas>
registrado_em: <AAAA-MM-DD>
---

# <Título>

Revisão: [[Revisão <Título>]] · Mapa: [[MOC <tema>]]

<Uma ou duas frases sobre o que a obra cobre.>

## Cobertura

| Seção | Itens | Lidos inteiros | Parciais | Pulados | Tamanho da fonte | Tamanho da nota | Fidelidade |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [[<pasta da obra>/01 - <Seção>\|01 - <Seção>]] | 13 | 13 | 0 | 0 | 9.800 palavras | 1.100 palavras | conferida |
| 02 - <Seção> | 9 | 0 | 0 | 0 | | | pendente |

Total: <X> de <Y> itens lidos inteiros. Atualizado em <AAAA-MM-DD>.

## Pendências

- <Aula> (lida parcialmente: <motivo>): segunda passada.
- <Item> (pulado: <quiz, prova, só link, download recusado>).

## Convenções destas notas

- Notas com palavras próprias, a partir de <transcrições da página, capítulos do leitor, PDF>.
- "(lida parcialmente)" marca item que não foi lido até o fim.
- Conteúdo de fora da obra aparece como "> Nota minha (fora da fonte):".
```

Para livro, a tabela troca "Seção / Itens" por "Nota / Capítulo / Páginas" e
o frontmatter leva `livro`, `autor`, `paginas_total` e `versao` (edição ou
data). Linha ainda não escrita fica sem link, para não criar link quebrado.

O tamanho da fonte vem **da fonte** (texto do leitor, sumário, duração), não
da nota. Nota rasa demais indica leitura de títulos; nota maior que o
capítulo indica conteúdo de fora.

## Nota de seção ou capítulo

```markdown
---
tags: [estudo, curso, <plataforma>, <tema>]
curso: "[[<Título>]]"
secao: <n>
fonte: <URL da seção ou do capítulo>
aulas: <n>
aulas_lidas_parcialmente: <n>
fidelidade: <conferida contra o texto integral | parcial (motivo) | pendente>
lido_em: <AAAA-MM-DD>
registrado_em: <AAAA-MM-DD>
---

# <NN> - <Título da seção>

Curso: [[<Título>]] · Revisão: [[Revisão <Título>]] · Mapa: [[MOC <tema>]]

## Ideia central

<Duas a quatro frases: o problema que a seção resolve e a resposta do autor.>

## Notas

### <Aula ou subtítulo>

- <Ideia, com o exemplo do autor quando ele ajuda a lembrar.>
- <Comando, parâmetro ou número exato, conferido na fonte ou no repositório.>
- Gotcha: <armadilha que o autor aponta.>

> Nota minha (fora da fonte): <complemento, opinião ou correção de versão.>

## Para aplicar

> Nota minha (fora da fonte): <projeto nomeado e hipótese verificável, em uma ou duas linhas. Omitir a seção se não houver as duas coisas.>
```

"Para aplicar" só existe quando a nota consegue dizer **em qual projeto** e
**o que conferir no código para saber se vale** (um arquivo, uma rota, uma
medição). "Vale para qualquer API" ou "útil em projetos com fila" não é
aplicação: sem projeto e hipótese, a seção sai.

Para livro, `curso:` vira `livro:` e `secao:` vira `capitulo:`, com `autor:` e
`paginas:`. Curso com aulas lista as aulas da seção (título, duração, URL e
"(lida parcialmente)" quando for o caso) antes de "Notas".

Tamanho: a nota é bem mais curta que a fonte. Um capítulo de 20 páginas
costuma render de 40 a 120 linhas. Mais que isso indica cópia ou detalhe
demais.

## Piso de conteúdo

O que mede a nota é o conteúdo, não a proporção de palavras. Meta de
percentual sobre a fonte não é critério de pronto: ela produz notas de duas
frases que batem a meta e não ensinam nada, ou corta o porquê para caber.

A nota de uma seção está pronta quando, para cada aula ou subtítulo que
ensina algo, ela:

- diz o mecanismo: o que é, como funciona e quando usar, a ponto de dar para
  aplicar sem voltar à fonte;
- traz o exemplo que o autor usa (o projeto, o comando, o trecho, o número),
  conferido na fonte ou no repositório;
- registra a armadilha ou a comparação que o autor aponta, quando houver.

Regras que acompanham o piso:

- A lista de aulas da seção vem antes de "Notas", com título e duração. Aula
  sem transcrição aparece como "sem transcrição (nota a partir da descrição)"
  e não conta como lida inteira.
- Aula que repete o que o vault já tem não some: leva uma linha com o link da
  nota que cobre o assunto.

## Revisão com flashcards

```markdown
---
tags: [estudo, revisao, flashcards]
curso: "[[<Título>]]"
registrado_em: <AAAA-MM-DD>
---

# Revisão <Título>: flashcards

Curso: [[<Título>]] · Mapa: [[MOC <tema>]]

Perguntas montadas a partir das notas (não são questões das provas da plataforma).

## [[<pasta da obra>/01 - <Seção>|01 - <Seção>]]

- <Pergunta curta>? ::: <Resposta em uma ou duas frases.>
```

O separador `:::` e a tag `flashcards` são o que o plugin Spaced Repetition
do Obsidian lê. Uma pergunta por ideia; nada de "liste os 12 itens". O cartão
não diz mais do que o bullet de onde saiu: confira cada um contra a nota.

## Mapas de conteúdo

No MOC do tema, uma linha por nota de capítulo, no grupo que fizer sentido,
com link de caminho completo.
