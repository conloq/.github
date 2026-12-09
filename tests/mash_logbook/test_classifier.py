from automation.mash_logbook import classifier


def test_commit_type_reads_conventional_prefix():
    assert classifier.commit_type("feat(auth): login") == "Funcionalidade"
    assert classifier.commit_type("fix!: corrigir 404") == "Correção"
    assert classifier.commit_type("Docs: README") == "Documentação"
    assert classifier.commit_type("ajustes gerais") == "Outro"


def test_bare_ref_belongs_to_commit_repository_and_merged_pr_number_is_ignored():
    depois = "2026-12-10T12:00:00Z"
    assert classifier.issue_refs("docs: alinhar decisões (#66)", "conloq/Back-End", depois) == ["conloq/Back-End#66"]
    assert classifier.issue_refs("fix: tela Closes conloq/Back-End#4 e #6", "conloq/frontend", depois) == ["conloq/Back-End#4", "conloq/frontend#6"]
    assert classifier.issue_refs("Merge pull request #11 from conloq/docs/66-x", "conloq/frontend", depois) == []
    assert classifier.issue_refs("feat: x (#7)", "conloq/frontend") == ["conloq/frontend#7"]  # sem data


def test_bare_ref_before_migration_still_means_mash():
    assert classifier.issue_refs("feat: CORS (#66)", "conloq/Back-End", "2026-12-08T23:00:00Z") == ["conloq/mash#66"]
    assert classifier.issue_refs("feat: CORS (#66)", "conloq/Back-End", "2026-12-09T00:00:00Z") == ["conloq/Back-End#66"]
    assert classifier.short_ref("conloq/mash#66") == "mash#66"
    assert classifier.short_ref("outra/repo#1") == "outra/repo#1"


def test_sanitize_removes_tokens_and_emails():
    texto = classifier.sanitize("chave ghp_" + "a" * 30 + " de joao@exemplo.com")
    assert "ghp_" not in texto and "@exemplo" not in texto
    assert texto.count("[removido]") == 2


def test_merge_commits_are_detected():
    assert classifier.is_merge("Merge pull request #3 from x", 1)
    assert classifier.is_merge("qualquer", 2)
    assert not classifier.is_merge("feat: x", 1)
