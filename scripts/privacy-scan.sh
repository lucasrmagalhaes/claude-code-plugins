#!/usr/bin/env bash
# Varredura de privacidade do repositório.
#
# Este script é público, então ele só traz padrões genéricos (e-mail, IP,
# caminho de usuário, tokens conhecidos). Termos específicos (nomes de
# empresa, sistemas, pessoas, chaves de issue) NUNCA ficam aqui: vêm de fora,
# numa lista privada com um padrão ERE por linha (linhas vazias e # ignoradas):
#
#   PRIVACY_SCAN_TERMS        conteúdo da lista (no CI, um secret do GitHub)
#   PRIVACY_SCAN_TERMS_FILE   caminho de um arquivo com a lista
#                             (padrão: .privacy-terms.local, ignorado pelo git)
#   PRIVACY_SCAN_REQUIRE_TERMS=1  falha se nenhuma lista privada for informada
#
# Uso: bash scripts/privacy-scan.sh [--historico]
#   --historico  varre também todo o histórico do git (git log -p --all)
set -euo pipefail

raiz="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$raiz"

este_arquivo="scripts/privacy-scan.sh"
historico=0
for arg in "$@"; do
    case "$arg" in
        --historico) historico=1 ;;
        -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
        *) echo "Opção desconhecida: $arg" >&2; exit 2 ;;
    esac
done

declare -a categorias=(
    "e-mail|i|[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}"
    "endereço IPv4|c|(^|[^0-9.])([0-9]{1,3}\.){3}[0-9]{1,3}([^0-9.]|$)"
    "caminho de usuário macOS|c|/Users/"
    "caminho de usuário Windows|i|[a-z]:[\\/]+users[\\/]"
    "caminho de usuário Linux|c|/home/[a-z]"
    "domínio Atlassian|i|[a-z0-9-]+\.atlassian\.net"
    "domínio interno|i|[a-z0-9-]+\.(internal|intranet|intra|corp|lan)([^a-z0-9-]|$)"
    "Bitbucket|i|bitbucket\.org/[a-z0-9_-]+"
    "UUID|i|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
    "token GitHub|c|(gh[opusr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})"
    "token OpenAI ou Anthropic|c|sk-(ant-)?[A-Za-z0-9_-]{20,}"
    "token Slack|c|xox[abprs]-[A-Za-z0-9-]{10,}"
    "chave AWS|c|(AKIA|ASIA)[0-9A-Z]{16}"
    "chave Google|c|AIza[0-9A-Za-z_-]{35}"
    "token Atlassian|c|ATATT[0-9A-Za-z_=-]{20,}"
    "chave privada|c|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    "credencial em URL|i|https?://[^/[:space:]:@]+:[^/[:space:]@]+@"
)

# Lista privada: secret, arquivo indicado ou arquivo local padrão.
termos_privados=""
arquivo_termos="${PRIVACY_SCAN_TERMS_FILE:-.privacy-terms.local}"
if [[ -n "${PRIVACY_SCAN_TERMS:-}" ]]; then
    termos_privados="$PRIVACY_SCAN_TERMS"
elif [[ -f "$arquivo_termos" ]]; then
    termos_privados="$(cat -- "$arquivo_termos")"
fi
termos_privados="$(printf '%s\n' "$termos_privados" | sed -e 's/\r$//' -e '/^[[:space:]]*#/d' -e '/^[[:space:]]*$/d')"
qtd_privados=0
[[ -n "$termos_privados" ]] && qtd_privados="$(printf '%s\n' "$termos_privados" | wc -l | tr -d ' ')"

if [[ "$qtd_privados" -eq 0 ]]; then
    if [[ "${PRIVACY_SCAN_REQUIRE_TERMS:-0}" == "1" ]]; then
        echo "::error::Lista privada de termos ausente (defina o secret PRIVACY_SCAN_TERMS)." >&2
        exit 1
    fi
    echo "::warning::Sem lista privada de termos: só os padrões genéricos serão verificados." >&2
fi

# -z: sem ele o git põe aspas em nomes com acento, e o arquivo ficaria de fora.
mapfile -d '' -t arquivos < <(
    git ls-files -z --cached --others --exclude-standard \
        | while IFS= read -r -d '' f; do
            [[ "$f" == "$este_arquivo" || "$f" == "$arquivo_termos" || ! -f "$f" ]] || printf '%s\0' "$f"
        done
)

if [[ "${#arquivos[@]}" -eq 0 ]]; then
    echo "Nenhum arquivo para varrer." >&2
    exit 1
fi

alvo_hist=""
if [[ "$historico" -eq 1 ]]; then
    alvo_hist="$(mktemp)"
    trap 'rm -f "$alvo_hist"' EXIT
    # Mensagens, autores e diffs de todos os commits, sem o próprio script.
    # Sem os sinais + e - do diff: "+@modulo.nome" passaria por e-mail.
    git log -p --all --output-indicator-new=' ' --output-indicator-old=' ' --format='commit %H%nAuthor: %an <%ae>%nCommitter: %cn <%ce>%n%n%B' \
        -- . ":(exclude)$este_arquivo" > "$alvo_hist"
fi

falhas=0
procurar() {
    local nome="$1" modo="$2" padrao="$3" achados situacao=0
    local opcoes=(-n -E -H)
    [[ "$modo" == "i" ]] && opcoes+=(-i)
    # O grep sai com 2 quando o padrão é inválido: isso não é "nada encontrado".
    # A mensagem dele fica de fora para não expor um termo privado no log.
    achados="$(grep -I "${opcoes[@]}" -e "$padrao" -- "${arquivos[@]}" 2>/dev/null)" || situacao=$?
    if [[ "$situacao" -gt 1 ]]; then
        echo "::error::Varredura de privacidade: ${nome} não pôde ser verificado (padrão ERE inválido ou arquivo ilegível)"
        falhas=$((falhas + 1))
        return
    fi
    if [[ "$situacao" -eq 0 ]]; then
        echo "::error::Varredura de privacidade: ${nome}"
        printf '%s\n' "$achados" | cut -c1-200
        falhas=$((falhas + 1))
    fi
    # -a: um byte nulo num único diff faria o grep tratar o histórico inteiro
    # como binário e pular tudo.
    if [[ -n "$alvo_hist" ]] && achados="$(grep -a "${opcoes[@]}" -e "$padrao" -- "$alvo_hist" \
            | tr -d '\000' | grep -a -v -i -E 'users\.noreply\.github\.com|noreply@anthropic\.com')"; then
        echo "::error::Varredura de privacidade (histórico do git): ${nome}"
        printf '%s\n' "$achados" | sed "s|^$alvo_hist:|historico:|" | cut -c1-200
        falhas=$((falhas + 1))
    fi
}

for categoria in "${categorias[@]}"; do
    nome="${categoria%%|*}"
    resto="${categoria#*|}"
    procurar "$nome" "${resto%%|*}" "${resto#*|}"
done

n=0
while IFS= read -r termo; do
    [[ -n "$termo" ]] || continue
    n=$((n + 1))
    # O termo não é impresso: o log do CI é público.
    procurar "termo privado nº $n" i "$termo"
done <<< "$termos_privados"

if [[ "$falhas" -gt 0 ]]; then
    echo "Varredura de privacidade falhou em ${falhas} verificação(ões)." >&2
    exit 1
fi

escopo="${#arquivos[@]} arquivo(s)"
[[ "$historico" -eq 1 ]] && escopo+=" e o histórico do git"
echo "Varredura de privacidade OK: ${escopo}, ${#categorias[@]} padrão(ões) genérico(s), ${qtd_privados} termo(s) privado(s), nenhum achado."
