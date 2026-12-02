# O kit passa a se chamar prumo

> 01/12/2026 · kit `spec-kit` · status: executado de outro jeito (seção 0)
> Relacionado: [plano 3](011226-3-vitrine-e-tabela-dos-runtimes.md), que reescreve a vitrine, por isso a troca de nome entra depois dele ou junto; a demonstração gravada espera esta troca, porque mostra o comando de instalação.
> Pronto quando: `npx prumo` instala; um projeto instalado com o `@bsdesenv/spec-kit` 1.x atualiza para o prumo sem perder nada e sem passo à mão; o pacote antigo aponta para o novo; e nenhuma referência ao nome antigo sobra fora das camadas de compatibilidade da seção 3.

## 0. Como terminou

O dono preferiu um corte limpo: em vez de renomear este repositório e manter o nome antigo aceito por
compatibilidade, o kit nasceu num repositório novo, `bsdesenv/prumo`, com um primeiro commit sem nenhum
resquício do nome antigo e na versão 1.0.0. A trava de genérico de lá tem "spec-kit" como termo proibido.

- O prumo é uma primeira versão, sem nada das versões deste: nem histórico das peças, nem código de
  compatibilidade. Quem usa este kit remove com o `remover` dele e instala o prumo (README deste
  repositório). O caminho foi provado numa cópia de um projeto real: o `remover` tirou as peças, com
  backup, e o `npx @bsdesenv/prumo instalar` aplicou as 118 dele.
- A versão de aviso (D6) e as camadas de compatibilidade (seção 3) não foram feitas.
- A D1 mudou: o npm recusa `prumo` sem escopo, por parecer demais com um pacote popular, e isso vale
  para qualquer um. O pacote é `@bsdesenv/prumo`; o comando instalado continua `prumo`.

## 1. Disponibilidade, conferida em 01/12/2026

| Onde | Estado |
|---|---|
| npm `prumo`, sem escopo | livre |
| npm `@bsdesenv/prumo` | livre |
| GitHub `bsdesenv/prumo` | livre |

**Risco registrado:** o nome já é usado no GitHub por pelo menos quatro projetos pequenos do mesmo espaço, ferramentas para agentes de IA de código. Cada um tem de 4 a 13 estrelas, e todos estão ativos. Nenhum ocupa o npm. Por isso, a decisão D1 é a primeira e não pode esperar: um nome livre no npm hoje pode não estar amanhã.

## 2. Decisões do dono

| # | Decisão | Recomendação |
|---|---|---|
| D1 | Pacote npm | `prumo`, sem escopo: o comando vira `npx prumo`, curto no site, no README e na demonstração. Reservar já, com uma versão de marcação publicada pelo próprio dono |
| D2 | Comando | `prumo` (`npx prumo`, `npx prumo atualizar`, `npx prumo remover`) |
| D3 | Repositório | Renomear `bsdesenv/spec-kit` para `bsdesenv/prumo`. O GitHub redireciona os links e os clones antigos |
| D4 | Site | `prumo.bsdesenv.com.br`, com o endereço antigo redirecionando para ele. O DNS é com o dono |
| D5 | Versão | 2.0.0: o comando muda, então a troca quebra compatibilidade pela régua do semver |
| D6 | O pacote antigo | Só o `npm deprecate` com a frase "o kit agora se chama prumo: `npx prumo atualizar`", que o `npx` mostra a quem roda o pacote antigo. A ideia de uma última 1.x que só avisasse foi descartada em 01/12: o portão de versão exigiria a documentação e o site citando uma versão que não instala nada, e ela teria de sair antes de o repositório mudar de nome. Com dois usuários conhecidos, o aviso direto a eles vale mais |
| D7 | Grafia | Resolvida pela marca: PRUMO no logotipo e `prumo` no comando e no pacote. Na prosa, a recomendação é "Prumo" |

## 2B. A marca (do dono, 01/12/2026)

Esta é a fonte dos arquivos do site, do README e do favicon. O símbolo escolhido foi a direção A: um P cuja haste vira o fio de um prumo, com o peso laranja.

**O símbolo, em SVG** (`viewBox="16 2 72 96"`; troque `TINTA` e `PESO` pelas cores do uso):

```svg
<path d="M34 8 V58" stroke="TINTA" stroke-width="12" fill="none"/>
<path d="M34 14 H58 A16 16 0 0 1 58 46 H34" stroke="TINTA" stroke-width="12" fill="none"/>
<rect x="32.5" y="58" width="3" height="10" fill="TINTA"/>
<path d="M24 68 H44 V74 L34 94 L24 74 Z" fill="PESO"/>
```

Em 16 px, o fio sai e o peso sobe: sem o `rect`, e o último caminho passa a ser `M24 62 H44 V68 L34 88 L24 68 Z`. A versão mono usa a tinta no peso.

| Papel | Cor |
|---|---|
| Fundo escuro | `#0E1020` |
| Tinta (sobre claro) | `#12142A` |
| Creme (fundo claro, e tinta sobre o escuro) | `#F3F1EA` |
| Laranja, a única cor da marca | `#F26A1B` |
| Texto apagado sobre o escuro | `#A3A9C9` |
| Texto secundário sobre o claro | `#5B5F73` |

O nome vai em Space Grotesk 700, o descritor e o terminal em JetBrains Mono, e o texto em Inter. O descritor é "spec-driven development", e o slogan é "Especifique antes, construa no eixo."

Regras de uso:

- **O laranja em texto só vai sobre o escuro** (6,2:1). Sobre o creme ele dá 2,7:1 e reprova para texto: no claro, ele fica só no peso e em detalhes grandes.
- **O exemplo de linha de comando mostra o comando real.** A folha da marca tem `prumo init` criando `spec.md` e `plan.md`, e o kit não tem `init` nem cria esses arquivos. No site vale a instalação de verdade (`npx prumo instalar`, a pasta `spec/`, as travas e os subagentes), pela regra do [plano 3](011226-3-vitrine-e-tabela-dos-runtimes.md): toda frase aponta para a peça que a cumpre.

## 3. Onde o nome está gravado, e como cada lugar muda

Medido com `git grep`: 84 arquivos versionados e 582 ocorrências. Em código, o nome aparece em seis papéis:

| Papel | Exemplos | Regra |
|---|---|---|
| Pacote e versão | `@bsdesenv/spec-kit` (13 vezes), a URL do npm, o aviso de versão nova | Passa a ser o pacote novo. O aviso de versão consulta o nome novo e, se achar o antigo instalado, manda migrar |
| Comando | `bin/spec-kit.mjs` | Vira `bin/prumo.mjs`. O pacote antigo (D6) cobre quem digitar o comando velho |
| Configuração gravada na máquina | `spec-kit.vizinhos`, `spec-kit.termos`, a pasta `spec-kit/termos-proibidos` | **Compatibilidade:** lê o caminho novo e, se ele não existe, o antigo. Grava só no novo. A migração da máquina copia, não move |
| Prefixos de arquivo temporário e de backup | `spec-kit-remocao-`, `spec-kit-atualizacao-`, `backups-ia/spec-kit-remocao-` | Troca direta. O remover e o atualizar continuam achando os backups antigos pelo prefixo antigo |
| Caminhos legados | `.spec-kit` | Ficam na camada de compatibilidade que já existe, sem nome novo |
| Mensagens, cabeçalhos e documentação | o restante | Troca direta |

Antes de mexer, a onda 0 levanta **tudo o que o kit grava num projeto instalado** que leve o nome: marcas em arquivo, o `kit.json`, o `historico/`, nomes de hook, comentários de bloco. Tudo isso é contrato com os projetos que já existem: o kit novo lê o antigo, e a atualização reescreve.

## 4. Execução

**Onda 0 (serial):** o levantamento da seção 3 nos projetos instalados, com fixtures de um projeto e de uma máquina da v1.8.x.

**Onda 1 (em paralelo, um dono por grupo de arquivos):**
- T1 pacote, `bin/`, `package.json` e o aviso de versão;
- T2 a configuração da máquina, com a leitura dupla;
- T3 os prefixos e as mensagens do instalador, do atualizador e do removedor;
- T4 os hooks e os verificadores que citam o nome.

**Onda 2:** README, DOCUMENTACAO, COMO-REPLICAR, ATUALIZAR, CHANGELOG e o site, junto com o plano 3.

**Onda 3, as provas:**
1. `sh testar.sh` verde.
2. `git grep -n "spec-kit"` sobra só nas camadas de compatibilidade e no CHANGELOG, e cada sobra está listada.
3. Instalação nova por `npx prumo` numa pasta vazia.
4. Atualização de um projeto e de uma máquina instalados com a v1.8.x: nada se perde, nada pede passo à mão, e a configuração antiga é lida.
5. Mutação: desligar a leitura do caminho antigo deixa a prova 4 vermelha.
6. CI com as duas rodadas verdes.

**Lançamento, com o dono:** reservar o nome (D1), renomear o repositório (D3), publicar a 2.0.0, publicar a última 1.x de aviso e rodar o `npm deprecate` (D6), e cuidar do DNS (D4).

## 5. Fora deste plano

Ferramentas fora do kit que o procuram pelo nome ou pelo caminho são atualizadas nos repositórios delas, depois da 2.0.0.
