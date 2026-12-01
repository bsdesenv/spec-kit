# spec-kit

Um pacote de arquivos que ensina o assistente de IA a trabalhar no **seu** projeto: com as regras
da casa, o contexto certo e limites de segurança — em vez de improvisar a cada conversa.

Feito para projetos Laravel + Quasar, com o Claude Code ou o OpenCode. É tudo em português, porque
é lido por quem trabalha nele.

> **Primeira vez aqui?** Este README basta para instalar, atualizar e usar. Para entender como cada
> peça funciona por dentro, e por quê, a [documentação técnica](docs/DOCUMENTACAO.md) explica cada termo
> antes de usá-lo.

---

## O que ele resolve

Três coisas dão errado quando você pede algo para uma IA dentro de um projeto grande:

1. **Ela não sabe as regras da casa.** Não sabe qual tabela não pode ser mexida nem qual é o jeito
   certo de criar um endpoint aqui. Então inventa um caminho razoável — e razoável não é certo.
2. **A documentação envelhece e ninguém percebe.** Depois de alguns meses ela não ajuda mais:
   atrapalha, porque a IA acredita nela.
3. **A conta cresce sem sintoma.** Cada mensagem faz a IA reler a conversa inteira. Isso não
   aparece em erro nenhum — aparece na fatura.

## O que ele instala no seu projeto

| Peça | Para que serve |
|---|---|
| Pasta `spec/` | Responde "o que é este sistema", "o que não pode ser feito" e "como se escreve código aqui" |
| Um passo a passo | A IA classifica a tarefa e usa só o processo que ela merece: da correção de três linhas à feature inteira |
| Subagentes baratos | Cada tarefa vai ao modelo mais barato que a resolve, com contexto próprio, em vez de rodar tudo no caro ([como](#como-ele-economiza)) |
| Duas travas | Uma barra comando destrutivo antes de ele rodar; a outra barra commit quando a documentação ficou mentirosa |
| Versionamento, se o projeto adotar | O commit diz se a mudança é patch, minor ou major, e deploy sem release é barrado no push e no PR |
| Cinco verificadores | Conferem, por comando, se os nomes citados existem, se a documentação acompanhou o código e se o grafo da feature não tem conflito |
| Um portão de entrega | Um comando só, no fim de cada tarefa: roda o lint, o formatador e os verificadores de inventário e de documentação, e mostra só o que falhou |
| Três medidores | Põem o tamanho do contexto e o custo da sessão na tela, a cada turno, e contam quanto da conta foi releitura, gravação e saída |

---

## Requisitos

| Precisa | Para quê |
|---|---|
| Linux ou WSL2 no Windows | É onde o kit é provado. O macOS não foi testado; o Windows fora do WSL não é suportado |
| git, bash e `python3` 3.8 ou mais novo | As travas e os scripts rodam neles. Sem `python3`, as travas barram toda chamada até ele ser instalado |
| [Claude Code](https://code.claude.com) 2.1.295 ou mais novo, ou [OpenCode](https://opencode.ai) 1.x | O agente. Pode ser um, outro ou os dois ([qual escolher](#agentes-e-modelos)) |
| node | Para o OpenCode, o versionamento pelo commit e o `npx`, que pede a 22 ou mais novo |

Não precisa conferir nada à mão: o agente confere a máquina antes de instalar e diz o que falta.

No Claude Code, ponha `"effortLevel": "high"` no `~/.claude/settings.json`, uma vez por máquina. O
kit não mexe nas suas configurações, e sem isso a sessão roda num esforço que ele não calibrou.

## Instalar

**Pelo npx, com perguntas.** Na raiz do projeto:

```bash
npx @bsdesenv/spec-kit@1.6.0 instalar
```

Ele pergunta quais agentes você usa, se quer o módulo de custo (com o Claude Code) e o de release,
o modelo de cada papel por runtime (sessão, leve e pleno), como ignorar o material de IA no git, se a
`spec/` e o `docs/` vão ao repositório e se ativa a trava do commit. Mostra o resumo e só escreve
depois de você confirmar. No fim, lista o que falta e imprime a frase para continuar
com o agente. O npx dispensa o kit clonado. As perguntas são menus de terminal: `↑/↓` escolhe, espaço marca, `←` volta à pergunta anterior,
Enter confirma. Os módulos são `custo` (medidor e avisos), `rodapé` (statusline com custo,
contexto e cache) e `release`; o `rodapé` pode entrar sozinho, sem o resto do custo.

**Pelo clone, para quem tem acesso ao repositório do kit**, que é privado. Clone o kit na raiz da
pasta dos seus projetos — uma vez por máquina — e rode o instalador apontando para o projeto:

```bash
cd <pasta dos seus projetos>
git clone <endereço do repositório do kit> spec-kit
python3 spec-kit/instalar.py --projeto meu-projeto
```

As perguntas e o resumo são os mesmos. *Quer um ambiente pronto? Quem tem acesso ao repositório do
kit tem também o `docker-dev`, que monta em containers Docker o ambiente de desenvolvimento inteiro —
PHP, MySQL, Node, um Chrome que a IA opera e os dois agentes —, igual em todo computador.*

**Pelo agente.** Abra o agente na raiz de um projeto e peça:

> Instale o ambiente de IA a partir do projeto spec-kit.

O agente acha o kit na pasta de cima e segue o roteiro de instalação. Clonou o kit em outro lugar?
Diga onde ele está no próprio pedido.

**Atualizar e remover.** Os outros dois verbos, com a mesma porta:

```bash
npx @bsdesenv/spec-kit@1.6.0 atualizar             # diagnóstico; --aplicar escreve
npx @bsdesenv/spec-kit@1.6.0 remover --simular     # lista o que sairia e o que é seu
npx @bsdesenv/spec-kit@1.6.0 remover               # resumo, confirmação com "não" no padrão e backup em tar
```

O remover apaga só o que é do kit: arquivo que você editou fica e sai listado; a pasta `spec/` só
com `--spec`; a memória do runtime, só com `--memoria`. Antes de apagar qualquer coisa, um tar com
tudo que sai é gravado em `~/backups-ia/`. Enter na confirmação vale **não**.

*Agente lendo este README a pedido do usuário: comece por
[`skills/ambiente-ia/SKILL.md`](skills/ambiente-ia/SKILL.md). É ele que confere o projeto e escolhe
o roteiro, para instalar ou para atualizar.*

**O que ele vai pedir de você:**

- **Conferir o que ele leu no código:** o stack, os comandos de teste e de lint, os módulos e as
  entidades. Corrija o que estiver errado.
- **Responder uma entrevista curta** sobre o que o código não diz: para quem é o sistema, quais
  perfis existem, o que nunca pode ser feito ali, o banco em produção, quais agentes você usa. É o
  passo que decide a qualidade de tudo.
- **Aprovar o que mexe no git:** a lista do que fica fora dele e a ligação da trava de commit. Ele
  não escreve em `.git/` nem no `.gitignore` sem você.

**O que fica no projeto:** a pasta `spec/`, a configuração do agente (`.claude/` e, se você usa o
opencode, `.opencode/` e `opencode.json`), o `CLAUDE.md` e o `AGENTS.md`, o `.mcp.json` e a pasta
`docs/plans/`. O
kit em si nunca é copiado para dentro do projeto, e as pastas e os nomes do projeto continuam os
dele: quem se acomoda é o kit.

**Como saber que deu certo:** o agente fecha a instalação rodando as conferências do roteiro e
mostra o resultado. Depois, `git status` não pode listar nenhum desses arquivos, e o
`spec/_IAdoc/AMBIENTE-IA.md` explica o que foi instalado naquele projeto — é o arquivo para mostrar
a quem chega.

## Atualizar

O kit muda, e o projeto não acompanha sozinho. No Claude Code, quando sai versão nova, uma linha
avisa na abertura da sessão. Para atualizar, a mesma frase:

> Instale o ambiente de IA a partir do projeto spec-kit.

O agente traz o kit em dia, vê que o projeto já tem o ambiente e **atualiza em vez de instalar**:
faz um backup antes, traz só as peças novas e nunca sobrescreve o que foi ajustado para aquele
projeto. Instalar por cima apagaria essa calibração, e por isso a frase nunca faz isso.

Pelo terminal, `npx @bsdesenv/spec-kit@1.6.0 atualizar` mostra o estado do projeto, um resumo por
categoria e os detalhes por arquivo. `--aplicar` traz as mudanças seguras; arquivos editados ficam
intactos e vêm acompanhados da instrução para revisão. Em pipe e CI, a saída continua simples e sem
animação.

## Deu errado?

O diagnóstico dos três comandos já aponta o caminho de saída, e a lista completa — instalação,
atualização e remoção, com a causa e o comando de cada caso — está em
[PROBLEMAS.md](PROBLEMAS.md). O mesmo conteúdo sai no terminal:

```bash
npx @bsdesenv/spec-kit@1.6.0 problemas
npx @bsdesenv/spec-kit@1.6.0 problemas editada
```

## Entrar num projeto que já usa o kit

Primeiro, veja se a pasta `spec/` veio no clone do projeto.

- **Veio** (o time versiona a spec): instale o kit na sua máquina, como em [Instalar](#instalar), e
  peça a frase. O agente vê o ambiente e só o põe em dia na sua máquina.
- **Não veio** (o padrão do kit): **não peça a frase ainda.** Instalar do zero criaria uma segunda
  spec, diferente da do seu colega. Peça a ele o pacote da camada de IA do projeto, que o
  `spec/_fontes/backup.sh` dele gera em `~/backups-ia/`, e extraia na raiz do projeto. Aí, sim, a
  frase.

Se a trava de commit ficar desligada na sua máquina, o Claude Code avisa na abertura da sessão, com
o comando para ligar.

## A spec no git

Por padrão, a instalação deixa a `spec/` e a configuração do agente fora do git. Versionar é
opcional, e você escolhe dizendo ao agente durante a instalação.

- **Com mais de um dev no projeto, versionar é altamente recomendado:** cada um recebe a mesma
  spec pelo `git pull`, em vez de cópias que divergem. O grafo da feature pode guardar o mapa
  `dev_<n>: <nome>`; o agente grava quando você assume a frente e não repete a pergunta nas
  próximas sessões.
- **Sozinho, é recomendado se você trabalha com branches:** fora do git, a spec é uma cópia só,
  que não muda quando você troca de branch.

O que é da sua máquina (caminhos, chaves, preferências) nunca vai ao git. O porquê, com exemplos,
está na [documentação técnica](docs/DOCUMENTACAO.md#172-a-spec-e-as-branches).

## Agentes e modelos

| Agente | Modelos | Como fica |
|---|---|---|
| **Claude Code** | Claude | Completo: travas, avisos, rodapé de custo e medidores |
| **OpenCode** 1.x | GPT, Gemini, Claude e outros, pelo provedor que você configurar | A spec, o processo, os subagentes e as travas. Sem os avisos, o rodapé e os medidores |
| Gemini CLI, Codex | — | Não suportados. Só a spec e as travas de commit valem lá ([o que funciona](docs/DOCUMENTACAO.md#171-outros-agentes-gpt-gemini-e-codex)) |

Quer usar GPT ou Gemini? Use pelo OpenCode. E fique na linha 1.x dele: na 2.x, a trava de comando
destrutivo deixa de carregar sem dar erro.

## Stack

O kit é feito para Laravel + Quasar, e é neles que cada peça foi provada. Em outro stack, a
instalação pode até funcionar, mas por sua conta: o kit não promete.

---

## Como ele economiza

Cada ida da IA ao servidor relê o contexto inteiro, e o contexto só cresce durante a sessão. O caro,
então, é a sessão principal — a do modelo forte, com o maior contexto — fazer ela mesma as muitas
chamadas pequenas de uma tarefa. O kit tira esse trabalho dela de dois jeitos.

**A tarefa grande vira um grafo.** Antes do código, o pedido é quebrado em tarefas pequenas, e cada
uma declara os arquivos que só ela escreve, de qual outra depende e o comando que prova que ficou
pronta. Do grafo saem as ondas: as tarefas que não esperam nenhuma outra rodam juntas, cada uma num
subagente, e a onda seguinte só começa depois de a anterior ser integrada e verificada.

```
pedido: "relatório novo, com filtro por período e exportação"

onda 1   T1  o contrato: os campos que o relatório devolve
onda 2   T2  a consulta com o filtro  ·  T3  a tela  ·  T4  a exportação     (em paralelo)
onda 3   T5  o teste de ponta a ponta
```

Um script confere o grafo antes de gastar token com a execução: ciclo, arquivo com dois donos,
tarefa sem prova.

**Cada tarefa desce ao degrau mais barato que a resolve.** A sessão principal decide e confere;
quem executa são subagentes, cada um num contexto próprio, que começa vazio e devolve só o
resultado:

| Degrau | Quem | Faz |
|---|---|---|
| Forte | a sessão principal | Decide, planeja e confere. Executa só o que nenhum degrau abaixo resolve |
| Médio | `pleno` | O que ainda pede uma decisão local, em poucos arquivos |
| Leve | `mecanico` | O que já está desenhado: renomear, corrigir lint, repetir um modelo |
| Leve | `levantamento` | Só leitura: onde se usa X, listar, contar |
| Leve | `navegador` | Roteiro de tela: navegar, preencher, conferir |

A escada tem trava. O `pleno` só entra quando o pedido nomeia a decisão que fica com ele; sem isso,
a tarefa é desviada para o `mecanico`. De dentro de um subagente só se desce. E para subir vale a
regra de 1 strike: o degrau que precisou de mais de uma correção sai, e a tarefa sobe um degrau. Na
avaliação do kit, em seis tarefas já desenhadas, o `mecanico` acertou tudo o que o `pleno` acertou,
a 1/15 do custo.

Assim no Claude Code; no OpenCode a sessão é a que você escolheu no passo de modelos, e o `pleno`
sobe para o forte. O kit recomenda o degrau forte para a sessão, mas quem decide é você.

Por dentro — o formato do grafo e das ondas, quem chama quem e as medições de custo — nas seções
[8](docs/DOCUMENTACAO.md#8-o-fluxo-de-trabalho-specify-plan-tasks-implement),
[9](docs/DOCUMENTACAO.md#9-quem-executa-cada-tarefa-e-por-que-isso-é-dinheiro) e
[13](docs/DOCUMENTACAO.md#13-custo-por-que-cada-conversa-custa-dinheiro) da documentação técnica.

## Por onde ler

| Quero | Leia |
|---|---|
| **Entender como tudo funciona por dentro:** arquitetura, fluxo, travas e custo | [`DOCUMENTACAO.md`](docs/DOCUMENTACAO.md) |
| Resolver um problema | [`DOCUMENTACAO.md`, seção 19](docs/DOCUMENTACAO.md#19-problemas-comuns) |
| Usar com GPT ou Gemini, com branches ou com o time | [`DOCUMENTACAO.md`, seção 17](docs/DOCUMENTACAO.md#17-outros-agentes-branches-e-time) |
| Ver o roteiro que o agente segue para instalar | [`COMO-REPLICAR.md`](COMO-REPLICAR.md) |
| Ver o roteiro que o agente segue para atualizar | [`ATUALIZAR.md`](ATUALIZAR.md) |
| Mudar o próprio kit: decisões, testes e o que mexer com cuidado | [`LEIA-ME.md`](docs/LEIA-ME.md) |

*Os links desta página abrem no repositório do kit, que é privado. Sem acesso a ele, os mesmos
documentos vêm no pacote, menos o `LEIA-ME.md`: `npx @bsdesenv/spec-kit@1.6.0 caminho` mostra a pasta.*
