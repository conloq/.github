# Guia do fluxo de trabalho do Mash (Conloq)

Atualizado em 30/12/2026 (Brasília): CodeRabbit revisa todo PR do Back-End e do frontend. Antes, em 13/12/2026: merge sem aprovação obrigatória. Antes, em 12/12/2026: fluxo alinhado ao GAPS, da criação da issue até a entrega da funcionalidade. Estado do GitHub conferido pela API na mesma data.

**Em uma frase:** toda tarefa vira uma issue no GitHub, nasce Draft, é checada contra o código e fica elegível com o carimbo, vira Ready só na Sprint Planning, quem implementa trabalha numa branch, o robô de testes (CI) barra código quebrado e o merge leva a issue para Done sozinho.

**De onde vem este guia.** É a versão curta, para quem implementa e para quem revisa, do ciclo completo (`docs/processo/ciclo-desenvolvimento.md`, no repo de coordenação do Team Lead). Não cria regra nova. Precedência, a mesma em todos os documentos do fluxo: curso (aulas GAPS) > skills `fatec-gaps*` > overlay do Mash (só exceções documentadas) > ciclo de desenvolvimento (fonte do fluxo) > este guia, [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md) e os templates (derivados). **Para implementar, a issue basta:** tudo o que você precisa está nela, neste guia e no EXECUCAO-AGENTE.md.

**O fluxo vive no GitHub.** Colegas e os agentes deles só enxergam issue, board, `AGENTS.md`, templates e CI. Nada fica só na pasta de alguém.

**Vale para todos os repos do Mash:** `conloq/Back-End`, `conloq/frontend`, `conloq/database`, `conloq/documentation`, `conloq/landing-page-conloq`, `conloq/mash-prototipo-iodo` e `conloq/.github`, sem fluxo próprio em nenhum. Em todos: issue pelo template, branch `<tipo>/<N>-<descricao-curta>` e PR com `Closes #N`. `conloq/mash` é o sistema legado: nada novo vai para lá. **Sem aprovação obrigatória** (Haimon, 13/12/2026): nenhum PR precisa de aprovação para o merge. Vale PR + CI verde onde houver CI obrigatório; no repo sem CI obrigatório (ou PR que não dispara check), o merge segue sem esperar check. Revisão de outra pessoa é opcional; quando acontecer, segue o mapa da aula 08 (seção 3, fase C).

**Onde criar a issue** (tipo de mudança → repo):

| Tipo de mudança | Repo |
|---|---|
| Rota, regra ou teste da API; migration do schema (fica em `Back-End/migrations`) | `conloq/Back-End` |
| Tela, componente ou lógica do navegador | `conloq/frontend` |
| Banco: MER, SQL de referência e documentação do schema | `conloq/database` |
| Landing page | `conloq/landing-page-conloq` |
| Documento (artigo, artefatos, pitch, IHC, design), épico e roadmap | `conloq/documentation` |
| Demo de visão do teste de iodo para a banca | `conloq/mash-prototipo-iodo` |
| Template, perfil da org, este guia, automações do Project | `conloq/.github` |

Entrega com rota e tela: uma issue em cada repo, no mesmo épico, a tela `blocked by` a rota.

---

## 1. Quem faz o quê

| Quem | Papel |
|---|---|
| **Haimon** (coordenador do time) | Decide o que entra, discute cada issue com o Team Lead e dá o ok no texto final. Faz o merge dos PRs (dele, dos agentes dele e dos colegas) com o CI verde. |
| **Team Lead** (agente do Haimon) | Coleta os fatos no código, escreve a issue, faz as checagens 1 e 2, publica, escreve o carimbo e muda o Status, sempre com ok do Haimon. Cuida do board, das docs e prepara a revisão. |
| **Quem implementa** | Agentes do Haimon e os colegas, sozinhos ou com os agentes deles (Claude Code, Codex...). Pega uma issue Ready, implementa e abre o PR com `Closes #N`. A pessoa responsável pela issue move o item para In progress ao criar a branch e para In review ao abrir o PR; agente de IA não move coluna, quem dirige o agente move. Não faz merge do próprio PR. |
| **Revisor** (opcional) | Outra pessoa do time, nunca o autor do PR. Não é obrigatório desde 13/12/2026; quando revisa, dá o parecer pelo mapa da aula 08 (seção 3, fase C). |
| **CI** (robô do GitHub) | Roda em todo PR. Back-End: formatação, migrations e testes. frontend: lint e formatação, testes (`npm test`) e build (`npm run build`). Se ficar vermelho, o merge fica travado. |
| **Board** (automação do GitHub) | PR mergeado com `Closes #N` fecha a issue e move o item para Done. |

---

## 2. O fluxo inteiro

```mermaid
flowchart TD
  A[Ideia, bug ou pedido] --> DUP{Já existe issue igual?}
  DUP -- sim --> UPD[Melhora a issue que já existe]
  DUP -- não --> B[Haimon + Team Lead:<br/>fatos do código e rascunho pelo template]
  UPD --> G1
  B --> G1{Checagem 1<br/>tem tudo que precisa?}
  G1 -- falta coisa --> B
  G1 -- ok --> G2{Checagem 2<br/>bate com o código real?}
  G2 -- não bate --> DV[DIVERGENT em Pendências]
  DV --> OK
  G2 -- ok --> OK[Ok do Haimon:<br/>issue publicada em Draft]
  OK --> PD{Pendências vazias?}
  PD -- não --> RES[Fica Draft até resolver] --> G1
  PD -- sim --> PUB[Carimbo Validada em sha data<br/>e Status Backlog, elegível]
  PUB --> SP[Sprint Planning escolhe:<br/>Ready + Sprint + responsável]
  SP --> REV{Quem implementa confere:<br/>código ou issue mudaram<br/>desde o carimbo?}
  REV -- mudou e não bate --> STOP[Para e avisa] --> G1
  REV -- ok --> IMP[Branch tipo/N-descricao<br/>commits pequenos]
  IMP --> DOC[Atualiza docs<br/>ou diz que não precisa]
  DOC --> CHK[Teste mínimo do tipo de mudança<br/>roda os testes e cola a saída real]
  CHK -- falhou --> IMP
  CHK -- ok --> PR[Abre PR com Closes #N]
  PR --> CI{CI obrigatório}
  CI -- vermelho --> IMP
  CI -- verde --> RV{Tem Request Changes<br/>ou Comment pendente?}
  RV -- sim --> IMP
  RV -- não --> MG[Merge na main]
  MG --> DONE[Issue fecha e vai<br/>pra Done sozinha]
  DONE --> SPR[Entrega da sprint:<br/>deploy no Render]
  SPR --> SM{Teste rápido em produção}
  SM -- quebrou --> RB[Volta a versão anterior<br/>e abre bug] --> B
```

---

## 3. Passo a passo, em palavras simples

### Fase A: preparar a issue (Haimon + Team Lead)
1. **Procura duplicata.** Se já existe issue aberta sobre isso, melhora ela. Se a parecida está fechada (o bug voltou, por exemplo), abre uma issue nova que cita a antiga (`Relacionada a conloq/<repo>#N`).
2. **Rascunho pelo template "Especificação"**, no repo onde o código muda, com os nomes reais de arquivo, função, rota, tabela e coluna tirados do código. Nome novo leva "a aprovar".
3. **Checagem 1:** resultado, critérios de aceite, "Checklist de Definição de Pronto (DoD)" só com o específico da entrega, fora do escopo, dependências (também no "blocked by"), épico pai, estimativa de 1 a 8, labels `scope:` e `type:`, Priority, "Como fazer" que dá para executar e "Como testar" com passos que dá para seguir. Issue carimbada antes de 13/12/2026 sem "Como testar" ganha o campo quando for conferida de novo.
4. **Checagem 2:** o Team Lead tenta *provar que a issue está errada* olhando o código, o banco e as outras issues. Contradição não impede publicar: vira `DIVERGENT` em "Pendências", com o esperado e o atual. Coisa que ninguém sabe ainda fica como `A CONFIRMAR`.
5. **Ok do Haimon.** Ele lê o texto final. Só então o Team Lead publica a issue com Status Draft, como sub-issue do épico. Com Pendências, ela fica Draft até resolver e ser conferida de novo.
6. **Carimbo e Backlog.** Pendências vazias e com ok do Haimon, o Team Lead escreve no corpo da issue a linha `Validada em <sha> (<data>)`, com a versão da `main` em que checou, e muda o Status para Backlog. A issue fica **elegível**, ainda não Ready.
7. **Ready só na Sprint Planning.** O time escolhe pelo objetivo da sprint, prioridade e capacidade, e põe Sprint e responsável. **Ninguém pega issue Draft, nem issue sem a linha `Validada em <sha> (<data>)`, em qualquer status.**

### Fase B: implementar (quem pegou a issue)
Regras fixas no `AGENTS.md` do Back-End e do frontend. O passo a passo completo está em [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md).
1. **Confere o carimbo.** Sem a linha `Validada em`: **para e avisa**. Com a linha: vê se o código que a issue cita mudou desde esse SHA e se a própria issue (corpo, critérios, bloqueios) foi editada depois da data. Mudou e não bate mais: **para e avisa**.
2. **Issue diferente do código?** Marca `DIVERGENT` com prova e para naquele ponto. Nunca escolhe sozinho. O que a issue pede pra **criar** e ainda não existe não é `DIVERGENT`: é o trabalho planejado.
3. **Só faz o que a issue pede.** Viu bug fora do escopo? Anota no PR, não mexe.
4. **Branch `<tipo>/<N>-<descricao-curta>`**, commits pequenos, nunca direto na `main`, nunca lê `.env`.
5. **Docs na mesma branch**, ou escreve `Docs: sem impacto` com o motivo.
6. **Código novo traz o teste mínimo** (tabela "Teste novo" do [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md)): rota, 1 teste do sucesso + 1 do erro principal; lógica pura do frontend, 1 caso válido + 1 inválido; tela, build no CI + captura de tela no PR. **Roda os testes e cola a saída real.** Teste que não rodou é "não verificado", nunca "passou".
7. **Abre o PR com `Closes #N` e para.** Issue de outro repo: `Closes conloq/<repo>#N`. Não faz merge do próprio PR. A pessoa responsável pela issue move o item para In review; agente de IA não mexe no board.

### Fase C: entrar na main (CI verde, sem aprovação obrigatória)
1. O CI roda sozinho no PR. Vermelho = merge travado, até pra admin.
   - **Revisão por IA (Back-End e frontend, Haimon, 30/12/2026):** o CodeRabbit revisa todo PR e comenta na linha do problema. O merge espera o check `CodeRabbit` terminar e todo comentário de revisão (na linha do código) ser resolvido: corrija e envie de novo, ou responda por que não se aplica e marque como resolvido. A IA é filtro inicial (aula 04); quem responde pela regra de negócio é a equipe.
   - Exceção: com o limite gratuito esgotado, o check passa com aviso e o PR pode entrar sem revisão da IA. Para pedir a revisão depois, comente `@coderabbitai review`.
   - Pode clicar em "Enable auto-merge": o PR entra sozinho quando os checks passarem e os comentários estiverem resolvidos.
2. **Revisão opcional.** Desde 13/12/2026 (Haimon) o merge não exige aprovação. Se outra pessoa revisar, usa o mapa de parecer da aula 08:
   - **Request Changes:** algum critério parcial, não iniciado ou divergente; quebra do DoD do projeto; evidência ausente; falta `Closes`/`Fixes`/`Resolves`; `console.log` de depuração, código comentado ou lixo no diff.
   - **Comment:** dúvida que impede concluir a revisão. Approve só depois da resposta.
   - **Approve:** só com todos os critérios feitos com evidência e o DoD 100% cumprido. Critério "parcial" ou "não verificado" no PR impede o Approve.
   - Request Changes ou Comment pendente: resolve antes do merge.
3. Merge.
4. **Done automático:** o merge com `Closes #N` e CI verde fecha a issue e o board move ela para Done. Issue fechada como duplicata ou não planejada sai do board (o Team Lead arquiva o item), não vai para Done.
5. **Produção na entrega da sprint:** deploy e teste rápido em produção (`/health` e os fluxos da sprint). Quebrou: volta a versão anterior e abre bug.

**DoD do projeto (vale para todo PR):** endereço único na seção "DoD do projeto (todo PR)" da issue [`conloq/documentation#56`](https://github.com/conloq/documentation/issues/56). A issue traz só o DoD específico da entrega.

---

## 4. As travas contra erro (e a redundância)

Cada erro comum tem **mais de uma barreira**. Se uma falha, a próxima pega.

```mermaid
flowchart LR
  subgraph E1[Issue errada ou velha]
    direction TB
    a1[Checagem 2 antes do carimbo] --> a2[Linha do carimbo na issue] --> a3[Quem implementa reconfere antes de codar] --> a4[DIVERGENT: para e avisa]
  end
  subgraph E2[Código quebrado]
    direction TB
    b1[Teste mínimo no PR<br/>rota: sucesso + erro; tela: build + captura] --> b2[CI obrigatório na main<br/>frontend: lint, teste e build] --> b4[Teste em produção na entrega da sprint]
  end
  subgraph E3[Doc desatualizada]
    direction TB
    c1[Regra no AGENTS.md] --> c2[Seção obrigatória no template do PR]
  end
```

| Erro | 1ª barreira | 2ª barreira | 3ª barreira |
|---|---|---|---|
| Issue duplicada | busca antes de criar | Team Lead audita o board | |
| Issue vaga | template obriga os campos | checagem 1 | issue fica Draft, ninguém pega |
| Issue contradiz o código | checagem 2 | quem implementa reconfere | `DIVERGENT` |
| Código ou issue mudou depois do carimbo | linha do carimbo com o SHA e a data | quem implementa reconfere no início | |
| Sai do escopo | regra no `AGENTS.md` | seção "fora do escopo" no PR | revisão opcional |
| Código quebrado | teste mínimo no PR | **CI obrigatório** | teste em produção na entrega da sprint |
| PR entra sem ninguém olhar | CI obrigatório + evidência no PR | CodeRabbit no Back-End e no frontend, salvo limite gratuito esgotado | revisão opcional de outra pessoa |
| Doc velha | regra no `AGENTS.md` | template do PR pede | revisão opcional |
| Agente inventa resultado | regra "cola a saída real" | CI roda de verdade | |
| Vazamento de segredo | agente não lê `.env` | regra "evidência sem segredo" | |
| Quebrou em produção | teste rápido na entrega da sprint | voltar versão + bug novo | |
| Mesmo erro se repetindo | retro da sprint | vira proposta no `fatec-skills`; as cópias travadas das skills não se editam | |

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

## 5. O que trava de verdade hoje (conferido pela API em 12/12/2026, Brasília)

| Trava | Back-End | frontend |
|---|---|---|
| Regras no `AGENTS.md` + `CLAUDE.md` | ✓ | ✓ |
| Template do PR (vem do `conloq/.github`) | ✓ | ✓ |
| Template de issue "Especificação" (vem do `conloq/.github`) | ✓ | ✓ |
| CI roda em todo PR | ✓ `test-and-lint`: instala, formatação, migrations ida e volta, testes (Node 22) | ✓ `Lint and Format`: lint e formatação; `Test and Build`: `npm ci`, `npm test`, `npm run build` |
| CI obrigatório na `main` | ✓ | ✓ `Lint and Format` e `Test and Build` |
| Merge espera o check `CodeRabbit` (desde 30/12/2026) | ✓ | ✓ |
| Vale até pra admin | ✓ | ✓ |
| Sem force push na `main` | ✓ | ✓ |
| Conversas do PR resolvidas antes do merge | ✓ | ✓ |
| Aprovação cai com commit novo | ✓ | ✓ |
| Aprovação exigida | 0 (desde 13/12/2026) | 0 (desde 13/12/2026) |

Board (Project #2): Status Draft, Backlog, Ready, In progress, In review e Done. A coluna Test saiu em 12/12/2026 (tinha 0 itens). Issue fechada e PR mergeado movem o item para Done (✓); quem adiciona a issue ao board põe Draft.

---

## 6. Buracos que ainda existem

Nenhuma destas linhas tem decisão ainda.

| Buraco | Risco | Como fechar |
|---|---|---|
| Carimbo escrito à mão | esquecer a linha ou não reconferir | proposta, não decidida: campo "Arquivos que toca", check de CI com `git log <sha>..HEAD -- <arquivos>` e Action que escreve a linha |
| Branch não precisa estar atualizada com a `main` | dois PRs verdes juntos podem quebrar | ligar "require branches to be up to date" |
| Teste em produção e voltar versão | manual, só na entrega da sprint | depois, se der tempo |
| Duplicata e não planejada vão para Done pela automação | contar como entrega | o Team Lead arquiva o item à mão |
| Retro ligada à skill | existe a regra, não está na rotina da sprint | colocar na pauta da retro |

Regra até fechar: **quem faz o passo confere à mão e cola a prova no PR ou na issue. Sem prova, não avança.**

---

## 7. Onde está cada coisa

| Preciso de | Onde |
|---|---|
| Este guia | `conloq/.github/FLUXO.md` |
| Ciclo completo (fonte do fluxo) | `docs/processo/ciclo-desenvolvimento.md` no repo de coordenação do Team Lead |
| Como executar uma issue | [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md) |
| DoD do projeto | seção "DoD do projeto (todo PR)" da `conloq/documentation#56` |
| Regras de cada repo | `AGENTS.md` do Back-End e do frontend |
| Exceções do Mash às regras do curso | `docs/processo/overlay-gaps-mash.md` no repo de coordenação |
| Status de cada issue | board da org, Project #2 "Mash" |
| Decisões e datas de sprint | issue `conloq/documentation#56` (roadmap) |
| Se a issue foi checada, e contra qual código | a linha `Validada em <sha> (<data>)` no corpo da issue |
| Skills do fluxo | `haimonvieira/fatec-skills` (cópias travadas em `.agents/skills/fatec-gaps*` no repo de coordenação) |
