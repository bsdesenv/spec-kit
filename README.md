# spec-kit

**A IA trabalhando no seu projeto como alguém da casa.** O spec-kit dá ao Claude Code e ao
OpenCode as regras do seu projeto, o contexto certo e um processo do tamanho de cada tarefa. E põe
travas que barram o erro antes de ele custar.

[![testar](https://github.com/bsdesenv/spec-kit/actions/workflows/testar.yml/badge.svg)](https://github.com/bsdesenv/spec-kit/actions/workflows/testar.yml)
[![npm](https://img.shields.io/npm/v/@bsdesenv/spec-kit)](https://www.npmjs.com/package/@bsdesenv/spec-kit)
[![licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)

```bash
npx @bsdesenv/spec-kit@1.6.0 instalar
```

<img src="docs/site/img/instalador.png" alt="O instalador do spec-kit no terminal: o painel do kit, o resumo das escolhas e o começo do plano" width="720">

Código aberto, licença MIT · Claude Code ou OpenCode · feito para Laravel + Quasar · tudo em
português · [spec-kit.bsdesenv.com.br](https://spec-kit.bsdesenv.com.br)

---

## Por que usar

Pedir código a uma IA num projeto grande dá errado de três jeitos, e nenhum aparece como erro:

- **Ela não sabe as regras da casa.** Não sabe qual tabela não se mexe nem como se cria um endpoint
  aqui. Inventa um caminho razoável, e razoável não é certo.
- **A documentação envelhece calada.** Depois de alguns meses ela atrapalha, porque a IA acredita
  nela.
- **A conta cresce sem sintoma.** Cada mensagem relê a conversa inteira. Não aparece em erro nenhum,
  aparece na fatura.

| Sem o kit | Com o kit |
|---|---|
| A IA improvisa a arquitetura a cada conversa | Uma pasta `spec/` diz o que é o sistema, o que nunca pode ser feito e como se escreve código ali |
| Toda tarefa ganha o mesmo processo, longo ou curto demais | A correção de três linhas passa direto; a feature ganha plano, partes e testes |
| Tudo roda no modelo mais caro | Cada parte desce ao subagente mais barato que a resolve: nas tarefas já desenhadas da avaliação, o leve acertou o mesmo que o médio, a 1/15 do custo |
| Um `rm -rf`, um `DROP` ou um `push --force` passam se a IA pedir | Uma trava barra o comando destrutivo antes de ele rodar |
| A documentação fica para trás sem ninguém ver | O commit é barrado quando ela deixou de dizer a verdade |
| O custo só aparece no fim do mês | O rodapé mostra contexto e custo a cada turno, e os medidores dizem onde foi o dinheiro |
| Atualizar a ferramenta apaga o que você ajustou | A atualização traz só o que mudou e pergunta antes de trocar o que é seu |

## O caminho de cada tarefa

Você pede como pediria a alguém do time. O kit leva o pedido por um trajeto fixo:

| Passo | Quem | O que acontece |
|---|---|---|
| **Pedido** | você | "Relatório novo, com filtro por período e exportação." |
| **Regras da casa** | `spec/` | O agente lê só a regra e a convenção que a tarefa toca, não a pasta inteira |
| **Plano** | skill `spec` | Classifica a tarefa. Se ela merece, quebra em partes que rodam em paralelo |
| **Execução** | subagentes | Cada parte vai ao modelo mais barato que a resolve |
| **Entrega** | `verificar-entrega.sh` | Lint, formatador e verificadores num comando, mostrando só o que falhou |
| **Commit** | `pre-commit` | Barrado se o código mudou e a documentação ficou para trás |

Em todo o caminho, o comando destrutivo pedido pela IA é barrado antes de rodar.

---

## Começar em 3 passos

**1. Instale na raiz do projeto.** O instalador pergunta quais agentes você usa, os módulos (custo,
rodapé e release), o modelo de cada papel e o que vai ao git. Mostra o resumo e só escreve depois
de você confirmar.

```bash
npx @bsdesenv/spec-kit@1.6.0 instalar
```

**2. Abra o agente no projeto e peça:**

> Instale o ambiente de IA a partir do projeto spec-kit.

Ele lê o código, confere com você o stack, os comandos e as entidades, e faz uma entrevista curta
sobre o que o código não diz: para quem é o sistema, quais perfis existem e o que nunca pode ser
feito. Não mexe no `.git/` nem no `.gitignore` sem você aprovar.

**3. Trabalhe normalmente.** Peça a tarefa como pediria a alguém do time. O processo entra sozinho,
e no fim um comando confere a entrega. O `spec/_IAdoc/AMBIENTE-IA.md` explica o que foi instalado
naquele projeto: é o arquivo para mostrar a quem chega.

**Precisa de:** Linux ou WSL2, git, bash, `python3` 3.8 ou mais novo, Node 22 ou mais novo, e o
[Claude Code](https://code.claude.com) 2.1.295+ ou o [OpenCode](https://opencode.ai) 1.x. O agente
confere a máquina antes e diz o que falta. No Claude Code, ponha `"effortLevel": "high"` no
`~/.claude/settings.json`, uma vez por máquina: o kit foi calibrado nesse esforço.

<details>
<summary><b>Sem npx: pelo clone</b></summary>

Clone o kit na pasta dos seus projetos, uma vez por máquina, e instale por ele:

```bash
git clone https://github.com/bsdesenv/spec-kit.git
python3 spec-kit/instalar.py --projeto meu-projeto
```

O agente acha o kit clonado na pasta de cima. Clonou em outro lugar? Diga onde no próprio pedido.

</details>

*Agente lendo este README a pedido do usuário: comece por
[`skills/ambiente-ia/SKILL.md`](skills/ambiente-ia/SKILL.md). É ele que confere o projeto e escolhe
o roteiro, para instalar ou para atualizar.*

---

## Guia de comandos

### No terminal: instalar, atualizar e remover

| Comando | O que faz |
|---|---|
| `npx @bsdesenv/spec-kit@1.6.0 instalar` | Instala no projeto da pasta atual, com perguntas. As escolhas ficam no `spec/_fontes/kit.json` |
| `npx @bsdesenv/spec-kit@1.6.0 atualizar` | Só diagnostica: o que está em dia, o que veio de versão antiga e o que você editou. Não escreve nada |
| `npx @bsdesenv/spec-kit@1.6.0 atualizar --aplicar` | Traz o que é novo. Peça que você editou só é trocada se você aceitar, peça por peça |
| `npx @bsdesenv/spec-kit@1.6.0 remover --simular` | Lista o que sairia e o que é seu |
| `npx @bsdesenv/spec-kit@1.6.0 remover` | Remove o que é do kit, com backup em tar em `~/backups-ia/` antes. Enter na confirmação vale **não** |
| `npx @bsdesenv/spec-kit@1.6.0 problemas` | Lista os problemas conhecidos, com a causa e o comando de saída de cada um |
| `npx @bsdesenv/spec-kit@1.6.0 caminho` | Mostra a pasta do kit que o npx baixou |

<details>
<summary><b>As opções que mais se usam</b></summary>

| Opção | Comando | Para |
|---|---|---|
| `--projeto DIR` | os três | Rodar de fora do projeto |
| `--simular` | `instalar`, `remover` | Ver o plano sem escrever nada |
| `--runtimes claude,opencode` | `instalar` | Escolher os agentes sem a pergunta |
| `--opcional custo=sim` | `instalar` | Ligar ou desligar um módulo: `custo` (medidor e avisos), `rodapé` (contexto e custo na tela) e `release` |
| `--reconfigurar` | `instalar` | Reabrir as escolhas gravadas; com `--etapa modelos`, só os modelos |
| `--sem-perguntas` | `instalar`, `remover` | Rodar em script e CI, sem terminal |
| `--trocar CAMINHO` | `atualizar` | Trocar uma peça editada pela do kit, sem perguntar |
| `--aceitar` | `atualizar` | Trocar todas as peças editadas pela do kit |
| `--spec` e `--memoria` | `remover` | Levar junto a pasta `spec/` e a memória do agente, que por padrão ficam |

`--help` em cada comando mostra todas. Nas perguntas, `↑/↓` escolhe, espaço marca, `←` volta e Enter
confirma.

</details>

### No agente: o dia a dia

| Peça | O que acontece |
|---|---|
| A tarefa, em linguagem natural | A skill `spec` classifica e conduz: lê só a parte da `spec/` que a tarefa toca e, se a tarefa merece, passa por SPECIFY, PLAN, TASKS e IMPLEMENT |
| "Instale o ambiente de IA a partir do projeto spec-kit." | Instala, ou, se o ambiente já existe, **atualiza**: backup antes, só peças novas, nada do que foi ajustado é sobrescrito |
| `/spec-analyze` | Audita se a `spec/` ainda é verdade contra o código e contra ela mesma. Só reporta, nunca corrige |
| `/consumo` | Mede o gasto real e propõe até cinco correções, para você aprovar |
| `/<nome-do-projeto>` | O inventário do projeto: onde fica cada coisa e qual o padrão de cada camada |
| `/<nome-do-projeto>-qa` | Roteiro de teste na tela, se houver MCP de navegador |

No Claude Code, a barra chama a skill; no OpenCode, peça pelo nome. Os subagentes `mecanico`,
`levantamento`, `navegador` e `pleno` não se chamam à mão: o agente principal delega a eles, do mais
barato para cima.

### No projeto: verificar e medir

| Comando | Quando |
|---|---|
| `sh spec/_fontes/verificar-entrega.sh` | No fim de cada tarefa: lint, formatador, inventário, documentação e preâmbulo num comando só, mostrando só o que falhou |
| `sh spec/_fontes/verificar-plano.sh` | Depois de escrever o plano de uma feature: confere ciclo, arquivo com dois donos e tarefa sem prova |
| `sh spec/_fontes/verificar-inventario.sh` | Quando desconfiar que a `spec/` cita algo que não existe mais |
| `./spec/_fontes/backup.sh` | Antes de mexer na camada de IA: empacota em `~/backups-ia/` o que o git não guarda |
| `python3 .claude/medir-consumo.py --dias 14` | Para ver quanto foi gasto de verdade, e onde: releitura, gravação e saída |
| `python3 .claude/medir-mcp.py` | Antes de ligar um servidor MCP: quanto ele cobra em toda chamada |

Os outros verificadores e o que cada um pergunta estão na
[documentação técnica](docs/DOCUMENTACAO.md#11-os-verificadores-estáticos).

---

## Perguntas de quem chega

**O kit mexe no meu código?** Não. Ele instala arquivos de configuração e de documentação: a pasta
`spec/`, a configuração do agente e alguns scripts. O código continua seu, e quem o altera é o
agente, quando você pede.

**E se eu não gostar?** `npx @bsdesenv/spec-kit@1.6.0 remover` tira só o que é do kit, com um backup
em tar antes. O que você editou fica, e sai listado.

**Meu código sai da máquina?** O kit não envia nada do projeto a lugar nenhum: são arquivos e
scripts locais. A única ida dele à rede é conferir, uma vez por dia, se há versão nova.

**Quanto custa?** Nada. É código aberto, licença MIT. O que você paga é o do seu agente, e o kit
existe para que essa conta seja menor.

**Funciona com GPT ou Gemini?** Sim, pelo OpenCode 1.x: a spec, o processo, os subagentes e as
travas. Os avisos, o rodapé de custo e os medidores são do Claude Code. Fique na linha 1.x do
OpenCode: na 2.x, a trava de comando destrutivo deixa de carregar sem dar erro. Gemini CLI e Codex
não são suportados ([o que funciona lá](docs/DOCUMENTACAO.md#171-outros-agentes-gpt-gemini-e-codex)).

**E fora de Laravel + Quasar?** O kit foi feito e provado nesse stack. Em outro, a instalação pode
funcionar, mas sem promessa.

**Serve para um time?** Sim. Por padrão, a `spec/` e a configuração do agente ficam fora do git, e
você escolhe na instalação. Com mais de um dev, versionar é altamente recomendado: cada um recebe
as mesmas regras pelo `git pull` ([o porquê](docs/DOCUMENTACAO.md#172-a-spec-e-as-branches)).

**Ele atualiza sozinho?** Não sem você. No Claude Code, uma linha avisa na abertura da sessão quando
sai versão nova. A frase da instalação, ou `npx @bsdesenv/spec-kit@1.6.0 atualizar --aplicar`, faz
backup, traz só o que mudou e pergunta antes de trocar o que foi ajustado para aquele projeto.

**Entrei num projeto que já usa o kit. E agora?** Veja se a pasta `spec/` veio no clone. Se veio,
instale o kit e peça a frase: o agente só põe o ambiente em dia. Se não veio, **não peça a frase
ainda**, ou ela criaria uma segunda spec. Peça ao colega o pacote que o `spec/_fontes/backup.sh`
dele gera em `~/backups-ia/`, extraia na raiz do projeto e aí, sim, peça a frase.

**Deu errado.** O diagnóstico de cada comando já aponta a saída. A lista completa está em
[PROBLEMAS.md](PROBLEMAS.md), e sai também no terminal: `npx @bsdesenv/spec-kit@1.6.0 problemas`.

---

## Como ele economiza

Cada ida da IA ao servidor relê o contexto inteiro, e o contexto só cresce durante a sessão. O caro
é a sessão principal fazer ela mesma as muitas chamadas pequenas de uma tarefa.

**A tarefa grande vira partes em ondas.** Cada parte declara os arquivos que só ela escreve, de qual
outra depende e o comando que prova que ficou pronta. As que não esperam nenhuma outra rodam juntas,
cada uma num subagente, e um script confere o plano antes de gastar token:

```
pedido: "relatório novo, com filtro por período e exportação"

onda 1   T1  o contrato: os campos que o relatório devolve
onda 2   T2  a consulta com o filtro  ·  T3  a tela  ·  T4  a exportação     (em paralelo)
onda 3   T5  o teste de ponta a ponta
```

**Cada parte desce ao degrau mais barato que a resolve.** A sessão principal decide e confere; quem
executa são subagentes, cada um com contexto próprio, que começa vazio e devolve só o resultado:

| Degrau | Quem | Faz |
|---|---|---|
| Forte | a sessão principal | Decide, planeja e confere |
| Médio | `pleno` | O que ainda pede uma decisão local, em poucos arquivos |
| Leve | `mecanico` | O que já está desenhado: renomear, corrigir lint, repetir um modelo |
| Leve | `levantamento` | Só leitura: onde se usa X, listar, contar |
| Leve | `navegador` | Roteiro de tela: navegar, preencher, conferir |

O degrau que precisa de mais de uma correção sai, e a tarefa sobe um degrau. O detalhe está nas
seções [8](docs/DOCUMENTACAO.md#8-o-fluxo-de-trabalho-specify-plan-tasks-implement),
[9](docs/DOCUMENTACAO.md#9-quem-executa-cada-tarefa-e-por-que-isso-é-dinheiro) e
[13](docs/DOCUMENTACAO.md#13-custo-por-que-cada-conversa-custa-dinheiro) da documentação técnica.

---

## Por onde ler

| Quero | Leia |
|---|---|
| **Entender como tudo funciona por dentro:** arquitetura, fluxo, travas e custo | [`DOCUMENTACAO.md`](docs/DOCUMENTACAO.md) |
| Resolver um problema | [`DOCUMENTACAO.md`, seção 19](docs/DOCUMENTACAO.md#19-problemas-comuns) |
| Usar com GPT ou Gemini, com branches ou com o time | [`DOCUMENTACAO.md`, seção 17](docs/DOCUMENTACAO.md#17-outros-agentes-branches-e-time) |
| Ver o roteiro que o agente segue para instalar | [`COMO-REPLICAR.md`](COMO-REPLICAR.md) |
| Ver o roteiro que o agente segue para atualizar | [`ATUALIZAR.md`](ATUALIZAR.md) |
| O que mudou em cada versão | [`CHANGELOG.md`](CHANGELOG.md) |
| Mudar o próprio kit: decisões, testes e o que mexer com cuidado | [`LEIA-ME.md`](docs/LEIA-ME.md) |

*Ambiente pronto, para quem tem acesso: o `docker-dev` monta em containers o ambiente de
desenvolvimento inteiro (PHP, MySQL, Node, um Chrome que a IA opera e os dois agentes), igual em todo
computador.*

Licença [MIT](LICENSE). Dúvidas e problemas: [issues](https://github.com/bsdesenv/spec-kit/issues).
