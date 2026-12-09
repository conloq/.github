from __future__ import annotations

import re

from .config import DEFAULT_REPOSITORY, FRENTES, ISSUES_MOVED_ON

TIPOS = {
    "feat": "Funcionalidade",
    "fix": "Correção",
    "docs": "Documentação",
    "chore": "Manutenção",
    "test": "Testes",
    "refactor": "Refatoração",
    "style": "Estilo",
    "ci": "Integração contínua",
    "build": "Build",
    "perf": "Desempenho",
}
_PREFIXO = re.compile(r"^(\w+)(?:\([^)]*\))?!?:", re.I)
_MERGE = re.compile(r"^Merge pull request #\d+", re.I)
_REF = re.compile(r"(?<![\w/])(?:([\w.-]+/[\w.-]+))?#(\d+)\b")

# Segredos e dados pessoais nunca vão para o texto nem para a IA.
_SEGREDO = re.compile(
    r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gh[ousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{16,}"
    r"|AKIA[0-9A-Z]{16}|[\w.+-]+@[\w-]+\.[\w.-]+)"
)


def frente(repository: str) -> str:
    return FRENTES.get(repository, "Outra")


def commit_type(message: str) -> str:
    m = _PREFIXO.match(message.strip())
    return TIPOS.get(m.group(1).lower(), "Outro") if m else "Outro"


def issue_refs(message: str, repository: str, date: str = "") -> list[str]:
    """Referências a issues, sempre como `dono/repo#N`.

    `#N` sem repositório é do repositório do commit, como o GitHub lê. Commit anterior a
    ISSUES_MOVED_ON (data ISO no começo de `date`) é exceção: na época, `#N` era conloq/mash#N.
    O número do PR em "Merge pull request #N" não é issue e fica de fora.
    """
    padrao = DEFAULT_REPOSITORY if date and date[:10] < ISSUES_MOVED_ON else repository
    texto = _MERGE.sub("", message)
    refs = []
    for repo, numero in _REF.findall(texto):
        ref = f"{repo or padrao}#{numero}"
        if ref not in refs:
            refs.append(ref)
    return refs


def short_ref(ref: str) -> str:
    """`conloq/Back-End#12` vira `Back-End#12`; referência de outra organização fica inteira."""
    return ref.removeprefix("conloq/")


def sanitize(text: str) -> str:
    return _SEGREDO.sub("[removido]", text)


def first_line(message: str) -> str:
    return sanitize(message.strip().splitlines()[0] if message.strip() else "")


def is_merge(message: str, parents: int) -> bool:
    return parents > 1 or bool(_MERGE.match(message.strip()))
