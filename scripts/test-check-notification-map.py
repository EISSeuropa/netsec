"""scripts/check-notification-map.py: every workflow has a row in
docs/notifications.md and is in the failure alarm, except the alarm itself
and a reusable workflow.

Run: python3 -m pytest scripts/test-check-notification-map.py -q
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "check_notification_map", Path(__file__).resolve().parent / "check-notification-map.py")
nmap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nmap)

ALARM = """name: Workflow failure alarm

on:
  workflow_run:
    workflows:
      - Nightly sync
      - Lint
    types: [completed]
"""
NIGHTLY = """name: Nightly sync

on:
  schedule:
    - cron: '0 3 * * *'
  workflow_dispatch:
"""
PR_CHECK = """name: Lint

on:
  pull_request:
    paths:
      - 'x/**'
"""


def repo(tmp_path, files, doc_rows):
    wf = tmp_path / ".github" / "workflows"
    wf.mkdir(parents=True)
    for name, text in files.items():
        (wf / name).write_text(text, encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "notifications.md").write_text(
        "\n".join(f"| `{r}` | x |" for r in doc_rows), encoding="utf-8")
    return tmp_path


def test_clean(tmp_path):
    root = repo(tmp_path, {"failure-alarm.yml": ALARM, "nightly.yml": NIGHTLY, "lint.yml": PR_CHECK},
                ["failure-alarm.yml", "nightly.yml", "lint.yml"])
    assert nmap.check(root) == []


def test_missing_row(tmp_path):
    root = repo(tmp_path, {"failure-alarm.yml": ALARM, "nightly.yml": NIGHTLY, "lint.yml": PR_CHECK},
                ["failure-alarm.yml", "lint.yml"])
    assert nmap.check(root) == ["nightly.yml: no row in docs/notifications.md"]


def test_workflow_not_in_alarm(tmp_path):
    weekly = NIGHTLY.replace("Nightly sync", "Weekly sync")
    root = repo(tmp_path, {"failure-alarm.yml": ALARM, "nightly.yml": NIGHTLY, "lint.yml": PR_CHECK, "weekly.yml": weekly},
                ["failure-alarm.yml", "nightly.yml", "lint.yml", "weekly.yml"])
    assert nmap.check(root) == ['weekly.yml: "Weekly sync" is not in failure-alarm.yml, so its failures reach nobody']


def test_reusable_workflow_needs_no_alarm(tmp_path):
    reusable = "name: Python check (reusable)\n\non:\n  workflow_call:\n    inputs: {}\n"
    root = repo(tmp_path, {"failure-alarm.yml": ALARM, "nightly.yml": NIGHTLY, "lint.yml": PR_CHECK, "_check.yml": reusable},
                ["failure-alarm.yml", "nightly.yml", "lint.yml", "_check.yml"])
    assert nmap.check(root) == []


def test_alarm_names_unknown_workflow(tmp_path):
    root = repo(tmp_path, {"failure-alarm.yml": ALARM, "nightly.yml": NIGHTLY}, ["failure-alarm.yml", "nightly.yml"])
    assert nmap.check(root) == ['failure-alarm.yml lists "Lint", which no workflow is called']


def test_triggers():
    assert nmap.triggers(NIGHTLY) == {"schedule", "workflow_dispatch"}
    assert nmap.triggers(PR_CHECK) == {"pull_request"}
