#!/bin/sh
# Trava de genérico, só do kit (não vai aos projetos): nada de outro projeto nem dado pessoal entra na
# árvore nem na mensagem de commit. Duas camadas:
#  - padrões, sem lista: e-mail fora de domínio de exemplo e pasta pessoal com nome de usuário
#    (/home/<nome>/, /Users/<nome>/, C:\Users\<nome>); na mensagem, também a marca de ferramenta de IA;
#  - termos de uma lista local, fora do repositório, porque lista dentro do kit seria o próprio
#    vazamento: uma ERE por linha, sem diferença de caixa, e # comenta. Acha-se pelo
#    `git config spec-kit.termos` ou em ${XDG_CONFIG_HOME:-~/.config}/spec-kit/termos-proibidos. Sem a
#    lista, a camada de termos não roda, e a saída diz isso.
# Exceção legítima mora em verificar-generico.permitidos, na raiz do repositório:
# <arquivo, aceita glob>:<ERE sobre a linha>. Esse arquivo não passa pela trava.
#
# Uso, de dentro do repositório:
#   sh verificar-generico.sh                      a árvore que vai ao commit (o índice)
#   sh verificar-generico.sh --mensagem ARQUIVO   uma mensagem de commit
#   sh verificar-generico.sh --commits FAIXA      as mensagens dos commits da faixa (o CI, a cada push)
# Sai 0 sem achado; 1 com achado, um por linha (arquivo:linha: motivo: trecho); 2 quando não consegue
# conferir, porque trava que falha barra.

set -u

falhar() { printf 'verificar-generico: %s\n' "$1" >&2; exit 2; }

eu="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
raiz=$(git rev-parse --show-toplevel 2>/dev/null) || falhar "fora de um repositório git"
cd "$raiz" || falhar "não entrou em $raiz"

PERMITIDOS=verificar-generico.permitidos
EMAIL='[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
PASTA='(/home|/Users)/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\[A-Za-z0-9._-]+'
MARCA='^co-authored-by:.*(claude|anthropic|opencode)|generated with .*(claude code|opencode)'
# RFC 2606 e 6761: o domínio de exemplo nunca é de alguém.
EXEMPLO='(^|\.)(example\.(com|org|net)|example|test|invalid|localhost)$'

modo=arvore
case "${1:-}" in
  --mensagem) [ -r "${2:-}" ] || falhar "uso: sh verificar-generico.sh --mensagem ARQUIVO"; modo=mensagem ;;
  --commits) [ -n "${2:-}" ] || falhar "uso: sh verificar-generico.sh --commits FAIXA"; modo=commits ;;
  '') ;;
  *) falhar "uso: sh verificar-generico.sh [--mensagem ARQUIVO | --commits FAIXA]" ;;
esac

tmp=$(mktemp -d) || falhar "sem pasta temporária"
trap 'rm -rf "$tmp"' EXIT
: > "$tmp/achados"

# Cada mensagem da faixa passa pelo modo --mensagem; o achado sai com o commit no lugar do arquivo.
if [ "$modo" = commits ]; then
  shas=$(git rev-list --no-merges "$2" 2>&1) || falhar "a faixa de commits não se lê: $shas"
  pior=0
  : > "$tmp/err"
  for c in $shas; do
    git log -1 --format=%B "$c" > "$tmp/msg" || falhar "a mensagem de $c não se lê"
    sh "$eu" --mensagem "$tmp/msg" > "$tmp/out" 2>> "$tmp/err"
    st=$?
    sed "s/^(mensagem)/$(git rev-parse --short "$c")/" "$tmp/out"
    [ $st -gt $pior ] && pior=$st
  done
  sort -u "$tmp/err" >&2
  exit $pior
fi

lista=$(git config --type=path --get spec-kit.termos 2>/dev/null)
[ -n "$lista" ] || lista="${XDG_CONFIG_HOME:-$HOME/.config}/spec-kit/termos-proibidos"
aviso=""
if [ -f "$lista" ]; then
  [ -r "$lista" ] || falhar "a lista local existe e não se lê: $lista"
  grep -v '^[[:space:]]*\(#\|$\)' "$lista" > "$tmp/termos"
else
  : > "$tmp/termos"
  aviso="verificar-generico: sem lista local ($lista); só a camada de padrões rodou"
fi

# A mensagem que o git entrega ao commit-msg traz comentários e, com `commit -v`, o diff depois da
# tesoura; nada disso vai para o commit.
if [ "$modo" = mensagem ]; then
  awk '/^# -+ >8 -+$/ { exit } /^#/ { next } { print }' "$2" > "$tmp/mensagem"
fi

# Imprime "arquivo:linha:conteúdo" de cada linha que bate; o código de saída é o do grep.
buscar() {
  if [ "$modo" = arvore ]; then
    git grep --cached -I -n -E "$@" -- . ":(exclude)$PERMITIDOS"
  else
    grep -n -E "$@" "$tmp/mensagem" > "$tmp/linhas"
    st=$?
    sed 's/^/(mensagem):/' "$tmp/linhas"
    return $st
  fi
}

coletar() {
  motivo=$1
  shift
  saida=$(buscar "$@" 2>&1)
  st=$?
  [ $st -le 1 ] || falhar "a busca de $motivo não rodou: $saida"
  [ $st -eq 0 ] && printf '%s\n' "$saida" | awk -v m="$motivo" '{ print m "\t" $0 }' >> "$tmp/achados"
  return 0
}

coletar "e-mail" -i -e "$EMAIL"
coletar "pasta pessoal" -e "$PASTA"
[ -s "$tmp/termos" ] && coletar "termo da lista local" -i -f "$tmp/termos"
[ "$modo" = mensagem ] && coletar "marca de ferramenta de IA" -i -e "$MARCA"

# Linha com e-mail conta só se algum deles não for de domínio de exemplo.
email_real() {
  printf '%s\n' "$1" | grep -oiE "$EMAIL" | awk -F@ -v ex="$EXEMPLO" 'tolower($2) !~ ex { r = 1 } END { exit !r }'
}

permitido() {
  [ -f "$PERMITIDOS" ] || return 1
  while IFS= read -r p; do
    case $p in '' | '#'*) continue ;; esac
    glob=${p%%:*}
    ere=${p#*:}
    # shellcheck disable=SC2254
    case $1 in $glob) printf '%s\n' "$2" | grep -qE -e "$ere" && return 0 ;; esac
  done < "$PERMITIDOS"
  return 1
}

total=0
while IFS='	' read -r motivo resto; do
  arq=${resto%%:*}
  r=${resto#*:}
  lin=${r%%:*}
  txt=${r#*:}
  if [ "$motivo" = "e-mail" ] && ! email_real "$txt"; then continue; fi
  permitido "$arq" "$txt" && continue
  printf '%s:%s: %s: %s\n' "$arq" "$lin" "$motivo" "$(printf '%s' "$txt" | sed 's/^[[:space:]]*//' | cut -c1-160)"
  total=$((total + 1))
done < "$tmp/achados"

[ -n "$aviso" ] && printf '%s\n' "$aviso" >&2
if [ "$total" -gt 0 ]; then
  printf 'verificar-generico: %s achado(s). Troque o nome por descrição genérica; exceção legítima vai em %s.\n' "$total" "$PERMITIDOS" >&2
  exit 1
fi
exit 0
