# spec-kit

**O assistente de IA trabalhando no seu projeto como alguém da casa:** com as regras do projeto, o
contexto certo, um processo do tamanho da tarefa e travas que barram o erro antes de ele custar.

[![testar](https://github.com/bsdesenv/spec-kit/actions/workflows/testar.yml/badge.svg)](https://github.com/bsdesenv/spec-kit/actions/workflows/testar.yml)
[![npm](https://img.shields.io/npm/v/@bsdesenv/spec-kit)](https://www.npmjs.com/package/@bsdesenv/spec-kit)
[![licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)

```bash
npx @bsdesenv/spec-kit@1.6.0 instalar
```

Para projetos Laravel + Quasar, com o [Claude Code](https://code.claude.com) ou o
[OpenCode](https://opencode.ai). Tudo em português, porque é lido por quem trabalha no projeto.
Site: [spec-kit.bsdesenv.com.br](https://spec-kit.bsdesenv.com.br).

---

## Por que usar

Pedir código a uma IA dentro de um projeto grande dá errado de três jeitos, e nenhum deles aparece
como erro:

1. **Ela não sabe as regras da casa.** Não sabe qual tabela não se mexe nem como se cria um
   endpoint aqui. Inventa um caminho razoável, e razoável não é certo.
2. **A documentação envelhece calada.** Depois de alguns meses ela atrapalha, porque a IA acredita
   nela.
3. **A conta cresce sem sintoma.** Cada mensagem relê a conversa inteira. Não aparece em erro
   nenhum, aparece na fatura.

O spec-kit resolve os três com arquivos que o próprio agente lê, e com scripts que o git e o agente
rodam nos momentos certos:

| Sem o kit | Com o kit |
|---|---|
| A IA improvisa a arquitetura a cada conversa | Uma pasta `spec/` diz o que é o sistema, o que nunca pode ser feito e como se escreve código ali |
| Toda tarefa ganha o mesmo processo, longo ou curto demais | A tarefa é classificada e recebe só o processo que merece: da correção de três linhas à feature com plano e testes |
| Tudo roda no modelo mais caro | Cada tarefa desce ao subagente mais barato que a resolve. Em tarefas já desenhadas, o degrau leve acertou o mesmo que o médio, a 1/15 do custo |
| Um `rm -rf` ou um `DROP` passam se a IA pedir | Uma trava barra o comando destrutivo antes de ele rodar |
| O código muda e a documentação fica para trás | O commit é barrado quando a documentação deixou de dizer a verdade |
| O custo só aparece no fim do mês | O rodapé mostra contexto e custo a cada turno, e os medidores dizem onde foi o dinheiro |

E ele se acomoda ao projeto, nunca o contrário: as pastas e os nomes continuam os seus, e a
atualização nunca troca o que você ajustou sem perguntar.

## Começar

**1. Instale na raiz do projeto.** O instalador pergunta quais agentes você usa, os módulos, os
modelos de cada papel e o que vai ao git, mostra o resumo e só escreve depois de você confirmar:

```bash
npx @bsdesenv/spec-kit@1.6.0 instalar
```

**2. Abra o agente no projeto e peça:**

> Instale o ambiente de IA a partir do projeto spec-kit.

O agente lê o código, confere com você o stack, os comandos e as entidades, e faz uma entrevista
curta sobre o que o código não diz: para quem é o sistema, quais perfis existem e o que nunca pode
ser feito. É o passo que decide a qualidade de tudo. Ele não mexe no `.git/` nem no `.gitignore` sem
você aprovar.

**3. Trabalhe normalmente.** Peça a tarefa como pediria a alguém do time. O processo entra sozinho.

O `spec/_IAdoc/AMBIENTE-IA.md` explica o que foi instalado naquele projeto: é o arquivo para mostrar
a quem chega.

### Requisitos

| Precisa | Para quê |
|---|---|
| Linux, ou WSL2 no Windows | É onde o kit é provado. O macOS não foi testado; o Windows fora do WSL não é suportado |
| git, bash e `python3` 3.8 ou mais novo | As travas e os scripts rodam neles |
| [Claude Code](https://code.claude.com) 2.1.295 ou mais novo, ou [OpenCode](https://opencode.ai) 1.x | O agente. Pode ser um, o outro ou os dois ([qual escolher](#agentes-e-modelos)) |
| Node 22 ou mais novo | O `npx`, o OpenCode e o versionamento pelo commit |

O agente confere a máquina antes de instalar e diz o que falta. No Claude Code, ponha
`"effortLevel": "high"` no `~/.claude/settings.json`, uma vez por máquina: o kit não mexe nas suas
configurações, e foi calibrado nesse esforço.

**Sem npx?** Clone o kit na pasta dos seus projetos, uma vez por máquina, e instale por ele:

```bash
git clone https://github.com/bsdesenv/spec-kit.git
python3 spec-kit/instalar.py --projeto meu-projeto
```

O agente acha o kit clonado na pasta de cima. Clonou em outro lugar? Diga onde no próprio pedido.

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

As opções que mais se usam:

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

### No agente: o dia a dia

| Peça | O que acontece |
|---|---|
| A tarefa, em linguagem natural | A skill `spec` classifica e conduz: lê só a parte da `spec/` que a tarefa toca e, se a tarefa merece, passa por SPECIFY, PLAN, TASKS e IMPLEMENT |
| "Instale o ambiente de IA a partir do projeto spec-kit." | Instala, ou, se o ambiente já existe, **atualiza**: backup antes, só peças novas, nada do que foi ajustado é sobrescrito |
| `/spec-analyze` | Audita se a `spec/` ainda é verdade contra o código e contra ela mesma. Só reporta, nunca corrige |
| `/consumo` | Mede o gasto real e propõe até cinco correções, para você aprovar |
| `/<nome-do-projeto>` | O inventário do projeto: onde fica cada coisa e qual o padrão de cada camada |
| `/<nome-do-projeto>-qa` | Roteiro de teste na tela, se houver MCP de navegador |

Os subagentes `mecanico`, `levantamento`, `navegador` e `pleno` não se chamam à mão: o agente
principal delega a eles, do mais barato para cima.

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

## Como ele economiza

Cada ida da IA ao servidor relê o contexto inteiro, e o contexto só cresce durante a sessão. O caro
é a sessão principal fazer ela mesma as muitas chamadas pequenas de uma tarefa. O kit tira esse
trabalho dela de dois jeitos.

**A tarefa grande vira um grafo.** Antes do código, o pedido é quebrado em tarefas pequenas. Cada uma
declara os arquivos que só ela escreve, de qual outra depende e o comando que prova que ficou pronta.
As que não esperam nenhuma outra rodam juntas, cada uma num subagente:

```
pedido: "relatório novo, com filtro por período e exportação"

onda 1   T1  o contrato: os campos que o relatório devolve
onda 2   T2  a consulta com o filtro  ·  T3  a tela  ·  T4  a exportação     (em paralelo)
onda 3   T5  o teste de ponta a ponta
```

Um script confere o grafo antes de gastar token: ciclo, arquivo com dois donos, tarefa sem prova.

**Cada tarefa desce ao degrau mais barato que a resolve.** A sessão principal decide e confere;
quem executa são subagentes, cada um com contexto próprio, que começa vazio e devolve só o resultado:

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

## Atualizar

No Claude Code, quando sai versão nova, uma linha avisa na abertura da sessão. Para atualizar, a
mesma frase da instalação, ou pelo terminal:

```bash
npx @bsdesenv/spec-kit@1.6.0 atualizar             # o diagnóstico
npx @bsdesenv/spec-kit@1.6.0 atualizar --aplicar   # traz o que é novo
```

A atualização faz backup antes, traz só o que mudou e nunca sobrescreve em silêncio o que foi
ajustado para aquele projeto. Instalar por cima apagaria essa calibração, e por isso a frase nunca faz
isso.

## Entrar num projeto que já usa o kit

Primeiro, veja se a pasta `spec/` veio no clone do projeto.

- **Veio** (o time versiona a spec): instale o kit na sua máquina e peça a frase. O agente vê o
  ambiente e só o põe em dia.
- **Não veio** (o padrão do kit): **não peça a frase ainda.** Instalar do zero criaria uma segunda
  spec, diferente da do seu colega. Peça a ele o pacote que o `spec/_fontes/backup.sh` dele gera em
  `~/backups-ia/`, extraia na raiz do projeto e aí, sim, peça a frase.

## A spec no git

Por padrão, a `spec/` e a configuração do agente ficam fora do git, e você escolhe na instalação.
**Com mais de um dev no projeto, versionar é altamente recomendado:** cada um recebe a mesma spec
pelo `git pull`. Sozinho, é recomendado se você trabalha com branches. O que é da sua máquina
(caminhos, chaves e preferências) nunca vai ao git ([o porquê](docs/DOCUMENTACAO.md#172-a-spec-e-as-branches)).

## Agentes e modelos

| Agente | Modelos | Como fica |
|---|---|---|
| **Claude Code** | Claude | Completo: travas, avisos, rodapé de custo e medidores |
| **OpenCode** 1.x | GPT, Gemini, Claude e outros, pelo provedor que você configurar | A spec, o processo, os subagentes e as travas. Sem os avisos, o rodapé e os medidores |
| Gemini CLI, Codex | — | Não suportados. Só a spec e as travas de commit valem lá ([o que funciona](docs/DOCUMENTACAO.md#171-outros-agentes-gpt-gemini-e-codex)) |

Quer usar GPT ou Gemini? Use pelo OpenCode, na linha 1.x: na 2.x, a trava de comando destrutivo
deixa de carregar sem dar erro.

O kit é feito para Laravel + Quasar, e é neles que cada peça foi provada. Em outro stack, a
instalação pode até funcionar, mas por sua conta.

## Deu errado?

O diagnóstico de cada comando já aponta a saída. A lista completa, com a causa e o comando de cada
caso, está em [PROBLEMAS.md](PROBLEMAS.md), e sai também no terminal:

```bash
npx @bsdesenv/spec-kit@1.6.0 problemas editada
```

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

Licença [MIT](LICENSE).
