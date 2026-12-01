# Changelog

Uma seção por versão, e cada versão é uma tag. O `atualizar.py` grava a versão no projeto
(`spec/_fontes/kit.json`) quando todas as cópias diretas ficam em dia, e o `aviso-kit.py` avisa o
usuário, na abertura da sessão, quando sai tag mais nova.

## v1.8.0 (01/12/2026)

- **Quem assume uma frente só diz qual é.** O nome do dev vem do `git config user.name`, o mesmo dos
  commits, qualquer que seja o remoto. A pergunta da frente já traz o nome, para o dev corrigir ali
  se estiver errado, e quem planeja responde a sua logo depois da quebra. Com o nome vazio ou
  genérico, a skill pergunta o nome também. O mapa `dev_<n>` e o validador não mudam.

## v1.7.0 (01/12/2026)

- **As pastas do kit por papel.** O que vai ao projeto mora em `pecas/`, e o que é só de quem mantém,
  em `manutencao/`; na raiz ficam a porta de entrada, os roteiros e os comandos. Nada muda no projeto
  nem nos comandos do `npx`, e a atualização reconhece as cópias de antes pelo mesmo histórico. Quem
  usa o kit clonado e cita um caminho de dentro dele passa ao novo: `claude/` virou `pecas/claude/`,
  `scripts/projeto/` virou `pecas/scripts/`, e assim por diante. Para quem mantém: as ferramentas de
  `scripts/kit/` estão em `manutencao/`, e o link local `.claude/hooks` do kit aponta para
  `pecas/claude/hooks`.
- **O pacote só sai pelo CI.** O `package.json` exige proveniência: fora do CI, o `npm publish` para
  antes de enviar qualquer coisa. Quem instala recebe sempre o pacote montado e testado no runner,
  com o atestado de origem.
- **O teste do safety-net não deixa pastas na raiz do projeto.** Interrompido, ele apaga as fixtures
  ao sair; morto sem chance de limpar, a rodada seguinte apaga as que passaram de uma hora.
- **Os desenhos do README se leem na largura da página.** O caminho de cada tarefa, o grafo e as
  frentes ganharam letra maior, mais contraste e menos texto; a explicação fica no próprio README.
- **Para quem mantém o kit: a versão não fica para trás em lugar nenhum.** O portão de versão roda
  também no push da tag, antes de ela chegar ao remoto, e confere, além do `package.json`, do
  CHANGELOG e dos comandos das docs, o `PROBLEMAS.md`, a abertura no terminal do site e a imagem
  dele, que o `manutencao/gerar-instalador-png.py` gera a partir do site com a versão gravada.
- **Para quem mantém o kit: a trava de genérico ficou mais larga.** Sem lista, e também no CI, ela
  barra segredo (chave, token, chave privada, senha dentro de URL), CPF, CNPJ, celular, domínio de
  órgão público e pasta de projeto no servidor. Com a lista local, barra o commit e o push quando um
  projeto ao lado do kit não está nela.

## v1.6.0 (01/12/2026)

Quem atualiza regrava a linha de base do consumo depois (`python3 .claude/medir-consumo.py --dias <n>
--gravar-baseline`): a base antiga não tem a taxa de acerto do cache.

- **O kit é público.** O repositório abre em `github.com/bsdesenv/spec-kit`, com o histórico a
  partir da v1.5.1, e o clone deixa de pedir acesso. O README passa a ser a porta de entrada: por
  que usar, o começo em três passos e o guia de comandos do terminal, do agente e do projeto. O site
  em `spec-kit.bsdesenv.com.br` sai do `docs/site/`, pelo GitHub Pages, e o portão de versão confere
  o comando que ele manda copiar. O kit se apresenta como nascido em Laravel + Quasar e ajustado ao
  stack do projeto na instalação; a documentação técnica diz o que ainda só conhece Laravel.
- **O instalador tem a cara do site.** O `instalar`, o `atualizar` e o `remover` abrem com a placa
  `>_` do logo, usam a tinta e o cinza do site e o amarelo de segurança como único acento, no lugar
  do azul e do lilás. O aviso fica âmbar, e a saída real no site e no README foi refeita.
- **A cópia de uma versão antiga continua reconhecida.** As versões de antes do histórico público
  ficam em `scripts/kit/historico-legado/`, só com o hash, e com o conteúdo nas do `pre-commit`, que
  a migração das listas lê. O `gerar-historico.py` as põe no pacote, e o `atualizar.py` as lê de um
  clone: o projeto instalado por qualquer versão anterior atualiza como antes.
- **O instalar e o remover param na ação que falha, e dizem o que ficou.** Permissão negada,
  disco cheio ou o git do projeto que recusa saem com `✗` e o motivo, numa caixa que conta o que já
  foi aplicado, com o roteiro `acao-falhou`, e a saída é 1. Rodar de novo refaz só o que falta. O
  remover mostra o caminho do backup antes de apagar. Ctrl-C na execução sai 130 com a contagem, e a
  pendência do `atualizar` cita a peça pelo caminho, não o cabeçalho dele.
- **A tela do instalador cabe no terminal e mostra o estado certo.** A caixa final e as pendências
  ficam na largura, com `~` no lugar da pasta pessoal e o caminho quebrado depois de `/`. Cada ação
  sai com o glifo do que aconteceu: `✓` escrita, `·` já estava, `!` pendência, `○` no plano e `✗`
  falhou. O projeto em dia vira uma linha só, e o plano e o resumo contam arquivos. O seletor não
  perde o alinhamento ao mover. O painel e os resumos apontam para a página do pacote no npm.
- **Perguntas e teclado.** `--reconfigurar --etapa modelos` volta a perguntar os modelos, com a
  numeração sem buraco. Shift+↑, F1 e Home não cancelam a instalação nem marcam tudo. A flag de um
  papel só (`--modelo claude:leve=...`) não apaga os outros modelos gravados. `--simular` sem
  `--runtimes` sai 2 também no terminal. Reabrir as escolhas pelo `atualizar` não imprime mais a
  frase para o agente no meio da atualização.
- **O que o projeto já versiona e o worktree.** Sem resposta de versionar, o `spec/` e o `docs/` que o
  projeto já versiona não vão ao ignore nem ganham sugestão de `git rm --cached`. Num worktree, a
  pergunta da trava e a etapa trava olham os mesmos hooks. O remover confirma num terminal com
  `NO_COLOR` ou `TERM=dumb`, em vez de pedir `--sem-perguntas`.
- **O kit é soberano nas peças dele.** A atualização não manda mais portar à mão, levar o diff ao
  spec-kit nem registrar adaptação. A peça editada no projeto, core ou não, e o arquivo que o kit
  não tem mais: no terminal, o `--aplicar` pergunta, peça por peça, se troca pela versão do kit (ou
  apaga) ou mantém. Sem terminal, mantém e avisa. `--trocar <caminho>` troca uma, e `--aceitar` troca
  todas, os dois já aplicando. A cópia que sai vai antes a um backup em `~/backups-ia`. No
  `pre-commit` trocado, as listas do projeto passam antes ao `kit.json`, também com o resto da cópia
  editado. A peça mantida fica desatualizada, e o grupo dela espera junto. Saem o `--portada`, os
  estados `adaptada`, `merge` e `fork`, o merge de três vias e o registro `adaptadas`, que, vindo de
  versões antigas, é ignorado e sai no `--aplicar`.
- **O `pre-commit` libera uma pasta inteira.** A exceção do `VERSIONAR_APESAR` (e do
  `git.versionar_apesar`) terminada em `/` libera a pasta, como uma skill do projeto dentro de
  `.claude/`.
- **As perguntas do instalador falam a língua de quem não conhece o kit.** Dizem o que a escolha
  faz, não o nome interno: "Quais assistentes de IA você usa?", "Mostrar quanto cada conversa
  custa?", "Barrar commit de arquivo que não deve ir ao git?". Cada opção mostra o efeito
  ao lado, também no modo linha, e "deixar pendente" virou "decidir depois".
- **As perguntas do instalador voltam.** `←` ou Backspace refaz a pergunta anterior, com a resposta
  dada como padrão (no modo linha, `<`). A confirmação "Seguir com a instalação?" ganha "voltar e
  corrigir", que refaz as perguntas sem escrever nada. Errar uma resposta não obriga mais a cancelar.
- **No clone, o roteiro manda rodar o `python3` do kit.** Antes de a versão ir ao npm, o `npx` dava 404.
- **A escolha múltipla do instalador marca com `[✓]` e `[ ]`.** O par `◉`/`○` só diferia pelo ponto
  de dentro, e com tudo marcado por padrão não se via o que estava marcado. Agora o marcado sai em
  verde, o desmarcado esmaecido, o rodapé conta os marcados, e as dicas das opções se alinham.
  Na escolha única (modelo, versionar), a bolinha `●`/`○` saiu, porque parecia caixa de marcar:
  fica só o `❯`, com a opção do cursor em destaque.
- **O aviso de versão nova, no projeto instalado pelo npx, dá o comando do npx.** Antes, ele
  mandava ler o `ATUALIZAR.md` e o `CHANGELOG.md` do kit, que quem usa o npx não tem. Agora diz
  `npx @bsdesenv/spec-kit@<versão> atualizar` e `--aplicar`, e onde está o `CHANGELOG.md` do pacote.
- **O instalador aceita os modelos que o Claude Code aceita.** No leve e no pleno, `fable` e
  `inherit` passam a valer, além de `haiku`, `sonnet`, `opus` e dos ids `claude-...`; na sessão
  principal, também `best`, `opusplan`, `default` e as variantes `[1m]`. O seletor oferece `fable`.
  O valor que só vale no outro papel e o erro de digitação de um alias são recusados, com a sugestão.
  O nome de modelo do provedor ou do gateway entra com aviso.
- **O pacote não leva o conteúdo de versão antiga que a trava de genérico acusa.** O prepack passa
  cada versão das peças pela trava, e 19 versões antigas ficam sem conteúdo no `historico/`. O hash
  delas continua lá: a cópia igual a uma delas segue `defasada` e se atualiza como antes. Só a
  cópia adaptada a partir de uma dessas versões perde a base do merge e vira pendência para portar à
  mão, o mesmo caminho de base que não está no pacote.
- **Todo problema de instalar, atualizar e remover tem roteiro.** A lista mora em
  `instalador/problemas.py` e sai em `spec-kit problemas`, com `spec-kit problemas <id>` para o
  detalhe; o `PROBLEMAS.md` é gerado da mesma lista. Os três comandos citam o id quando detectam o
  caso: no `atualizar`, o `editada` de peça core agora diz que o conteúdo pode ser cópia de
  instalação antiga, não só edição local, e aponta o roteiro; o `instalar` e o `remover` ligam
  falhas e pendências aos mesmos ids. Todos os comandos dos roteiros usam `npx`.
- **O instalador pergunta os modelos, e cada runtime aceita o que sabe.** Pergunta nova por papel
  (sessão principal, leve, pleno) e por harness habilitado, em seletor no terminal — nunca
  digitação —, com a flag `--modelo HARNESS:PAPEL=ID` e a resposta no bloco `modelos` do
  `kit.json`. O seletor mostra os aliases do Claude e a lista de `opencode models`; um id
  `claude-...` fora dos aliases entra pela flag. No Claude Code, alias (`haiku`, `sonnet`, `opus`) ou
  id `claude-...`, com o padrão do kit aplicado ao papel sem resposta (`haiku` no leve, `sonnet` no
  pleno); a sessão não tem padrão. No OpenCode, o id tem de constar em `opencode models` da máquina,
  senão é recusado: fora da lista não é API configurada. Quem grava nos agentes e no `opencode.json`
  é o instalador, nunca a IA, e o `remover` reconhece a própria gravação (o mesmo critério das
  `adaptadas`). A tabela de preço saiu do kit: o `precos.json` é do projeto, e a IA o escreve por
  último com os preços dos modelos escolhidos, buscados na página do provedor; modelo sem preço fica
  `SEM PRECO`, e o rodapé mostra `US$ ?`. O instalar avisa o que sabe ler no próprio nome: degrau
  invertido no Claude (leve em tier acima do pleno) e degraus fundidos (o mesmo id no leve e no
  pleno); entre provedores não avisa o que não sabe. Para mudar o modelo depois, `--etapa modelos
  --modelo ...` regrava por cima, sem reinstalar. Sem flag ou resposta no terminal, o padrão só
  preenche placeholder do kit: o `model:` que o projeto escreveu fica intocado.
- **Versionar é escolha da instalação.** Uma pergunta nova, `versionar` (`--versionar nenhum|spec|docs|ambos`),
  diz o que vai ao repositório: `spec/`, `docs/`, os dois ou nenhum. Vai ao `kit.json` em `git.versionar`,
  sai do `.gitignore` e do `.git/info/exclude`, e o `pre-commit` lê a escolha, sem fork do hook. Sem
  resposta, os dois ficam fora do git, como antes, e a pendência pede a escolha. Ao mudar uma escolha
  gravada, o instalar remove dos dois arquivos as linhas exatas que ele escreveu antes, e só elas:
  linha de terceiros fica, e o `git check-ignore` passa a refletir a resposta.
- **Frentes entre devs no plano.** A fase TASKS pergunta quantos devs trabalham na frente (1, 2, 3...), salvo
  se a pessoa já disse. O grafo grava `devs:` e, com 2 ou mais, leva `frente:` em cada tarefa: a 0 é a
  fundação, que entra antes, e de 1 a N cada dev. O `verificar-plano.sh` confere a divisão (frente
  ausente, dependência entre frentes, arquivo em duas frentes, `possui` e `hubs` fora da fundação, frente
  vazia) e imprime a divisão de cada dev. Feature com tarefa pendente sem `devs:` fica vermelha até o
  `atualizar` pôr `devs: 1`.
- **O plano grava quem pega cada frente.** O cabeçalho do bloco `plano` aceita `dev_<n>: <nome>`
  (`dev_0` é a fundação). Quando o dev diz "sou o Fulano, frente 2", a skill grava `dev_2: Fulano` e,
  nas próximas sessões, lê o mapa em vez de perguntar. Sem o nome no mapa, ela não executa tarefa de
  frente: confirma o nome e a frente, grava e segue, e nunca escolhe por eliminação.
  O `verificar-plano.sh` confere índice (0 a `devs`), nome vazio, lacuna, frente repetida e o mesmo
  nome em duas frentes (a fundação pode repetir), e imprime o nome na divisão.
- **Atualizar ajusta o que o kit mudou, não só copia.** O `pre-commit` é peça core, com as listas do
  projeto no `kit.json` (`naoversionar`, `liberar`, `versionar_apesar`): quem tinha a lista copiada e
  editada tem as listas migradas no `--aplicar`, e a cópia do kit entra. Só edição fora das listas
  fica para a mão. Feature com grafo pendente e sem `devs:` ganha `devs: 1`.
- **A atualização reabre as escolhas.** Em terminal, o `--aplicar` pergunta a escolha nova (versionar) e
  oferece mudar as anteriores. `instalar --reconfigurar` faz a mesma pergunta, com a resposta atual como
  padrão; `atualizar --escolhas` abre só essa parte. Sem terminal, a linha `escolhas` do diagnóstico diz o
  gravado e o comando.
- **Instalar, atualizar e remover compartilham a mesma hierarquia visual.** O `atualizar` em terminal
  apresenta o kit e o projeto, resume estados e contagens, mantém os detalhes por arquivo e fecha
  com o próximo passo. `NO_COLOR` e `TERM=dumb` usam caixas ASCII; em pipe/CI, a saída existente
  permanece intacta. O diagnóstico continua sem aplicar mudanças; só `--aplicar` escreve.
- **A abertura vira um painel de produto compartilhado.** Marca e versão em destaque; operação,
  capacidades do kit, agentes suportados, repositório, licença e mantenedor em seções delimitadas.
  Acentos de cor organizam a leitura em TTY; o mesmo painel se mantém legível em ASCII.
- **O instalador vira experiência de produto de verdade.** Abertura em caixa com versão, o que é,
  o que entra, autor (do `LICENSE`), repositório e licença; perguntas com `◇`, trilho `│`, ponteiro
  `❯` e checkbox `◉/○`, com setas, espaço, `a`, Enter e Esc/Ctrl-C; uma única pergunta de módulos;
  tarefas com `◆`, spinner e barra de progresso; conclusão em caixa com a frase pronta. O `rodapé`
  vira opcional separado do `custo`, com o `precos.json` compartilhado por `requer`; o `custo`
  antigo do `kit.json` migra. Fora de TTY a saída segue linha, sem ANSI.
- **O terminal do instalar vira produto.** Cabeçalho com versão, projeto e runtime; perguntas em
  bloco, com título curto e a ajuda em linhas — nunca mais a linha de 200 caracteres; etapas ao
  vivo com `✓` e contagem `X de Y`; o `atualizar.py` roda sob spinner, sem o dump; o resumo traz as
  pendências numeradas e a frase para o agente em destaque. Cor só em terminal, com `NO_COLOR` e
  `TERM=dumb` respeitados; fora dele a saída segue legível para máquina, e os greps dos harnesses
  não mudaram.
- **O remover entra.** `spec-kit remover` apaga só o que é do kit: peça cujo blob está no histórico
  ou registrado em `adaptadas`; instância que ninguém preencheu. O que você editou fica, listado
  como pendência. `spec/` inteira só com `--spec`; a memória do runtime, só com `--memoria`. Antes
  de apagar, um tar com tudo que sai vai para `~/backups-ia/` com o nome do projeto; falha no tar
  aborta tudo. A confirmação tem Enter valendo **não**; sem terminal, `--sem-perguntas`. O
  `--simular` mostra o plano sem escrever. O README, a DOCUMENTACAO e o `--help` do shim mostram os
  três verbos: instalar, atualizar e remover.
- **Instalar e atualizar por linha de comando, com as escolhas na mão.** O `instalar.py` resolve as
  respostas na ordem flag, `kit.json`, terminal e padrão, e faz o determinístico dos Passos 2, 6 e
  7: pastas, cópias, permissão, `kit.json`, `atualizar.py --aplicar` e a trava. No terminal ele
  pergunta só o que falta, mostra o resumo e só escreve depois de "Seguir? [S/n]"; sem TTY, as
  flags respondem. O `--simular` não escreve e lista as ações, as pendências e a frase para
  continuar com o agente. Nunca sobrescreve: o que já existe vai para "pulado", e resposta nova
  que desliga algo deixa o que sobrou como pendência. A exceção é o campo `model:` dos agentes e as
  chaves de modelo do `opencode.json`: flag ou resposta no TTY trocam; o padrão só preenche
  placeholder do kit. A porta npm leva o mesmo motor com
  `npx @bsdesenv/spec-kit@1.6.0 instalar`, sem dependência e sem script de instalação.
- **O `atualizar.py` deixa de depender do git do kit.** O pacote leva `historico/pecas.json` e os
  objetos de todas as versões das peças, e o modo pacote tira dali o histórico, a base do merge e
  a versão do `package.json`; o `--aplicar` grava `porta` (`clone` ou `npm`), e o `git merge-file`
  continua sendo o merge. O `.claude/medir-mcp.py` passa a ser peça do opcional `custo`; quem já o
  tinha copiado à mão vai vê-lo como `editada`, e `--trocar .claude/medir-mcp.py` troca pela cópia
  do kit.
- **O aviso de versão nova enxerga o projeto instalado pelo npx.** Com `porta: npm` no `kit.json`
  e sem kit clonado, o `aviso-kit` consulta `npm view @bsdesenv/spec-kit version` uma vez por dia,
  com tempo curto, e guarda a marca e a versão no git do projeto; sem npm, sem git ou com falha,
  fica em silêncio. A porta clone segue como hoje.
- **A publicação é por tag da `main`, em stage e com 2FA.** O `publicar.yml` confere a `main`, roda
  os testes, confere a versão e faz `npm stage publish` por OIDC, sem token; o mantenedor aprova
  cada versão com 2FA. Tag feita em branch não publica, e o `verificar-versao.sh` barra tag,
  `package.json`, CHANGELOG ou versão nas docs divergentes.
- **O roteiro, o README, o ATUALIZAR e a DOCUMENTACAO acompanham.** O `COMO-REPLICAR` chama o
  `instalar` nos Passos 2, 6 e 7, ganha a seção Retomar e aponta o catálogo no item 11; o README e
  o ATUALIZAR mostram as três portas com a versão fixa; a DOCUMENTACAO ganha o capítulo 16B; a
  skill `ambiente-ia` tenta o npx quando não acha o clone. O repositório ganha o `LICENSE` MIT.

- **O cache de contexto tem um capítulo só.** A `DOCUMENTACAO.md` ganha "O cache de contexto": as
  quatro camadas, o TTL por balde, o que quebra o cache, o que cada peça do kit faz e as sete regras
  de sessão. Os outros documentos apontam para ele e não repetem a conta. A "Operação barata" do
  projeto não cresce: o que ela repetia da `DOCUMENTACAO.md` saiu.
- **Uma tabela de preço só.** O `claude/precos.json` (opcional `custo`) chega ao projeto como
  `.claude/precos.json`, com `fonte` e `conferido_em`. Modelo fora da tabela fica sem preço (`SEM
  PRECO`, `US$ ?`), e o Haiku 5.5 tem faixa acima de 100k tokens de prompt.
- **O aviso de pausa usa o TTL real.** Ele lê o TTL da última chamada da conversa principal que
  gravou cache e diz "5 min" ou "60 min", com o custo de regravar.
- **O `aviso-consumo` avisa de configuração que quebra o cache**, só ao humano: cache desligado
  (`DISABLE_PROMPT_CACHING` e variantes), `ENABLE_TOOL_SEARCH=false` e o modelo `opusplan`.
- **O rodapé mostra custo e cache nativos.** Custo e contexto vêm do que o Claude Code manda, e o
  segmento "cache 91% até 14:32" vira "cache frio" quando vence (`prompt_cache` exige Claude Code
  2.1.251 ou mais novo; sem ele, cai no cálculo pela tabela).
- **O medidor mede o cache.** `TAXA DE ACERTO` (total e por dia), `REGRAVACOES inteiras` com a causa e
  a prova de cada uma e `TTL recomendado`, que é conta e não ordem: o kit não grava `promptCacheTtl`.
  A linha de base ganha `acerto_principal` e `acerto_subagentes`.
- **O portão de entrega ganha a etapa `PREAMBULO`**, com o `verificar-preambulo.sh`: orçamento de
  bytes para o `CLAUDE.md` com os `@imports`, para a `description` e para o corpo de agente, e
  `model:` em skill ou comando reprova. O script chega pelo `atualizar.py`; a etapa, não: o portão do
  projeto é instância, e o `ATUALIZAR.md` diz o bloco a copiar.

- **O repositório do kit ficou organizado por função.** Os destinos no projeto não mudam e a árvore instalada é a mesma de antes, comparada byte a byte na instalação limpa e na atualização a partir da versão anterior. Quem mantém o kit encontra os verificadores entregues em `scripts/projeto/`, as ferramentas só do kit em `scripts/kit/`, os testes em `tests/` e a referência técnica em `docs/DOCUMENTACAO.md`. A raiz tem uma trava (`tests/raiz.test.py`). Único texto entregue que muda: a instrução da skill `spec-analyze` sobre copiar os verificadores passa a apontar `scripts/projeto/`. Quem já instalou mantém o texto antigo, porque essa skill é copiada uma vez e não se atualiza.

- **Agentes têm uma fonte só, e as regras de segurança valem nos dois runtimes.** Antes, os agentes do Claude Code e do OpenCode eram escritos à mão, duas vezes, e divergiam. O navegador do OpenCode clicava em Entrar com a senha salva; agora nenhum runtime tenta logar, e os dois devolvem `PASS`, `FAIL` ou `BLOCKED`. **Limite:** os agentes são instâncias, copiadas uma vez na instalação e nunca atualizadas. Instalações novas recebem a versão nova. Projetos que já têm os agentes continuam com a versão antiga até reinstalar ou ajustar à mão, e quem usa o `navegador` do OpenCode deve ajustar.
- **Todo arquivo de texto do kit é lido e gravado em UTF-8.** Antes, 43 `open()` usavam o encoding
  do locale. Num locale latin-1, o `kit.json` gravado pelo `atualizar` com acento ficava ilegível
  para o `instalar`, e o mesmo valia para os hooks e o medidor. O `tests/codificacao.test.py` lê o
  código e barra o `open()` de texto sem `encoding`.
- **A conferência do kit sujo não deixa passar nome com espaço ou acento, e falha fechada.** O
  `instalar` e o `atualizar` liam o `git status` sem `-z`, e o git punha esse nome entre aspas: a
  peça suja passava por limpa. Agora os dois usam a mesma leitura, com `-z`. Se o git do kit dá erro
  (índice corrompido, por exemplo), os dois recusam e dizem que não deu para conferir, em vez de
  seguir como se o kit estivesse limpo.
- **O backup do `remover` é privado e sem repetição.** Ele pode levar a memória do projeto, que
  na origem é `0700`, e saía num `tgz` `0644`, legível por outros usuários da máquina. Agora a pasta
  `~/backups-ia` nasce `0700` e o `tgz` já nasce `0600`, também no `atualizar`. Cada arquivo entra
  uma vez: a pasta que sai entrava inteira, com os arquivos que já vinham pelas próprias ações, e o
  `.gitignore` entrava uma vez por linha tirada. Com o HOME sem escrita, o `remover` sai 1 sem
  traceback e não apaga nada.
- **A versão do kit segue uma regra só nos três comandos.** No clone, o painel do `instalar` dizia
  a versão do `package.json`, que ainda não tinha saído, e o `atualizar` gravava o `git describe`.
  Agora os três usam o `instalador/versao.py`: no clone, o `git describe`; no pacote, o
  `package.json`. O `spec-kit atualizar --help` se apresenta pelo nome do comando, com acento.
- **Cancelar diz o que aconteceu.** Esc ou Ctrl-C nas perguntas do `instalar` saíam com 130 e uma
  linha em branco; agora dizem "instalação cancelada: nada foi escrito". O `remover` diz "remoção
  cancelada: nada foi removido" no não e no Esc, em vez de "nada removido" ou de nada.
- **O painel de abertura é só do `instalar` num terminal.** Ele saía em toda execução do
  `instalar` e do `remover`, também em pipe, e no `atualizar`, duas vezes quando ele reabria as
  escolhas. No `remover`, "O QUE O KIT ENTREGA" aparecia logo antes de apagar. Nos outros casos, a
  abertura é uma linha: `spec-kit v1.6.0 · remoção`.
- **O seletor de modelos do OpenCode filtra pelo que se digita.** A lista de `opencode models`
  passava de 50 opções para rolar. Agora ela sai agrupada pelo provedor, e digitar parte do nome
  filtra; Backspace apaga o filtro antes de voltar. O `opencode models` só roda depois da escolha do
  OpenCode: quem escolhe só o Claude não espera por ele. A primeira pergunta sai sem total, e a
  numeração não pula mais de "(1/11)" para "(2/8)".
- **O `remover` mostra o plano por pasta, e as pendências falam a língua de quem usa.** O plano
  listava cerca de 177 ações cruas (`apaga`, `pasta-fora`, `linha-fora`) antes da confirmação.
  Agora sai uma linha por pasta, com verbo e contagem: `apagar .claude/ (52 arquivos, 8 pastas
  vazias)`, `tirar do .gitignore (2 linhas do kit)`. A lista inteira fica no backup. As pendências
  do `instalar` e do `remover` trocam "passo 6" e "passo memoria" por uma categoria em palavra
  (`agente`, `memória`, `modelo`, `módulo`, `sobra`, `editado`), sem citar o `COMO-REPLICAR.md`, e
  o caminho da memória sai com `~` no lugar de `$MEM` e do HOME.
- **O catálogo de extras sai acentuado.** As descrições do `maquina.json` que aparecem na pergunta
  de extras e nas pendências diziam "so", "codigo" e "portao"; o `tests/manifesto.test.py` barra a
  volta.

## v1.5.1 (20/11/2026)

- **O medidor de consumo lê a data do git no fuso zero.** O git novo escreve o `+00:00` como `Z`, e
  o Python antes do 3.11 não lê esse formato: com commit em UTC, o bloco de qualidade (retrabalho e
  custo por entrega) sumia da medição e da linha de base, sem erro. O CI no Python 3.8 pegou.

## v1.5.0 (20/11/2026)

Requer o `python3` 3.8 ou mais novo: o `conferir-maquina.sh`, no topo dos dois roteiros, confere.
O kit clonado como `.spec-kit/`, de antes desta versão, segue sendo achado.

- **O roteiro de instalação para quando o projeto já tem o ambiente.** Só a skill gatilho e o
  `ATUALIZAR.md` faziam o teste da `spec/produto.md`. O agente que abrisse o `COMO-REPLICAR.md`
  direto, pelo caminho que a DOCUMENTACAO ensina, instalava por cima e apagava a calibração do
  projeto. Agora os dois roteiros rodam o teste no topo e param quando o projeto não é o caso deles.
- **A trava de genérico, só do kit.** O `verificar-generico.sh` acusa e-mail fora de domínio de
  exemplo, pasta pessoal com nome de usuário e, na mensagem de commit, a marca de ferramenta de IA;
  com a lista local, fora do repositório, acusa também nomes de projetos, de clientes e de pessoas.
  Roda no commit do kit, pelos hooks de `.githooks/`, e no CI, a cada push. Não vai aos projetos.
- **O `pre-commit` ganha um ponto de extensão, e a regra do cenário de vídeo sai dele.** Depois das
  regras do kit, ele roda cada arquivo de `spec/_fontes/hooks/pre-commit.d/`, em ordem alfabética:
  código diferente de 0 barra, e arquivo sem permissão de execução também, com a mensagem. A regra do
  bloco do cenário de vídeo era de outro projeto: quem usa o módulo fica sem ela até o módulo pôr a
  dele em `pre-commit.d/`.
- **A linha da lista de ferramentas do container sai da instalação e da atualização.** Instrução que
  vale para a máquina inteira mora no arquivo de instrução do usuário, não no projeto. O projeto que
  já tem a linha fica com ela: o kit não a cobra mais. O comentário da porta do navegador, no
  `mcp.json` e no roteiro, fala da porta de costume, sem citar ambiente nenhum.
- **O kit se acha pela convenção, sem caminho de máquina.** Clonado na raiz da pasta dos projetos,
  ele é achado subindo a partir do projeto (`spec-kit/` ou `.spec-kit/`); o `SPEC_KIT` fica para
  quem clonou em outro lugar. Os blocos dos roteiros, o roteador e a skill `consumo` usam a mesma
  linha, e o `aviso-kit` a mesma ordem. O `atualizar.py` deixa de gravar o caminho no `kit.json` e
  tira o que os projetos antigos têm: o caminho é de cada máquina, e o `kit.json` pode ir ao git.
- **O aviso de versão nova não depende de alguém trazer o kit.** Uma vez por dia, o `aviso-kit` busca
  as tags do remoto, com tempo curto e sem pedir senha, e compara pela maior tag do kit, não pela que
  o clone local alcança.
- **Instalar e atualizar viram clonar e pedir.** Com o kit clonado na raiz da pasta dos projetos, o
  pedido "Instale o ambiente de IA a partir do projeto spec-kit" instala ou atualiza qualquer
  projeto, sem skill na máquina: o README do kit manda o agente para o roteador
  (`skills/ambiente-ia/SKILL.md`). O topo dos dois roteiros traz o kit em dia (`git pull --ff-only`,
  só com o clone limpo) e roda o `conferir-maquina.sh`, que barra sem git, bash ou `python3` 3.8 e
  avisa do resto. Os comandos que escrevem em `.git/` o agente roda com a aprovação do usuário,
  depois de conferir os hooks em uso, em vez de imprimi-los. O CI ganha uma rodada no Python 3.8.
- **A porta de instalação ganha prova automática.** O `instalacao.test.sh` roda os blocos do Passo 6
  do `COMO-REPLICAR` num projeto de fixture sem spec, com o kit na pasta de cima, e cobra as
  instâncias que o passo tem de produzir, o diagnóstico do `atualizar.py` em dia e os harnesses
  instalados verdes. Entra no `testar.sh`, e por ele no CI: um `cp` que some do Passo 6 deixa o CI
  vermelho.
- **O modelo do `AMBIENTE-IA.md` cita o `aviso-kit` e o `aviso-travas`.** A instalação já os
  ligava, e a doc do projeto não os citava, nem na tabela de travas nem nos comandos de harness.

## v1.4.0 (19/11/2026)

Requer o Claude Code 2.1.295 ou mais novo, pelo `onFailure` das travas.


- **O medidor reparte o resultado do Read por agente.** Era a maior fatia do contexto, e só o do
  Bash tinha a sublinha. Agora `resultado:Read por agente` diz se a leitura pesa na principal ou no
  subagente.
- **Proposta do parecer de consumo não se perde sem decisão.** A skill `consumo` carrega ao parecer
  seguinte toda melhoria que o usuário não aprovou nem recusou, grava a decisão no parecer e no
  índice, e termina pedindo a aprovação, pelo número.
- **Trava que falha barra, nos dois runtimes.** O `safety-net` e a `trava-pleno` liberavam a
  chamada quando falhavam. Sem `python3`, o comando saía vazio e passava. Também passavam a entrada
  que não era JSON, o script sem permissão, o erro interno e o código de saída diferente de 0 e 2.
  Agora barram, com o motivo. O hook ganhou o `"onFailure": "block"` (Claude Code 2.1.295 ou mais
  novo), que barra quando ele não inicia, estoura o tempo, sai com código inesperado ou devolve
  JSON inválido. O `safety-net.sh` barra sem `python3`, com entrada inválida e com erro do juiz de
  arquivo intocável, e a `trava-pleno` barra em erro. O plugin do OpenCode barra quando não roda o
  script, quando o código não é 0 e quando o JSON vem quebrado. Avisos e rodapé seguem calados em
  falha, porque não são trava.
- **Trava desligada vira aviso ao usuário.** Trava que não está ligada não roda, então não tem como
  barrar. O hook novo `aviso-travas` avisa o usuário, na abertura da sessão e no fim de cada
  resposta, quando a trava de commit está desligada: `core.hooksPath` fora de `spec/_fontes/hooks`,
  ou hook sem permissão de execução, que o git ignora. Na abertura, avisa também quando o OpenCode
  de um projeto que o usa está na 2.x, onde o plugin não carrega.
- **A atualização liga a fiação e a forma que barra.** O `atualizar.py --aplicar` liga no
  `settings.json` o hook do kit que falta (antes, só apontava a falta) e põe o `onFailure` nas
  travas, quando o resto do arquivo fica igual byte a byte. Com formato próprio, a pendência traz o
  trecho exato a colar e não segura a versão.
- **O `spec-acompanha` lê a data no macOS.** O `stat -c` do GNU não existe no BSD. No macOS, todo
  doc parecia de 1970, e o commit era barrado com a spec em dia. Ele é instância, porque os
  `GATILHOS` moram nele: o `ATUALIZAR` porta a função `mtime` sem tocar nos gatilhos.
- **O primeiro bloqueio de um projeto começa pelo motivo.** Sem o log criado, o `safety-net`
  escrevia `safety-net.log: No such file or directory` antes do motivo. A sessão real da prova
  desta versão mostrou isso.

## v1.3.0 (17/11/2026)

- **O aviso de contexto chega no fim da resposta, não no meio da tarefa.** O `aviso-contexto`
  rodava só no `UserPromptSubmit`: o aviso ao usuário ("tarefa nova? /clear", "o cache venceu")
  chegava com o pedido já enviado e a tarefa rodando, a cada mensagem, inclusive as mandadas
  durante o trabalho, quando não havia mais nada a decidir. Agora ele também roda no `Stop` e, fora
  do verde, avisa o usuário no fim de cada resposta, com a faixa, o `/clear` para tarefa nova e
  quanto uma pausa acima de 60 min regrava. No pedido, só orienta o modelo a delegar a leitura, e
  o modelo não repete o `/clear`. O aviso de cache vencido no pedido sai: o custo da pausa já vem
  antes dela.
- **Hook do kit sem fiação vira pendência na atualização.** O script do hook desce pela cópia
  direta, mas o `settings.json` se porta à mão, e um hook novo, ou que mudou de evento, chegava ao
  projeto e nunca rodava. O `atualizar.py` compara a fiação do `claude/settings.json` do kit com a
  do projeto (mesmo evento chamando a peça, em qualquer formato de comando) e acusa o que falta,
  sem segurar a versão. O experimento de atualização agora parte da fiação da versão anterior e só
  fica em dia depois de portada.

## v1.2.0 (14/11/2026)

- **O projeto diz, dentro dele, que trava muda no kit.** A seção 3.9 do modelo do `AMBIENTE-IA.md`
  dizia que o kit "não é usado no dia a dia", e quem fosse mexer numa trava só sabia da regra do
  core na atualização seguinte, já com o fork feito. Agora ela diz que o kit é a fonte, como o
  projeto se atualiza por ele, e que trava, validador e receita se mudam lá; o `ATUALIZAR.md` manda
  portar a seção.
- **O formato da data do plano sai das cópias diretas.** A skill `spec` e a memória
  `planos-em-docs-plans` traziam `DDMMAA` hardcoded, e o projeto com outra convenção era obrigado a
  adaptar peça core; agora as duas apontam para o formato que `spec/convencoes-processo.md` fixa
  (`DDMMAA` por padrão), e a convenção local mora na instância, onde sempre devia estar.
- **Ajuste que não é cópia não segura a versão.** Um `settings.json` de formato próprio (atribuição
  "a mão"), um hook órfão ou o CLI do OpenCode na 2.x prendiam a gravação da versão para sempre, e o
  `aviso-kit` dizia "versão desconhecida" em toda sessão de um projeto com as cópias em dia. A
  versão agora é segurada só por cópia fora de dia; o ajuste continua avisando e saindo 1.
- **`docs/plans` entra no backup padrão.** O `pre-commit` padrão mantém `docs/` fora do
  versionamento, e o `backup.sh` não levava os planos: sem histórico e sem pacote, plano se perdia
  de vez. Onde a camada é versionada, `CAMADA` segue vazia e nada muda.
- **O experimento de atualização roda contra um clone do kit em HEAD**, porque o `atualizar.py`
  recusa kit sujo e o harness não pode depender de a working tree de quem desenvolve estar limpa.
- **A saída com motivo `Doc-OK` sobe ao kit.** Mudança que não torna o capítulo falso (tirar um
  comentário, apagar função que ele não cita) vencia a doc do mesmo jeito, e a única saída era
  tocar o capítulo só para carimbar a data. Nasceu num projeto e vivia só lá, com o harness
  (cópia direta) editado para testá-la — o fork às avessas. Agora o modelo
  `verificar-documentacao.sh` traz o mecanismo (variável `DOC_OK` antes do commit, trailer
  `Doc-OK: <motivo>` depois, motivo mínimo de 10 caracteres, e a data do capítulo nunca ignora o
  trailer), o `verificar.test.sh` traz os casos nos dois sentidos, e a regra de escrita está no
  modelo de `convencoes.md`.
- **Factory em tinker é bloqueado em todo projeto.** `make()` grava os pais declarados como
  `X::factory()`: em 29/09/2026 um tinker "sem persistir" deixou registros falsos na base. A trava
  nasceu desse incidente, mas vivia só na cópia local de um projeto; agora é regra do kit, com
  fixtures nos dois sentidos (factory fora do tinker passa).
- **`migrate`/`db:seed` viram calibração, não fork.** Dois projetos greenfield liberavam os dois
  comandos editando o `safety-net.sh`, e a cópia divergia do kit para sempre. O hook passa a ler o
  `safety-net.conf` ao lado (instância opcional): `BANCO_NASCE_DE_MIGRATION=1` libera `migrate` e
  `db:seed`, com `migrate:fresh/reset/rollback` e `db:wipe` barrados como antes; sem o conf vale a
  política estrita. O hook fica idêntico em todo projeto e a política local vive na instância, com
  a decisão registrada em `spec/regras.md`.
- **Peça core não tem adaptação local.** As travas, os validadores e as receitas (`core` no
  `maquina.json`: `safety-net`, verificadores, `trava-pleno`, `commit-msg`, as skills `spec` e
  `consumo`) não admitem fork no projeto: mecanismo ou política nova se muda no spec-kit e desce a
  todos pela atualização — aconteceu de uma trava nascida de incidente num projeto existir só na
  cópia local de outro, e de política divergir entre projetos que atualizam pelo mesmo kit. A
  peculiaridade do projeto entra pela instância que o core lê (fixtures, listas, conf); sem lugar,
  é lacuna do kit. O `--portada` recusa nessas peças e o registro antigo aparece como `fork`, que
  para o grupo e sai com `--trocar` depois de levar o diff ao kit.
- **Kit sujo não distribui cópia.** O `--aplicar` copiava a working tree do kit, commitada ou não:
  a cópia suja não bate com commit nenhum e virava `editada` inexplicável no projeto (aconteceu com
  um `safety-net.sh` que não casava com blob nenhum do histórico), e o blob que o `--portada`
  registrasse podia nem existir no git do kit, quebrando o merge futuro. Com mudança não commitada
  em peça do manifesto, `--aplicar`, `--portada` e `--trocar` recusam; o diagnóstico roda sempre.
- **O merge de três vias respeita o grupo parado.** O `--aplicar` mesclava a peça adaptada mesmo
  quando outra peça do grupo estava `editada`, ou quando o merge vizinho conflitava: o harness e o
  que ele testa deixavam de andar juntos. Agora todo merge se calcula antes de escrever qualquer
  peça, e grupo parado fica inteiro como está, merge incluído.
- **A checagem 1 do `spec-analyze` pula o que não é tabela.** Interface, trait, enum e classe
  abstrata na pasta dos models viravam entidade ausente: o fallback inventava a tabela pelo nome da
  classe. O modelo ganha a linha `<DECLARACAO_SEM_TABELA>` e o parágrafo que a explica; o
  `ATUALIZAR.md` diz como portar à instância.
- **Respostas da instalação no `spec/_fontes/kit.json`, aplicadas pelo `atualizar.py`:** `runtimes`
  (vence a detecção pelas pastas).
- **Adaptação local deixa de travar a atualização, sem virar escudo contra o kit.** A cópia que o
  projeto adapta de propósito (o `pre-commit` com o `NAO_VERSIONAR`, uma convenção de data) ficava
  `editada` para sempre: o grupo dela parava a cada atualização, a versão nunca era gravada e o
  `aviso-kit` avisava "versão desconhecida" em toda sessão. Agora `atualizar.py --portada <caminho>`
  registra no `kit.json` o blob local e o da origem (`adaptadas`); a peça conta como em dia enquanto
  o kit não mexe na origem e, quando mexe, o `--aplicar` traz a mudança por merge de três vias com a
  base exata; só o conflito vai para a mão. `--trocar <caminho>` põe a cópia do kit sobre a edição
  que não vale guardar. A versão de um projeto em dia passa a ser gravada mesmo com adaptação.
- **Nenhum projeto leva a marca do Claude Code** (`Co-Authored-By` no commit, "Generated with" no
  PR). O `settings.json` do kit traz o `attribution` vazio; o `atualizar.py` o põe onde falta, e só
  regrava o `settings.json` se o resto dele fica igual byte a byte; o `commit-msg` recusa a marca de
  ferramenta de IA que escapar, e deixa passar co-autor humano.
- **Opcional `custo`** no `maquina.json`: com a resposta `false`, as peças do módulo ficam fora, e o
  hook do `settings.json` que ainda as chama vira pendência. A trava de comando destrutivo
  (`safety-net`) não é opcional: entra em todo projeto.
- **O OpenCode deixa de escrever em arquivo intocável.** O plugin só entregava ao `safety-net.sh` as
  ferramentas de leitura, e o `edit`, o `write` e o `apply_patch` do OpenCode escreviam no `.env`, no
  `vendor/`, no `storage/` e nos seeders e factories, que o Claude Code barra pelos `Edit(...)` e
  `Write(...)` do `permissions.deny`. Agora o hook confere a escrita contra essa lista, inclusive
  cada arquivo e destino de renomeação do `apply_patch`. As fixtures ganham o bloco de escrita:
  projeto que tirou seeders ou factories do `deny` troca essas linhas para `PASSA`.
- **Texto genérico nas regras de banco do `safety-net`:** `php artisan migrate` e `db:seed` seguem
  barrados, mas a mensagem não fala mais de um projeto só.
- **O OpenCode fica na linha 1.x.** O `safety-net.js` é da API de plugin da 1.x, e na 2.x a trava some
  sem erro. O plugin passa a `1.19.5`, a última da 1.x; a instalação roda `npm install` sem nome de
  pacote, que respeita a versão fixada; e o `atualizar.py` acusa o CLI na 2.x onde o OpenCode vale.
- **O módulo de vídeo saiu do kit** para repositório próprio, com o histórico.
- **A sincronização entre runtimes saiu do kit** para o container de desenvolvimento, assada na
  imagem: ela lê e grava as
  tabelas do OpenCode e muda junto com a versão que o `Dockerfile` do ambiente fixa.

## v1.1.0 (13/11/2026)

- **Cópias diretas sem o modelo.** A lista delas é o `maquina.json`, e o `atualizar.py` as
  diagnostica e traz (`--aplicar`). A cópia igual a uma versão do histórico do kit é trocada; a
  editada no projeto nunca, e o grupo dela espera. Os roteiros deixam de listar cópia direta.
- **Versão no projeto** e aviso na sessão quando o kit tem versão nova (`aviso-kit.py`, entrada nova
  no `SessionStart` do `settings.json`).
- **Bit de execução corrigido no kit:** `safety-net.sh`, o harness dele, `hooks/pre-commit` e
  `instalar-review.sh`. Agora o modo vem da origem.
- **Avaliação:** `avaliar.py rodar --agente` mede um subagente direto, e o resultado guarda o fim da
  resposta do agente.

## v1.0.0 (13/11/2026)

O kit até a F1 do programa, antes da F2. É a primeira versão marcada, e a base para provar a
atualização da versão anterior.
