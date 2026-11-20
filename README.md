# spec-kit

Um pacote de arquivos que ensina o assistente de IA a trabalhar no **seu** projeto: com as regras
da casa, o contexto certo e limites de segurança — em vez de improvisar a cada conversa.

Feito para projetos Laravel + Quasar, com o Claude Code ou o opencode. É tudo em português, porque
é lido por quem trabalha nele.

> **Primeira vez aqui?** Este README basta para instalar e usar. Para entender como cada peça
> funciona por dentro, e por quê, a [documentação técnica](DOCUMENTACAO.md) explica cada termo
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

## Como usar, em dois passos

**1.** Clone o kit na raiz da pasta dos seus projetos — uma vez por máquina:

```bash
cd <pasta dos seus projetos>
git clone https://github.com/bsdesenv/spec-kit.git
```

**2.** Abra o agente em qualquer projeto, no Claude Code ou no opencode, e peça:

> Instale o ambiente de IA a partir do projeto spec-kit.

A mesma frase atualiza um projeto que já tem o ambiente. O agente acha o kit na pasta de cima, traz
o kit em dia, confere a máquina e segue o roteiro certo: se o projeto já tem o ambiente, atualiza em
vez de instalar, porque instalar por cima apagaria o que foi calibrado para ele. Ele entrevista você
sobre o projeto e pede aprovação antes de escrever no git; o resto é com ele. Quem conduz é
[`skills/ambiente-ia/SKILL.md`](skills/ambiente-ia/SKILL.md), e é por ele que o agente começa.

**O kit é lido de fora, nunca copiado para dentro do projeto.** O que fica lá é só o resultado. E
quem se acomoda é o kit: as pastas e os nomes do projeto continuam os dele.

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

Assim no Claude Code; no opencode a sessão fica no degrau médio, e o `pleno` sobe para o forte.

Por dentro — o formato do grafo e das ondas, quem chama quem e as medições de custo — nas seções
[8](DOCUMENTACAO.md#8-o-fluxo-de-trabalho-specify-plan-tasks-implement),
[9](DOCUMENTACAO.md#9-quem-executa-cada-tarefa-e-por-que-isso-é-dinheiro) e
[13](DOCUMENTACAO.md#13-custo-por-que-cada-conversa-custa-dinheiro) da documentação técnica.

## Por onde ler

| Quero | Leia |
|---|---|
| **Entender como tudo funciona por dentro:** arquitetura, fluxo, travas e custo | [`DOCUMENTACAO.md`](DOCUMENTACAO.md) |
| Resolver um problema | [`DOCUMENTACAO.md`, seção 19](DOCUMENTACAO.md#19-problemas-comuns) |
| Levar o kit para outra máquina | [`DOCUMENTACAO.md`, seção 17](DOCUMENTACAO.md#17-levar-o-kit-para-outra-máquina) |
| Ver o roteiro que o agente segue para instalar | [`COMO-REPLICAR.md`](COMO-REPLICAR.md) |
| Ver o roteiro que o agente segue para atualizar | [`ATUALIZAR.md`](ATUALIZAR.md) |
| Mudar o próprio kit: decisões, testes e o que mexer com cuidado | [`LEIA-ME.md`](LEIA-ME.md) |
