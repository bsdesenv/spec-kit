#!/bin/sh
# Trava de genérico, só do kit (não vai aos projetos): nada de outro projeto nem dado pessoal entra na
# árvore, na mensagem de commit nem no histórico que o pacote leva. Duas camadas:
#  - padrões, sem lista: e-mail fora de domínio de exemplo e pasta pessoal com nome de usuário
#    (/home/<nome>/, /Users/<nome>/, C:\Users\<nome>); na mensagem, também a marca de ferramenta de IA;
#  - termos de uma lista local, fora do repositório, porque lista dentro do kit seria o próprio
#    vazamento: uma ERE por linha, sem diferença de caixa, e # comenta. Acha-se pelo
#    `git config spec-kit.termos` ou em ${XDG_CONFIG_HOME:-~/.config}/spec-kit/termos-proibidos. Sem a
#    lista, a camada de termos não roda, e a saída diz isso.
# Exceção legítima mora em verificar-generico.permitidos, na raiz do repositório:
# <arquivo, aceita glob>:<ERE do trecho permitido>. Só o trecho que a ERE casa sai da linha; o resto
# passa de novo pela busca, e o que estiver ao lado do trecho continua acusado. ERE que casa a linha
# vazia, ou com .* na ponta, isentaria a linha inteira e barra com 2. Esse arquivo não passa pela trava.
#
# Uso, de dentro do repositório:
#   sh scripts/kit/verificar-generico.sh                      a árvore que vai ao commit (o índice)
#   sh scripts/kit/verificar-generico.sh --mensagem ARQUIVO   uma mensagem de commit
#   sh scripts/kit/verificar-generico.sh --commits FAIXA      as mensagens dos commits da faixa (o CI, a cada push)
#   sh scripts/kit/verificar-generico.sh --historico [PASTA]  cada versão de peça que o pacote leva em
#                                         PASTA/objetos (padrão: historico/), no caminho de origem dela
# Sai 0 sem achado; 1 com achado, um por linha (arquivo:linha: motivo: trecho; no histórico, o arquivo é
# origem@hash); 2 quando não consegue conferir, porque trava que falha barra.

set -u

falhar() { printf 'verificar-generico: %s\n' "$1" >&2; exit 2; }

eu="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
chamada=$PWD
raiz=$(git rev-parse --show-toplevel 2>/dev/null) || falhar "fora de um repositório git"
cd "$raiz" || falhar "não entrou em $raiz"

PERMITIDOS=verificar-generico.permitidos
SEP=$(printf '\001')  # delimitador do sed que nenhuma ERE da exceção usa
EMAIL='[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
PASTA='(/home|/Users)/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\[A-Za-z0-9._-]+'
MARCA='^co-authored-by:.*(claude|anthropic|opencode)|generated with .*(claude code|opencode)'
# RFC 2606 e 6761: o domínio de exemplo nunca é de alguém.
EXEMPLO='(^|\.)(example\.(com|org|net)|example|test|invalid|localhost)$'

modo=arvore
case "${1:-}" in
  --mensagem) [ -r "${2:-}" ] || falhar "uso: sh scripts/kit/verificar-generico.sh --mensagem ARQUIVO"; modo=mensagem ;;
  --commits) [ -n "${2:-}" ] || falhar "uso: sh scripts/kit/verificar-generico.sh --commits FAIXA"; modo=commits ;;
  --historico)
    modo=historico
    pasta=${2:-$raiz/historico}
    case $pasta in /*) ;; *) pasta=$chamada/$pasta ;; esac
    [ -f "$pasta/pecas.json" ] || falhar "sem $pasta/pecas.json: rode python3 gerar-historico.py antes" ;;
  '') ;;
  *) falhar "uso: sh scripts/kit/verificar-generico.sh [--mensagem ARQUIVO | --commits FAIXA | --historico [PASTA]]" ;;
esac

# Exceção que isenta a linha inteira devolveria o furo que a regra do trecho fecha: barra antes de buscar.
if [ -f "$PERMITIDOS" ]; then
  while IFS= read -r p; do
    case $p in '' | '#'*) continue ;; *:*) ;; *) falhar "exceção sem ':' em $PERMITIDOS: $p" ;; esac
    ere=${p#*:}
    printf '\n' | grep -qE -e "$ere" 2> /dev/null
    case $? in
      0) falhar "exceção que casa a linha vazia isentaria tudo, em $PERMITIDOS: $p" ;;
      2) falhar "exceção que não compila, em $PERMITIDOS: $p" ;;
    esac
    case $ere in
      '.*'* | '^.*'* | *'.*' | *'.*$') falhar "exceção com .* na ponta leva a linha inteira, em $PERMITIDOS: $p" ;;
    esac
  done < "$PERMITIDOS"
fi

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

# Cada par origem e hash do histórico com o objeto presente: o objeto que o pacote não leva não se confere.
if [ "$modo" = historico ]; then
  python3 - "$pasta" > "$tmp/pares" 2> "$tmp/err" <<'PY' || falhar "o $pasta/pecas.json não se lê: $(cat "$tmp/err")"
import json, os, re, sys
pasta = sys.argv[1]
with open(os.path.join(pasta, "pecas.json"), encoding="utf-8") as f:
    pecas = json.load(f)["pecas"]
for origem in sorted(pecas):
    for h in sorted(set(pecas[origem]["historico"]) | {pecas[origem]["atual"]}):
        if not re.fullmatch("[0-9a-f]{40}", h):
            sys.exit("hash inválido em " + origem + ": " + h)
        if os.path.isfile(os.path.join(pasta, "objetos", h)):
            print(origem + "\t" + h)
PY
fi

# A mensagem que o git entrega ao commit-msg traz comentários e, com `commit -v`, o diff depois da
# tesoura; nada disso vai para o commit.
if [ "$modo" = mensagem ]; then
  awk '/^# -+ >8 -+$/ { exit } /^#/ { next } { print }' "$2" > "$tmp/mensagem"
fi

# Imprime "arquivo:linha:conteúdo" de cada linha que bate; o código de saída é o do grep.
buscar() {
  case $modo in
    arvore) git grep --cached -I -n -E "$@" -- . ":(exclude)$PERMITIDOS" ;;
    historico)
      st=1
      while IFS='	' read -r origem h; do
        grep -I -n -E "$@" -- "$pasta/objetos/$h" > "$tmp/linhas"
        s=$?
        [ $s -le 1 ] || return $s
        [ $s -eq 0 ] || continue
        st=0
        while IFS= read -r l; do printf '%s@%s:%s\n' "$origem" "$h" "$l"; done < "$tmp/linhas"
      done < "$tmp/pares"
      return $st ;;
    *)
      grep -n -E "$@" "$tmp/mensagem" > "$tmp/linhas"
      st=$?
      sed 's/^/(mensagem):/' "$tmp/linhas"
      return $st ;;
  esac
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

# A linha sem os trechos que as exceções do arquivo casam. Cada trecho vira um espaço, para não colar
# o que estava dos dois lados.
sem_permitidos() {
  linha=$2
  if [ -f "$PERMITIDOS" ]; then
    while IFS= read -r p; do
      case $p in '' | '#'*) continue ;; esac
      glob=${p%%:*}
      ere=${p#*:}
      # shellcheck disable=SC2254
      case $1 in
        $glob) linha=$(printf '%s\n' "$linha" | sed -E "s${SEP}${ere}${SEP} ${SEP}g") || return 2 ;;
      esac
    done < "$PERMITIDOS"
  fi
  printf '%s\n' "$linha"
}

# O motivo do achado ainda casa no que sobrou da linha?
acusa() {
  case $1 in
    e-mail) email_real "$2" ;;
    "pasta pessoal") printf '%s\n' "$2" | grep -qE -e "$PASTA" ;;
    "termo da lista local") printf '%s\n' "$2" | grep -qiE -f "$tmp/termos" ;;
    *) printf '%s\n' "$2" | grep -qiE -e "$MARCA" ;;
  esac
}

total=0
while IFS='	' read -r motivo resto; do
  arq=${resto%%:*}
  r=${resto#*:}
  lin=${r%%:*}
  txt=${r#*:}
  caminho=$arq
  [ "$modo" = historico ] && caminho=${arq%@*}  # a exceção vale pelo caminho de origem da versão
  sobra=$(sem_permitidos "$caminho" "$txt") || falhar "a exceção de $PERMITIDOS não se aplicou em $arq:$lin"
  acusa "$motivo" "$sobra" || continue
  printf '%s:%s: %s: %s\n' "$arq" "$lin" "$motivo" "$(printf '%s' "$txt" | sed 's/^[[:space:]]*//' | cut -c1-160)"
  total=$((total + 1))
done < "$tmp/achados"

[ -n "$aviso" ] && printf '%s\n' "$aviso" >&2
if [ "$total" -gt 0 ]; then
  if [ "$modo" = historico ]; then
    printf 'verificar-generico: %s achado(s) no histórico. O hash da versão vai a scripts/kit/historico-retido, e o pacote deixa de levar o conteúdo dela.\n' "$total" >&2
  else
    printf 'verificar-generico: %s achado(s). Troque o nome por descrição genérica; exceção legítima vai em %s.\n' "$total" "$PERMITIDOS" >&2
  fi
  exit 1
fi
exit 0
