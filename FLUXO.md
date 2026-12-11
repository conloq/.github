# Guia do fluxo de trabalho do Mash (Conloq)

Atualizado em 11/12/2026 com as decisões do Haimon de 10/12/2026. Estado do GitHub conferido só lendo em 11/12/2026, 16:30 (Brasília).

**Em uma frase:** toda tarefa vira uma issue no GitHub, nasce Draft, só vira Ready depois de checada contra o código, quem implementa trabalha numa branch, o robô de testes (CI) barra código quebrado, outra pessoa aprova, e o merge leva a issue para Done sozinho.

**O fluxo vive no GitHub.** Colegas e os agentes deles só enxergam issue, board, `AGENTS.md`, templates e CI. Nada fica só na pasta de alguém.

---

## 1. Quem faz o quê

| Quem | Papel |
|---|---|
| **Haimon** (team lead) | Escreve as issues, decide o que entra. |
| **Team Lead** (agente do Haimon) | Checa a issue Draft contra o código, escreve a linha do carimbo, cuida do board, das docs e dos repos, prepara a revisão. |
| **Quem implementa** | Agentes do Haimon e os colegas, sozinhos ou com os agentes deles (Claude Code, Codex...). Pega uma issue Ready, implementa e abre o PR com `Closes #N`. Não faz merge do próprio PR sem a aprovação de outra pessoa. |
| **Revisor** | Outra pessoa do time, nunca o autor do PR. Aprova ou pede mudança contra os critérios da issue. |
| **CI** (robô do GitHub) | Roda em todo PR. Back-End: formatação, migrations e testes. frontend: hoje o obrigatório é só lint e formatação (veja a seção 6). Se ficar vermelho, o merge fica travado. |
| **Board** (automação do GitHub) | PR mergeado com `Closes #N` fecha a issue e move o item para Done. |

---

## 2. O fluxo inteiro

```mermaid
flowchart TD
  A[Ideia, bug ou pedido] --> DUP{Já existe issue igual?}
  DUP -- sim --> UPD[Melhora a issue que já existe]
  DUP -- não --> B[Issue Draft no GitHub<br/>template obriga os campos]
  B --> G1{Checagem 1<br/>tem tudo que precisa?}
  G1 -- falta coisa --> B
  G1 -- ok --> G2{Checagem 2<br/>bate com o código real?}
  G2 -- não bate --> B
  G2 -- ok --> PUB[Ready + linha do carimbo<br/>Validada em sha data]
  PUB --> SP[Entra na sprint<br/>só se estiver Ready]
  SP --> REV{Quem implementa confere:<br/>o código mudou desde o carimbo?}
  REV -- mudou e não bate --> STOP[Para e avisa] --> B
  REV -- ok --> IMP[Branch curta<br/>commits pequenos]
  IMP --> DOC[Atualiza docs<br/>ou diz que não precisa]
  DOC --> CHK[Escreve o teste mínimo do tipo de mudança<br/>roda os testes e cola a saída real]
  CHK -- falhou --> IMP
  CHK -- ok --> PR[Abre PR com Closes #N]
  PR --> CI{CI obrigatório}
  CI -- vermelho --> IMP
  CI -- verde --> RV{1 aprovação de outra pessoa<br/>contra a issue}
  RV -- pediu mudança --> IMP
  RV -- ok --> MG[Merge na main]
  MG --> DONE[Issue fecha e vai<br/>pra Done sozinha]
  DONE --> SPR[Entrega da sprint:<br/>deploy no Render]
  SPR --> SM{Teste rápido em produção}
  SM -- quebrou --> RB[Volta a versão anterior] --> B
```

---

## 3. Passo a passo, em palavras simples

### Fase A: preparar a issue (Haimon escreve, Team Lead checa)
1. **Procura duplicata.** Se já existe issue sobre isso (aberta ou fechada), melhora ela em vez de criar outra.
2. **Issue nasce Draft no GitHub**, no repo onde o código muda, pelo template "Especificação". O template obriga os campos. **Ninguém pega issue Draft.**
3. **Checagem 1:** a issue tem problema, critérios de aceite, o que está fora do escopo e como provar?
4. **Checagem 2:** o Team Lead tenta *provar que a issue está errada* olhando o código, o banco e as outras issues. Rota, campo ou valor errado segura o Ready até a issue ser corrigida.
5. Coisa que ninguém sabe ainda fica em "Pendências" como `A CONFIRMAR`, e a issue continua Draft.
6. **Carimbo e Ready.** Passou nas duas checagens: o Team Lead escreve na issue a linha `Validada em <sha> (<data>)`, com a versão da `main` em que checou, e a issue vai para Ready.

### Fase B: implementar (quem pegou a issue)
Regras fixas no `AGENTS.md` do Back-End e do frontend. O guia completo está em [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md).
1. **Confere o carimbo:** lê a linha `Validada em <sha> (<data>)` e vê se o código que a issue cita mudou desde esse SHA. Se mudou e não bate mais, **para e avisa**.
2. **Issue diferente do código?** Marca `DIVERGENT` com prova e para naquele ponto. Nunca escolhe sozinho. O que a issue pede pra **criar** e ainda não existe não é `DIVERGENT`: é o trabalho planejado.
3. **Só faz o que a issue pede.** Viu bug fora do escopo? Anota no PR, não mexe.
4. **Branch curta**, commits pequenos, nunca direto na `main`, nunca lê `.env`.
5. **Docs na mesma branch**, ou escreve `Docs: sem impacto` com o motivo.
6. **Código novo traz o teste mínimo** (tabela "Teste novo" do [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md)). Rota nova ou alterada: 1 teste do sucesso + 1 do erro principal, ligados aos critérios de aceite. Lógica pura do frontend: 1 caso válido + 1 inválido. Tela: nenhum teste novo, vale o build no CI e a captura de tela no PR. Código antigo que o PR não tocou fica sem teste por enquanto. **Roda os testes e cola a saída real.** Teste que não rodou é "não verificado", nunca "passou".
7. **Abre o PR com `Closes #N` e para.** Não aprova nem faz merge do próprio PR, não mexe no board.

### Fase C: entrar na main (CI + 1 aprovação)
1. O CI roda sozinho no PR. Vermelho = merge travado, até pra admin.
2. **1 aprovação de outra pessoa**, que confere se o PR cumpre os critérios da issue e tem os testes. Commit novo depois da aprovação derruba a aprovação: precisa aprovar de novo.
3. Merge.
4. **Done automático:** o merge com `Closes #N` fecha a issue e o board move ela para Done. A prova fica no PR: CI verde, aprovação, testes e docs.
5. **Produção na entrega da sprint:** deploy e teste rápido em produção (`/health` e os fluxos da sprint). Quebrou: volta a versão anterior e abre bug.

---

## 4. As travas contra erro (e a redundância)

Cada erro comum tem **mais de uma barreira**. Se uma falha, a próxima pega.

```mermaid
flowchart LR
  subgraph E1[Issue errada ou velha]
    direction TB
    a1[Checagem 2 antes do Ready] --> a2[Linha do carimbo na issue] --> a3[Quem implementa reconfere antes de codar] --> a4[DIVERGENT: para e avisa]
  end
  subgraph E2[Código quebrado]
    direction TB
    b1[Teste mínimo no PR<br/>rota: sucesso + erro; tela: build + print] --> b2[CI obrigatório na main<br/>frontend: hoje só lint] --> b3[1 aprovação de outra pessoa] --> b4[Teste em produção na entrega da sprint]
  end
  subgraph E3[Doc desatualizada]
    direction TB
    c1[Regra no AGENTS.md] --> c2[Seção obrigatória no template do PR] --> c3[1 aprovação de outra pessoa]
  end
```

| Erro | 1ª barreira | 2ª barreira | 3ª barreira |
|---|---|---|---|
| Issue duplicada | busca antes de criar | Team Lead audita o board | |
| Issue vaga | template obriga os campos | checagem 1 | issue fica Draft, ninguém pega |
| Issue contradiz o código | checagem 2 | quem implementa reconfere | `DIVERGENT` |
| Código mudou depois da issue | linha do carimbo com o SHA | quem implementa reconfere no início | |
| Sai do escopo | regra no `AGENTS.md` | seção "fora do escopo" no PR | aprovação de outra pessoa |
| Código quebrado | teste mínimo no PR (rota: sucesso + erro; tela: build + print) | **CI obrigatório** | aprovação + teste em produção na entrega da sprint |
| PR entra sem ninguém olhar | 1 aprovação de outra pessoa | aprovação cai com commit novo | |
| Doc velha | regra no `AGENTS.md` | template do PR pede | aprovação de outra pessoa |
| Agente inventa resultado | regra "cola a saída real" | CI roda de verdade | |
| Vazamento de segredo | agente não lê `.env` | regra "evidência sem segredo" | |
| Quebrou em produção | teste rápido na entrega da sprint | voltar versão + bug novo | |
| Mesmo erro se repetindo | retro da sprint | vira ajuste na skill `fatec-gaps` | |

### Por que existem 3 camadas de regra
Agentes diferentes leem arquivos diferentes. Então a mesma regra mora em lugares que se cobrem:

```mermaid
flowchart TD
  R[Regras do fluxo] --> AG[AGENTS.md no repo<br/>Codex e outros leem]
  R --> CL[CLAUDE.md com @AGENTS.md<br/>Claude Code lê]
  R --> EX[EXECUCAO-AGENTE.md<br/>no conloq/.github, o detalhe]
  R --> TP[Template do PR<br/>obriga a preencher]
  R --> CI[CI obrigatório<br/>única trava que ninguém pula]
```

Texto é conselho: o agente pode ignorar. **O CI obrigatório é a única trava que bloqueia de verdade.**

---

## 5. O que trava de verdade hoje (conferido só lendo em 11/12/2026, 16:30, Brasília)

| Trava | Back-End | frontend |
|---|---|---|
| Regras no `AGENTS.md` + `CLAUDE.md` | ✓ | ✓ |
| Template do PR (vem do `conloq/.github`) | ✓ | ✓ |
| Template de issue "Especificação" (vem do `conloq/.github`) | ✓ | ✓ |
| CI roda em todo PR | ✓ `test-and-lint`: instala, formatação, migrations ida e volta, testes (Node 22) | ✓ `Lint and Format`: lint e formatação; `test-and-build.yml` existe, mas não é obrigatório |
| CI obrigatório na `main` | ✓ | ✓ só `Lint and Format` |
| Vale até pra admin | ✓ | ✓ |
| Sem force push na `main` | ✓ | ✓ |
| Conversas do PR resolvidas antes do merge | ✓ | ✓ |
| Aprovação cai com commit novo | ✓ | ✓ |
| 1 aprovação exigida | ✗ (0) | ✗ (0) |

Board (Project #2): issue fechada e PR mergeado movem o item para Done (✓). Status Draft ainda não existe (✗).

---

## 6. Buracos que ainda existem

As três primeiras linhas já são regra decidida em 10/12/2026, mas o GitHub ainda **não** força. As outras ainda não têm decisão.

| Buraco | Risco | Como fechar |
|---|---|---|
| **1 aprovação decidida, GitHub exige 0** | um PR com CI verde entra sem ninguém revisar | ligar 1 aprovação na proteção da `main` do Back-End e do frontend (os 4 do time têm permissão de escrita, então conseguem aprovar) |
| **frontend: `npm test` e `npm run build` decididos, mas não obrigatórios** | tela quebrada passa se o lint estiver ok | marcar o job do `test-and-build.yml` como check obrigatório |
| **Status Draft decidido, não existe no board** | issue nova cai em Backlog e parece pronta para pegar | criar a opção Draft no Status do Project #2 |
| Carimbo escrito à mão | esquecer a linha ou não reconferir | proposta, não decidida: campo "Arquivos que toca", check de CI com `git log <sha>..HEAD -- <arquivos>` e Action que escreve a linha |
| Branch não precisa estar atualizada com a `main` | dois PRs verdes juntos podem quebrar | ligar "require branches to be up to date" |
| Teste em produção e voltar versão | manual, só na entrega da sprint | depois, se der tempo |
| Retro ligada à skill | existe a regra, não está na rotina da sprint | colocar na pauta da retro |

Regra até fechar: **quem faz o passo confere à mão e cola a prova no PR ou na issue. Sem prova, não avança.**

---

## 7. Onde está cada coisa

| Preciso de | Onde |
|---|---|
| Este guia | `conloq/.github/FLUXO.md` |
| Ciclo completo (versão técnica) | `docs/processo/ciclo-desenvolvimento.md` no repo do Team Lead |
| Como o agente executa uma issue | [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md) |
| Regras de cada repo | `AGENTS.md` do Back-End e do frontend |
| Coisas só do Mash | `docs/processo/overlay-gaps-mash.md` no repo do Team Lead |
| Status de cada issue | board da org, Project #2 "Mash" |
| Decisões e datas de sprint | issue `conloq/documentation#56` (roadmap) |
| Se a issue foi checada, e contra qual código | a linha `Validada em <sha> (<data>)` na própria issue |
| Skills do fluxo | `.agents/skills/fatec-gaps*` no repo do Team Lead |
