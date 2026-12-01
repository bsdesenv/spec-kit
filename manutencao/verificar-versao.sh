#!/bin/sh
# O portão antes do npm stage publish: a tag, o package.json, o CHANGELOG e as docs que citam a
# versão têm de dizer a mesma coisa, senão o pacote sai com número errado. Cada divergência sai
# como arquivo:linha. Sai 2 sem TAG, 1 se houver divergência, 0 se tudo bate.
#
# Uso: sh scripts/kit/verificar-versao.sh TAG [RAIZ]
#   RAIZ padrão: a pasta deste script. O publicacao.test.sh passa raízes falsas.

set -u
if [ $# -lt 1 ] || [ -z "$1" ]; then
  echo "uso: sh scripts/kit/verificar-versao.sh TAG [RAIZ]" >&2
  exit 2
fi
TAG=$1
RAIZ=${2:-$(cd "$(dirname "$0")/../.." && pwd)}
falhas=0

# python3 lê o JSON em vez de grep: o package.json pode vir formatado de qualquer jeito. -I ignora
# módulos soltos na pasta do pacote.
VERSAO=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["version"])' "$RAIZ/package.json" 2>/dev/null)
if [ -z "$VERSAO" ]; then
  echo "package.json: não dá para ler o campo version"
  falhas=$((falhas + 1))
else
  if [ "$TAG" != "v$VERSAO" ]; then
    L=$(grep -n '"version"' "$RAIZ/package.json" | head -n 1 | cut -d: -f1)
    echo "package.json:$L: version $VERSAO, mas a tag é $TAG (esperado v$VERSAO)"
    falhas=$((falhas + 1))
  fi
  # As docs que o usuário copia, e o site: uma versão velha ali instala o pacote errado.
  for f in README.md COMO-REPLICAR.md ATUALIZAR.md docs/DOCUMENTACAO.md skills/ambiente-ia/SKILL.md bin/spec-kit.mjs docs/site/index.html; do
    [ -f "$RAIZ/$f" ] || continue
    for achado in $(grep -nEo '@bsdesenv/spec-kit@[0-9]+\.[0-9]+\.[0-9]+' "$RAIZ/$f"); do
      v=${achado##*@}
      if [ "$v" != "$VERSAO" ]; then
        echo "$f:${achado%%:*}: cita @bsdesenv/spec-kit@$v, e o package.json diz $VERSAO"
        falhas=$((falhas + 1))
      fi
    done
  done
fi

# O CHANGELOG precisa do título da tag, com a data depois do parêntese, como as outras versões.
if ! awk -v t="## $TAG (" 'index($0, t) == 1 { ok = 1 } END { exit (ok ? 0 : 1) }' "$RAIZ/CHANGELOG.md" 2>/dev/null; then
  echo "CHANGELOG.md: falta a linha que começa com \"## $TAG (\""
  falhas=$((falhas + 1))
fi

if [ "$falhas" -gt 0 ]; then
  echo "verificar-versao: $falhas divergência(s) para $TAG"
  exit 1
fi
echo "verificar-versao: $TAG bate com package.json, CHANGELOG e docs"
exit 0
