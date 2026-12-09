from automation.mash_project_notifier.repository_reader import (
    link_pull_request_to_issue,
    read_pull_requests,
)


class FakeClient:
    def __init__(self, response):
        self.response = response
        self.paths = []

    def rest(self, method, path, payload=None):
        self.paths.append((method, path, payload))
        return self.response


def test_link_pull_request_to_issue_requires_explicit_cross_repository_reference():
    pr = {
        "repository": "conloq/Back-End",
        "title": "Implementar endpoint",
        "body": "Closes conloq/mash#34",
    }

    assert link_pull_request_to_issue(pr) == [{"repository": "conloq/mash", "number": 34}]


def test_bare_issue_reference_belongs_to_the_pr_repository():
    pr = {
        "repository": "conloq/frontend",
        "title": "Tela de receitas",
        "body": "Closes #45",
    }

    assert link_pull_request_to_issue(pr) == [{"repository": "conloq/frontend", "number": 45}]


def test_html_comment_in_pr_template_is_not_a_reference():
    pr = {
        "repository": "conloq/frontend",
        "title": "Tela de receitas",
        "body": "Closes #45<!-- ex.: Closes #32. Outro repo: Closes conloq/mash#32. -->",
    }

    assert link_pull_request_to_issue(pr) == [{"repository": "conloq/frontend", "number": 45}]


def test_bare_issue_reference_in_legacy_mash_pr_stays_in_mash():
    pr = {
        "repository": "conloq/mash",
        "title": "Corrigir documentação #34",
        "body": "Fixes #34",
    }

    assert link_pull_request_to_issue(pr) == [{"repository": "conloq/mash", "number": 34}]


def test_read_pull_requests_filters_by_updated_timestamp_and_allowlist():
    client = FakeClient([
        {
            "number": 1,
            "updated_at": "2026-09-01T12:00:00Z",
            "repository": "conloq/frontend",
        },
        {
            "number": 2,
            "updated_at": "2026-08-31T12:00:00Z",
            "repository": "conloq/frontend",
        },
    ])

    result = read_pull_requests(client, ("conloq/frontend",), "2026-09-01T00:00:00Z")

    assert [x["number"] for x in result] == [1]
    assert client.paths == [("GET", "/repos/conloq/frontend/pulls?state=all&sort=updated&direction=desc&per_page=100", None)]
