from datetime import date, datetime

from automation.mash_project_notifier.main import _is_daily_window, _pr_events, build_run_plan


def project(items):
    return {
        "project": {"id": "project-id", "title": "Mash", "number": 2},
        "status_field": {"id": "status-field", "name": "Status", "options": [{"id": "ready", "name": "Ready"}, {"id": "done", "name": "Done"}]},
        "iterations": [
            {"id": "s2", "title": "Sprint 2", "startDate": "2026-09-01", "duration": 15},
            {"id": "s3", "title": "Sprint 3", "startDate": "2026-09-16", "duration": 15},
        ],
        "items": items,
        "data_quality": "ok",
    }


def item(item_id, status_id, status_name):
    return {
        "item_id": item_id,
        "number": 34,
        "title": "Implementar integração",
        "url": "https://github.com/conloq/mash/issues/34",
        "repository": "conloq/mash",
        "status_id": status_id,
        "status_name": status_name,
        "sprint": "Sprint 2",
    }


def test_first_run_only_creates_baseline_and_daily_summary_when_requested():
    plan = build_run_plan(project([item("item-34", "ready", "Ready")]), date(2026, 9, 1), {}, daily=True)

    assert plan["metrics"]["remaining"] == 1
    assert [event["kind"] for event in plan["events"]] == ["daily_summary"]
    assert plan["baseline"] is True


def test_existing_snapshot_detects_done_transition_and_next_sprint_distance():
    previous = {
        "items": {"item-34": {"status_id": "ready", "status_name": "Ready", "sprint": "Sprint 2"}},
        "sent_keys": [
            "sprint_started:Sprint 2:2026-09-01",
            "sprint_completed:Sprint 2:2026-09-15",
        ],
    }

    plan = build_run_plan(project([item("item-34", "done", "Done")]), date(2026, 9, 1), previous, daily=False)

    assert plan["calendar"]["next"]["title"] == "Sprint 3"
    assert plan["calendar"]["days_until_next"] == 15
    assert [event["kind"] for event in plan["events"]] == ["task_done"]
    assert plan["events"][0]["event_key"] == "task_done:item-34:ready:done"


def test_after_last_sprint_still_detects_status_events_without_daily_summary():
    previous = {
        "items": {"item-34": {"status_id": "ready", "status_name": "Ready", "sprint": "Sprint 3"}},
        "sent_keys": [],
    }

    plan = build_run_plan(project([item("item-34", "done", "Done")]), date(2026, 11, 24), previous, daily=True)

    assert plan["calendar"]["current"] is None
    assert plan["metrics"] == {}
    assert [event["kind"] for event in plan["events"]] == ["task_done"]


def test_daily_window_accepts_delayed_scheduled_runs():
    assert _is_daily_window(datetime(2026, 11, 24, 8, 59), 9) is False
    assert _is_daily_window(datetime(2026, 11, 24, 9, 0), 9) is True
    assert _is_daily_window(datetime(2026, 11, 24, 10, 47), 9) is True


def test_daily_summary_is_published_once_per_day():
    previous = {
        "items": {"item-34": {"status_id": "ready", "status_name": "Ready", "sprint": "Sprint 2"}},
        "sent_keys": ["sprint_started:Sprint 2:2026-09-01"],
    }
    first = build_run_plan(project([item("item-34", "ready", "Ready")]), date(2026, 9, 1), previous, daily=True)
    assert [event["kind"] for event in first["events"]] == ["daily_summary"]

    again = build_run_plan(project([item("item-34", "ready", "Ready")]), date(2026, 9, 1), first["snapshot"], daily=True)
    assert again["events"] == []


def test_backend_pr_is_evidence_for_planning_issue_without_changing_task_count():
    project_item = item("item-34", "ready", "Ready")
    pull_requests = [
        {
            "repository": "conloq/Back-End",
            "number": 8,
            "title": "Implementar contrato de análise",
            "body": "Closes conloq/mash#34",
            "url": "https://github.com/conloq/Back-End/pull/8",
            "merged_at": "2026-09-01T18:00:00Z",
        }
    ]

    events = _pr_events(pull_requests, {"item-34": project_item}, set())
    plan = build_run_plan(project([project_item]), date(2026, 9, 1), {"items": {"item-34": project_item}, "sent_keys": []}, daily=False)

    assert len(events) == 1
    assert events[0]["target_repository"] == "conloq/mash"
    assert events[0]["target_issue_number"] == 34
    assert plan["metrics"]["total"] == 1
    assert plan["metrics"]["remaining"] == 1


def test_frontend_pr_closing_its_own_issue_is_evidence_for_that_project_item():
    project_item = {**item("item-45", "ready", "Ready"), "repository": "conloq/frontend", "number": 45}
    pull_requests = [
        {
            "repository": "conloq/frontend",
            "number": 12,
            "title": "Tela de receitas",
            "body": "Closes #45<!-- ex.: Closes conloq/mash#32 -->",
            "url": "https://github.com/conloq/frontend/pull/12",
            "merged_at": "2026-09-01T18:00:00Z",
        }
    ]

    events = _pr_events(pull_requests, {"item-45": project_item}, set())

    assert len(events) == 1
    assert events[0]["target_repository"] == "conloq/frontend"
    assert events[0]["target_issue_number"] == 45


def test_unlinked_backend_pr_is_not_assigned_to_a_project_task():
    events = _pr_events(
        [{
            "repository": "conloq/Back-End",
            "number": 9,
            "title": "Refatorar código",
            "body": "Sem referência de Issue",
            "merged_at": "2026-09-01T18:00:00Z",
        }],
        {},
        set(),
    )

    assert events == []
