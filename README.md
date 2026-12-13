# .github

Repositório especial da organização [Conloq](https://github.com/conloq). O README que aparece no perfil da organização está em [profile/README.md](profile/README.md): papéis da squad (PO, PM e Devs), padrões de commits/branches/PRs e links dos repositórios. O fluxo de trabalho está em [FLUXO.md](FLUXO.md).

## Conteúdo

- [profile/README.md](profile/README.md): perfil público da organização.
- [automation/](automation/): automação de notificações de sprint (GitHub Actions + Python).
- [tests/](tests/): testes da automação.
- [FLUXO.md](FLUXO.md): guia do fluxo de trabalho, da ideia ao Done, com as travas contra erro.
- [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md): como um agente de IA executa uma issue.

## Modelo de Pull Request

O arquivo `.github/pull_request_template.md` deste repositório é o modelo de Pull Request da organização. O GitHub preenche a descrição de todo Pull Request novo com ele, em qualquer repositório público da `conloq` que não tenha um modelo próprio. O `Testes-Automatizados-GAPS` tem o dele e não é afetado.

O modelo cobre as cinco seções do laboratório da aula 08 de GAPS (Auditoria de Pull Requests e Revisão de Código), com estes nomes no template: Tipo de alteração, Issue, O que mudou, DoD e Critérios -> evidência. Além delas, tem Documentação atualizada, Checks rodados, Fora do escopo encontrado / DIVERGENT e Parecer do revisor. As cinco da aula:

1. **Tipo de Alteração:** marque uma opção; ela deve bater com o prefixo do título (`feat`, `fix`, `refactor`, `docs`, `chore` ou `ci`).
2. **Issue Relacionada:** `Closes #N` (também `Fixes` ou `Resolves`). A issue nasce no repo onde o código muda; issue de outro repo leva o nome dele: `Closes conloq/<repo>#N`. A issue fecha sozinha no merge.
3. **Descrição das Alterações:** o que mudou e por quê, em poucas linhas.
4. **Checklist da Definição de Pronto (DoD):** marque só o que foi feito. Item que não se aplica fica desmarcado, com uma nota. Fonte única do DoD do projeto: seção "DoD do projeto (todo PR)" da `conloq/documentation#56`.
5. **Evidências de Teste:** JSON de resposta no backend, captura de tela no frontend. Sem token nem senha.

Duas diferenças em relação ao modelo da aula, por decisão do projeto: código novo ou alterado a partir de 10/12/2026 traz teste automático essencial (rota: sucesso + erro principal; lógica pura do frontend: válido + inválido; detalhes em [EXECUCAO-AGENTE.md](EXECUCAO-AGENTE.md)), a tela vale com build no CI e captura de tela (exceção documentada à aula 08) e o código anterior fica sem teste (conloq/mash#41); e não há item de linter no checklist, porque o CI obrigatório de cada repositório já confere: no Back-End, `test-and-lint` roda a formatação (Prettier), as migrations e `npm test`; no frontend, `Lint and Format` roda lint e formatação e `Test and Build` roda `npm test` e `npm run build`.

Revisão é opcional (o merge não exige aprovação desde 13/12/2026). Quem revisa segue as cinco etapas da mesma aula: rastreabilidade com a issue, higiene do Git, qualidade do código, evidências e parecer pelo mapa da aula 08 (Request Changes para critério parcial, quebra de DoD ou falta de evidência; Comment para dúvida; Approve só com tudo feito e DoD 100%), resumido na fase C do [FLUXO.md](FLUXO.md).

Para mudar o modelo, edite o arquivo por branch `docs/...` e Pull Request neste repositório. Um repositório que precise de um modelo diferente cria o seu próprio `.github/pull_request_template.md`.
