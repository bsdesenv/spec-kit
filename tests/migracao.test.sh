#!/bin/sh
# A migracao provada de ponta a ponta: um projeto instalado pela v1.5.1, com uma peca nao core
# adaptada e registrada pelo --portada da tag, atualiza pelo pacote do HEAD. O projeto nasce dos
# blocos do Passo 6 da tag, como no instalacao.test.sh dela; a adaptacao e uma edicao real, e o
# pacote do HEAD e montado e instalado offline pelo npm.
#
# O kit e soberano: o registro da v1.5.1 nao vale mais, a peca adaptada e editada, e sem terminal o
# --aplicar a mantem. O --aceitar traz a do kit, com a copia adaptada no backup; a peca nova do HEAD
# entra, e os harnesses instalados saem verdes. O kit.json fica na versao do pacote, com a porta npm
# e sem o registro antigo.
#
# Uso: sh migracao.test.sh

set -u
KIT=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d)
trap 'chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"' EXIT
export HOME="$T/home" GIT_CONFIG_GLOBAL="$T/gitconfig" GIT_CONFIG_NOSYSTEM=1
export npm_config_cache="$T/npm-cache" npm_config_update_notifier=false npm_config_audit=false \
  npm_config_fund=false NO_UPDATE_NOTIFIER=1
unset SPEC_KIT
mkdir -p "$HOME"
git config --global user.name Teste
git config --global user.email teste@example.com
git config --global init.defaultBranch main
ok=0
falhas=0
conferir() {
  if [ "$2" = "$3" ]; then
    ok=$((ok + 1))
    printf 'ok     %s\n' "$1"
  else
    falhas=$((falhas + 1))
    printf 'FALHA  %s (esperado %s, veio %s)\n' "$1" "$2" "$3"
  fi
}

# 1. O kit como o projeto o tinha na v1.5.1: o clone local traz a tag, e o projeto fica abaixo
# dele, como o usuario o tem. Nada do HEAD entra na instalacao.
P="$T/projetos"
mkdir -p "$P"
git clone -q --branch v1.5.1 "$KIT" "$P/spec-kit"
K151="$P/spec-kit"
conferir "o clone do kit sai na tag v1.5.1" v1.5.1 \
  "$(git -C "$K151" describe --tags --exact-match 2>/dev/null)"

# O projeto: Laravel + Quasar minimo, sem spec, num repositorio git.
A="$P/loja"
mkdir -p "$A/app/Models" "$A/routes" "$A/frontend/src/pages"
printf '<?php\n' > "$A/artisan"
printf '{"require": {"laravel/framework": "^11.0"}}\n' > "$A/composer.json"
printf '<?php\nnamespace App\\Models;\nclass Pedido {}\n' > "$A/app/Models/Pedido.php"
printf '<?php\n' > "$A/routes/web.php"
printf '{"dependencies": {"quasar": "^2.0", "vue": "^3.0"}}\n' > "$A/frontend/package.json"
(cd "$A" && git init -q && git add -A && git commit -q -m "projeto")

# O que o agente faria antes do Passo 6: o ignore (Passo 2) e as respostas do Passo 4.
printf 'spec/\n.claude\n.opencode\nCLAUDE.md\nAGENTS.md\n.mcp.json\nopencode.json\n' >> "$A/.git/info/exclude"
printf 'docs/\n' > "$A/.gitignore"
mkdir -p "$A/spec/_fontes"
printf '{"runtimes": ["claude", "opencode"], "opcionais": {"custo": true, "release": false}}\n' > "$A/spec/_fontes/kit.json"

# Os blocos do Passo 6 da tag, como estao no roteiro: o principal e o dos verificadores.
awk '/^## Passo 6/,/^## Passo 7/' "$K151/COMO-REPLICAR.md" \
  | awk '/^```bash$/ { n++; dentro = (n <= 2); next } /^```$/ { dentro = 0 } dentro' > "$T/passo6.sh"
(cd "$A" && sh "$T/passo6.sh") > "$T/passo6.out" 2>&1
conferir "o Passo 6 da v1.5.1 roda do começo ao fim" 0 \
  "$(grep -c 'kit não achado\|No such file' "$T/passo6.out")"

# As lacunas que o agente preencheria nos passos seguintes.
for f in "$A"/.claude/agents/*.md "$A"/.opencode/agents/*.md "$A/opencode.json"; do
  sed -i 's/<MODELO_LEVE>/modelo-leve/g; s/<MODELO_MEDIO>/modelo-medio/g; s/<MODELO_PLENO>/modelo-pleno/g' "$f"
done
sed -i 's#"__COMANDOS_DE_VERIFICACAO__"#"Bash(php artisan test:*)"#; s#__FRONT_BUILD_DIRS__#frontend/dist#g' "$A/.claude/settings.json"
sed -i "s#<CAMINHO_ABSOLUTO_ARTISAN>#$A/artisan#g" "$A/.mcp.json"

# 2. A peca nao core que mudou entre a v1.5.1 e o HEAD, adaptada numa linha que o HEAD nao tocou:
# o timeout do ramo no statusline. A edicao e real, e o merge de tres vias a mantem junto com a
# reescrita do HEAD. O blob da v1.5.1 e a base que o --portada da tag registra.
BASE151=$(git -C "$K151" rev-parse "v1.5.1:claude/statusline.py")
conferir "a instalação da v1.5.1 trouxe o statusline da tag" "$BASE151" \
  "$(git hash-object "$A/.claude/statusline.py")"
conferir "a linha adaptada existe uma vez só na v1.5.1" 1 \
  "$(grep -c 'timeout=1)' "$A/.claude/statusline.py")"
sed -i 's/timeout=1)/timeout=3)/' "$A/.claude/statusline.py"
ADAPTADO=$(git hash-object "$A/.claude/statusline.py")
[ "$ADAPTADO" != "$BASE151" ]
conferir "a adaptação é uma edição real" 0 $?
(cd "$A" && python3 "$K151/atualizar.py" --projeto "$A" --portada .claude/statusline.py) \
  > "$T/portada.out" 2>&1
conferir "o --portada da v1.5.1 registra a adaptação" 0 $?
conferir "o --portada da v1.5.1 não reclama" 0 "$(grep -c '^  erro' "$T/portada.out")"
REG=$(python3 - "$A/spec/_fontes/kit.json" <<'PY'
import json
import sys
r = json.load(open(sys.argv[1])).get("adaptadas", {}).get(".claude/statusline.py") or {}
print(r.get("local", "-"), r.get("kit", "-"))
PY
)
set -- $REG
conferir "o registro guarda o blob local da adaptação" "$ADAPTADO" "$1"
conferir "o registro guarda a base da v1.5.1" "$BASE151" "$2"
(cd "$A" && python3 "$K151/atualizar.py" --projeto "$A") > "$T/diag151.out" 2>&1
conferir "o diagnóstico da v1.5.1 vê a peça adaptada" 1 \
  "$(grep -c 'adaptada 1 ' "$T/diag151.out")"

# 3. O pacote do HEAD: o clone do HEAD com o atualizar.py, o manutencao/gerar-historico.py, o package.json e o
# verificar-entrega.test.sh de agora por cima. O harness do portão passou a detectar a etapa
# preambulo no portão ao lado, porque o portão é instância e não é atualizado; sem isso, o teste
# novo quebraria num projeto antigo. O npm pack roda o prepack de verdade e gera o historico/.
H="$T/head"
git clone -q "$KIT" "$H"
for f in atualizar.py manutencao/gerar-historico.py package.json pecas/scripts/verificar-entrega.test.sh instalador/ui.py instalador/problemas.py; do mkdir -p "$H/$(dirname "$f")"; cp "$KIT/$f" "$H/$f"; done
mkdir -p "$T/pacote"
(cd "$H" && npm pack --pack-destination "$T/pacote") > "$T/pack.out" 2>&1
conferir "o npm pack do HEAD sai" 0 $?
TARBALL=
n=0
for f in "$T/pacote"/*.tgz; do
  [ -f "$f" ] && { n=$((n + 1)); TARBALL=$f; }
done
conferir "o npm pack gera um tarball só" 1 "$n"
[ -f "$H/historico/pecas.json" ]
conferir "o prepack gera historico/pecas.json" 0 $?
[ -f "$H/historico/objetos/$BASE151" ]
conferir "o histórico do pacote guarda a base da v1.5.1" 0 $?
cmp -s "$H/historico/objetos/$BASE151" "$K151/claude/statusline.py"
conferir "o objeto da base é o arquivo da v1.5.1, byte a byte" 0 $?
tar -tzf "$TARBALL" > "$T/tar.out" 2>/dev/null
conferir "o tarball leva o historico/pecas.json" 1 \
  "$(grep -c '^package/historico/pecas\.json$' "$T/tar.out")"
conferir "o tarball leva o objeto da versão da v1.5.1" 1 \
  "$(grep -c "^package/historico/objetos/$BASE151$" "$T/tar.out")"

# O tarball instalado offline numa pasta temporaria: o R8 do plano diz que o npm exec offline pode
# pedir rede, e o npm install do tarball local nao. O atualizar roda pelo bin do pacote.
I="$T/instalado"
mkdir -p "$I"
(cd "$I" && npm install --offline --no-audit --no-fund "$TARBALL") > "$T/npm-install.out" 2>&1
conferir "o tarball instala offline" 0 $?
PKG="$I/node_modules/@bsdesenv/spec-kit"
[ -f "$PKG/atualizar.py" ]
conferir "o pacote instalado traz o atualizar.py" 0 $?

# 4. O HEAD ve a adaptada como editada (o registro da v1.5.1 nao vale mais); sem terminal, o
# --aplicar a mantem e sai 1; o --aceitar traz a do kit, com a copia adaptada no backup.
(cd "$A" && node "$PKG/bin/spec-kit.mjs" atualizar --projeto "$A") > "$T/diag-head.out" 2>&1
conferir "o pacote do HEAD vê a adaptada como editada" 1 \
  "$(grep -cE '^ *editada +\.claude/statusline\.py' "$T/diag-head.out")"
(cd "$A" && node "$PKG/bin/spec-kit.mjs" atualizar --aplicar --projeto "$A") > "$T/update.out" 2>&1
conferir "sem terminal, o --aplicar mantém a editada e sai 1" 1 $?
grep -q 'timeout=3' "$A/.claude/statusline.py"
conferir "a cópia adaptada fica como estava" 0 $?
(cd "$A" && node "$PKG/bin/spec-kit.mjs" atualizar --aceitar --projeto "$A") > "$T/aceitar.out" 2>&1
conferir "o --aceitar do tarball sai 0" 0 $?
conferir "toda peça termina ok" 0 \
  "$(grep -cE '^ *(editada|sobra|defasada|falta|modo) ' "$T/aceitar.out")"

# A peca do kit entrou inteira, e a copia adaptada foi para o backup.
grep -q 'def carregar_precos' "$A/.claude/statusline.py"
conferir "o statusline do HEAD entra" 0 $?
grep -q 'timeout=3' "$A/.claude/statusline.py"
conferir "a adaptação local sai da peça" 1 $?
BK=$(ls "$HOME"/backups-ia/spec-kit-atualizacao-*.tgz 2>/dev/null | head -n 1)
tar -xzOf "$BK" .claude/statusline.py 2>/dev/null | grep -q 'timeout=3'
conferir "a cópia adaptada está no backup" 0 $?

# A peca nova do HEAD, opcional custo ligado no kit.json.
[ -f "$A/.claude/medir-mcp.py" ]
conferir "o .claude/medir-mcp.py entra" 0 $?
conferir "o medir-mcp instalado é o do pacote" \
  "$(git hash-object "$PKG/pecas/claude/medir-mcp.py")" "$(git hash-object "$A/.claude/medir-mcp.py")"

# O kit.json fica com a versao do pacote, a porta npm, e sem o registro antigo de adaptacao.
KJINFO=$(python3 - "$A/spec/_fontes/kit.json" "$PKG/package.json" "$PKG/pecas/claude/statusline.py" <<'PY'
import hashlib
import json
import sys
kj = json.load(open(sys.argv[1]))
pk = json.load(open(sys.argv[2]))
dados = open(sys.argv[3], "rb").read()
kit = hashlib.sha1(b"blob %d\0" % len(dados) + dados).hexdigest()
reg = "sem-registro" if "adaptadas" not in kj else "com-registro"
print(kj.get("versao", "-"), kj.get("porta", "-"), reg, "v" + pk["version"], kit)
PY
)
set -- $KJINFO
VERSAO_KIT=v$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["version"])' "$KIT/package.json")
conferir "o kit.json fica na versão do pacote ($VERSAO_KIT)" "$VERSAO_KIT" "$4"
conferir "o kit.json fica com a versão do pacote" "$4" "$1"
conferir "o kit.json fica com a porta npm" npm "$2"
conferir "o kit.json sai sem o registro antigo de adaptação" sem-registro "$3"

# 5. Os harnesses instalados, cada um pelo interpretador do proprio tipo.
grep -q 'ENTREGA_PREAMBULO' "$A/spec/_fontes/verificar-entrega.test.sh"
conferir "o harness do portão instalado é o compatível com portão antigo" 0 $?
cd "$A" || exit 1
for h in $(find .claude .opencode spec/_fontes -name '*.test.py' -o -name '*.test.sh' -o -name '*.test.mjs' | sort); do
  case $h in
    *.py) cmd=python3 ;;
    *.mjs) cmd=node ;;
    *) case $(head -1 "$h") in *bash*) cmd=bash ;; *) cmd=sh ;; esac ;;
  esac
  $cmd "$h" > "$T/h.out" 2>&1
  r=$?
  conferir "harness instalado verde: $h" 0 "$r"
  [ "$r" -eq 0 ] || tail -5 "$T/h.out" | sed 's/^/       /'
done

printf 'migracao: %s ok, %s falha(s)\n' "$ok" "$falhas"
[ "$falhas" -eq 0 ]
