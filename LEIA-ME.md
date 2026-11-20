# Starter kit de spec

Estrutura de contexto para agentes de IA (Claude Code e opencode), portável entre projetos Laravel.

Segue o **spec-driven development**, o pipeline que o GitHub Spec Kit, o OpenSpec e o Kiro consolidaram: `specify → plan → tasks → implement`, mais `analyze`. Três desvios deliberados do padrão, cada um registrado na tabela Rosetta que o `COMO-REPLICAR` gera no `README.md` do projeto: a *constitution* vem partida em regra inviolável e convenção de estilo; a profundidade é adaptativa em vez de fixa; e existe documentação persistente do sistema, que o Spec Kit não tem por ser organizado só por feature.

Mora **fora do repositório de qualquer projeto** (para levar a outra máquina, ver "Levar para outra máquina") — é o que impede o material do kit de entrar no commit de quem o usa.

O kit tem repositório **próprio**, `github.com/bsdesenv/spec-kit`, com histórico, diff e recuperação. Por isso a regra "nada com nome de projeto entra aqui" é condição, não higiene: o que se commita aqui sai da máquina.

## Como usar

São **dois roteiros**, e a escolha errada destrói trabalho. O teste que decide:

```bash
[ -f spec/produto.md ] && echo "JA TEM -> ATUALIZAR.md" || echo "NAO TEM -> COMO-REPLICAR.md"
```

| Situação | Roteiro | O que faz |
|---|---|---|
| Projeto nunca teve este ambiente | `COMO-REPLICAR.md` | Escreve a `spec/` do zero, entrevistando o usuário |
| Projeto já tem e ficou para trás | `ATUALIZAR.md` | Traz só as peças de máquina novas, sem tocar no conteúdo daquele projeto |

**Nunca rodar o `COMO-REPLICAR` sobre um ambiente existente.** Ele sobrescreve instância: o `spec-analyze` calibrado, as fixtures com os nomes reais e a `spec/` que descreve aquele produto. Nada é versionado, então não há como recuperar.

O usuário clona o kit na raiz da pasta dos projetos e, em qualquer projeto, pede ao agente:

> Instale o ambiente de IA a partir do projeto spec-kit.

A mesma frase serve para os dois roteiros: o agente acha a pasta, o README o manda para o roteador, `skills/ambiente-ia/SKILL.md`, e ele roda o teste acima. O topo de cada roteiro traz o kit em dia e confere a máquina (`conferir-maquina.sh`). Nada se instala na máquina: o kit se acha subindo a partir do projeto, ou pelo `SPEC_KIT` de quem o clonou em outro lugar.

O kit **não é copiado para dentro do projeto**. É lido daqui, e o que fica lá é só o resultado.

Serve tanto para projeto que nunca teve agente quanto para projeto que já tem um arquivo de instrução grande e crescido por acréscimo. No segundo caso o Passo 1B trata o arquivo antigo como fonte principal, não como obstáculo.

O último passo gera `spec/_IAdoc/AMBIENTE-IA.md`, a doc de onboarding daquele projeto: um arquivo só, explicando MCPs, `spec/`, skills, agentes, travas e o fluxo de trabalho, para alguém que nunca viu nada disso. É por último porque descreve o que foi realmente instalado, e tem que descrever só o que existe.

## O que tem aqui

```
COMO-REPLICAR.md            # roteiro de INSTALACAO, projeto que nunca teve
ATUALIZAR.md                # roteiro de ATUALIZACAO, projeto que ja tem
instalar-review.sh          # copiado para spec/_fontes/ de cada projeto
backup.sh                   # copiado para spec/_fontes/ de cada projeto
verificar-inventario.sh     # copiado para spec/_fontes/, com as lacunas preenchidas
verificar-plano.sh          # grafo da feature: ondas, donos, contratos e cobertura de AC; copia direta
verificar-documentacao.sh   # doc de dev e de uso contra o codigo, pelo campo `cobre:`
verificar-comentarios.sh    # comentario que virou artigo: docblock longo, titulo markdown
verificar-template.sh       # expressao de template que so funciona no script (condicional)
verificar.test.sh           # harness dos verificadores, por fixture reprova-/passa-
fixtures/                   # as fixtures do harness, uma pasta por verificador
verificar-entrega.sh        # o portao de entrega: lint, formatador, inventario e documentacao num comando; bloco de variaveis a preencher
verificar-entrega.test.sh   # harness do portao, em repositorio temporario com stubs; copia direta
testar.sh                   # roda todos os harnesses do kit; o CI (.github/workflows/testar.yml) chama este
CHANGELOG.md                # uma secao por versao, e cada versao e uma tag
maquina.json                # a lista unica das copias diretas: origem, destino, sinal e grupo
atualizar.py                # diagnostica e traz as copias diretas sem o modelo; nunca troca a editada
atualizar.test.py           # harness do atualizar.py, com kit falso e historico
avaliacao/                  # avaliacao do agente: avaliar.py (executor), a suite sintetica e commit/ (caso de commit,
                            # com a suite no projeto); roda do kit, nao se instala
memory/
├── MEMORY.md               # índice, uma linha por memória
├── planos-em-docs-plans.md executor-nome-modelo-runtime.md   # cópia direta
├── estruturar-resposta-em-passos.md buscar-o-padrao-antes-de-decidir.md   # cópia direta
└── spec-e-a-fonte-de-verdade.md                              # instância
spec/
├── SKILL.md                # pipeline SPECIFY, PLAN, TASKS, IMPLEMENT
├── analyze/SKILL.md        # o /analyze do padrão: auditoria de consistência
├── consumo/SKILL.md        # o parecer de consumo: economia contra qualidade
└── templates/
    ├── produto.md regras.md convencoes.md roteamento.md glossario.md estado.md
    ├── convencoes-processo.md  # estilo de plano e destino de arquivo, lido só na fase de plano
    ├── operacao-barata.md  # a seção do CLAUDE.md que decide o custo de cada chamada
    ├── feature.md          # usado em todo SPECIFY, fica no projeto
    ├── review.md           # esqueleto do agente de review
    ├── inventario.md       # skill de inventário, gera TRES arquivos: SKILL.md + duas references/
    ├── qa.md               # skill de QA, só com MCP de navegador
    └── ambiente-ia.md      # a doc de onboarding, gerada no ULTIMO passo
claude/
├── settings.json           # deny genérico (arquivos intocáveis e os quatro embutidos), allow de leitura, statusLine, e dois marcadores a preencher
├── settings.local.json
├── statusline.py           # rodapé: contexto, custo e esforço da sessão, vermelho acima de 160k e no max
├── statusline.test.py      # confere as faixas do rodapé
├── medir-consumo.py        # mede o gasto real pelos transcripts de sessão: composição do custo, saída, preâmbulo e contexto por agente, e o retrabalho de antes do kit, contra a linha de base
├── medir-consumo.test.py   # confere o medidor contra transcript e banco de fixture
├── agents/{mecanico,pleno,navegador,levantamento}.md  # executores: barato (mecanico), pleno (pleno), roteiro de tela (navegador, haiku), leitura (levantamento, haiku)
├── hooks/safety-net.sh     # bloqueia comando destrutivo e leitura de arquivo intocavel
├── hooks/aviso-lote.py     # avisa, sem bloquear, a sequencia de respostas com uma ferramenta so
├── hooks/aviso-delegacao.py # avisa, sem bloquear, sessao principal dirigindo Chrome
├── hooks/aviso-contexto.py # avisa, sem bloquear, contexto acima de 120k no fim da resposta
├── hooks/aviso-leitura.py  # avisa, sem bloquear, resultado de Bash ou Read acima de 8 KB
├── hooks/aviso-plano.py    # valida, sem bloquear, o grafo da feature a cada gravacao
├── hooks/aviso-consumo.py  # mede o consumo uma vez por dia e lanca o parecer, sem bloquear
├── hooks/aviso-kit.py      # avisa o usuario quando o kit tem versao nova; o modelo nao recebe nada
├── hooks/aviso-travas.py   # avisa o usuario quando uma trava esta desligada; nunca bloqueia
└── hooks/trava-pleno.py    # desvia ao mecanico o pleno sem decisao nomeada; barra o subagente que sobe
hooks/
├── pre-commit              # material de IA fora do commit, NAO_VERSIONAR
├── commit-msg              # chama o spec-acompanha; Conventional Commits pelo commitlint, se o projeto versiona
├── spec-acompanha          # trava que mantém a spec honesta, GATILHOS a preencher
├── pre-push                # push sem tag v* na deploy, aviso de release e de doc na de trabalho; BRANCH_DEPLOY e BRANCH_RELEASE a preencher
└── versionamento.test.sh   # harness dos de cima, com gatilhos de fixture
ci/
├── release-github.yml      # check de release no PR, se o deploy entra por PR no GitHub
└── release-gitlab.yml      # o mesmo check como job de MR no GitLab
opencode/
└── agents/{mecanico,navegador,pleno}.md  # executor leve, tela e pleno
mcp/
├── mcp.json                # <CAMINHO_ABSOLUTO_ARTISAN> e <BROWSER_URL>, este ultimo da maquina, nao do projeto
└── opencode.json           # <CAMINHO_ABSOLUTO_ARTISAN>, <MODELO_MEDIO> (sessão e explore), <MODELO_LEVE> (small_model); bloco compaction
skills/
└── ambiente-ia/SKILL.md    # o roteador: acha o kit e escolhe o roteiro; fica no kit, nada vai à máquina
```

## Levar para outra máquina

O kit é um clone: clonar na raiz da pasta dos projetos e pronto. O conteúdo é portátil — a `spec/`, os roteiros, as travas, a
seção **Operação barata** e os três medidores não têm nada de máquina dentro. Mas **três pontos
são da máquina, não do kit**, e um deles falha em silêncio:

| Ponto | O que fazer na máquina nova | Se esquecer |
|---|---|---|
| Onde está o kit | Clonar na raiz da pasta dos projetos; em outro lugar, `export SPEC_KIT=<caminho>` no perfil do shell | Os blocos `bash` dos roteiros não acham o kit e param dizendo isso. Falha barulhenta, é a boa |
| `python3` no PATH | Conferir com `python3 -V` | As travas barram toda chamada que conferem, com o motivo, até instalar. O rodapé de contexto e custo some e os dois medidores não rodam, calados por design |
| `effortLevel` no `~/.claude/settings.json` | `"effortLevel": "high"`, uma vez por máquina. O roteiro não escreve nas configurações do usuário: conferir com `grep effortLevel ~/.claude/settings.json` e dizer o que pôr | A sessão roda no esforço padrão do modelo, e não no `high` que o `roteamento.md` descreve, com `xhigh` só para plano, arquitetura e debug não óbvio. Nada quebra e ninguém vê: o custo da sessão sai de um esforço que a spec não diz |

Depois disso, o roteiro é o de sempre: `ATUALIZAR.md` em projeto que já tem, `COMO-REPLICAR.md` em
projeto que nunca teve. O que o agente instala é o mesmo texto, com os números do projeto de origem
como referência datada até a primeira medição local.

E o que **envelhece** em vez de mudar de máquina: a tabela `PRECO` de `medir-consumo.py` e de
`statusline.py` traz os preços por MTok dos modelos em uso. Preço errado não quebra nada — só faz o
custo em dólar sair torto; as contagens de token continuam certas.

## A regra que sustenta o kit

**Nada com nome de projeto entra aqui.** Nem nome de sistema, nem de entidade, nem de método, nem de tabela, nem dado pessoal. Laravel e Quasar podem aparecer: são o alvo do kit, não um projeto. Em outros stacks pode não haver suporte.

**E a contrapartida, na hora de instalar: quem se acomoda é o kit.** A estrutura de pastas, a convenção de nome e o jeito de fazer do projeto mandam; o kit chega como hóspede e preenche as lacunas com o que achou lá. Fora de `spec/`, `.claude/` e `docs/plans/`, que são o contrato do próprio ambiente, nenhum caminho daqui é obrigatório. E peça sem alvo real — verificador sem o que verificar, skill sem procedimento possível, checagem sobre pasta que não existe — **não se instala**: não reprova nada e dá sensação de cobertura, que é pior que a ausência declarada.

### A trava de genérico

Quem segura a regra é o `verificar-generico.sh`, que só existe no kit e não vai aos projetos. A verificação antes era um grep à mão, e falhou duas vezes: um agente de review com o vocabulário de um projeto ficou aqui até alguém conferir, e o nome de um cliente entrou num parecer em 17/11.

| Camada | O que acusa | Lista |
|---|---|---|
| Padrões | E-mail fora de domínio de exemplo; pasta pessoal com nome de usuário (`/home/<nome>/`, `/Users/<nome>/`, `C:\Users\<nome>`); na mensagem de commit, também a marca de ferramenta de IA | Nenhuma: vale em qualquer máquina e no CI |
| Termos | Nomes de projetos, de clientes e de pessoas, e-mails e caminhos desta máquina | Local, fora do repositório, porque lista dentro do kit seria o próprio vazamento |

Onde ela roda:

- **No commit**, pelos hooks do kit em `.githooks/`: o `pre-commit` confere a árvore que vai ao commit, e o `commit-msg`, a mensagem. Ligue uma vez por clone: `git config core.hooksPath .githooks`.
- **No CI, a cada push e PR**: a árvore inteira e as mensagens dos commits novos, só com a camada de padrões. O histórico antigo guarda marcas e nomes e fica como está.
- **À mão**: `sh verificar-generico.sh` confere a árvore; `--mensagem ARQUIVO`, uma mensagem; `--commits FAIXA`, as mensagens de uma faixa.

**A lista local.** Uma expressão regular por linha, sem diferença de caixa, e `#` comenta. Termo específico, nunca palavra comum: "cenário", por exemplo, é palavra do kit inteiro. Mora em `~/.config/spec-kit/termos-proibidos`, ou em `$XDG_CONFIG_HOME/spec-kit/` quando a variável existe. Em máquina que perde o `~/.config` a cada recriação, como um container, guarde a lista numa pasta que persiste e aponte para ela pelo git, cuja configuração costuma persistir: `git config --global spec-kit.termos <arquivo>`. Sem lista, a camada de termos não roda, e a trava diz isso a cada rodada.

**Exceção legítima** vai em `verificar-generico.permitidos`, no formato `<arquivo, aceita glob>:<ERE sobre a linha>`, com um comentário dizendo por quê. As de hoje: o e-mail da marca de IA e o de uma coautoria humana no harness do `commit-msg`, um usuário de mentira num teste, o endereço do próprio kit e o do container que o README aponta.

## As duas travas

O kit instala dez hooks no Claude Code (`safety-net`, oito avisos e a `trava-pleno`), mais o `pre-commit` e o `commit-msg` e, se o projeto versiona pelo commit, o `pre-push`:

| Hook | Momento | O que faz |
|---|---|---|
| `claude/hooks/safety-net.sh` | `PreToolUse` do Claude Code; no opencode, pelo plugin, também nas ferramentas de leitura e de escrita | Barra comando destrutivo antes de chegar ao shell; escrita em arquivo intocável pelo `edit`, `write` e `apply_patch` do opencode (os `Edit(...)` e `Write(...)` do `permissions.deny`, que o Claude Code já aplica sozinho); e leitura de arquivo intocável (os `Read(...)`) pelo Bash e pelo opencode: o operando de caminho, a busca e a listagem recursivas e o `git grep` cujo pathspec alcança arquivo rastreado da lista (`git grep x` na raiz lê o lock file versionado), conferido a partir do diretório em que roda (`cd x &&`, `git -C x`). A mensagem nomeia até cinco arquivos e traz a exclusão pronta, `-- ':!caminho'` ou somada ao pathspec que já existe; `':!package-lock.json'` sozinho não fecha subdiretório, o que fecha é `':!*package-lock.json'`. `git log -S`, `git show` e `git diff` ficam fora dessa conferência |
| `claude/hooks/aviso-lote.py` | `PostToolBatch` do Claude Code, uma vez por resposta | **Avisa, nunca bloqueia**: a cada três respostas seguidas com uma ferramenta só, põe uma linha no contexto lembrando o lote. A regra lida em todo turno não pegou (96,3% de respostas solitárias medidas), e lote não tem nada no disco para verificador conferir. Não existe no opencode, cujo plugin não recebe o id da resposta para agrupar as chamadas |
| `claude/hooks/aviso-delegacao.py` | `PreToolUse` do Chrome no Claude Code | **Avisa, nunca bloqueia**: quando a sessão principal dirige o navegador, lembra que tela é do `navegador`; dentro de subagente, silêncio |
| `claude/hooks/aviso-contexto.py` | `Stop` e `UserPromptSubmit` no Claude Code | **Avisa, nunca bloqueia**: acima de 120k de contexto, no fim de cada resposta (`Stop`), avisa o usuário para dar `/clear` em tarefa nova e diz quanto uma pausa acima de 60 min regrava; no pedido (`UserPromptSubmit`), só manda o modelo delegar a leitura, porque aviso ao usuário com a tarefa já rodando não muda nada |
| `claude/hooks/aviso-leitura.py` | `PostToolUse` de Bash e Read no Claude Code | **Avisa, nunca bloqueia**: resultado acima de 8 KB na sessão principal lembra que leitura é do `levantamento` |
| `claude/hooks/aviso-plano.py` | `PostToolUse` de Write, Edit e MultiEdit no Claude Code | **Avisa, nunca bloqueia**: a cada gravação de `spec/features/*.md` com bloco `plano`, roda o `verificar-plano.sh` e põe no contexto as ondas e a linha `retomar`, ou as falhas; no opencode, o validador roda à mão |
| `claude/hooks/aviso-consumo.py` | `SessionStart` (abertura e `/clear`) no Claude Code | **Avisa, nunca bloqueia**: uma vez por dia, mede o consumo contra a linha de base; a cada 7 dias, ou quando custo ou qualidade pioram, lança o `pleno` em segundo plano pela skill `consumo`, que propõe melhorias para aprovar |
| `claude/hooks/aviso-kit.py` | `SessionStart` (abertura e `/clear`) no Claude Code | **Avisa, nunca bloqueia**: compara a versão gravada em `spec/_fontes/kit.json` pelo `atualizar.py` com a última tag do kit e, se o kit está à frente, mostra uma linha só ao usuário (`systemMessage`). Sem kit nesta máquina, cala |
| `claude/hooks/aviso-travas.py` | `SessionStart` (abertura e `/clear`) e `Stop` no Claude Code | **Avisa, nunca bloqueia**: trava desligada não roda, então não barra. Avisa o usuário (`systemMessage`) quando a trava de commit está desligada (`core.hooksPath` fora de `spec/_fontes/hooks`, ou hook sem permissão de execução, que o git ignora) e, na abertura, quando o opencode de um projeto que o usa está na 2.x, onde o plugin do `safety-net` não carrega. Repete no fim de cada resposta até resolver |
| `claude/hooks/trava-pleno.py` | `PreToolUse` do `Agent` no Claude Code; no opencode, pelo plugin, no `task` | **Desvia e barra**: o `pleno` cujo prompt não traz a linha `Decidir:` com a decisão que fica com ele roda no `mecanico` (tarefa já desenhada é dele, em qualquer número de arquivos), com uma nota para devolver BLOQUEIO se faltar decisão; dentro de subagente, barra a chamada que não desce de degrau. Desvia em vez de barrar porque a recusa custava um turno da sessão principal, e em vez de avisar porque o aviso chegaria depois de a execução no modelo maior estar paga. No opencode, quem segura a descida é o `permission.task` de cada agente |
| `hooks/pre-commit` | `git commit`, em qualquer runtime | Barra material de IA entrando em commit |
| `hooks/commit-msg` + `hooks/spec-acompanha` | `git commit`, em qualquer runtime | Barra commit que toca código descrito pela spec sem o doc certo da `spec/` junto: no stage, se a spec é versionada; mexido depois do último commit, se não é. Se o projeto versiona, barra também cabeçalho fora de Conventional Commits, que é o que decide patch, minor ou major |
| `hooks/pre-push` | `git push`, se o projeto versiona | Barra push direto para a branch de deploy de commit sem tag `v*`. No deploy por PR ou MR, quem cobra é o check de `ci/`, para GitHub ou GitLab. No push da branch de trabalho, para uma vez por commit quando ele sobe sem release ou quando os verificadores da documentação divergem |

Trava que falha barra: o `safety-net` e a `trava-pleno` sem `python3`, com script que não roda, código de saída inesperado ou tempo estourado barram a chamada com o motivo, no Claude Code pelo `"onFailure": "block"` do hook (Claude Code 2.1.295 ou mais novo) e no opencode pelo plugin.

As travas de commit são as que funcionam nos dois runtimes e também quando a pessoa commita na mão, porque o commit é o único ponto por onde todos passam. Ativado por `git config core.hooksPath spec/_fontes/hooks`, que grava local e nunca é commitado.

Escape: a linha `Spec-OK: <motivo>` na mensagem. Vale só para a regra da spec, e fica no `git log`, onde `git log --grep '^Spec-OK:'` mostra cada dispensa com o motivo. Por isso a regra roda no `commit-msg`: o `pre-commit` roda antes de a mensagem existir. A regra de não versionar material de IA é política e não tem escape.

Depois das regras dele, o pre-commit roda cada arquivo de `spec/_fontes/hooks/pre-commit.d/`, em ordem alfabética: é onde o projeto, ou um módulo dele, põe a trava própria, sem editar o hook do kit. Código diferente de 0 barra o commit; arquivo sem permissão de execução também barra, com a mensagem, porque trava que não roda não é trava. Sem a pasta, nada muda.

**E a família de verificadores estáticos, que não é hook nem bloqueia nada:** roda por comando, no checklist e na auditoria. `verificar-inventario.sh` impede o inventário de dar o nome errado, `verificar-documentacao.sh` impede a doc de ensinar o que o código não faz mais, `verificar-comentarios.sh` impede o comentário de virar capítulo, e `verificar-template.sh` pega a expressão de template que nenhum lint avalia. Os de documentação, comentários e template obedecem à mesma regra dos hooks — **régua nova nasce com fixture nos dois sentidos**, `reprova-*` e `passa-*`, rodadas por `verificar.test.sh`. O `verificar-plano.sh` segue a mesma regra e valida o grafo antes de qualquer agente começar. No projeto de origem os dois primeiros nasceram sem fixture e precisaram de quatro correções no mesmo dia.

O portão de entrega, `verificar-entrega.sh`, não confere nada novo: é o comando do fim de toda tarefa. Roda o lint do front nos arquivos alterados e novos, o formatador do back (que corrige no lugar e diz o que corrigiu, sem tratar isso como falha), o inventário e a documentação, sempre todas as etapas, imprime só a que falha e fecha com `entrega verde` ou `entrega vermelha`. Etapa com a variável vazia é pulada, e marcador de instância esquecido sai vermelho. A suíte de teste e os verificadores de comentário e de template ficam de fora. Ele tem harness próprio, `verificar-entrega.test.sh`, que prova o mecanismo num repositório temporário, com as etapas trocadas por stubs, e não a instância.

E uma terceira peça, que **não** é trava: `claude/statusline.py` não impede nada, só põe o tamanho do contexto, o custo e o esforço da sessão no rodapé, a cada turno, com o `max` em vermelho. Está aqui pelo mesmo motivo que os hooks: a medição de 01/09/2026 no projeto de origem mostrou sessões chegando a 766k de contexto, com 78% da conta em releitura, e ninguém percebeu por vinte dias — porque o sintoma não aparece em log, aparece na fatura. Regra de economia sem número na tela envelhece em duas semanas. Aquele retrato é de 01/09/2026 e já não é o estado atual: com os limites mecânicos e a delegação por subagente, a medição de 07/10/2026 deu custo por chamada 2,7× menor, contexto médio de 70k e a conta repartida em 36% de releitura, 29% de gravação e 35% de saída (22%, 40% e 38% com a gravação de cache de 1 hora a 2×, que é como o medidor cobra hoje). O que ela sustenta está em `spec/templates/operacao-barata.md`, e `claude/medir-consumo.py` refaz a conta quando alguém quiser conferir: além do total, imprime `COMPOSICAO DO CUSTO` (releitura, gravação e saída), `SAIDA` (saída separada por agente: a principal e cada tipo de subagente) e `PREAMBULO` (o fixo da primeira chamada), e a linha de base guarda a saída média.

## Template contra instância

A fronteira não é *genérico contra específico*, é **template contra instância**. Quase tudo aqui é o esqueleto de algo que, no projeto, existe preenchido:

| Aqui | No projeto |
|---|---|
| `spec/templates/produto.md` | `spec/produto.md` |
| `spec/templates/review.md` | `spec/_fontes/review.md` |
| `spec/templates/convencoes-processo.md` | `spec/convencoes-processo.md` |
| `spec/templates/inventario.md` | `.claude/skills/<projeto>/SKILL.md` mais `references/backend.md` e `references/frontend.md` |
| `claude/agents/mecanico.md` `pleno.md` `levantamento.md` e `navegador.md` (condicional: só com MCP de navegador e skill de QA) | `.claude/agents/`, com o modelo do runtime preenchido |
| `verificar-inventario.sh` | `spec/_fontes/verificar-inventario.sh`, com os caminhos do stack |
| `verificar-documentacao.sh` `verificar-comentarios.sh` `verificar-template.sh` | `spec/_fontes/`, com os caminhos, as extensões e os arquivos de menu e de rota do stack |
| `verificar-entrega.sh` | `spec/_fontes/verificar-entrega.sh`, com o lint, as pastas e extensões do front e o formatador do back no bloco do topo |
| `claude/hooks/safety-net.fixtures.txt` | `.claude/hooks/safety-net.fixtures.txt`, com os nomes reais de tabela, branch e container. O bloco `{REPO}` do `git grep` é a exceção: não leva nome do projeto e se copia como veio, e só os dois harnesses do `safety-net` o entendem |
| `spec/templates/qa.md` | `.claude/skills/<projeto>-qa/SKILL.md` |
| `spec/analyze/SKILL.md` com marcador | `.claude/skills/spec-analyze/` com os comandos do projeto |
| `memory/spec-e-a-fonte-de-verdade.md` | `~/.claude/projects/<slug>/memory/` |
| `claude/settings.json` com marcador | `.claude/settings.json` resolvido |
| `mcp/mcp.json` com lacuna | `.mcp.json` com o caminho real |

Cópia direta, sem instanciação: `spec/SKILL.md`, `spec/consumo/SKILL.md`, `instalar-review.sh`, `verificar-plano.sh`, `verificar.test.sh`, `verificar-entrega.test.sh` e quatro das cinco memórias (`planos-em-docs-plans`, `executor-nome-modelo-runtime`, `estruturar-resposta-em-passos` e `buscar-o-padrao-antes-de-decidir`), que valem iguais em todo projeto.

**Duas instalam condicionalmente.** `qa.md` só entra se houver MCP de navegador: skill de QA num projeto sem navegador descreve um procedimento impossível, e não instalar é a resposta certa. `inventario.md` entra quase sempre, porque a checagem 3 do `spec-analyze` audita exatamente esse arquivo e sem ele nasce sem alvo; junto dele entra o `verificar-inventario.sh`, que é o que impede o inventário de mentir.

**Os executores não são opcionais.** `claude/agents/mecanico.md` e `pleno.md` (mais `levantamento.md` e, condicional, `navegador.md`) são os pares do `mecanico`, do `navegador` e do `pleno` do opencode; no opencode, `navegador.md` também é condicional ao MCP de navegador. Existem porque a tabela de `roteamento.md` nomeia quem executa cada tier (leve, médio e pleno). Sem eles a tabela promete um executor que não existe, e **toda tarefa trivial roda no modelo principal com a pré-leitura inteira carregada**. Isso passou despercebido por semanas em dois projetos: é o defeito mais caro que este kit já produziu, e o mais invisível.

## Ao alterar o kit

Cada projeto tem cópias instaladas que **não** se atualizam sozinhas. Alterar aqui não propaga.

Propagar projeto a projeto, pelo `ATUALIZAR.md`, quando fizer sentido para cada um, em vez de sair sincronizando os dez de uma vez. E **nunca** pelo `COMO-REPLICAR`, que é o atalho que parece eficiente e apaga a calibração daquele projeto.

Ao acrescentar uma peça nova aqui, registrar no mesmo commit por onde ela chega aos projetos: cópia direta no `maquina.json`, que o `atualizar.py` lê; instância na lista do passo 2 e na tabela do passo 4 do `ATUALIZAR.md`; hook com a fiação no `claude/settings.json`. Peça nova sem esse registro nunca chega aos projetos que já existem: a atualização não sabe que ela existe.

**Mudança no kit se prova aqui e num projeto.** Aqui, `sh testar.sh` roda todos os harnesses (o CI
roda o mesmo a cada push). Mudança que mexe no comportamento do agente (roteamento, esforço,
instrução) passa também pela avaliação: `python3 avaliacao/avaliar.py estimar`, `rodar` e
`comparar` contra a rodada anterior, com o custo aprovado antes de rodar. Depois, aplicar pelo
`ATUALIZAR.md` no projeto aberto e passar o portão do passo 6 lá, antes do commit aqui. Foi aplicando o kit a um projeto, em 28/09/2026, que apareceram o
medidor contando em dobro e a régua que se desligava sob `LC_ALL=C`.
