#!/usr/bin/env python3
"""Fail when a workflow's failures could reach nobody.

Rule set on 30 November 2026 (CLAUDE.md section 0, docs/notifications.md):
IT alerts go to admin@, day-to-day notices to arthur.laudrain@, and nothing
fails silently. Ported from EISSeuropa.github.io's script of the same name
(PR 2317). The failure alarm raises a pull-request run only on the bots'
`*/auto` branches, so listing a PR check costs nothing on a person's PR.

Checks:
- every workflow file in .github/workflows/ has a row in
  docs/notifications.md (its file name in backticks)
- every workflow other than the alarm itself and a reusable one (only
  `workflow_call:`) is listed, by its `name:`, in failure-alarm.yml
- every name failure-alarm.yml lists is the name of a workflow

Run by the "Notification map check" workflow on every PR that touches a
workflow, this script or the doc.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def workflow_name(text: str) -> str | None:
    m = re.search(r"^name:\s*(.+?)\s*$", text, re.M)
    return m.group(1).strip("'\"") if m else None


def triggers(text: str) -> set[str]:
    """The event names under the top-level `on:` block."""
    m = re.search(r"^on:\s*\n((?:[ \t]+.*\n|\s*\n)+)", text, re.M)
    if not m:
        return set()
    return set(re.findall(r"^  ([a-z_]+):", m.group(1), re.M))


def alarm_list(text: str) -> set[str]:
    block = re.search(r"workflows:\n((?:\s+- .+\n)+)", text)
    if not block:
        raise ValueError("failure-alarm.yml: no workflows: list found")
    return {line.strip()[2:].strip().strip("'\"") for line in block.group(1).splitlines()}


def check(root: pathlib.Path) -> list[str]:
    workflows = root / ".github" / "workflows"
    alarm = workflows / "failure-alarm.yml"
    doc = (root / "docs" / "notifications.md").read_text(encoding="utf-8")
    listed = alarm_list(alarm.read_text(encoding="utf-8"))
    names = set()
    errors = []
    for path in sorted(workflows.glob("*.yml")):
        text = path.read_text(encoding="utf-8")
        name = workflow_name(text)
        names.add(name)
        if f"`{path.name}`" not in doc:
            errors.append(f"{path.name}: no row in docs/notifications.md")
        if path == alarm:
            continue
        if triggers(text) == {"workflow_call"}:
            continue  # reusable: its runs belong to the workflow that calls it
        if not name:
            errors.append(f"{path.name}: no name: line")
        elif name not in listed:
            errors.append(f"{path.name}: \"{name}\" is not in failure-alarm.yml, so its failures reach nobody")
    for name in sorted(listed - names):
        errors.append(f"failure-alarm.yml lists \"{name}\", which no workflow is called")
    return errors


def main() -> int:
    errors = check(ROOT)
    if errors:
        print("Notification map check failed (docs/notifications.md):")
        print("\n".join(f"- {e}" for e in errors))
        return 1
    count = len(list((ROOT / ".github" / "workflows").glob("*.yml")))
    print(f"Notification map: {count} workflows, each with a row and in the failure alarm.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
