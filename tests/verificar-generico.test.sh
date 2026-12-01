#!/bin/sh
# Harness da trava de genérico, nos dois sentidos, em repositórios descartáveis. Os achados de
# propósito se montam por partes (o @ e a pasta pessoal vêm de variáveis), para este arquivo não
# carregar o que a trava acusa: ele mesmo passa por ela, na árvore do kit.
#
# Uso: sh verificar-generico.test.sh

set -u
KIT=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT

# Nada da máquina de quem roda entra: nem a lista local, nem o git config do usuário.
export XDG_CONFIG_HOME="$T/config" GIT_CONFIG_GLOBAL="$T/gitconfig" GIT_CONFIG_NOSYSTEM=1
git config --global user.name Teste
git config --global user.email teste@example.com
git config --global init.defaultBranch main

arroba=@
home=/ho
real="ana.souza${arroba}empresa-real.com.br"
ok=0
falhas=0

conferir() {
  if [ "$2" = "$3" ]; then
    ok=$((ok + 1))
  else
    falhas=$((falhas + 1))
    printf 'FALHA  %s (esperado %s, veio %s)\n' "$1" "$2" "$3"
    sed 's/^/       /' "$T/out" "$T/err" 2>/dev/null
  fi
}

repo() {
  R="$T/r-$1"
  mkdir -p "$R" && cd "$R" && git init -q && cp "$KIT/scripts/kit/verificar-generico.sh" .
}
arvore() { sh verificar-generico.sh > "$T/out" 2> "$T/err"; echo $?; }
mensagem() {
  printf '%b' "$1" > "$T/msg"
  sh verificar-generico.sh --mensagem "$T/msg" > "$T/out" 2> "$T/err"
  echo $?
}
lista() { mkdir -p "$XDG_CONFIG_HOME/spec-kit" && printf '%s\n' "$@" > "$XDG_CONFIG_HOME/spec-kit/termos-proibidos"; }
sem_lista() { rm -f "$XDG_CONFIG_HOME/spec-kit/termos-proibidos"; }

# --- árvore: o que reprova
repo email; sem_lista
echo "contato: $real" > doc.md; git add -A
conferir "árvore: e-mail de aparência real reprova" 1 "$(arvore)"
grep -q '^doc.md:1: e-mail: contato' "$T/out"
conferir "árvore: o achado diz arquivo, linha, motivo e trecho" 0 $?

repo pasta
echo "rode em ${home}me/ana/projetos" > doc.md; git add -A
conferir "árvore: pasta pessoal com nome reprova" 1 "$(arvore)"

repo windows
printf 'C:%sUsers%sana%sprojetos\n' '\' '\' '\' > doc.md; git add -A
conferir "árvore: pasta pessoal do Windows reprova" 1 "$(arvore)"

repo termo; lista 'zorbax' '# comentário não vira termo' ''
echo "Projeto ZORBAX, módulo de vendas" > doc.md; git add -A
conferir "árvore: termo da lista local reprova, sem diferença de caixa" 1 "$(arvore)"

repo misto; sem_lista
echo "ana${arroba}example.com e $real" > doc.md; git add -A
conferir "árvore: e-mail real ao lado de um de exemplo reprova" 1 "$(arvore)"

# --- árvore: o que passa
repo exemplo
echo "ana${arroba}example.com, b${arroba}loja.test, c${arroba}x.example, d${arroba}y.invalid" > doc.md
echo "sem nada aqui" > outro.md; git add -A
conferir "árvore: domínios de exemplo passam" 0 "$(arvore)"

repo comentario; lista '# só comentário'
echo "Projeto Zorbax" > doc.md; git add -A
conferir "árvore: lista só com comentário não acusa nada" 0 "$(arvore)"

repo semlista; sem_lista
echo "Projeto Zorbax" > doc.md; git add -A
conferir "árvore: sem lista local, a camada de termos não roda" 0 "$(arvore)"
grep -q 'sem lista local' "$T/err"
conferir "árvore: e a saída diz que a lista falta" 0 $?

repo permitido
echo "teste em ${home}me/x/projeto" > a.test.py
cp a.test.py b.md
printf '# usuário de mentira\na.test.py:%sme/x/\n' "$home" > verificar-generico.permitidos
git add -A
conferir "árvore: a exceção vale só no arquivo dela" 1 "$(arvore)"
grep -q '^b.md:' "$T/out" && ! grep -q '^a.test.py:' "$T/out"
conferir "árvore: acusa o arquivo de fora e cala o permitido" 0 $?
git rm -q --cached b.md
conferir "árvore: só com o arquivo permitido, passa" 0 "$(arvore)"

# A exceção cala o trecho que ela casa, não a linha: o que estiver ao lado continua acusado.
repo trecho; lista 'zorbax'
echo "o kit mora em github.com/zorbax/kit" > so.md
echo "Projeto Zorbax, ao lado de github.com/zorbax/kit" > junto.md
echo "fulana${arroba}exemplo.com e $real" > emails.md
printf '*:zorbax/kit\n*:fulana@exemplo\\.com\n' > verificar-generico.permitidos
git add -A
conferir "árvore: termo ao lado do trecho permitido reprova" 1 "$(arvore)"
grep -q '^junto.md:' "$T/out" && grep -q '^emails.md:' "$T/out" && ! grep -q '^so.md:' "$T/out"
conferir "árvore: acusa o termo e o e-mail ao lado do trecho, e cala a linha só com o trecho" 0 $?
sem_lista

repo isenta
echo "texto" > a.md
printf 'a.md:x*\n' > verificar-generico.permitidos; git add -A
conferir "árvore: exceção que casa a linha vazia barra com 2" 2 "$(arvore)"
printf 'a.md:.*Zorbax.*\n' > verificar-generico.permitidos; git add -A
conferir "árvore: exceção com .* na ponta barra com 2" 2 "$(arvore)"
printf 'a.md:Zorbax\n' > verificar-generico.permitidos; git add -A
conferir "árvore: exceção que descreve só o trecho passa" 0 "$(arvore)"

repo indice
echo "limpo" > doc.md; git add -A
echo "$real" >> doc.md
conferir "árvore: o que não está no índice não conta" 0 "$(arvore)"
git add -A
conferir "árvore: o que está no índice conta" 1 "$(arvore)"

repo gitconfig; sem_lista
printf 'zorbax\n' > "$T/lista-pelo-git"
git config --global spec-kit.termos "$T/lista-pelo-git"
echo "Zorbax" > doc.md; git add -A
conferir "árvore: a lista apontada pelo git config vale" 1 "$(arvore)"
git config --global --unset spec-kit.termos

# --- trava que falha barra
repo quebrada; lista '('
echo "texto" > doc.md; git add -A
conferir "árvore: lista que não compila barra com 2" 2 "$(arvore)"
sem_lista

cd "$T" && sh "$KIT/scripts/kit/verificar-generico.sh" > "$T/out" 2> "$T/err"
conferir "fora de um repositório git barra com 2" 2 $?

# --- mensagem
repo msg; sem_lista
conferir "mensagem: limpa passa" 0 "$(mensagem 'fix(frete): o cálculo arredonda depois da soma\n\nAntes arredondava cada item.\n')"
conferir "mensagem: a marca Co-Authored-By reprova" 1 "$(mensagem "fix: x\n\nCo-Authored-By: Claude Opus <noreply${arroba}anthropic.com>\n")"
conferir "mensagem: a marca Generated with reprova" 1 "$(mensagem 'feat: y\n\nGenerated with [Claude Code](https://claude.com/claude-code)\n')"
conferir "mensagem: coautoria humana com e-mail de exemplo passa" 0 "$(mensagem "fix: z\n\nCo-Authored-By: Fulana <fulana${arroba}example.com>\n")"
conferir "mensagem: e-mail real reprova" 1 "$(mensagem "fix: z\n\nRevisado por $real\n")"
# O git põe "# Author: Nome <e-mail>" no modelo da mensagem quando o autor não é quem commita.
conferir "mensagem: linha de comentário não conta" 0 "$(mensagem "fix: w\n# Author:    Ana <$real>\n")"
conferir "mensagem: o diff depois da tesoura não conta" 0 "$(mensagem "fix: v\n# ------------------------ >8 ------------------------\n+$real\n")"
lista 'zorbax'
conferir "mensagem: termo da lista local reprova" 1 "$(mensagem 'feat: tela do Zorbax\n')"
sem_lista

# --- commits de uma faixa, como o CI confere cada push
repo commits; sem_lista
echo a > a.md; git add -A; git commit -q -m "docs: a"
base=$(git rev-parse HEAD)
echo b > b.md; git add -A; git commit -q -m "fix: b" -m "Co-Authored-By: Claude <noreply${arroba}anthropic.com>"
echo c > c.md; git add -A; git commit -q -m "fix: c"
sh verificar-generico.sh --commits "$base..HEAD" > "$T/out" 2> "$T/err"
conferir "commits: a marca num commit da faixa reprova" 1 $?
grep -q "^$(git rev-parse --short HEAD~1):" "$T/out"
conferir "commits: o achado diz o commit" 0 $?
sh verificar-generico.sh --commits "HEAD~1..HEAD" > "$T/out" 2> "$T/err"
conferir "commits: fora da faixa, o histórico não conta" 0 $?
sh verificar-generico.sh --commits "naoexiste..HEAD" > "$T/out" 2> "$T/err"
conferir "commits: faixa que não se lê barra com 2" 2 $?
# A árvore de cada commit conta: o trecho que um commit põe e o seguinte tira foi publicado assim mesmo.
base=$(git rev-parse HEAD)
echo "contato: $real" > d.md; git add -A; git commit -q -m "docs: d"
git rm -q d.md; git commit -q -m "docs: sem d"
sh verificar-generico.sh > "$T/out" 2> "$T/err"
conferir "commits: a árvore do topo, sozinha, passa" 0 $?
sh verificar-generico.sh --commits "$base..HEAD" > "$T/out" 2> "$T/err"
conferir "commits: o e-mail que um commit pôs e o seguinte tirou reprova" 1 $?
grep -q "^$(git rev-parse --short HEAD~1):d.md:1: e-mail: contato" "$T/out" && [ "$(grep -c . "$T/out")" -eq 1 ]
conferir "commits: o achado diz commit, arquivo e linha, uma vez" 0 $?
sh verificar-generico.sh --commits HEAD --not "$base" > "$T/out" 2> "$T/err"
conferir "commits: aceita a faixa em vários argumentos, como o pre-push passa" 1 $?
sh verificar-generico.sh --commit HEAD > "$T/out" 2> "$T/err"
conferir "commit: a árvore de um commit limpo passa" 0 $?
sh verificar-generico.sh --commit naoexiste > "$T/out" 2> "$T/err"
conferir "commit: commit que não se lê barra com 2" 2 $?
lista 'zorbax'
echo "Projeto Zorbax" > z.md; git add -A; git commit -q -m "docs: z"
git rm -q z.md; git commit -q -m "docs: sem z"
sh verificar-generico.sh --commits HEAD~2..HEAD > "$T/out" 2> "$T/err"
grep -q "^$(git rev-parse --short HEAD~1):z.md:1: termo da lista local" "$T/out"
conferir "commits: com a lista local, o termo na árvore de um commit reprova" 0 $?
# Cada commit vale pelas exceções que ele trazia: depois de renomear o arquivo e a exceção, o commit
# antigo segue coberto pela dele, e a exceção de hoje não isenta o commit que não a tinha.
lista 'zorbax'
base=$(git rev-parse HEAD)
echo "Projeto Zorbax" > velho.md; echo "velho.md:Zorbax" > verificar-generico.permitidos; git add -A; git commit -q -m "docs: velho"
git mv velho.md novo.md; echo "novo.md:Zorbax" > verificar-generico.permitidos; git add -A; git commit -q -m "docs: novo"
sh verificar-generico.sh --commits "$base..HEAD" > "$T/out" 2> "$T/err"
conferir "commits: o commit de antes da renomeação vale pela exceção que ele trazia" 0 $?
git rm -q novo.md; git commit -q -m "docs: sem novo"
echo "Projeto Zorbax" > outro.md; git add -A; git commit -q -m "docs: outro"
sh verificar-generico.sh --commits HEAD~1..HEAD > "$T/out" 2> "$T/err"
conferir "commits: a exceção de outro arquivo não isenta" 1 $?
git rm -q outro.md verificar-generico.permitidos; git commit -q -m "docs: limpo"
sem_lista

# --- histórico do pacote: cada versão no caminho de origem, só o objeto que o pacote leva
repo historico; sem_lista
a=$(printf 'a%.0s' $(seq 40)); b=$(printf 'b%.0s' $(seq 40)); c=$(printf 'c%.0s' $(seq 40))
d=$(printf 'd%.0s' $(seq 40)); e=$(printf 'e%.0s' $(seq 40))
mkdir -p h/objetos sub
echo "limpo" > "h/objetos/$a"
echo "contato: $real" > "h/objetos/$b"
echo "teste em ${home}me/x/projeto" > "h/objetos/$c"
echo "Projeto Zorbax" > "h/objetos/$e"
printf '{"formato": 1, "pecas": {"doc.md": {"atual": "%s", "historico": ["%s", "%s", "%s"]}, "a.test.py": {"atual": "%s", "historico": ["%s", "%s"]}}}\n' \
  "$a" "$a" "$b" "$d" "$c" "$c" "$e" > h/pecas.json
printf 'a.test.py:%sme/x/\n' "$home" > verificar-generico.permitidos
cd sub && sh ../verificar-generico.sh --historico ../h > "$T/out" 2> "$T/err"; st=$?; cd ..
conferir "histórico: versão com e-mail real reprova, com a pasta dita a partir de quem chama" 1 $st
grep -q "^doc.md@$b:1: e-mail: contato" "$T/out" && [ "$(grep -c . "$T/out")" -eq 1 ]
conferir "histórico: o achado diz origem@hash; a exceção vale pelo caminho de origem; objeto ausente não conta" 0 $?
grep -q 'historico-retido' "$T/err"
conferir "histórico: a saída manda o hash para o historico-retido" 0 $?
lista 'zorbax'
sh verificar-generico.sh --historico h > "$T/out" 2> "$T/err"
grep -q "^a.test.py@$e:1: termo da lista local" "$T/out"
conferir "histórico: com a lista local, o termo numa versão antiga reprova" 0 $?
sem_lista
rm "h/objetos/$b"
conferir "histórico: sem o objeto acusado, passa" 0 "$(sh verificar-generico.sh --historico h > "$T/out" 2> "$T/err"; echo $?)"
conferir "histórico: sem pecas.json barra com 2" 2 "$(sh verificar-generico.sh --historico sub > "$T/out" 2> "$T/err"; echo $?)"

# --- os hooks do kit, num commit de verdade
for h in pre-commit commit-msg pre-push; do
  [ -x "$KIT/.githooks/$h" ]
  conferir "hook: .githooks/$h tem bit de execução (sem ele o git o ignora calado)" 0 $?
done
repo hooks
mkdir .githooks && cp "$KIT/.githooks/pre-commit" "$KIT/.githooks/commit-msg" "$KIT/.githooks/pre-push" .githooks/ && mkdir -p scripts/kit && cp "$KIT/scripts/kit/verificar-generico.sh" scripts/kit/
git config core.hooksPath .githooks
echo "ok" > a.md; git add -A
git commit -q -m "docs: a" > /dev/null 2>&1
conferir "hook: commit limpo passa" 0 $?
echo "$real" > b.md; git add -A
git commit -q -m "docs: b" > /dev/null 2>&1
conferir "hook: o pre-commit barra a árvore com achado" 1 $?
git rm -q --cached b.md && rm b.md
echo "ok" > c.md; git add -A
git commit -q -m "fix: c" -m "Co-Authored-By: Claude <noreply${arroba}anthropic.com>" > /dev/null 2>&1
conferir "hook: o commit-msg barra a marca" 1 $?
# O pre-push: o commit feito com --no-verify não chega ao remoto, nem com o seguinte tirando o trecho.
git init -q --bare "$T/remoto.git" && git remote add origin "$T/remoto.git"
git commit -q -m "docs: c" > /dev/null 2>&1
git push -q origin main > "$T/out" 2> "$T/err"
conferir "hook: o pre-push deixa subir o commit limpo" 0 $?
echo "$real" > e.md; git add -A; git commit -q --no-verify -m "docs: e"
git rm -q e.md; git commit -q -m "docs: sem e" > /dev/null 2>&1
git push -q origin main > "$T/out" 2> "$T/err"
conferir "hook: o pre-push barra o commit com achado, mesmo tirado depois" 1 $?
[ "$(git --git-dir="$T/remoto.git" rev-parse main)" = "$(git rev-parse HEAD~2)" ]
conferir "hook: o remoto fica onde estava" 0 $?
git push -q origin --delete naoexiste > /dev/null 2>&1
git push -q origin HEAD~2:refs/heads/outra > "$T/out" 2> "$T/err"
conferir "hook: branch nova com o que o remoto já tem passa" 0 $?

printf 'verificar-generico: %s ok, %s falha(s)\n' "$ok" "$falhas"
[ "$falhas" -eq 0 ]
