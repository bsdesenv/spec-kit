# Abertura pública: repositório limpo, README de entrada e site

**Data:** 01/12/2026 · **Status:** em execução

O dono pediu o README como porta de entrada (o porquê, o começo e o guia de comandos), um site no
GitHub Pages em `spec-kit.bsdesenv.com.br` e o repositório público, sem que nada tenha vazado em
commit nenhum. É o caminho (b) do S3 da [segunda revisão](301126-revisao-2-para-merge.md), que ficou
como projeto próprio.

## 1. O que a auditoria achou

Toda versão de arquivo de todas as refs (1.723 blobs, 267 commits, 7 tags), as mensagens e os
metadados dos commits, contra a lista local de termos, os padrões da trava e padrões de chave e
token.

| Onde | Achado |
|---|---|
| Árvore de hoje (`main` e `desenv`) | Limpa, só as exceções do `verificar-generico.permitidos` |
| Versões antigas de arquivo | Nomes de outros projetos, caminhos do servidor e um usuário pessoal em link |
| Mensagens de commit | Nomes de outros projetos em 8 commits e 77 linhas de marca de ferramenta de IA |
| Autor e committer | O e-mail pessoal em todos os commits e tags, e um e-mail institucional no primeiro |
| Chaves, tokens e senhas | Nenhum, em versão nenhuma |
| GitHub | 0 PR, 0 issue, 75 execuções de CI com log |

A trava cobria a árvore, as mensagens de cada push e o histórico que o pacote leva. O histórico git
inteiro, que vira público junto com o repositório, ela nunca olhou.

## 2. Decisões

| # | Decisão | Quem | O que valeu |
|---|---|---|---|
| D1 | Repositório novo em vez de reescrever o atual | dono, com a recomendação | Reescrever tira só o que a lista conhece; o repositório novo expõe só o que se audita inteiro. O antigo fica privado, renomeado |
| D2 | O histórico público começa na v1.5.1, não num commit só | delegada ao sênior | O experimento de atualização e a migração provam a subida a partir da tag anterior; sem ela, a prova some. A árvore da v1.5.1 passa limpa na auditoria e entra sem os planos, que vêm da `main` |
| D3 | `main` num commit só sobre a v1.5.1; os commits da `desenv` um a um | delegada ao sênior | As 134 versões intermediárias ficam fora; os commits recentes já passaram pela trava com a lista e são revistos de novo na faixa |
| D4 | Autoria pelo e-mail noreply do GitHub | dono | O nome fica, que é autoria; o e-mail pessoal e o institucional saem |
| D5 | Publicação no npm, pelo CI, com aprovação por 2FA | dono | O pacote não leva conteúdo do histórico antigo, só hashes |

## 3. O que se fez

- **Histórico legado.** As versões de antes do histórico público moram em
  `scripts/kit/historico-legado/`: o `pecas.json` com os hashes de cada origem e, em `objetos/`, o
  conteúdo das do `pre-commit`, que a migração das listas lê. O `gerar-historico.py` junta os hashes
  aos do git e confere cada objeto (nome igual ao hash do conteúdo, e passa pela trava); o
  `atualizar.py` faz o mesmo quando roda de um clone. Prova: `gerar-historico.test.py` e
  `atualizar-ajustes.test.py`, com mutação de cada regra.
- **Trava sobre cada commit.** O `--commits` confere a mensagem e a árvore de cada commit, com as
  exceções que aquele commit trazia, e aceita a faixa em vários argumentos. O `.githooks/pre-push`
  roda isso com a lista local sobre o que o remoto ainda não tem. Prova: `verificar-generico.test.sh`.
- **README** reescrito como porta de entrada, e **site** em `docs/site/index.html`, publicado pelo
  `site.yml`, com as mesmas regras de cadeia dos outros workflows e o comando no portão de versão.
- As menções a repositório privado saíram das docs, do roteador de instalação e dos workflows. Um
  identificador de caso real saiu de um plano antigo.

## 4. A migração

1. Gerar o `historico-legado` a partir do repositório antigo, e auditar os objetos.
2. Montar o repositório novo: a árvore da v1.5.1 sem `docs/plans/` (tag `v1.5.1`), a `main` num
   commit, e os commits da `desenv` em cima, com a autoria noreply e sem marca de IA.
3. Auditar o repositório novo inteiro, com a varredura de antes, e rodar o `testar.sh` nele.
4. Renomear o atual para `spec-kit-privado`, criar o `bsdesenv/spec-kit` privado e subir.
5. Trocar o `.git` da pasta de trabalho pelo do repositório novo; o antigo vai para
   `spec-kit-privado/`, ao lado.
6. CI verde nas duas rodadas.

## 5. O que depende do dono

1. Merge da `desenv` na `main`.
2. Tornar o repositório público.
3. DNS no Cloudflare: `CNAME spec-kit` para o domínio `github.io` da organização, só DNS (nuvem cinza) até o certificado
   sair. Depois, o domínio no Pages e a verificação do domínio na organização.
4. npm: o escopo do pacote, o trusted publisher (`bsdesenv/spec-kit`, `publicar.yml`), a tag
   `v1.6.0` e a aprovação com 2FA, como no [plano do npx](271126-instalador-npx.md#6-o-que-depende-do-usuário).

## 6. Registro

| Data | O que | Commit |
|---|---|---|
| 01/12/2026 | Auditoria, decisões e o mecanismo, na `desenv` | — |
