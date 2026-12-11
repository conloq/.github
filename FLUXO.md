# Guia do fluxo de trabalho do Mash (Conloq)

Atualizado em 10/12/2026, conferido no GitHub nesse dia.

**Em uma frase:** toda tarefa vira uma issue bem checada, o agente implementa numa branch, o robô de testes (CI) barra código quebrado, alguém confere, e só então entra na `main`.

---

## 1. Quem faz o quê

| Quem | Papel |
|---|---|
| **Haimon** (team lead) | Decide o que entra, revisa, faz merge. Única pessoa que diz "Done". |
| **Team Lead** (agente no OpenBot) | Escreve e checa as issues, cuida do board, das docs e dos repos. |
| **Agente dev** (Claude Code ou Codex) | Pega uma issue pronta, implementa e abre o PR. Para aí. |
| **CI** (robô do GitHub) | Roda em todo PR. Back-End: formatação, migrations e testes. frontend: só lint e formatação (ainda não roda testes nem build). Se ficar vermelho, o merge fica travado. |

---

## 2. O fluxo inteiro

```mermaid
flowchart TD
  A[Ideia, bug ou pedido] --> B[Rascunho da issue<br/>no repo do Team Lead]
  B --> DUP{Já existe issue igual?}
  DUP -- sim --> UPD[Melhora a issue que já existe]
  DUP -- não --> G1{Checagem 1<br/>tem tudo que precisa?}
  G1 -- falta coisa --> B
  G1 -- ok --> G2{Checagem 2<br/>bate com o código real?}
  G2 -- não bate --> B
  G2 -- ok --> PUB[Publica a issue<br/>com carimbo da versão do código]
  PUB --> SP[Entra na sprint<br/>só se estiver Ready]
  SP --> REV{Agente confere de novo:<br/>o código mudou desde o carimbo?}
  REV -- mudou e não bate --> STOP[Agente para e avisa] --> B
  REV -- ok --> IMP[Branch curta<br/>commits pequenos]
  IMP --> DOC[Atualiza docs<br/>ou diz que não precisa]
  DOC --> CHK[Roda testes local<br/>e cola a saída real]
  CHK -- falhou --> IMP
  CHK -- ok --> PR[Abre PR e PARA]
  PR --> CI{CI obrigatório}
  CI -- vermelho --> IMP
  CI -- verde --> RV{Revisão humana<br/>contra a issue}
  RV -- faltou algo --> IMP
  RV -- ok --> MG[Merge na main]
  MG --> PROD{Vai pra produção?}
  PROD -- não --> DONE
  PROD -- sim --> DEP[Deploy no Render]
  DEP --> SM{Teste rápido em produção}
  SM -- quebrou --> RB[Volta a versão anterior] --> B
  SM -- ok --> DONE[Done com provas]
```

---

## 3. Passo a passo, em palavras simples

### Fase A: preparar a issue (Team Lead)
1. **Rascunho primeiro.** A ideia vira um arquivo em `specs/` no repo do Team Lead, nunca direto no GitHub.
2. **Procura duplicata.** Se já existe issue sobre isso, melhora ela em vez de criar outra.
3. **Checagem 1:** a issue tem problema, critérios de aceite, o que está fora do escopo e como provar?
4. **Checagem 2:** tenta *provar que a issue está errada* olhando o código, o banco e as outras issues. Rota, campo ou valor errado barra a publicação.
5. **Publica com carimbo.** A issue guarda a versão do código (SHA) em que foi checada.
6. Coisa que ninguém sabe ainda fica escrita como `A CONFIRMAR`, e a issue nasce `Draft`, não `Ready`.

### Fase B: implementar (agente dev)
Regras fixas no `AGENTS.md` do Back-End e do frontend. O guia completo está em [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md).
1. **Confere o carimbo:** o código mudou desde que a issue foi checada? Se mudou e não bate mais, **para e avisa**.
2. **Issue diferente do código?** Marca `DIVERGENT` com prova e para naquele ponto. Nunca escolhe sozinho. O que a issue pede pra **criar** e ainda não existe não é `DIVERGENT`: é o trabalho planejado.
3. **Só faz o que a issue pede.** Viu bug fora do escopo? Anota no PR, não mexe.
4. **Branch curta**, commits pequenos, nunca direto na `main`, nunca lê `.env`.
5. **Docs na mesma branch**, ou escreve `Docs: sem impacto` com o motivo.
6. **Escreve o teste essencial** (rota: sucesso + erro principal; lógica do frontend: válido + inválido), **roda os testes e cola a saída real.** Teste que não rodou é "não verificado", nunca "passou".
7. **Abre o PR e para.** Não faz merge, não mexe no board.

### Fase C: entrar na main (CI + revisão humana)
1. O CI roda sozinho no PR. Vermelho = merge travado, até pra admin.
2. Uma pessoa confere se o PR cumpre os critérios da issue.
3. Merge. Se a mudança vai pra produção: deploy e teste rápido em produção (`/health` e o fluxo que mudou).
4. **Done só com provas:** PR mergeado, CI verde e, se foi pra produção, deploy e teste em produção.

---

## 4. As travas contra erro (e a redundância)

Cada erro comum tem **mais de uma barreira**. Se uma falha, a próxima pega.

```mermaid
flowchart LR
  subgraph E1[Issue errada ou velha]
    direction TB
    a1[Checagem 2 antes de publicar] --> a2[Carimbo do SHA] --> a3[Agente reconfere antes de codar] --> a4[DIVERGENT: para e avisa]
  end
  subgraph E2[Código quebrado]
    direction TB
    b1[Agente roda testes local] --> b2[CI obrigatório na main<br/>frontend: só lint] --> b3[Revisão humana] --> b4[Teste em produção + voltar versão]
  end
  subgraph E3[Doc desatualizada]
    direction TB
    c1[Regra no AGENTS.md] --> c2[Seção obrigatória no template do PR] --> c3[Revisão humana]
  end
```

| Erro | 1ª barreira | 2ª barreira | 3ª barreira |
|---|---|---|---|
| Issue duplicada | busca antes de publicar | Team Lead audita o board | |
| Issue vaga | checagem 1 | issue nasce Draft, não Ready | |
| Issue contradiz o código | checagem 2 | agente reconfere | `DIVERGENT` |
| Código mudou depois da issue | carimbo do SHA | agente reconfere no início | |
| Agente sai do escopo | regra no `AGENTS.md` | seção "fora do escopo" no PR | revisão humana |
| Código quebrado | testes local do agente | **CI obrigatório** | teste em produção |
| Doc velha | regra no `AGENTS.md` | template do PR pede | revisão humana |
| Agente inventa resultado | regra "cola a saída real" | CI roda de verdade | |
| Vazamento de segredo | agente não lê `.env` | regra "evidência sem segredo" | |
| Quebrou em produção | teste rápido pós-deploy | voltar versão + bug novo | |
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

## 5. O que trava de verdade hoje (conferido em 10/12/2026)

| Trava | Back-End | frontend |
|---|---|---|
| Regras no `AGENTS.md` + `CLAUDE.md` | ✓ | ✓ |
| Template do PR (vem do `conloq/.github`) | ✓ | ✓ |
| CI roda em todo PR | ✓ `test-and-lint`: instala, formatação, migrations ida e volta, testes (Node 22) | ✓ `Lint and Format`: só lint e formatação |
| CI obrigatório na `main` | ✓ | ✓ |
| Vale até pra admin | ✓ | ✓ |
| Sem force push na `main` | ✓ | ✓ |
| Conversas do PR resolvidas antes do merge | ✓ | ✓ |
| Último CI na `main` | verde | verde |

---

## 6. Buracos que ainda existem

Isso **não** está travado ainda.

| Buraco | Risco | Como fechar |
|---|---|---|
| **0 aprovações exigidas** | um PR com CI verde entra sem ninguém revisar | exigir 1 aprovação (mas aí ninguém aprova o próprio PR) |
| **frontend: CI não roda testes nem build** | tela quebrada passa se o lint estiver ok | adicionar `npm test` e `npm run build` no CI |
| Branch não precisa estar atualizada com a `main` | dois PRs verdes juntos podem quebrar | ligar "require branches to be up to date" |
| Teste em produção e voltar versão | manual, ninguém automatizou | depois, se der tempo |
| Retro ligada à skill | existe a regra, não está na rotina da sprint | colocar na pauta da retro |

Regra até fechar: **quem faz o passo confere à mão e cola a prova na issue. Sem prova, não avança.**

---

## 7. Onde está cada coisa

| Preciso de | Onde |
|---|---|
| Este guia | `conloq/.github/FLUXO.md` |
| Ciclo completo (versão técnica) | `docs/processo/ciclo-desenvolvimento.md` no repo do Team Lead |
| Como o agente executa uma issue | [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md) |
| Regras de cada repo | `AGENTS.md` do Back-End e do frontend |
| Coisas só do Mash | `docs/processo/overlay-gaps-mash.md` no repo do Team Lead |
| Rascunhos de issue | `specs/` no repo do Team Lead |
| Decisões e datas de sprint | issue `conloq/documentation#56` (roadmap) |
| Skills do fluxo | `.agents/skills/fatec-gaps*` no repo do Team Lead |
