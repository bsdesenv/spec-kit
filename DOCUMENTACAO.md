# Documentação do spec-kit

A documentação técnica do kit: o que ele instala, como as peças se encaixam e por quê. Nenhum termo
é usado antes de ser explicado, e tudo o que aparece aqui existe de verdade dentro do kit.

Para instalar e sair usando, o [`README.md`](README.md) basta. A visão de conjunto, com as camadas e
o caminho de uma tarefa, está na [seção 4](#4-como-o-kit-funciona-por-cima); as outras aprofundam
cada peça.

---

## Índice

1. [O que é o spec-kit](#1-o-que-é-o-spec-kit)
2. [O problema que ele resolve](#2-o-problema-que-ele-resolve)
3. [Vocabulário: as 12 palavras que você precisa saber](#3-vocabulário-as-12-palavras-que-você-precisa-saber)
4. [Como o kit funciona por cima](#4-como-o-kit-funciona-por-cima)
5. [Instalando em um projeto](#5-instalando-em-um-projeto)
6. [O que aparece no projeto depois da instalação](#6-o-que-aparece-no-projeto-depois-da-instalação)
7. [A pasta `spec/`, arquivo por arquivo](#7-a-pasta-spec-arquivo-por-arquivo)
8. [O fluxo de trabalho: SPECIFY, PLAN, TASKS, IMPLEMENT](#8-o-fluxo-de-trabalho-specify-plan-tasks-implement)
9. [Quem executa cada tarefa (e por que isso é dinheiro)](#9-quem-executa-cada-tarefa-e-por-que-isso-é-dinheiro)
10. [As travas: o que o kit bloqueia sozinho](#10-as-travas-o-que-o-kit-bloqueia-sozinho)
11. [Os verificadores estáticos](#11-os-verificadores-estáticos)
12. [A auditoria `spec-analyze`](#12-a-auditoria-spec-analyze)
13. [Custo: por que cada conversa custa dinheiro](#13-custo-por-que-cada-conversa-custa-dinheiro)
14. [Manter a `spec/` verdadeira](#14-manter-a-spec-verdadeira)
15. [Template contra instância (a regra que evita o desastre)](#15-template-contra-instância-a-regra-que-evita-o-desastre)
16. [Atualizando um projeto que já tem o ambiente](#16-atualizando-um-projeto-que-já-tem-o-ambiente)
17. [Levar o kit para outra máquina](#17-levar-o-kit-para-outra-máquina)
18. [Alterar o kit sem quebrar os projetos](#18-alterar-o-kit-sem-quebrar-os-projetos)
19. [Problemas comuns](#19-problemas-comuns)
20. [Mapa de arquivos do kit](#20-mapa-de-arquivos-do-kit)

---

## 1. O que é o spec-kit

O spec-kit é uma **pasta com arquivos prontos** que você instala em um projeto para que o
assistente de IA (o Claude Code, por exemplo) trabalhe ali com regras, contexto e limites — em vez
de improvisar a cada conversa.

Ele não é um programa nem um serviço: é texto, mais scripts de shell e de Python que o runtime e o
git chamam nos momentos certos. Quem faz o trabalho é o próprio assistente de IA, lendo esses
arquivos. Da máquina, pede pouco: git, `python3` e o runtime (seção 5.1).

É feito para projetos Laravel + Quasar, e é neles que cada peça foi provada. Em outros stacks pode
não haver suporte.

Depois de instalado, um projeto ganha três coisas:

| Ganho | Na prática |
|---|---|
| **Contexto** | Uma pasta `spec/` que responde "o que é este sistema", "o que não pode ser feito" e "como se escreve código aqui" |
| **Processo** | Um passo a passo que a IA segue em toda tarefa, do pedido até o commit |
| **Travas** | Bloqueios automáticos: comando perigoso barrado antes de rodar, commit barrado quando a documentação ficou mentirosa |

---

## 2. O problema que ele resolve

Quando você pede algo para um assistente de IA dentro de um projeto grande, três coisas dão errado
com frequência:

**1. Ele não sabe as regras da casa.** Não sabe que aquela tabela do banco não pode ser alterada,
que existe um jeito certo de criar um endpoint, que aquele diretório é gerado automaticamente. Aí
ele inventa um caminho razoável — e razoável não é o mesmo que certo.

**2. A documentação envelhece e ninguém percebe.** Você escreve um arquivo bonito explicando o
sistema. Três meses depois o sistema mudou e o arquivo não. A partir daí ele não ajuda: atrapalha,
porque a IA acredita nele.

**3. A conta cresce sem sintoma.** Cada mensagem que você manda faz a IA reler **toda** a conversa
anterior. Uma sessão longa custa muito mais que várias curtas fazendo o mesmo trabalho. Isso não
aparece em log nem em erro — aparece na fatura no fim do mês.

O kit ataca os três. Contra o primeiro, a pasta `spec/`. Contra o segundo, travas e verificadores
que reprovam documentação desatualizada. Contra o terceiro, regras de operação barata e três
medidores que põem o número na tela.

---

## 3. Vocabulário: as 12 palavras que você precisa saber

| Palavra | O que significa aqui |
|---|---|
| **Agente** | O assistente de IA que lê seu código e edita arquivos. Neste kit, o Claude Code e o opencode |
| **Runtime** | O programa onde o agente roda. O kit suporta dois: Claude Code e opencode. Cada um procura arquivos de configuração com nomes diferentes, e é por isso que várias peças aparecem em dupla |
| **Sessão** | Uma conversa, do começo até você limpar com `/clear`. Tudo o que foi dito nela continua sendo relido a cada nova mensagem |
| **Contexto** | Tudo o que o agente "está enxergando" naquele momento: as instruções, os arquivos abertos, o histórico da conversa. Quanto maior, mais caro |
| **Token** | A unidade de cobrança. Aproximadamente um pedaço de palavra. Você paga por token lido e por token escrito |
| **Prompt / preâmbulo** | O bloco fixo de instruções que vai junto em toda chamada: as regras do sistema, a lista de ferramentas e o `CLAUDE.md` do projeto |
| **`CLAUDE.md`** | O arquivo de instruções que o agente carrega **sempre**, em toda tarefa. Por isso ele é curto: cada linha ali custa em todo turno |
| **Skill** | Um procedimento passo a passo que o agente lê **só quando precisa**. Fica em `.claude/skills/<nome>/SKILL.md`. É o oposto do `CLAUDE.md`: barato porque é sob demanda |
| **Subagente** | Uma segunda IA, chamada pela principal para uma tarefa fechada, com contexto próprio (que começa vazio, e portanto barato). Fica em `.claude/agents/<nome>.md` |
| **MCP** | Um servidor que dá ferramentas extras ao agente — por exemplo, controlar o navegador para conferir uma tela, ou consultar a documentação de uma biblioteca |
| **Hook** | Um script que roda sozinho num momento definido. Há dois tipos: os do runtime, ligados a eventos da sessão (antes de um comando, ao fim da resposta, na abertura), e os do git, que rodam no commit e no push. O kit usa os dois (seção 10) |
| **Fixture** | Um caso de teste de exemplo. Neste kit, um arquivo que **deve** ser reprovado (`reprova-*`) ou que **deve** passar (`passa-*`) por um verificador |

Mais quatro termos que aparecem o tempo todo:

- **`spec/`** — a pasta de contexto do projeto: o que o sistema é, o que não pode, como se coda.
  É a "fonte de verdade".
- **Degrau** — o nível de modelo que executa uma tarefa: leve, médio ou forte. Cada subagente tem
  o seu, e a tarefa vai ao mais barato que a resolve (seção 9).
- **Grafo e onda** — a quebra de uma tarefa grande em tarefas menores, dizendo quem depende de
  quem. Uma onda é o grupo de tarefas que podem rodar juntas (seção 8).
- **Spec-driven development** — desenvolvimento guiado por especificação: primeiro se escreve o
  que vai mudar e como se prova que funcionou; só depois se escreve o código. O kit segue o
  pipeline que o GitHub Spec Kit, o OpenSpec e o Kiro consolidaram (`specify → plan → tasks →
  implement`, mais `analyze`), com três desvios de propósito, registrados na tabela Rosetta que a
  instalação gera no `README.md` da `spec/`.

---

## 4. Como o kit funciona por cima

A ideia central é curta: **o kit mora fora do seu projeto e nunca é copiado para dentro dele.**

```
~/projetos/spec-kit/         <- o kit. Não faz parte de nenhum projeto
~/projetos/meu-projeto/      <- seu projeto. Recebe só o RESULTADO da instalação
```

O agente lê o roteiro que está no kit, faz perguntas sobre o seu projeto, e escreve no projeto
arquivos preenchidos com as respostas. O kit em si não vira arquivo do projeto. Isso evita dois
problemas: material do kit entrando no commit de quem o usa, e dez projetos com dez cópias
divergentes do mesmo texto.

O gatilho é a própria frase. Com o kit clonado na raiz da pasta dos projetos, você abre o agente em
qualquer projeto e pede *"Instale o ambiente de IA a partir do projeto spec-kit"*. O agente acha a
pasta, e o README dela o manda para [`skills/ambiente-ia/SKILL.md`](skills/ambiente-ia/SKILL.md), o
roteador, que confere se o projeto já tem o ambiente e escolhe o roteiro. Nada se instala na
máquina: o kit se acha subindo a partir do projeto, ou pelo `SPEC_KIT` de quem o clonou em outro
lugar.

### Como o kit chega ao projeto

Por uma de duas portas, e o que decide qual é o projeto ter ou não o `spec/produto.md` (seção 5.2):

| Porta | Quando | O que é do agente | O que é de script |
|---|---|---|---|
| Instalação ([`COMO-REPLICAR.md`](COMO-REPLICAR.md)) | O projeto nunca teve o ambiente | Detectar o stack, entrevistar você e escrever a `spec/` e as instâncias a partir dos templates | O `atualizar.py --aplicar`, no passo 6, traz as cópias diretas |
| Atualização ([`ATUALIZAR.md`](ATUALIZAR.md)) | O projeto já tem | Reconhecer o projeto de novo e portar à mão o que é instância | O `atualizar.py` diagnostica cada cópia direta e traz as que ficaram para trás |

A divisão segue uma fronteira só. **Cópia direta** é a peça que vale igual em todo projeto e chega
como está; **instância** é a peça preenchida com a realidade de um projeto, e nunca se sobrescreve
(seção 15). A lista das cópias diretas é o `maquina.json`, e o mecanismo está na seção 16.

### As peças, em camadas

Depois de instalado, o ambiente age em camadas. O que as separa é quando cada uma entra em jogo e
quanto contexto ela custa:

| Camada | Peças | Quando age | Custo de contexto |
|---|---|---|---|
| Instrução permanente | O `CLAUDE.md`, e o `AGENTS.md` que aponta para ele | Em toda chamada, de todo agente | Pago em toda chamada; por isso curto |
| Conhecimento sob demanda | A `spec/` e as skills (`spec`, `spec-analyze`, `consumo`, inventário, QA) | Quando a tarefa pede | Só o que se lê, e a classificação da tarefa decide quanto |
| Execução delegada | Os subagentes `levantamento`, `mecanico`, `pleno`, `navegador` e `review` | Quando a sessão principal delega | Contexto próprio, que começa vazio; a sessão recebe só o resultado |
| Hooks do runtime | `safety-net`, `trava-pleno` e oito avisos | Em eventos da sessão: antes e depois de uma ferramenta, ao receber o pedido, ao fim da resposta, na abertura | Nenhum enquanto calados; o aviso é uma linha |
| Hooks do git | `pre-commit`, `commit-msg` e `pre-push` | No commit e no push, seja do agente, seja seu | Nenhum: rodam fora da sessão |
| Verificadores | Os `verificar-*.sh` e o portão de entrega | Por comando, na gravação do grafo e no push | Só a saída do que falhou |
| Medidores | O rodapé, o `medir-consumo.py` e o `medir-mcp.py` | A cada turno, ou por comando | O rodapé fica fora do contexto do modelo |

No opencode, um plugin faz o papel das duas travas; os avisos, o rodapé e os medidores são só do
Claude Code.

### O caminho de uma tarefa

```
pedido
  ├─ classificação, pela tabela de spec/roteamento.md: quantas fases, quanto da
  │  spec ler, qual degrau executa                                          (seção 8)
  ├─ SPECIFY → PLAN → TASKS: o que muda, o que reusar, o grafo em ondas      (seção 8)
  │     └─ a cada gravação do grafo, o verificar-plano.sh confere ciclo, donos e provas
  ├─ IMPLEMENT: cada tarefa no degrau mais barato que a resolve              (seção 9)
  │     └─ o safety-net barra comando destrutivo; a trava-pleno segura a escada
  ├─ verificar: o portão de entrega, num comando só                          (seção 11)
  ├─ revisar, quando a tarefa pagar: o subagente review lê o diff            (seção 9)
  ├─ spec/ atualizada, com a sua aprovação                                   (seção 14)
  └─ commit: o pre-commit e o commit-msg barram material de IA e spec esquecida (seção 10)
```

Tarefa pequena pula as fases do meio: a profundidade é escolhida, não fixa (seção 8).

---

## 5. Instalando em um projeto

### 5.1. Antes de começar

| Requisito | Como conferir | Se faltar |
|---|---|---|
| O kit na raiz da pasta dos projetos | `ls ../spec-kit/COMO-REPLICAR.md`, da raiz do projeto | `git clone https://github.com/bsdesenv/spec-kit.git` na pasta dos projetos. Clonado em outro lugar, `export SPEC_KIT=<caminho>` no perfil do shell |
| `python3` no PATH | `python3 -V` | As travas barram, com o motivo, toda chamada que conferem (o Bash, as ferramentas de arquivo do opencode e o `Agent`) até ele ser instalado. O rodapé de custo e os dois medidores somem calados |
| Claude Code 2.1.295 ou mais novo | `claude --version` | Trava que falha sem decidir (script que não roda, tempo estourado) deixa a chamada passar, em vez de barrar |
| `effortLevel` em `high` no `~/.claude/settings.json` | `grep effortLevel ~/.claude/settings.json` | O roteiro não escreve nas configurações do usuário: ele diz o que pôr. Sem isso a sessão roda no esforço padrão do modelo, e não no que o `roteamento.md` descreve |
| Um repositório git | `git status` | O hook de commit precisa de git |

O agente roda o `conferir-maquina.sh` do kit antes de tudo: sem git, bash ou `python3` 3.8 o roteiro
para, com a mensagem do que instalar, e o resto só avisa.

### 5.2. Escolher o roteiro certo — este passo não se pula

Existem **dois** roteiros, e escolher o errado destrói trabalho. O teste que decide:

```bash
[ -f spec/produto.md ] && echo "JA TEM -> ATUALIZAR.md" || echo "NAO TEM -> COMO-REPLICAR.md"
```

| Resultado | Roteiro | O que ele faz |
|---|---|---|
| Não tem | [`COMO-REPLICAR.md`](COMO-REPLICAR.md) | Escreve a `spec/` do zero, entrevistando você |
| Já tem | [`ATUALIZAR.md`](ATUALIZAR.md) | Traz só as peças novas do kit, sem tocar no conteúdo daquele projeto |

**Nunca rode o `COMO-REPLICAR` num projeto que já tem o ambiente.** Ele sobrescreve o que foi
calibrado para aquele projeto — a auditoria com os comandos reais, as fixtures com os nomes reais,
a `spec/` que descreve aquele produto. Nada disso é versionado no git, então não há como
recuperar. E o sintoma não aparece na hora: aparece semanas depois, quando a auditoria começa a
responder "não se aplica" para tudo.

As palavras que você usa no pedido — "instalar", "refazer", "padronizar" — **não** decidem nada.
Quem decide é o teste acima. Os dois roteiros o rodam no topo e param quando o projeto não é o caso
deles.

### 5.3. O comando

Abra o agente na raiz do projeto e diga, em português:

> Instale o ambiente de IA a partir do projeto spec-kit.

A mesma frase serve para atualizar: o agente roda o teste da seção 5.2 e segue o roteiro que ele
indica, seja qual for a palavra do pedido. Com o kit fora da convenção, diga no pedido onde ele está.

### 5.4. O que vai acontecer (instalação nova)

O roteiro tem nove passos. Você participa dos passos 1 a 5, principalmente:

| Passo | O que acontece | O que você faz |
|---|---|---|
| **1** | O agente investiga o projeto: framework, banco, rotas, comandos de teste e lint, convenção de pastas | Confere a tabela que ele apresenta e corrige o que estiver errado |
| **1B** | Se já existe um `CLAUDE.md` grande, ele é tratado como **a melhor fonte que existe**, não como obstáculo | Confirma o que vira regra, o que vira convenção e o que é resíduo |
| **2** | Resolve o `.gitignore`: a `spec/`, o `.claude/` e a `docs/` não entram no repositório | Escolhe entre o ignore desta máquina e o do time, e aprova o comando |
| **3** | Rascunha o `produto.md` lendo o código: módulos, entidades, perfis | Lê o rascunho e aponta o que ficou errado |
| **4** | Entrevista as lacunas que o código não responde (10 perguntas) | **Responde.** É o passo que decide a qualidade de tudo |
| **5** | Escreve os arquivos da `spec/` | Aprova |
| **6** | Instala a "máquina": skills, subagentes, hooks, verificadores, portão de entrega, MCPs, medidores | Nada, além de conferir |
| **7** | Ativa as travas de commit | Aprova o `git config core.hooksPath spec/_fontes/hooks`, que o agente roda depois de conferir os hooks em uso — e o `npm install` e o `push.followTags`, se o projeto versiona pelo commit |
| **8** | Escreve ou reorganiza o `CLAUDE.md`, enxuto (ele entra em toda chamada de todo agente: a tabela de travas e a medição vão para o `AMBIENTE-IA.md`), e cria o `AGENTS.md` como link para ele | Aprova item a item |
| **9** | Gera `spec/_IAdoc/AMBIENTE-IA.md`, a documentação de boas-vindas daquele projeto | Lê e confere |

Duas coisas que o agente **não** faz sem você: escrever dentro de `.git/`, que ele roda só com a sua
aprovação, depois de conferir os hooks em uso; e apagar material antigo, que espera a verificação
final passar.

### 5.5. Como saber se deu certo

O roteiro traz quinze conferências. As seis que mais pegam problema:

```bash
# 1. Nenhuma lacuna esquecida (não pode achar nada)
grep -rn "<[A-Z_]\{4,\}>\|__FRONT_BUILD_DIRS__" .claude/ .opencode/ spec/ .mcp.json opencode.json

# 2. As travas funcionam (o harness de shell do safety-net pode passar de um minuto)
sh .claude/hooks/safety-net.test.sh
node .opencode/plugins/safety-net.test.mjs
python3 .claude/hooks/aviso-lote.test.py
python3 .claude/hooks/aviso-delegacao.test.py
python3 .claude/hooks/aviso-contexto.test.py
python3 .claude/statusline.test.py
python3 .claude/hooks/aviso-leitura.test.py
python3 .claude/hooks/aviso-plano.test.py
python3 .claude/hooks/aviso-consumo.test.py
python3 .claude/hooks/aviso-kit.test.py
python3 .claude/hooks/aviso-travas.test.py
python3 .claude/hooks/trava-pleno.test.py

# 3. Os executores existem de verdade (a tabela de roteamento promete estes nomes;
#    o explore do opencode não tem arquivo, é declarado no opencode.json),
#    e o embutido que herdaria o modelo caro está negado
ls .claude/agents/ .opencode/agents/
grep -c 'Agent(claude)' .claude/settings.json   # tem que devolver 1

# 4. Nada de IA entrando no git
git status --porcelain

# 5. O inventário não mente
sh spec/_fontes/verificar-inventario.sh

# 6. O portão de entrega fecha verde, e o mecanismo dele passa no próprio teste
sh spec/_fontes/verificar-entrega.test.sh
sh spec/_fontes/verificar-entrega.sh
```

---

## 6. O que aparece no projeto depois da instalação

```
meu-projeto/
├── CLAUDE.md                  # instruções que o agente carrega SEMPRE. ~150 linhas
├── AGENTS.md                  # link simbólico para o CLAUDE.md (o opencode procura este nome)
├── .mcp.json                  # servidores MCP do Claude Code
├── opencode.json              # o equivalente do opencode, com o modelo médio da sessão, o leve do small_model e a compactação
├── spec/                      # a fonte de verdade. NÃO vai para o git
│   ├── produto.md regras.md convencoes.md convencoes-processo.md
│   ├── roteamento.md glossario.md estado.md README.md
│   ├── features/              # uma ficha por feature grande
│   ├── _fontes/               # scripts e modelos: hooks, verificadores, portão de entrega, backup, review
│   └── _IAdoc/AMBIENTE-IA.md  # a documentação de boas-vindas do projeto
├── .claude/                   # tudo do runtime Claude Code. NÃO vai para o git
│   ├── settings.json          # permissões (com os embutidos caros negados), rodapé de custo, hook de segurança
│   ├── skills/                # spec, spec-analyze, consumo, inventário, QA
│   ├── agents/                # mecanico, pleno, navegador, levantamento, review
│   ├── hooks/safety-net.sh    # trava de comando perigoso e de arquivo intocável
│   ├── hooks/aviso-lote.py    # aviso de respostas seguidas com uma ferramenta só
│   ├── hooks/aviso-delegacao.py  # aviso de sessão principal dirigindo Chrome
│   ├── hooks/aviso-contexto.py   # aviso de contexto acima de 120k, no fim da resposta
│   ├── hooks/aviso-leitura.py    # aviso de resultado de leitura acima de 8 KB
│   ├── hooks/aviso-plano.py      # aviso do grafo da feature a cada gravação
│   ├── hooks/aviso-consumo.py    # mede o consumo uma vez por dia e lança o parecer
│   ├── hooks/aviso-kit.py        # aviso de kit com versão nova, na abertura
│   ├── hooks/aviso-travas.py     # aviso de trava desligada, na abertura e no fim da resposta
│   ├── hooks/trava-pleno.py      # trava do pleno sem decisão e do subagente que sobe
│   ├── statusline.py          # rodapé com contexto, custo e esforço da sessão
│   ├── statusline.test.py     # confere as faixas do rodapé
│   └── medir-consumo.py       # medidor de gasto por sessão: composição do custo, saída, preâmbulo e contexto por agente
├── .opencode/                 # o mesmo, do outro runtime
└── docs/plans/                # planos datados. NÃO vai para o git
```

**Por que nada disso vai para o git?** Porque é material de trabalho, não de produto, e porque em
muitos times a política não permite versionar instrução de IA. A consequência é séria: **não há
histórico e não há como recuperar**. Por isso o kit instala o `backup.sh`, e por isso a auditoria
cobra que ele tenha rodado.

A exceção é a `docs/`, que vai sempre no `.gitignore` do time (e não no ignore local): ela é a
pasta que mais recebe arquivo no dia a dia e a que um `git add .` distraído commita inteira.

---

## 7. A pasta `spec/`, arquivo por arquivo

Cada arquivo responde **uma** pergunta. Se você não sabe onde escrever algo, procure a pergunta.

| Arquivo | Responde | Exemplo do que entra |
|---|---|---|
| `produto.md` | O que este sistema **é** | Para quem serve, quais módulos existem, quais entidades e perfis |
| `regras.md` | O que **não** pode ser feito, nunca | "Não alterar a estrutura de tabela por migration: as tabelas existem em produção" — sempre com o porquê |
| `convencoes.md` | **Como** se escreve código aqui | Onde mora cada camada, o que reusar antes de criar, quais comandos de verificação rodar |
| `convencoes-processo.md` | Como se escreve o que **não** é código | Estilo de plano e parecer, onde arquivo novo mora. Lido só na fase de planejamento |
| `roteamento.md` | Quanto processo e qual modelo cada tarefa merece | A tabela de decisão, os nomes dos subagentes, o registro de calibração |
| `glossario.md` | O que cada termo do domínio significa | Principalmente **os pares que se parecem e não são a mesma coisa** |
| `estado.md` | Onde o projeto está agora | Direção atual, decisões tomadas, perguntas em aberto (`Q-001`, `Q-002`…) |
| `features/<nome>.md` | O que esta entrega específica faz | Histórias, critérios de aceite, suposições e o grafo de execução |
| `README.md` | Índice da pasta | Mais a tabela Rosetta, que traduz os nomes do mercado para os nomes daqui |

Duas regras que valem para a pasta inteira:

1. **Ela só vale enquanto for verdade.** Uma `spec/` desatualizada é pior que nenhuma: a IA
   acredita nela.
2. **Regra sem o porquê é contornada.** Toda regra em `regras.md` traz a consequência concreta de
   violá-la. Sem isso vira burocracia, e a primeira pessoa com pressa passa por cima.

---

## 8. O fluxo de trabalho: SPECIFY, PLAN, TASKS, IMPLEMENT

Este é o coração do kit, e mora na skill `spec` ([`spec/SKILL.md`](spec/SKILL.md)).

### As quatro fases

| Fase | Obrigatória? | O que entrega |
|---|---|---|
| **SPECIFY** | Sempre | O que muda (em comportamento, não em arquivo), o que fica **fora** de escopo, e como se prova que funcionou |
| **PLAN** | Só em tarefa grande | Arquitetura, análise de reuso, o que já existe que resolve parte disso |
| **TASKS** | Só em tarefa grande | O grafo em ondas: 1 tarefa = 1 entregável = 1 commit, de 2 a 5 minutos, com dono de arquivo e de contrato |
| **IMPLEMENT** | Sempre | Implementar, testar, verificar, revisar quando pagar, e commitar |

### O grafo de execução

Em tarefa grande, a quebra em tarefas vira um grafo no bloco ` ```plano ` da própria feature. Cada
tarefa declara os arquivos que **só ela escreve**, o contrato que possui ou apenas lê, de que tarefa
depende, o contexto mínimo, a prova observável e o comando de verificação. As ondas saem do grafo:
a onda 1 começa inteira no mesmo turno, até o `limite` de revisão declarado; a onda seguinte só
começa depois de a anterior integrar e verificar.

O `verificar-plano.sh` prova o grafo antes de gastar token: ciclo, dependência inexistente, dois
donos no mesmo arquivo ou contrato, consumidor antes do dono, tarefa sem prova ou AC sem cobertura
saem em vermelho. A validação é determinística e barata; o julgamento de se o `limite` é ambicioso
continua com o usuário.

Uma tarefa do bloco, tirada das fixtures do validador:

```
### T-004 — Criar pedido [pendente]
- refs: AC-001, AC-004
- depende: T-001
- escreve: src/pedidos/criar.ts, src/pedidos/criar.test.ts
- possui: -
- le: ContratoPedido
- contexto: src/types/pedido.ts, src/pedidos/criar.ts
- prova: o pedido criado aparece no relatório
- verifica: npm test -- criar
- executor: pleno
- decidir: a validação do pedido contra o contrato novo
```

| Campo | O que declara | O que o validador reprova |
|---|---|---|
| `refs` | Os critérios de aceite (`AC-xxx`) que a tarefa cobre | AC que nenhuma tarefa cobre |
| `depende` | As tarefas que precisam fechar antes. É daqui que saem as ondas | Ciclo, tarefa inexistente, e dependência sem arquivo nem contrato em comum que não diga o porquê em `motivo_depende` |
| `escreve` | Os arquivos que só ela escreve | Dois donos no mesmo arquivo |
| `possui` e `le` | O contrato que ela define, ou que só lê | Dois donos no mesmo contrato, e quem lê antes de quem define |
| `contexto` | O mínimo que o executor precisa abrir | — |
| `prova` e `verifica` | O que se observa quando fica pronta, e o comando que confere | Tarefa sem prova |
| `executor` e `decidir` | O degrau (seção 9) e, acima do `mecanico`, a decisão que fica com ele | `decidir` vazio em tarefa aberta acima do `mecanico` |

No topo do bloco ficam o `limite` (quantas tarefas a onda abre de uma vez: a capacidade de
revisão), a `justificativa` dele e a `parada` (quando a onda para). A cada gravação da feature, o
hook `aviso-plano` roda o validador e põe no contexto as ondas, ou as falhas.

Na execução, a onda inteira começa no mesmo turno, um subagente por tarefa, até o `limite`. Fora de
`escreve` o subagente não edita, e fora do contrato ele para e reporta. Ele não commita: devolve o
diff e a evidência (comando, saída e código de saída), e a sessão integra, verifica a onda uma vez e
commita tarefa por tarefa, marcando `[concluida]` no bloco. É desse status que a retomada lê, depois
de compactar ou noutra sessão: a linha `retomar` do validador diz de onde seguir. Na segunda falha
de uma tarefa, a onda para, a tarefa sobe de degrau pela regra de 1 strike, e as outras não mexem
no arquivo dela.

### A profundidade é escolhida, não fixa

Este é o primeiro desvio do padrão de mercado. Em vez de rodar as quatro fases sempre, a tarefa é
classificada antes de começar, pela tabela de `spec/roteamento.md`:

| Sinal | Fases |
|---|---|
| 1 arquivo, menos de 30 linhas, já existe algo parecido | SPECIFY + IMPLEMENT |
| 1 a 3 arquivos, padrão conhecido, contrato inalterado | SPECIFY + TASKS + IMPLEMENT |
| Mais de 3 arquivos, ou toca uma regra inviolável, ou muda contrato, ou é debug sem pista | As quatro |
| Muda a direção do produto | As quatro, mais atualizar a `spec/` com sua aprovação |

O critério não é o tamanho aparente, é **quanto ainda precisa ser decidido durante a execução**.

E a mesma classificação decide **quanto da `spec/` vai ser lido**. Abrir a pasta inteira para mover
um botão já gastou mais que a própria correção.

### O que o SPECIFY sempre produz

Mesmo numa tarefa trivial, são três linhas. E duas coisas são obrigatórias de declarar:

- **Suposição (`ASM-xxx`)** — quando o agente preencheu uma lacuna com um palpite razoável. Ele
  não pode fingir que era certeza.
- **Pergunta em aberto (`Q-xxx`)** — quando falta informação que só você tem. Aí ele **pergunta**,
  em vez de adivinhar.

### Onde o trabalho é gravado

São dois destinos, e eles têm papéis diferentes:

| Arquivo | Quando | Natureza |
|---|---|---|
| `docs/plans/<DDMMAA>-<nome>.md` | **Sempre**, antes de perguntar se pode executar. Vale também para parecer, análise e diagnóstico | Histórico. Não se reescreve |
| `spec/features/<nome>.md` | Só em tarefa de 3 ou 4 fases | Estado vivo. Se atualiza até virar `implementada` |

Os dois se apontam: o plano cita a feature, a feature cita o plano.

### Um exemplo pequeno

> **Pedido:** "o botão Cancelar do diálogo de edição está com o texto errado, deveria ser Voltar"

Classificação: 1 arquivo, menos de 30 linhas → SPECIFY + IMPLEMENT, executado pelo subagente
barato. O SPECIFY são três linhas ("troca o rótulo do botão; não mexe no comportamento; prova:
abrir a tela e ver Voltar"). Leitura: só a seção de frontend de `convencoes.md`. Um commit.

### Um exemplo grande

> **Pedido:** "preciso de um relatório novo, com filtro por período e exportação"

Classificação: mais de 3 arquivos e contrato novo → as quatro fases. Nasce a ficha em
`spec/features/`, com histórias e critérios de aceite; o PLAN diz o que reusar; o TASKS quebra em
commits; o IMPLEMENT roda cada um, com revisão antes de fechar. E, ao terminar, a `spec/` precisa
absorver o que passou a existir — o módulo novo entra no `produto.md`.

---

## 9. Quem executa cada tarefa (e por que isso é dinheiro)

Modelos de IA têm tamanhos e preços diferentes. Um modelo leve resolve uma edição mecânica tão
bem quanto o pleno; o pleno é para decisão de arquitetura. O kit declara três degraus — leve,
médio e pleno — e cinco papéis de executor, mais a sessão:

| Papel | Claude Code, degrau | opencode, degrau | Para quê |
|---|---|---|---|
| Executor de tela | `navegador`, leve | `navegador`, leve | Roteiro de tela fechado: navegar, preencher, conferir texto e estado, console e rede. Devolve PASS ou FAIL |
| Levantamento | `levantamento`, leve | `explore`, médio | Só leitura: onde se usa X, listar, contar, extrair fatos, conferir o inventário. Devolve `arquivo:linha` |
| Executor mecânico | `mecanico`, leve | `mecanico`, leve | Tarefa fechada: rename, correção de lint, CRUD a partir de template |
| Executor pleno | `pleno`, médio | `pleno`, forte | 1 a 3 arquivos, padrão conhecido, pode exercer julgamento local |
| Revisor | `review` | `review` | Confere o diff antes do commit, em tarefa grande |
| Sessão | principal, forte | `opencode.json`, médio | Trabalho padrão, decisão e conversa com o usuário |

Três deles pedem ressalva. O `explore` do opencode não tem arquivo em `.opencode/agents/`: é
declarado no `opencode.json`. O `review` não vem da pasta `agents/` do kit: o `instalar-review.sh`
o gera nos dois runtimes, a partir de um corpo só. E o `navegador` só entra onde há MCP de
navegador, nos dois runtimes.

Cada subagente tem **contexto próprio, que começa vazio**. É por isso que delegar economiza: não é
só usar um modelo mais barato, é tirar as idas ao servidor de um contexto grande e pôr num contexto
pequeno.

Os subagentes **embutidos** do Claude Code (`Explore`, `Plan`, `general-purpose` e `claude`) herdam
o modelo da sessão, que é o caro. O kit os nega no `settings.json`, para que a tarefa não caia
neles sem erro nenhum, e o `levantamento` (leitura e contagem, em modelo leve) faz o papel deles.

O **esforço de raciocínio** também é preço. A sessão principal roda em `high`, pelo `effortLevel`
do `~/.claude/settings.json`, e sobe para `xhigh` só em plano, arquitetura e debug não óbvio. O
esforço do executor é fixo no `effort:` do frontmatter, para o `xhigh` do plano não vazar para quem
só executa: `mecanico` e `pleno` em `high`, `levantamento` e `navegador` em `medium`. No opencode a sessão roda no degrau médio, declarado no `model` do `opencode.json`; o `mecanico` e o
`navegador` são o leve e o `pleno` é o topo, e o `small_model` fica no leve. O bloco `compaction` do
mesmo arquivo (`auto`, `prune`, `reserved`) faz o contexto se compactar sozinho quando enche.

**A armadilha mais cara que este kit já produziu:** a tabela de `roteamento.md` nomear um executor
barato que **não existe como arquivo** em `.claude/agents/`. Nada dá erro. O que acontece é que
toda tarefa trivial roda no modelo principal, com a leitura inteira carregada — por semanas, sem
sintoma nenhum além da fatura. Isso passou despercebido em dois projetos.

Por isso, na conferência final: `ls .claude/agents/ .opencode/agents/`. Todo nome prometido na
tabela precisa estar lá, menos o `explore` do opencode, que não tem arquivo e se confere com
`grep explore opencode.json`.

### A escada: quem chama quem

A sessão principal chama qualquer degrau. De dentro de um subagente só se desce: o `pleno` chama o
`mecanico`, para a sobra repetitiva do que ele decidiu, com o arquivo que escreveu como modelo, e o
`levantamento`, para a leitura grande; os outros não chamam ninguém. Subir é decisão da sessão,
pela regra de 1 strike, e o bloqueio de um subagente volta para ela.

A escada tem trava, e não aviso: `.claude/hooks/trava-pleno.py` dispara em `PreToolUse` do `Agent`
e desvia para o `mecanico` o `pleno` cujo prompt não traz a linha `Decidir:`, porque o degrau sai
do que resta decidir, não do tamanho, e tarefa já desenhada é do `mecanico` em qualquer número de
arquivos; o pedido que pedia mesmo decisão volta dele como BLOQUEIO barato. Dentro de subagente,
barra a chamada que não desce. Avisar não serviria, porque o aviso chega depois de a execução no
modelo maior estar paga, e barrar o `pleno` custaria um turno da sessão principal. No opencode, o
plugin leva o `task` ao mesmo script e aplica o desvio nos argumentos, e a descida fica com o
`permission.task` de cada agente. No grafo, o mesmo critério é o campo `decidir:`, que o
`verificar-plano.sh` cobra de toda tarefa aberta acima do `mecanico`.

### Subir de degrau: a regra de 1 strike

Em tarefa sem plano, a sessão abre a execução com uma linha `Executor: <degrau>, motivo: <o que
decide o degrau>`, para a escolha aparecer antes do gasto. Se o degrau escolhido precisar de mais de
uma correção ou de mais de um re-prompt, a tarefa sai dele e sobe: no Claude Code, o leve sobe para
o `pleno`, e o `pleno` volta para a sessão; no opencode, o leve sobe para a sessão, a sessão para o
`pleno`, e o `pleno` decide com o usuário. Fora de um laço de erro óbvio, nunca se troca de modelo
no meio de uma execução.

O freio do laço é o teto de turnos de cada executor, no frontmatter (`maxTurns` no Claude Code,
`steps` no opencode): quem bate no teto devolve o trabalho parcial, e isso conta como a falha da
regra.

---

## 10. As travas: o que o kit bloqueia sozinho

Documento não impede nada. Por isso o kit instala dez hooks no Claude Code (`safety-net`, `aviso-lote`, `aviso-delegacao`, `aviso-contexto`, `aviso-leitura`, `aviso-plano`, `aviso-consumo`, `aviso-kit`, `aviso-travas`, `trava-pleno`) — scripts que rodam automaticamente.

Trava que falha barra: o `safety-net` e a `trava-pleno` sem `python3`, com script que não roda, código de saída inesperado ou tempo estourado barram a chamada com o motivo, no Claude Code pelo `"onFailure": "block"` do hook (Claude Code 2.1.295 ou mais novo) e no opencode pelo plugin. Aviso é o contrário: em falha, cala, porque não é trava. E trava desligada, que não roda e por isso não barra, vira aviso ao usuário: o `aviso-travas` confere, na abertura da sessão e no fim de cada resposta, se a trava de commit está ligada (`core.hooksPath` e o bit de execução dos hooks) e, na abertura, se o opencode do projeto segue na linha 1.x.

### O que roda em cada momento

| Momento | Peça | Tipo | O que faz |
|---|---|---|---|
| Abertura da sessão, e depois de `/clear` | `aviso-consumo` | medição | Mede o consumo uma vez por dia e, quando piora, lança o parecer em segundo plano (seção 13) |
| | `aviso-kit` | aviso ao usuário | Versão nova do kit (seção 16) |
| | `aviso-travas` | aviso ao usuário | Trava de commit desligada, ou opencode fora da linha 1.x |
| Ao receber o pedido | `aviso-contexto` | aviso ao modelo | Contexto acima de 120k: delegar a leitura (seção 13) |
| Antes de um comando de terminal | `safety-net` | **trava** | Barra comando destrutivo e leitura de arquivo intocável (10.1) |
| Antes de chamar um subagente | `trava-pleno` | **trava** | Desvia o `pleno` sem decisão e barra a chamada que sobe (seção 9) |
| Antes de usar o Chrome | `aviso-delegacao` | aviso ao modelo | Tela é do `navegador` (seção 13) |
| Depois de `Bash` ou `Read` | `aviso-leitura` | aviso ao modelo | Resultado acima de 8 KB na sessão principal: delegar ao `levantamento` (seção 13) |
| Depois de gravar um arquivo | `aviso-plano` | aviso ao modelo | Feature com grafo: roda o `verificar-plano.sh` e põe as ondas ou as falhas no contexto (seção 8) |
| Depois de cada lote de ferramentas | `aviso-lote` | aviso ao modelo | A cada cinco respostas seguidas com uma ferramenta só, lembra do lote (seção 13) |
| Ao fim de cada resposta | `aviso-contexto` | aviso ao usuário | Contexto acima de 120k ou de 160k: `/clear` antes da tarefa nova (seção 13) |
| | `aviso-travas` | aviso ao usuário | Trava de commit desligada |
| A cada turno | `statusline.py` | rodapé | Contexto, custo e esforço da sessão, fora do contexto do modelo |
| `git commit` | `pre-commit` e `commit-msg` | **trava** | Material de IA fora do commit, a spec junto e, se o projeto versiona pelo commit, Conventional Commits (10.2 e 10.2B) |
| `git push` | `pre-push` | **trava** | Se o projeto versiona pelo commit: push sem tag na branch de deploy (10.2B) |

O aviso ao modelo entra no contexto e orienta a próxima chamada. O aviso ao usuário aparece só na
tela, e chega quando ele pode agir: na abertura e no fim da resposta, nunca com a tarefa rodando.

### 10.1. `safety-net`: comando perigoso

| Onde | `.claude/hooks/safety-net.sh` e `.opencode/plugins/safety-net.js` |
|---|---|
| Quando roda | Antes de **todo** comando de terminal que o agente tenta executar, e de toda leitura pelas ferramentas nativas do opencode |
| O que faz | Lê o comando e bloqueia o que for destrutivo antes de ele chegar ao shell. E bloqueia leitura de arquivo intocável: confere o caminho contra os `Read(...)` do `permissions.deny` |
| Como se testa | `sh .claude/hooks/safety-net.test.sh` e `node .opencode/plugins/safety-net.test.mjs`. Pedem `git` instalado e a raiz gravável: as fixtures do `git grep` rodam num repositório descartável que o harness cria dentro da raiz e apaga ao sair. O de shell pode passar de um minuto |

Ele existe em dois runtimes porque a mesma proteção precisa valer nos dois. As regras são as
mesmas; o que muda é a ponte com cada programa.

A lista de arquivo intocável (`.env`, `vendor/`, lock file) mora no `permissions.deny` do
`.claude/settings.json`, e a ferramenta nativa do Claude Code obedece a ela sozinha. O Bash não:
`cat .env` passava, muitas vezes sem nem pedir permissão. O `safety-net` lê a mesma lista a cada
chamada e barra quatro coisas, no Bash e no opencode:

- o arquivo que um comando abre (`cat .env`);
- a busca recursiva que passa por um (`grep -rn x backend/` lê o `.env` sem citá-lo). A
  mensagem traz o `--exclude` que resolve;
- a listagem recursiva de uma pasta da lista (`ls -R node_modules`);
- o `git grep` cujo pathspec alcança arquivo rastreado da lista (`git grep x` na raiz lê o lock
  file versionado). Ele não tem operando de caminho, só pathspec, e por isso precisa de regra
  própria: a trava confere os arquivos que ele varreria, a partir do diretório em que roda
  (`cd x &&` e `git -C x`). A mensagem nomeia até cinco deles e traz a exclusão pronta,
  `-- ':!caminho'`, ou somada ao pathspec que já existe. Cuidado com lock file em subpasta:
  `':!package-lock.json'` sozinho não fecha o subdiretório, e o que fecha é
  `':!*package-lock.json'`. `git log -S`, `git show` e `git diff` ficam fora dessa conferência.

Ele barra acidente, não intenção: `php -r` e `python3 -c` que leiam o arquivo passam.

### 10.2. `pre-commit` e `commit-msg`: a spec honesta

| Onde | `spec/_fontes/hooks/pre-commit`, `spec/_fontes/hooks/commit-msg` e `spec/_fontes/hooks/spec-acompanha` |
|---|---|
| Quando roda | A cada `git commit`, em qualquer runtime — e também quando **você** commita na mão |
| O que faz | (1) o `pre-commit` barra material de IA entrando no repositório; (2) o `commit-msg`, pelo `spec-acompanha`, barra commit que toca código descrito pela spec sem o doc certo da `spec/` junto |
| Como se ativa | `git config core.hooksPath spec/_fontes/hooks` |
| Como se desativa | `git config --unset core.hooksPath` |
| Escape | Só da regra 2: a linha `Spec-OK: <motivo>` na mensagem, com 10 caracteres ou mais |

Cada gatilho do bloco `GATILHOS` do `spec-acompanha` diz o prefixo de código, os docs da `spec/`
que o satisfazem e o modo: `A` dispara só com arquivo novo (model, controller, tela), `*` com
qualquer mudança (rotas, policy, dependência). Cada gatilho é conferido contra o doc dele: migration
nova com só o `estado.md` mexido reprova.

"O doc acompanhou" depende de a `spec/` estar no git, e o hook decide sozinho pelo `git ls-files`.
Versionada, o doc tem de estar no stage do mesmo commit. Fora do git, que é o padrão do kit, o doc
tem de ter mudado (mtime) depois do último commit — ainda heurística, mas conferida doc a doc, e
não por qualquer `.md` da pasta.

O escape mora na mensagem, e por isso a regra roda no `commit-msg` e não no `pre-commit`, que roda
antes de a mensagem existir. O motivo fica no `git log`, e `git log --grep '^Spec-OK:'` mostra
cada dispensa: escape que não deixa rastro vira o caminho de sempre. A regra 1 é política e
**não** tem escape.

Depois das regras dele, o pre-commit roda cada arquivo de `spec/_fontes/hooks/pre-commit.d/`, em ordem alfabética: é onde o projeto, ou um módulo dele, põe a trava própria, sem editar o hook do kit. Código diferente de 0 barra o commit; arquivo sem permissão de execução também barra, com a mensagem, porque trava que não roda não é trava. Sem a pasta, nada muda.

As travas de commit são as mais importantes do kit porque o commit é o único ponto por onde todo
mundo passa: os dois runtimes, e a pessoa também. Por isso o `commit-msg` entra em todo projeto,
versione ele pelo commit ou não: sem config do commitlint, só a parte do versionamento sai da
frente.

Antes de ativar, confira se já existe hook em uso (`ls .git/hooks/`), porque `core.hooksPath`
substitui a pasta inteira.

### 10.2B. `commit-msg` e `pre-push`: o versionamento, se o projeto adotar

| Onde | `spec/_fontes/hooks/commit-msg`, `spec/_fontes/hooks/pre-push` |
|---|---|
| Quando entra | O projeto versiona pelo commit: config do commitlint ou tag `v*`. Sem isso o `pre-push` não se instala, a parte do commitlint no `commit-msg` sai da frente, e a checagem 7D fica `PENDENTE` |
| O que faz | O `commit-msg` recusa cabeçalho fora de Conventional Commits, que é o que a ferramenta de release lê para decidir patch, minor ou major. O `pre-push` recusa push direto para a branch de deploy de commit sem tag `v*`. No push da branch de trabalho (`BRANCH_RELEASE`) ele não recusa: se o topo sobe sem release, calcula a versão pelo `--dry-run` e para o push **uma vez por commit**, dizendo qual sairia; no terminal, pergunta se faz a release agora. No mesmo push roda `verificar-inventario.sh` e `verificar-documentacao.sh`, os que existirem, e avisa se divergem. Sincronizar de novo sobe assim mesmo |
| Como se ativa | O mesmo `core.hooksPath` do `pre-commit`, mais `npm install` e `git config push.followTags true` em todo clone novo. O segundo faz todo `git push` levar a tag anotada — inclusive o do botão de sincronizar do VS Code, que sem ele não leva |
| Escape | `--no-verify`, o do próprio git |
| Harness | `sh spec/_fontes/hooks/versionamento.test.sh` |

Quando o deploy entra por PR ou MR, o `pre-push` só pega o atalho; o caminho real é cobrado no CI,
por um check que o kit traz para as duas plataformas com a mesma lógica: `ci/release-github.yml`
(GitHub Actions, em `.github/workflows/`) e `ci/release-gitlab.yml` (job do `.gitlab-ci.yml`). A
lógica mora no arquivo do CI, e não num script da `spec/`, porque a `spec/` não é versionada e o CI
só enxerga o que é. Os dois sinalizam; bloquear o merge pede regra de branch com o check
obrigatório, que é configuração da plataforma.

---

## 11. Os verificadores estáticos

Seis scripts que não bloqueiam nada. Rodam por comando, seu ou do agente, na checklist e na
auditoria, e três deles também sozinhos: o `aviso-plano` roda o do grafo a cada gravação da
feature, e o `pre-push`, nos projetos que versionam pelo commit, roda o de inventário e o de
documentação. Quatro confrontam um tipo de texto com o disco, o quinto confere o grafo da feature
por dentro, e o sexto, o portão de entrega, junta dois deles ao lint e ao formatador num comando
só.

| Script | Pergunta que ele faz | Entra quando |
|---|---|---|
| `verificar-inventario.sh` | Os nomes que a skill de inventário cita existem mesmo? | Quase sempre |
| `verificar-documentacao.sh` | O código que esta página de doc ensina mudou depois dela? | Só se houver documentação fora da `spec/` |
| `verificar-comentarios.sh` | Este comentário virou um artigo dentro do código? | Só nas linguagens com `/** */` e `//` |
| `verificar-template.sh` | Esta expressão de template só funciona no script, e não na tela? | Só se o front tiver template declarativo |
| `verificar-plano.sh` | O grafo da feature tem ciclo, arquivo com dois donos, contrato sem dono ou AC descoberto? | Sempre que houver `spec/features/` com bloco `plano` |
| `verificar-entrega.sh` | O lint, o formatador, o inventário e a documentação estão em ordem, de uma vez? | Quase sempre |

Rodar é simples:

```bash
sh spec/_fontes/verificar-inventario.sh     # sai 1 se achar citação sem lastro
sh spec/_fontes/verificar-plano.sh          # valida o grafo de execução em spec/features/
sh spec/_fontes/verificar.test.sh           # roda as fixtures dos verificadores, incluindo as do grafo
sh spec/_fontes/verificar-entrega.sh        # o fim da tarefa num comando só
sh spec/_fontes/verificar-entrega.test.sh   # o mecanismo do portão, em repositório temporário
```

### O portão de entrega

Rodar cada verificação à mão no fim da tarefa custa de três a cinco idas ao servidor, uma por
comando, com o contexto no maior tamanho. O `verificar-entrega.sh` roda as que o projeto tem num
comando só:

| Etapa | O que roda | Quando falha |
|---|---|---|
| Lint do front | O lint do projeto, só nos arquivos alterados e novos que caem nas pastas e extensões declaradas | O lint sai com erro |
| Formatador do back | O formatador do projeto, só nos arquivos alterados e novos que caem nas pastas e extensões declaradas | Só se o próprio formatador sair com erro: reescrever o arquivo não é falha, e o portão diz quais corrigiu |
| Inventário | `verificar-inventario.sh` | O verificador sai com erro |
| Documentação | `verificar-documentacao.sh` | O verificador sai com erro |

Ele roda **todas** as etapas, sem parar na primeira falha (parar devolveria a ida ao servidor que
ele existe para tirar), imprime só a que falhou (`FALHA  <etapa> (saiu N)`, com o que ela disse) e
fecha com `entrega verde` ou `entrega vermelha`. A suíte de testes e os verificadores de comentário
e de template ficam de fora.

O que é do projeto são seis variáveis no topo do arquivo: `LINT`, `LINT_PASTAS`, `LINT_EXTENSOES`,
`FORMATADOR`, `FORMATADOR_PASTAS` e `FORMATADOR_EXTENSOES`. Vazia, a variável desliga a etapa de
propósito, menos `FORMATADOR_PASTAS`: vazia, ela tira o filtro e o formatador recebe os arquivos de
todas as pastas, as fixtures dos verificadores incluídas, que ele reescreveria. Com o marcador
`<...>` do kit ainda dentro, o portão sai vermelho antes de rodar qualquer coisa, dizendo qual
falta, porque esquecer de preencher não pode virar etapa pulada.

### A regra que vale para toda régua nova

**Régua nova nasce com fixture nos dois sentidos.** Para os verificadores de documentação, de
comentários e de template existe uma pasta em `fixtures/` com arquivos `reprova-*` (que **devem**
ser reprovados) e `passa-*` (que **devem** passar). O `verificar.test.sh` roda todas e confere.
O portão tem harness próprio, o `verificar-entrega.test.sh`: roda num repositório temporário, com
as etapas trocadas por stubs, e prova o mecanismo (o que o portão pega e o que deixa passar), não
que as pastas e os comandos preenchidos são os do projeto. Isso só se prova rodando o portão de
verdade.

Por que os dois sentidos: uma régua que só testa o que pega vira alarme falso e acaba desligada;
uma que só testa o que ignora deixa de pegar e vira decoração. No projeto de origem, os dois
primeiros verificadores nasceram sem fixture e precisaram de quatro correções no mesmo dia.

### Por que "peça sem alvo não se instala"

Um verificador que não tem o que verificar não reprova nada e **dá sensação de cobertura**. Isso é
pior que a ausência declarada: você acha que está protegido e não está. A mesma lógica vale para
skill que descreve um procedimento impossível e para checagem de auditoria sobre pasta que não
existe. Quando a peça não se aplica, a resposta certa é "não se aplica", dito em três palavras.

---

## 12. A auditoria `spec-analyze`

É uma skill instalada em `.claude/skills/spec-analyze/`, e você a chama quando quer saber se a
`spec/` ainda é verdade:

- antes de fechar uma feature;
- ao voltar a um projeto parado;
- quando desconfiar que a documentação envelheceu.

Ela roda uma bateria de checagens de shell — de verdade, executando os comandos, nunca respondendo
de memória — comparando a `spec/` com duas coisas: **o código que existe** e **ela mesma**.

Exemplos do que ela pega:

| Checagem | O que acha |
|---|---|
| Entidades | Uma tabela no banco que o `produto.md` não menciona |
| Rotas e módulos | Uma tela que existe e não está listada em lugar nenhum |
| Inventário | Um nome listado que não existe mais no disco |
| Perguntas | Uma pergunta marcada como aberta que já foi respondida há meses |
| Backup | Se o `backup.sh` rodou recentemente |
| Documentação | Página de doc mais velha que o código que ela cobre |

**Ela só reporta. Nunca corrige.** Uma auditoria que edita sozinha destrói a única garantia que a
`spec/` oferece, que é ter passado por aprovação humana. Toda divergência vira o ciclo de sempre:
detectar, perguntar, obter aprovação, atualizar.

Diferença para o `commit-msg`: o hook confere se o **doc certo** acompanhou o commit e pega
esquecimento grosseiro; a auditoria compara **conteúdo** e pega o que passa por baixo dele.

---

## 13. Custo: por que cada conversa custa dinheiro

Esta é a parte do kit que mais se paga, e a que menos se parece com engenharia.

### O mecanismo, em três frases

1. Cada vez que o agente fala com o servidor, **todo o contexto é lido de novo** — a conversa
   inteira, os arquivos que ele abriu, as instruções.
2. O contexto **só cresce** durante a sessão.
3. Logo, a conta tem três partes: o contexto relido a cada ida, o que se grava de novo no cache e
   a saída. A releitura é o **número de idas ao servidor multiplicado pelo tamanho do contexto**, e
   cresce com o **quadrado** do número de chamadas. Quanto cada parte pesa muda com o jeito de
   trabalhar, como mostram as duas medições abaixo.

### Os números que sustentam isso

Medição real de 01/09/2026, antes das regras abaixo, sobre 64 sessões de 20 dias úteis do projeto
de origem, lendo os campos de uso de cada chamada — não estimativa:

| Medida | Valor |
|---|---|
| Contexto lido | 3,47 bilhões de tokens, em 14.248 chamadas |
| Contexto médio por chamada | 243k (pico de 766k) |
| Respostas que usaram **uma só** ferramenta | 92,5% |
| Parte da conta que é releitura | 78% |
| Custo equivalente | ≈ US$ 2.082 |

Uma única sessão de 1.034 chamadas custou 12,8% do gasto de 20 dias.

**O regime mudou em 07/10/2026.** Com as regras abaixo, os limites mecânicos (auto-compact perto de
200k, saída de `Bash` cortada em 15000 caracteres, embutidos negados) e a delegação por subagente,
a mesma conta ficou assim:

| Medida | 01/09/2026 | 07/10/2026 |
|---|---|---|
| Custo por chamada | referência | 2,7× menor |
| Contexto médio por chamada | 243k | 70k |
| Releitura de contexto | 78% da conta | 36% |
| Gravação de cache | não separada | 29% |
| Saída | 12% | 35% |

Em 07/10 a gravação está contada a 1,25×. O medidor cobra a gravação de cache de 1 hora a 2×, e com
isso a linha `COMPOSICAO DO CUSTO` mostra 22% de releitura, 40% de gravação e 38% de saída. Com a
sessão curta, a conta deixou de ser quase toda releitura. Três achados reescreveram a regra 7 e
encurtaram o resto:

- **O preâmbulo virou a peça maior.** 45,7k na primeira chamada da sessão principal (mediana, linha
  `PREAMBULO`), pagos em toda chamada e gravados de novo em toda sessão e em todo subagente. Por isso
  o `CLAUDE.md` guarda só o que muda decisão: no projeto de origem foi de 18 para 13 KB, uns 1,4k
  tokens a menos por chamada, em todo agente. A tabela de travas e a medição moram no
  `AMBIENTE-IA.md`, seções 3.7 e 3.10.
- **A saída é quase toda raciocínio.** Na sessão principal, 8,5M tokens gravados contra 2,5M
  escritos. A alavanca é o esforço da sessão, não o tamanho da resposta: `high` como padrão, `xhigh`
  para plano, arquitetura e debug não óbvio.
- **O transcript de subagente grava o `usage` parcial do streaming.** No modelo médio, 4,4k tokens
  de saída gravados contra ~69k escritos. O medidor conta a saída de cada resposta pelo maior entre
  o gravado e o escrito, a 3,6 caracteres por token, e a linha `SAIDA` separa a saída por agente.

### As sete regras, em ordem de impacto

Elas ficam na seção **Operação barata** do `CLAUDE.md` (modelo em
[`spec/templates/operacao-barata.md`](spec/templates/operacao-barata.md)), e não numa skill, porque
regra que decide **como** cada chamada é feita precisa estar carregada antes da primeira chamada.

1. **Lote.** Comandos que não dependem um do outro vão na mesma resposta. Três `grep` e um `cat`
   que não se esperam são **uma** ida ao servidor, não quatro.
2. **Uma tarefa, uma sessão.** Terminou, `/clear`. Seis sessões curtas custam um quarto de uma
   longa fazendo o mesmo trabalho.
3. **Só o que vai ser lido.** `sed -n '120,190p'` em vez de abrir o arquivo inteiro; `--stat` antes
   do diff completo. É a maior fatia isolada do contexto. Leitura de mais de 8 KB na sessão principal é
   do `levantamento`.
4. **Um blob por vez.** O conteúdo de um arquivo entra no contexto uma vez só. Nada de reler o
   arquivo depois de editar para conferir.
5. **Orçamento de tela.** Roteiro de tela é do `navegador`. Um screenshot por verificação, e só
   quando o que se quer ver é visual. Cada um pesa ~1,4k tokens **e fica no contexto até o fim da
   sessão**.
6. **Delegar é o padrão.** A sessão principal decide e confere: tela vai para o `navegador`, leitura
   e contagem para o `levantamento`, edição fechada para o `mecanico`, julgamento local para o
   `pleno`. Os embutidos `Explore`, `Plan`, `general-purpose` e `claude` herdam o modelo caro e
   ficam negados.
7. **O preâmbulo pesa.** Toda chamada paga o preâmbulo inteiro, e toda sessão nova o grava de novo.
   O `CLAUDE.md` entra em todo agente, então guarda só o que muda decisão: o que não muda mora na
   `spec/`. As ferramentas dos MCPs entram adiadas, só pelo nome, e desligá-los quase nunca
   compensa: medir antes com `medir-mcp.py`.

### Os três medidores

| Medidor | Comando | Responde |
|---|---|---|
| Rodapé de sessão | automático, a cada turno | Quanto contexto esta sessão já tem e quanto custou. Verde até 120k, amarelo até 160k, **vermelho acima** (60% e 80% da janela de compactação) — vermelho quer dizer limpar antes da próxima tarefa |
| Consumo | `python3 .claude/medir-consumo.py --dias 14` | Quanto foi gasto de verdade, lendo os transcripts das sessões, comparado com a linha de base. As linhas que ele imprime estão logo abaixo |
| Preâmbulo de MCP | `python3 .claude/medir-mcp.py` | Quanto cada servidor MCP cobra em **toda** chamada, faça ele algo ou não |

O que o `medir-consumo.py` imprime, além do total:

- `COMPOSICAO DO CUSTO`: releitura, gravação e saída;
- `SAIDA`: a saída separada por agente, a principal e cada tipo de subagente;
- `PREAMBULO`: o fixo da primeira chamada de cada transcript;
- `CONTEXTO por agente`: média e p90 do contexto, transcripts e chamadas por transcript, a
  principal e cada tipo de subagente;
- `RACIOCINIO`, `GRAVACAO`, `ERROS` e `CUSTO POR ENTREGA`, que abrem a conta pelo que decide: o
  raciocínio da sessão principal por esforço, a regravação de cache por causa, o erro por classe e
  o custo por commit de entrega;
- a comparação com a linha de base, que guarda também a saída média;
- com `--dias`, o `RETRABALHO antes do kit`: o retrabalho da janela de mesmo tamanho que termina no
  commit do kit, tirado de `--kit COMMIT` ou da primeira linha de `.claude/consumo-kit` (dado do
  projeto, que a atualização do kit não sobrescreve). Sem os dois, a linha não sai.

Por que a medição importa mais que a regra: **regra de economia sem número na tela envelhece em
duas semanas.** No projeto de origem, sessões chegando a 766k passaram vinte dias sem ninguém
perceber, porque o sintoma não aparece em log — aparece na fatura.

A regra do lote tem, além do número, um aviso dentro da sessão. Lida em todo turno, ela não pegou:
96,3% das respostas seguiam com uma ferramenta só. Lote não deixa nada no disco para verificador
conferir, então a única trava possível é o hook `PostToolBatch` do Claude Code, que dispara uma
vez por resposta: `.claude/hooks/aviso-lote.py` conta as respostas seguidas com uma chamada e, a
cada cinco, põe uma linha no contexto. Avisa e nunca bloqueia, porque resposta de uma chamada é
legítima quando a próxima depende do resultado. No opencode não existe: o plugin não recebe o id
da resposta, e agrupar chamada por tempo erraria.

Três outros avisos completam o controle de contexto: `.claude/hooks/aviso-contexto.py` dispara quando a
sessão passa de 120k (amarelo) ou 160k (vermelho): no `Stop`, ao fim de cada resposta, avisa o
usuário para dar `/clear` em tarefa nova e diz quanto uma pausa acima de 60 min regrava, porque é
ali que ele escolhe o próximo pedido; no `UserPromptSubmit`, só manda o modelo delegar a leitura,
porque o aviso ao usuário com a tarefa já rodando chegava tarde demais para mudar algo. E
`.claude/hooks/aviso-delegacao.py` dispara em `PreToolUse` quando a sessão principal usa o Chrome
— padrão é o subagente `navegador` com roteiro fechado. O terceiro,
`.claude/hooks/aviso-leitura.py`, monitora resultado de `Bash` e `Read` acima de 8 KB na sessão
principal e sugere delegar para `levantamento`.

O consumo também se vigia sozinho. O `.claude/hooks/aviso-consumo.py` roda ao abrir a sessão, uma vez por dia: mede pelo `medir-consumo.py` e compara com a linha de base. A cada 7 dias, ou antes quando custo por chamada, contexto, saída, preâmbulo, erros por chamada ou retrabalho medido pelo git pioram além dos limiares do topo do script, ele lança o `pleno` em segundo plano pela skill `consumo`. O parecer confere se as melhorias anteriores funcionaram e propõe até cinco novas, cada uma com evidência, mudança, economia, risco à qualidade e o indicador que mostra se a qualidade piorou. Economia que piora erros ou retrabalho é recusada, e nada muda sem aprovação.

O degrau do executor tem trava, e não aviso: a `trava-pleno`, descrita na
[seção 9](#a-escada-quem-chama-quem) junto com a escada que ela segura.

### O que **não** funciona (já foi tentado)

- **Enxugar o `CLAUDE.md` antes de encurtar as sessões.** Com o contexto médio em 243k, o preâmbulo
  fixo era 35k, e cortar 1 KB devolvia 0,1% da conta. Com as sessões curtas (70k), o preâmbulo
  virou a peça maior e enxugar passou a pagar. A ordem importa: primeiro a sessão curta, depois o
  arquivo curto, tirando o que não muda decisão, nunca a regra.
- **Pedir "seja conciso".** Em 01/09 a saída era 12% da conta; em 07/10, 35%, e quase toda
  raciocínio, que o texto da resposta não mostra. A alavanca é o esforço da sessão, não o tamanho
  da resposta.
- **Desligar MCP para economizar.** Parece óbvio e quase nunca vale: no projeto de origem os três
  servidores somavam 10,2k de um preâmbulo de 35k a 208k, e em 07/10/2026 as ferramentas dos MCPs
  já entravam adiadas, só pelo nome. Meça com `medir-mcp.py` **antes**.
- **Negar ferramenta embutida ou skill no `permissions.deny` para encurtar o preâmbulo.** Testado
  em 07/10/2026: ferramenta embutida e `Skill(...)` negadas continuam na lista que o modelo recebe.
  Saem dela só o `Agent(...)` e o servidor MCP negado inteiro (`mcp__<servidor>`), e este encurta
  de fato: conector sem uso leva junto ferramentas que entram com o schema inteiro.

---

## 14. Manter a `spec/` verdadeira

Uma spec desatualizada é pior que nenhuma. Por isso a skill `spec` termina toda tarefa percorrendo
duas listas de gatilhos — e a segunda é a que sempre escapa.

**Gatilhos de contradição** — a tarefa tornou falso algo que a spec afirma:

- contradiz algo em `produto.md`, `regras.md` ou `convencoes.md`;
- responde uma pergunta que estava aberta em `estado.md`;
- confirma ou invalida uma suposição registrada;
- muda o sentido de um termo do `glossario.md`.

**Gatilhos de omissão** — a tarefa criou algo que a spec não descreve:

| Criou | Atualizar |
|---|---|
| Entidade, tabela ou coluna nova | `produto.md`, e o inventário |
| Módulo, tela, rota ou endpoint novo | `produto.md` |
| Perfil ou permissão nova | `produto.md` e `regras.md` |
| Termo de domínio novo | `glossario.md` |
| Comando novo de build, lint ou teste | `convencoes.md` |
| Decisão que sobreviva à tarefa | `estado.md` |

**Omissão é tão grave quanto contradição.** Uma spec que descreve 8 entidades num sistema que tem 9
não está incompleta: está **errada**, porque afirma implicitamente que são 8.

A pergunta que pega o que escapa: *"o que existe no sistema depois desta tarefa que não existia
antes, e a `spec/` não menciona?"*

E o ciclo é sempre o mesmo: **detectar, perguntar, obter aprovação, atualizar.** O agente nunca
atualiza a `spec/` por conta própria, e nunca deixa de atualizar depois de aprovado.

---

## 15. Template contra instância (a regra que evita o desastre)

A fronteira do kit não é *genérico contra específico*. É **template contra instância**.

- **Template** é o esqueleto que mora aqui no kit, com lacunas escritas como `<ASSIM>`.
- **Instância** é o mesmo arquivo já preenchido com a realidade de um projeto.

| No kit | No projeto |
|---|---|
| `spec/templates/produto.md` | `spec/produto.md` |
| `spec/templates/inventario.md` | `.claude/skills/<projeto>/SKILL.md` mais duas referências |
| `claude/agents/mecanico.md` `pleno.md` `levantamento.md` e `navegador.md` (condicional: só com MCP de navegador e skill de QA) | `.claude/agents/`, com o modelo preenchido |
| `verificar-inventario.sh` | `spec/_fontes/verificar-inventario.sh`, com os caminhos do stack |
| `verificar-entrega.sh` | `spec/_fontes/verificar-entrega.sh`, com o lint, as pastas e extensões do front e o formatador do back no bloco do topo |
| `claude/hooks/safety-net.fixtures.txt` | `.claude/hooks/safety-net.fixtures.txt`, com os nomes reais de tabela, branch e container. O bloco `{REPO}` do `git grep` é a exceção: não leva nome do projeto e se copia como veio |
| `mcp/mcp.json` | `.mcp.json`, com os caminhos reais |

Algumas peças são **cópia direta**, porque valem iguais em todo projeto: a skill `spec`, o
`instalar-review.sh`, o `verificar.test.sh`, o `verificar-entrega.test.sh` e quatro das cinco
memórias.

**Instância nunca se sobrescreve.** É por isso que existem dois roteiros, e é o erro que o
`ATUALIZAR.md` existe para evitar.

### E a contrapartida: quem se acomoda é o kit

Na hora de instalar, **a estrutura do projeto manda**. Convenção de nome, organização de pastas,
jeito de fazer: são os do projeto. O kit chega como hóspede e preenche as lacunas com o que achou
lá. Fora de `spec/`, `.claude/` e `docs/plans/`, que são o contrato do próprio ambiente, nenhum
caminho do kit é obrigatório.

Se em algum momento parecer que o projeto é que deveria se mexer para caber no kit, a leitura está
invertida.

---

## 16. Atualizando um projeto que já tem o ambiente

O kit muda com o tempo, e as cópias instaladas nos projetos **não se atualizam sozinhas**. Quem
avisa que há o que trazer é o `aviso-kit`, na abertura da sessão, quando sai versão nova do kit.
Para trazer, o roteiro é o [`ATUALIZAR.md`](ATUALIZAR.md).

Ele tem sete passos, e a ordem importa:

| Passo | O que faz |
|---|---|
| **1** | **Backup antes de qualquer coisa.** `bash "$K/backup.sh"`, o do kit e não o do projeto, que pode estar com o `CAMADA` vazio e levar só a memória. Nada aqui é versionado, então o tar é o único caminho de volta |
| **2** | Reconhece o projeto de novo e diagnostica: o `atualizar.py` diz o estado de cada cópia direta, e o roteiro lista as instâncias que entraram no kit depois da instalação |
| **3** | `atualizar.py --aplicar`: traz as cópias diretas que ficaram para trás ou que faltam, e nunca toca na que o projeto editou |
| **4** | Porta **à mão** o que é instância, conferindo antes se a seção já existe (projeto atualizado duas vezes não pode ganhar a mesma seção duplicada) |
| **5** | Confere o `AGENTS.md` |
| **6** | Roda tudo: os harness, os verificadores, o portão de entrega, a auditoria |
| **7** | Relata o que mudou e onde está o backup. **Só apague o tar depois que o passo 6 passar inteiro** |

O erro que este roteiro existe para evitar: rodar `cp` do kit por cima de uma instância. Parece
eficiente — são dez arquivos, o `cp` é uma linha, o resultado parece igual. O que se perde é a
auditoria calibrada, as fixtures com os nomes reais e a `spec/` inteira daquele produto.

### O mecanismo: manifesto, histórico e versão

**O manifesto.** O `maquina.json` lista as cópias diretas: de onde cada uma sai no kit (`origem`),
para onde vai no projeto (`destino`) e quatro marcas. O `sinal` diz o que o projeto precisa ter
para a peça valer (`.claude/`, `.opencode/`, `spec/_fontes/`); o `grupo` junta as peças que só
funcionam juntas, como um harness e o que ele testa, e que por isso atualizam juntas ou nenhuma; o
`opcional` liga a peça a um módulo que a instalação pode deixar de fora (custo, guarda, release); e
o `core` marca trava, validador ou receita, que não aceita adaptação local. O `COMO-REPLICAR` e o
`ATUALIZAR` apontam para ele, sem lista própria.

**O estado de cada peça sai do histórico, não de uma versão gravada.** O `atualizar.py` compara a
cópia do projeto com todas as versões da origem no git do kit:

| Estado | Quer dizer | O que acontece |
|---|---|---|
| `ok` | Igual à origem atual | Nada |
| `modo` | Igual, mas sem o bit de execução | O `--aplicar` corrige |
| `defasada` | Igual a uma versão antiga da origem | O `--aplicar` troca. Nada se perde: o git do kit guarda a versão que sai |
| `falta` | Não existe, e o sinal vale neste projeto | O `--aplicar` copia |
| `editada` | Diferente de toda versão da origem: alguém a mudou no projeto | Fica para a mão, e o grupo dela para inteiro |
| `adaptada` | Editada de propósito e registrada com `--portada`, e o kit não mexeu na origem desde então | Conta como `ok` |
| `merge` | Adaptada cuja origem o kit mudou | O `--aplicar` faz o merge de três vias; só conflito vai para a mão |
| `fork` | Adaptação registrada em peça `core` | O grupo para até a mudança ir para o kit e o `--trocar` trazer a cópia dele |
| `fora` | O sinal não vale (outro runtime, sem hooks de commit) | Não entra |
| `sobra` | Arquivo numa pasta de cópia direta que a origem não tem mais | Sai à mão |

Como o reconhecimento é pelo histórico, atualiza também o projeto que nunca gravou versão, e a
edição local nunca é sobrescrita. Pelo mesmo motivo, com o kit sujo em peça do manifesto, o
`--aplicar`, o `--portada` e o `--trocar` recusam: cópia sem commit não bate com versão nenhuma e
viraria `editada` no projeto.

**A versão.** Cada versão do kit é uma tag e uma seção do [`CHANGELOG.md`](CHANGELOG.md). Quando
todas as cópias diretas ficam em dia, o `atualizar.py` grava a versão em `spec/_fontes/kit.json`, o
mesmo arquivo que guarda as respostas da instalação (runtimes e opcionais) e as adaptações
registradas. Com pendência, fica gravada a anterior: o arquivo diz o que o projeto tem, não o que
tentou ter. É dessa versão que o `aviso-kit` parte para dizer que há tag mais nova.

---

## 17. Levar o kit para outra máquina

O kit é um clone: clonar na raiz da pasta dos projetos e pronto. Mas **três pontos são da máquina,
não do kit**, e um deles falha em silêncio:

| Ponto | O que fazer | Se esquecer |
|---|---|---|
| Onde está o kit | Clonar na raiz da pasta dos projetos; em outro lugar, `export SPEC_KIT=<caminho>` no perfil do shell | Os blocos de comando dos roteiros não acham o kit e param dizendo isso. Falha barulhenta, que é a boa |
| `python3` no PATH | `python3 -V` | As travas barram toda chamada que conferem, com o motivo, até instalar. O rodapé de custo e os medidores somem calados, por design |
| `effortLevel` no `~/.claude/settings.json` | `"effortLevel": "high"`, uma vez por máquina | A sessão roda no esforço padrão do modelo, e não no `high` que o `roteamento.md` descreve. Nada quebra e ninguém vê: o custo da sessão sai de um esforço que a spec não diz |

E uma coisa que **envelhece** em vez de mudar de máquina: a tabela de preços por milhão de tokens
dentro de `statusline.py` e `medir-consumo.py`. Preço errado não quebra nada — só faz o valor em
dólar sair torto; as contagens de token continuam certas.

---

## 18. Alterar o kit sem quebrar os projetos

### A regra que sustenta tudo

**Nada com nome de projeto entra aqui.** Nem nome de sistema, nem de entidade, nem de método, nem
de tabela, nem dado pessoal. O que é específico de um projeto vira lacuna a preencher na
instalação. Laravel e Quasar podem aparecer: são o alvo do kit, não um projeto.

Quem segura a regra é a trava de genérico, o `verificar-generico.sh`, que só existe no kit: roda no
commit, pelos hooks de `.githooks/`, e no CI, a cada push. Ela acusa e-mail e pasta pessoal sem
precisar de lista, e os nomes de uma lista local, que fica fora do repositório. Como ligar os hooks e
preencher a lista está no [`LEIA-ME.md`](LEIA-ME.md#a-trava-de-genérico).

### Ao acrescentar uma peça nova

1. Se for uma régua (verificador, hook), ela **nasce com fixture nos dois sentidos**.
2. Registre, no mesmo commit, por onde ela chega aos projetos: cópia direta no `maquina.json`, que
   o `atualizar.py` lê; instância na lista do passo 2 e na tabela do passo 4 do `ATUALIZAR.md`; e,
   se for hook, a fiação no `claude/settings.json`, que o `atualizar.py` cobra. **Peça nova sem esse
   registro nunca chega aos projetos que já existem**, porque a atualização não sabe que ela existe.
3. Prove aqui antes de propagar: `sh testar.sh` roda todos os harnesses, o mesmo que o CI roda a
   cada push. O resto do que vale para quem mantém o kit, com a avaliação do agente, está no
   [`LEIA-ME.md`](LEIA-ME.md#ao-alterar-o-kit).
4. Propague projeto a projeto, pelo `ATUALIZAR.md`, quando fizer sentido para cada um — nunca
   sincronizando dez de uma vez, e **nunca** pelo `COMO-REPLICAR`.

---

## 19. Problemas comuns

| Sintoma | Causa provável | Como resolver |
|---|---|---|
| O agente não acha o kit pela frase | O kit não está na raiz da pasta dos projetos | Clone-o lá, ou diga no pedido onde ele está; para os blocos dos roteiros, `export SPEC_KIT=<caminho>` |
| O rodapé de contexto e custo não aparece | Falta `python3`, ou o bloco `statusLine` não está no `settings.json` | `python3 -V`, e teste com `echo '{"model":{"display_name":"x"},"transcript_path":""}' \| python3 .claude/statusline.py` |
| O `pre-commit` ou o `commit-msg` não bloqueia nada | O hook não foi ativado | `git config core.hooksPath spec/_fontes/hooks` |
| O `commit-msg` bloqueia um commit legítimo pela spec | O gatilho não sabe se a spec já descreve o que mudou | `git commit -m "..." -m "Spec-OK: <motivo>"` — mas confira antes se a spec realmente não precisava mudar |
| O `commit-msg` reclama da spec toda vez | Gatilho largo demais | Ajuste `GATILHOS` no `spec-acompanha`, ou troque o modo de `*` para `A` |
| Outros hooks do projeto pararam de funcionar | `core.hooksPath` substitui `.git/hooks/` inteiro | Mova os hooks antigos para `spec/_fontes/hooks/` |
| Todo commit é recusado com "Rode: npm install" | Clone novo, num projeto que versiona pelo commit | `npm install` |
| O check de release fica vermelho no PR ou MR | O commit do topo não tem tag `v*`, ou a tag subiu depois dele | Rodar o release e `git push --follow-tags`; se a tag já subiu, rodar o job de novo |
| O push pelo botão do editor subiu o commit e não a tag | `push.followTags` desligado: o sincronizar do VS Code só leva tag com `git.followTagsWhenSync` | `git config push.followTags true`, e um `git push --follow-tags` para a tag que ficou |
| O `spec-analyze` reporta "não se aplica" em tudo | Alguém rodou o `COMO-REPLICAR` por cima de um ambiente existente | Restaure do backup e use o `ATUALIZAR.md` |
| O agente ignora a `spec/` e pergunta o básico | A entrevista do passo 4 ficou rasa | Volte ao `produto.md` e ao `estado.md` e preencha o que ficou vago |
| Toda tarefa pequena parece cara | Os arquivos dos subagentes não existem | `ls .claude/agents/ .opencode/agents/` e compare com a tabela de `roteamento.md` |
| Uma tarefa rodou num subagente embutido, no modelo caro | `Agent(claude)`, ou outro embutido, fora do `deny` do `settings.json` | `grep -c 'Agent(claude)' .claude/settings.json` tem que devolver 1; se não, acrescente ao `deny`, ao lado de `Explore`, `Plan` e `general-purpose` |
| O portão sai vermelho com `instancia incompleta` | O bloco de variáveis do `verificar-entrega.sh` ainda tem o marcador `<...>` do kit | Preencha a variável que a mensagem nomeia, no topo do arquivo; para desligar uma etapa, deixe a variável vazia de propósito |
| O `CLAUDE.md` aparece duas vezes no contexto do opencode | A linha `"instructions"` no `opencode.json` | Remova a linha: o opencode já lê `AGENTS.md` e `CLAUDE.md` sozinho |
| A auditoria acusa nomes que existem | O inventário comprime famílias (`foo_*`) em vez de listar um por linha | Liste cada nome por extenso, uma por linha |
| Material de IA apareceu no `git status` | O ignore não cobre, ou o arquivo já estava rastreado | Confira com `git check-ignore -v <caminho>` e `git ls-files docs/` |

---

## 20. Mapa de arquivos do kit

```
README.md                   # a porta de entrada: instalar e usar
DOCUMENTACAO.md             # este arquivo
LEIA-ME.md                  # a visão de dentro: decisões, fronteiras, o que mudar com cuidado
COMO-REPLICAR.md            # roteiro de INSTALAÇÃO (projeto que nunca teve)
ATUALIZAR.md                # roteiro de ATUALIZAÇÃO (projeto que já tem)
CHANGELOG.md                # uma seção por versão; cada versão é uma tag

maquina.json                # o manifesto das cópias diretas
atualizar.py                # a parte mecânica das duas portas: diagnostica e traz as cópias diretas
atualizar.test.py           # o harness dele

skills/ambiente-ia/SKILL.md # o roteador: acha o kit, confere se o projeto tem o ambiente e escolhe o roteiro
conferir-maquina.sh         # o primeiro comando dos roteiros: git, bash, python3 e o runtime

spec/
├── SKILL.md                # o pipeline: SPECIFY, PLAN, TASKS, IMPLEMENT
├── analyze/SKILL.md        # a auditoria de consistência
└── templates/              # os esqueletos da spec/, das skills e dos agentes

claude/                     # o lado Claude Code: settings, agentes, os dez hooks, rodapé e medidores
opencode/                   # o lado opencode: agentes, plugin, package.json
mcp/                        # os dois arquivos de configuração de MCP
hooks/pre-commit            # material de IA fora do commit
hooks/commit-msg            # a spec junto (spec-acompanha) e Conventional Commits, se o projeto versiona
hooks/spec-acompanha        # gatilhos da spec, chamado pelo commit-msg
hooks/pre-push              # push sem tag na branch de deploy; aviso de release e de doc na de trabalho
hooks/versionamento.test.sh # harness dos de cima
ci/                         # o check de release no PR (GitHub) ou MR (GitLab)
memory/                     # as memórias do runtime, mais o índice

verificar-inventario.sh     # nome citado contra o disco
verificar-plano.sh          # grafo da feature: ondas, donos, contratos e cobertura de AC
verificar-documentacao.sh   # doc contra o código
verificar-comentarios.sh    # comentário que virou artigo
verificar-template.sh       # expressão de template que só funciona no script
verificar.test.sh           # o harness dos verificadores estáticos e do grafo
fixtures/                   # as fixtures do harness, uma pasta por verificador
verificar-entrega.sh        # o portão de entrega: lint, formatador, inventário e documentação num comando
verificar-entrega.test.sh   # o harness do portão, em repositório temporário

instalar-review.sh          # regenera o agente review nos dois runtimes
backup.sh                   # empacota a camada de IA fora do repositório

testar.sh                   # todos os harnesses do kit, o mesmo que o CI roda a cada push
instalacao.test.sh          # a porta de instalação provada sem o agente: o Passo 6 num projeto de fixture
verificar-generico.sh       # a trava de genérico, só do kit: nada de outro projeto nem dado pessoal
verificar-generico.permitidos  # as exceções da trava, cada uma com o porquê
.githooks/                  # os hooks do próprio kit, que chamam a trava no commit
avaliacao/                  # o agente em tarefas repetíveis, para mudança que mexe na instrução
docs/plans/                 # os planos do próprio kit
```

### Onde continuar

| Quero | Leia |
|---|---|
| Instalar em um projeto | [`COMO-REPLICAR.md`](COMO-REPLICAR.md) |
| Atualizar um projeto | [`ATUALIZAR.md`](ATUALIZAR.md) |
| Entender as decisões de dentro do kit | [`LEIA-ME.md`](LEIA-ME.md) |
| Ver o pipeline em detalhe | [`spec/SKILL.md`](spec/SKILL.md) |
| Ver as checagens da auditoria | [`spec/analyze/SKILL.md`](spec/analyze/SKILL.md) |
| Ver as regras de custo, com os números | [`spec/templates/operacao-barata.md`](spec/templates/operacao-barata.md) |
| Ver como se decide a profundidade | [`spec/templates/roteamento.md`](spec/templates/roteamento.md) |
