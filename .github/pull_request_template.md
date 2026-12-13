## Issue

Closes #<!-- número da issue deste repo. Também valem Fixes (bug) e Resolves. Issue em outro repo: troque a linha inteira por Closes conloq/<repo>#número. -->

## Tipo de alteração

- [ ] Nova funcionalidade (`feat`)
- [ ] Correção de bug (`fix`)
- [ ] Refatoração ou melhoria técnica (`refactor`)
- [ ] Documentação (`docs`)
- [ ] Infra, CI ou config (`chore`/`ci`)

## O que mudou

<!-- Duas ou três linhas. O detalhe está no diff. -->

## Critérios -> evidência

<!-- Um item por Critério de Aceitação da issue, na mesma ordem. Sem token, senha nem dado real. -->

| Critério | Status | Evidência |
|---|---|---|
| <!-- copie o critério --> | feito / parcial / não verificado (parcial ou não verificado impede o Approve) | <!-- saída de comando, método + rota + status + JSON, ou captura de tela --> |

## Documentação atualizada

<!-- Escolha um. PR com impacto em docs não declarado não está pronto. -->

- [ ] Docs atualizadas nesta branch:
  - <!-- ex.: config/swagger.json: PATCH /recipes/:id -->
- [ ] `Docs: sem impacto`, porque <!-- uma linha -->

Impacto em outro repo: <!-- ex.: conloq/database, coluna nova. Ou "nenhum". -->

## Checks rodados

<!-- Comando e resultado real, colado da saída. O que não rodou fica "não verificado" com o motivo.
     Back-End: npm test, npm run format:check (MySQL descartável quando o teste precisa de banco). Mexeu em rota: chame a rota e cole a resposta.
     frontend: npm test, npm run lint, npm run format:check, npm run build. -->

| Comando | Resultado |
|---|---|
| <!-- comando --> | <!-- saída ou "não verificado: motivo" --> |

## DoD

<!-- O DoD do projeto vale para todo PR e mora num lugar só: seção "DoD do projeto (todo PR)" da conloq/documentation#56. Não há cópia aqui. -->

- [ ] Conferi item por item o [DoD do projeto](https://github.com/conloq/documentation/issues/56) (seção "DoD do projeto (todo PR)"), inclusive a revisão do próprio diff (aula 08, etapa 3). O merge não exige aprovação (Haimon, 13/12/2026).
- [ ] DoD específico desta entrega, copiado da seção "Checklist de Definição de Pronto (DoD)" da issue:
  - [ ] <!-- item da issue -->

## Fora do escopo encontrado / DIVERGENT

<!-- Opcional. Bug ou divergência achada e NÃO corrigida aqui. -->

## Parecer do revisor (aula 08)

<!-- Revisão opcional (o merge não exige aprovação desde 13/12/2026). Se houver, quem revisa é outra pessoa, nunca o autor. Use a primeira linha que se aplica:
     Request Changes: critério parcial, não iniciado ou divergente; quebra do DoD; evidência ausente; sem Closes/Fixes/Resolves; console.log, código comentado ou lixo no diff.
     Comment: dúvida que impede concluir a revisão; Approve só depois da resposta.
     Approve: todos os critérios feitos com evidência e DoD 100% cumprido. -->
