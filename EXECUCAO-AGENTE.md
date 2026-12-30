# Execução de issue por agente

Como um agente de IA executa qualquer issue da Conloq/Mash. A issue diz **o que** fazer (formato GAPS: Contrato, Regras de Negócio, Como fazer, Fora do Escopo, Critérios de Aceitação, Como testar, Evidências Esperadas, DoD). Este arquivo diz **como** executar. Vale para Back-End e frontend. As regras curtas estão na seção "Implementing an issue" do `AGENTS.md` de cada repo; este arquivo é o detalhe.

Sem `gh` (ou sem login): leia a issue e os comentários pela API REST pública, `curl -s https://api.github.com/repos/conloq/<repo>/issues/<n>` e `.../issues/<n>/comments?per_page=100`. Siga o cabeçalho `Link` até ler todas as páginas de comentários: decisão de escopo pode estar no último.

Se este arquivo e a issue divergirem, a issue vale para o escopo e este arquivo vale para o método. Divergência entre a issue e o código não se resolve sozinho: vira `DIVERGENT` (passo 2).

De onde vem: versão curta, para quem implementa, do ciclo completo (`docs/processo/ciclo-desenvolvimento.md`, no repo de coordenação do Team Lead); não cria regra nova. Precedência, a mesma em todos os documentos do fluxo: curso (aulas GAPS) > skills `fatec-gaps*` > overlay do Mash (só exceções documentadas) > ciclo de desenvolvimento (fonte do fluxo) > [FLUXO.md](FLUXO.md), este arquivo e os templates (derivados). Você não precisa abrir o repo de coordenação: a issue, o [FLUXO.md](FLUXO.md) e este arquivo bastam. DoD de todo PR: seção "DoD do projeto (todo PR)" da `conloq/documentation#56`.

```mermaid
flowchart TD
  A[1. Revalidar a issue<br/>contra o HEAD] -->|instrução não bate<br/>com o código| X[PARAR e reportar]
  A -->|ok| B[2. Ler Contrato e<br/>Regras de Negócio]
  B -->|diverge do código| D[DIVERGENT com evidência<br/>parar naquele ponto]
  B -->|ok| C[3. Recortar o escopo]
  C --> E[4. Branch curta<br/>commits pequenos]
  E --> F[5. Atualizar docs<br/>ou declarar sem impacto]
  F --> G[6. Rodar checks<br/>e colar saída real]
  G -->|falhou| E
  G -->|ok| H[7. Abrir PR<br/>critério para evidência]
  H --> I[8. Parar: Done não é do agente]
```

## 1. Revalide a issue antes de tocar no código

1. Atualize as refs sem integrar: `git fetch origin`. Trabalhe a partir de `origin/main`.
2. Ache no corpo da issue a linha `Validada em <sha> (<data>)`, escrita pelo Team Lead quando a issue passou nas checagens. **Issue sem a linha `Validada em`: pare e avise.** Ninguém pega issue sem carimbo, em qualquer status.
3. Liste os arquivos, rotas, models e migrations que a issue cita (inclusive em `Como fazer`) e veja se algum mudou depois do carimbo: `git log --oneline <sha>..origin/main -- <arquivos citados>`.
4. Veja também se a própria issue mudou depois da data do carimbo: corpo, critérios de aceite e bloqueios (histórico de edição da issue e `updated_at`, comentários com decisão), e se outro repo que ela cita mudou o que ela usa.
5. Se algo mudou: releia cada arquivo citado em `origin/main` e confira cada instrução da issue contra ele e contra o texto atual da issue.
6. Se uma instrução não bate mais com o código ou com a issue: **pare e reporte**. Não implemente. Informe o arquivo ou a seção, o commit ou a edição que mudou e a instrução afetada. A issue volta para conferência do Team Lead.

## 2. Leia Contrato e Regras de Negócio

1. Leia `Contrato` e `Regras de Negócio` inteiros antes de planejar.
2. Compare com o código em `origin/main`, o `config/swagger.json` (Back-End) e o `AGENTS.md` do repo.
3. Se divergir, marque `DIVERGENT` no seu relatório com:
   - **Esperado:** o que a issue diz, com a seção.
   - **Atual:** o que o código faz, com `arquivo:linha` e SHA.
4. Rota, função ou comportamento que a issue pede para **criar** e que ainda não existe é o trabalho planejado, não `DIVERGENT`. `DIVERGENT` é premissa velha ou comportamento existente que contradiz a issue.
5. Pare só no ponto divergente. Siga com o resto se ele não depender do ponto parado.
6. Nunca escolha sozinho entre issue e código. Nunca mude o contrato por conveniência do código.

## 3. Toque só no que a issue pede

- Altere só o que `Como fazer` e os Critérios de Aceitação pedem.
- Tudo em `Fora do Escopo` é proibido, mesmo que pareça fácil.
- Achou bug ou melhoria fora do escopo: anote no PR em "Fora do escopo encontrado". Não corrija.

## 4. Implemente em branch curta

- Uma branch por issue, a partir de `origin/main`: `<tipo>/<N>-<descricao-curta>`, com o número da issue. Criou a branch: avise a pessoa responsável pela issue, que move o item para In progress (você não move).
- Commits pequenos, um passo lógico cada, no padrão `tipo: descrição` (`feat`, `fix`, `refactor`, `docs`, `chore`, `ci`).
- Nunca faça commit direto na `main`.
- Não leia `.env`. Use `.env.example`.
- Migration só em banco descartável. Nunca em banco compartilhado ou de produção.

### Teste novo: só o essencial

Vale para código novo ou alterado a partir de 10/12/2026. Código antigo que você não tocou não precisa ganhar teste.

| Mudou | Teste obrigatório | Como |
|---|---|---|
| Rota do Back-End (nova ou alterada) | 1 teste do sucesso + 1 teste do erro principal que a issue pede (ex.: 400, 404, 409) | `node:test` + `fetch` em `test/<assunto>.test.js`, no mesmo jeito do `test/smoke.test.js` |
| Lógica pura no frontend (validação, cálculo, formatação em `src/services/`) | 1 teste do caso válido + 1 do inválido | caso novo com `node:test` dentro de `scripts/verify-frontend.mjs`, como o teste de `validarRampa` (o `npm test` roda só esse arquivo: arquivo novo em `scripts/` nunca roda) |
| Tela do frontend | nenhum teste novo; o CI roda `npm run build` e a evidência é a captura de tela (exceção documentada à aula 08, nível 1) | |
| Só docs, CI ou config | nenhum | |

- Não instale biblioteca de teste nova, não crie meta de cobertura, não escreva teste para código fora da issue.
- O teste nasce dos Critérios de Aceitação: cada critério sobre comportamento de rota tem pelo menos um teste.
- Escreva o teste, veja ele **falhar** sem a sua mudança quando der, e passar com ela.

## 5. Atualize a documentação ANTES de abrir o PR

Mudou algo que está documentado: atualize na **mesma branch**. Nada documentado mudou: diga isso no PR, com o motivo em uma linha.

**PR com impacto em docs não declarado não está pronto.**

Onde cada coisa está documentada:

| Se você mudou                                                   | Atualize                                                                                       | Repo            |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | --------------- |
| Rota, payload, status, mensagem de erro                         | `config/swagger.json`                                                                          | Back-End        |
| Comando, script, porta, setup                                   | `README.md` e a seção de comandos do `AGENTS.md`                                               | o repo alterado |
| Variável de ambiente                                            | `.env.example` e `README.md`                                                                   | o repo alterado |
| Regra para quem trabalha no repo (limite, convenção, fronteira) | `AGENTS.md`                                                                                    | o repo alterado |
| Evidência de rota criada ou alterada                            | `docs/evidence/<issue>-<tema>.md`, no formato dos que já existem                               | Back-End        |
| Tela, rota de tela ou chamada nova à API                        | `README.md` e `AGENTS.md`                                                                      | frontend        |
| Tabela ou coluna (migration)                                    | a migration é a fonte. A documentação de referência em `conloq/database` fica para o Team Lead | Back-End        |

Regras:

- Docs descrevem o código como ele está na sua branch. Não copie status de issue nem de sprint para doc.
- O contrato decidido mora na issue. Se a sua mudança exigiria mudar o contrato, isso é `DIVERGENT` (passo 2), não atualização de doc.
- Doc em **outro** repositório (`conloq/documentation`, `conloq/database`, outro repo de produto): não edite nesse PR. Liste em "Impacto em outro repo" no PR. O Team Lead propaga.
- O estado do projeto mora no board (Project #2) e no roteiro `conloq/documentation#56`. Quem atualiza é o Team Lead, depois do merge. Não é passo do agente.

## 6. Rode os checks e cole a saída real

Rode os passos de `Como testar` e os comandos de `Evidências Esperadas` da issue e os checks do repo:

| Repo     | Checks                                                                                                                                                                                                                                                         |
| -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Back-End | `npm test`, `npm run format:check` (contra MySQL descartável quando o teste precisa de banco). Mudou rota: também `npm run db:migrate`, `npm start` e chamada de cada rota alterada. O CI roda `npm test` e `format:check` no job `test-and-lint`, com Node 22 |
| frontend | `npm test`, `npm run lint`, `npm run format:check`, `npm run build` (e `npm run build:css` quando mudou classe)                                                                                                                                                |

- Cole a saída real no PR, resumida no que prova o critério.
- Check que você não rodou é **não verificado**. Diga isso e o motivo. Nunca escreva resultado que não viu.
- Check vermelho: volte ao passo 4.
- Evidência sem segredo: sem token, senha, host de banco ou dado real de usuário.

## 7. Abra o PR

Use o template do repo. Ele pede:

- **Issue:** `Closes #<n>` (também valem `Fixes` e `Resolves`) quando a issue está no mesmo repo do PR (o normal: tela no `frontend`, rota no `Back-End`). Issue em outro repo: `Closes conloq/<repo>#<n>`. `Fixes` para bug.
- **Critérios para evidência:** cada Critério de Aceitação com a prova (saída de comando, resposta HTTP, screenshot) ou `não verificado` e o motivo.
- **Documentação atualizada:** os arquivos de doc alterados, ou `Docs: sem impacto` com o motivo.
- **Checks rodados:** comando e resultado de cada um.
- **Revisão do próprio diff (aula 08, etapa 3):** sem `console.log` de depuração, sem código comentado, sem lixo no diff (`dist/`, `.DS_Store`, `node_modules`, `.env`).

No Back-End e no frontend, o CodeRabbit revisa o PR e o merge espera o check dele: corrija ou responda cada comentário de revisão e marque como resolvido. Com o limite gratuito esgotado, o check passa sem revisão.

Revisão de outra pessoa é opcional (o merge não exige aprovação desde 13/12/2026). Quando houver, o revisor dá o parecer pelo mapa da aula 08 (seção 3, fase C, do [FLUXO.md](FLUXO.md)): critério parcial ou `não verificado` impede o Approve. Por isso, cole a evidência de cada critério.

Se o template não carregar (no clone ele não aparece sem `gh pr create`), o corpo do PR ainda traz: link da issue, o que mudou, cada critério com a sua evidência, docs atualizadas ou `Docs: sem impacto` com motivo, checks com saída real, lista de `não verificado` e fora do escopo. Evidência de rota vai no PR, não em outra issue.

## 8. Pare no PR

- Nunca mova a issue para Done nem para outra coluna. Quem move para In progress (ao criar a branch) e para In review (ao abrir o PR) é a pessoa responsável pela issue, que dirige você: avise-a.
- Nunca faça merge.
- Done é automático: o merge do PR com `Closes #N` e CI verde fecha a issue e o board move o item para Done. Deploy e smoke em produção acontecem na entrega da sprint, não em cada PR.
- Issue fechada como duplicata ou não planejada não vai para Done: o Team Lead tira o item do board.

## Relatório final do agente

Ao terminar ou parar, entregue:

1. PR aberto (link) ou o motivo de não ter aberto.
2. Cada critério: feito, parcial, não iniciado, divergente ou não verificado.
3. Pontos `DIVERGENT`, com esperado e atual.
4. Checks rodados e resultado. Checks não rodados e por quê.
5. Docs atualizadas, ou a declaração de sem impacto.
6. Impacto em outro repo, se houver.
