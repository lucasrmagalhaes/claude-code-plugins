#!/usr/bin/env bash
set -euo pipefail

destino=""
origem=""
titulo=""
titulo_arquivo=""
descricao_arquivo=""
rascunho=0
simular=0
revisores=()

uso() {
    cat <<'AJUDA'
Uso: abrir-pr.sh --titulo "corrige o total do carrinho" --descricao-arquivo /tmp/descricao.md [opções]

Abre uma pull request no GitHub usando apenas gh e git. A autenticação é a do
gh (gh auth login); o script não lê nem guarda token.

  --titulo TEXTO             Título da PR (obrigatório, ou --titulo-arquivo)
  --titulo-arquivo ARQ       Lê o título de um arquivo: use quando ele vem de
                             commits, para o shell não interpretar $() nem aspas
  --descricao-arquivo ARQ    Arquivo Markdown com o corpo da PR (obrigatório)
  --destino BRANCH           Branch de destino (padrão: a branch padrão do repositório)
  --origem BRANCH            Branch de origem (padrão: a branch atual)
  --revisor LOGIN            Revisor no GitHub (repetível)
  --rascunho                 Abre como draft
  --simular                  Faz as conferências e mostra o comando sem criar a PR
  -h, --help                 Mostra esta ajuda
AJUDA
}

valor() {
    [[ $# -ge 2 && -n "$2" && "$2" != --* ]] || { echo "Erro: $1 precisa de um valor." >&2; exit 2; }
}

# Recusa o que o git leria como opção ou refspec: "+main:refs/heads/x" no fetch
# sobrescreveria a branch local x.
conferir_branch() {
    if [[ "$2" == [-+]* ]] || ! git check-ref-format "refs/heads/$2"; then
        echo "Erro: $1 não é um nome de branch válido: $2" >&2
        exit 2
    fi
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --titulo|--titulo-arquivo|--descricao-arquivo|--destino|--origem|--revisor) valor "$@" ;;
    esac
    case "$1" in
        --titulo) titulo="$2"; shift 2 ;;
        --titulo-arquivo) titulo_arquivo="$2"; shift 2 ;;
        --descricao-arquivo) descricao_arquivo="$2"; shift 2 ;;
        --destino) destino="$2"; shift 2 ;;
        --origem) origem="$2"; shift 2 ;;
        --revisor) revisores+=("$2"); shift 2 ;;
        --rascunho) rascunho=1; shift ;;
        --simular) simular=1; shift ;;
        -h|--help) uso; exit 0 ;;
        *) echo "Opção desconhecida: $1" >&2; uso >&2; exit 2 ;;
    esac
done

if [[ -n "$titulo_arquivo" ]]; then
    [[ -f "$titulo_arquivo" ]] || { echo "Erro: --titulo-arquivo precisa apontar para um arquivo existente." >&2; exit 2; }
    titulo="$(cat -- "$titulo_arquivo")"
fi
[[ -n "$titulo" ]] || { echo "Erro: --titulo é obrigatório." >&2; exit 2; }
[[ -n "$descricao_arquivo" && -f "$descricao_arquivo" ]] \
    || { echo "Erro: --descricao-arquivo precisa apontar para um arquivo existente." >&2; exit 2; }

command -v gh >/dev/null || { echo "Erro: gh não encontrado (https://cli.github.com)." >&2; exit 1; }
gh auth status >/dev/null 2>&1 || { echo "Erro: gh não está autenticado. Rode: gh auth login" >&2; exit 1; }

atual="$(git branch --show-current)"
origem="${origem:-$atual}"
[[ -n "$origem" ]] || { echo "Erro: o HEAD não está em nenhuma branch. Informe --origem." >&2; exit 1; }
destino="${destino:-$(gh repo view --json defaultBranchRef -q .defaultBranchRef.name)}"
conferir_branch --origem "$origem"
conferir_branch --destino "$destino"

[[ "$origem" != "$destino" ]] || { echo "Erro: origem e destino são a mesma branch ($origem)." >&2; exit 1; }

# O caminho completo evita que "nova" case com "outra/nova".
situacao=0
git ls-remote --exit-code origin "refs/heads/$origem" >/dev/null || situacao=$?
if [[ "$situacao" -eq 2 ]]; then
    echo "Erro: a branch '$origem' não existe na origin. Faça o push antes de abrir a PR." >&2
    exit 1
elif [[ "$situacao" -ne 0 ]]; then
    echo "Erro: não foi possível consultar a origin (git ls-remote saiu com $situacao)." >&2
    exit 1
fi

git fetch -q origin \
    "+refs/heads/$destino:refs/remotes/origin/$destino" \
    "+refs/heads/$origem:refs/remotes/origin/$origem"

local_sha="$(git rev-parse HEAD)"
remoto_sha="$(git rev-parse "origin/$origem")"
if [[ "$atual" == "$origem" && "$local_sha" != "$remoto_sha" ]]; then
    echo "Aviso: a branch local difere da origin/$origem. Confira se o push está atualizado." >&2
fi

existente="$(gh pr list --head "$origem" --state open --json number,url -q '.[0] | select(.) | "#\(.number) \(.url)"')"
if [[ -n "$existente" ]]; then
    echo "Já existe PR aberta para '$origem': $existente" >&2
    exit 1
fi

echo "Commits que entram (origin/$destino..origin/$origem):" >&2
git log --oneline "origin/$destino..origin/$origem" >&2

chaves="$(git log --format=%s "origin/$destino..origin/$origem" | grep -oE '^[A-Z][A-Z0-9]+-[0-9]+' | sort -u || true)"
if [[ "$(printf '%s' "$chaves" | grep -c . || true)" -gt 1 ]]; then
    echo "Aviso: os commits citam mais de uma chave de issue ($(printf '%s' "$chaves" | tr '\n' ' ')). A branch pode estar empilhada em outra ainda não mergeada." >&2
fi

comando=(gh pr create --base "$destino" --head "$origem" --title "$titulo" --body-file "$descricao_arquivo" --assignee "@me")
[[ "$rascunho" -eq 1 ]] && comando+=(--draft)
for revisor in "${revisores[@]+"${revisores[@]}"}"; do
    comando+=(--reviewer "$revisor")
done

if [[ "$simular" -eq 1 ]]; then
    printf 'Simulação. Comando que seria executado:\n' >&2
    printf '%q ' "${comando[@]}"
    printf '\n'
    exit 0
fi

url="$("${comando[@]}")"
echo "PR #${url##*/} criada: ${url}"
