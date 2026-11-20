# Changelog

Uma seção por versão, e cada versão é uma tag. O `atualizar.py` grava a versão no projeto
(`spec/_fontes/kit.json`) quando todas as cópias diretas ficam em dia, e o `aviso-kit.py` avisa o
usuário, na abertura da sessão, quando sai tag mais nova.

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
  arquivo intocável, e a `trava-pleno` barra em erro. O plugin do opencode barra quando não roda o
  script, quando o código não é 0 e quando o JSON vem quebrado. Avisos e rodapé seguem calados em
  falha, porque não são trava.
- **Trava desligada vira aviso ao usuário.** Trava que não está ligada não roda, então não tem como
  barrar. O hook novo `aviso-travas` avisa o usuário, na abertura da sessão e no fim de cada
  resposta, quando a trava de commit está desligada: `core.hooksPath` fora de `spec/_fontes/hooks`,
  ou hook sem permissão de execução, que o git ignora. Na abertura, avisa também quando o opencode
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
  "a mão"), um hook órfão ou o CLI do opencode na 2.x prendiam a gravação da versão para sempre, e o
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
- **O opencode deixa de escrever em arquivo intocável.** O plugin só entregava ao `safety-net.sh` as
  ferramentas de leitura, e o `edit`, o `write` e o `apply_patch` do opencode escreviam no `.env`, no
  `vendor/`, no `storage/` e nos seeders e factories, que o Claude Code barra pelos `Edit(...)` e
  `Write(...)` do `permissions.deny`. Agora o hook confere a escrita contra essa lista, inclusive
  cada arquivo e destino de renomeação do `apply_patch`. As fixtures ganham o bloco de escrita:
  projeto que tirou seeders ou factories do `deny` troca essas linhas para `PASSA`.
- **Texto genérico nas regras de banco do `safety-net`:** `php artisan migrate` e `db:seed` seguem
  barrados, mas a mensagem não fala mais de um projeto só.
- **O opencode fica na linha 1.x.** O `safety-net.js` é da API de plugin da 1.x, e na 2.x a trava some
  sem erro. O plugin passa a `1.19.5`, a última da 1.x; a instalação roda `npm install` sem nome de
  pacote, que respeita a versão fixada; e o `atualizar.py` acusa o CLI na 2.x onde o opencode vale.
- **O módulo de vídeo saiu do kit** para repositório próprio, com o histórico.
- **A sincronização entre runtimes saiu do kit** para o container de desenvolvimento, assada na
  imagem: ela lê e grava as
  tabelas do opencode e muda junto com a versão que o `Dockerfile` do ambiente fixa.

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
