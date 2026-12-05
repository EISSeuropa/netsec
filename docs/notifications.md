# Notifications and failure alerts

The rule and the full map for the three EISS repositories are in
[`docs/notifications.md`](https://github.com/EISSeuropa/EISSeuropa.github.io/blob/master/docs/notifications.md)
in the EISS site repository. They were set by the maintainer on
30 November 2026 and are mandatory.

1. IT alerts go to admin@eiss-europa.com: a failed run, an error, a
   missed heartbeat, an expired token or any other sign that a system is
   not working.
2. Day-to-day notifications go to arthur.laudrain@eiss-europa.com: a
   draft waiting, an approval, a data PR to review.

Nothing fails silently. Writing to the log alone does not count.

## How each route reaches the right inbox

GitHub notifies a person at the email address of their GitHub account,
so two repository variables (Settings, Secrets and variables, Actions,
Variables) decide the inbox:

- `IT_ALERT_ASSIGNEES`: the account whose notification email is admin@
  (`EISSeuropa`, once its notification email is set to admin@).
  `failure-alarm.yml` assigns its issues to it, and so do the three
  workflows that open an IT-alert issue of their own:
  `autopr-token-health.yml`, `linkedin-version-check.yml` (the refresh
  token reminder) and `directory-welcome.yml` (a channel that failed).
- `NOTICE_ASSIGNEES`: the account whose notification email is
  arthur.laudrain@. The bios, WG membership and spotlight PRs request its
  review.

Until `IT_ALERT_ASSIGNEES` is set, IT alerts are assigned to both
maintainer accounts (`EISSeuropa,APB-LDN`). Until `NOTICE_ASSIGNEES` is
set, review requests go to `APB-LDN`, as before. If an assignee loses
access, the issue is still filed, unassigned.

The news approvers (`NEWS_APPROVERS`) and the profile approvers
(`PROFILE_APPROVERS`) are people with a job to do on the PR, and keep
their own variables.

## Workflows in this repository

`scripts/check-notification-map.py` (run by `notification-map-check.yml`)
fails a PR when a workflow in `.github/workflows/` has no row here, or is
missing from the list in `failure-alarm.yml`. The failure alarm raises a
pull-request run only on the bots' `*/auto` branches. A person's own PR
shows its failures to that person.

| Workflow file | Runs | IT alert on failure | Day-to-day notice |
|---|---|---|---|
| `_pycheck.yml` | Called by the PR checks | The calling workflow's | None |
| `action-pins-check.yml` | PRs | Failure alarm (bot PRs only) | None |
| `autopr-token-health.yml` | Mondays | Failure alarm, and an issue to `IT_ALERT_ASSIGNEES` when the token needs attention | None |
| `branch-sweep.yml` | Daily | Failure alarm | None |
| `brand-lint.yml` | PRs | Failure alarm (bot PRs only) | None |
| `calendar-drift.yml` | PRs | Failure alarm (bot PRs only) | None |
| `check-social-credentials.yml` | By hand | Failure alarm | None |
| `codeql-dependabot-shim.yml` | Dependabot PRs | Failure alarm (bot PRs only) | None |
| `codeql-dependabot-status.yml` | When the CodeQL shim ends | Failure alarm | None |
| `css-class-collisions.yml` | PRs | Failure alarm (bot PRs only) | None |
| `data-shape-check.yml` | PRs | Failure alarm (bot PRs only) | None |
| `directory-interactions.yml` | PRs | Failure alarm (bot PRs only) | None |
| `directory-welcome.yml` | Tuesdays | Failure alarm, and an issue to `IT_ALERT_ASSIGNEES` when a channel failed | None (auto-merged ledger) |
| `external-link-arrows.yml` | PRs | Failure alarm (bot PRs only) | None |
| `failure-alarm.yml` | When a listed workflow ends, and daily for startup failures | Itself: a failed alarm shows in the Actions tab only, the one gap this table accepts | None |
| `i18n-drift.yml` | PRs | Failure alarm (bot PRs only) | None |
| `issue-lifecycle-comment.yml` | Issue labelled | Failure alarm | Comment to the reporter |
| `issue-sweep.yml` | Daily | Failure alarm | None |
| `keyword-themes-issue.yml` | Monthly | Failure alarm | `help wanted` issue for volunteers |
| `launch-qa-link-check.yml` | Mondays, PRs | Failure alarm | None |
| `lighthouse.yml` | PRs | Failure alarm (bot PRs only) | None |
| `linkedin-version-check.yml` | Monthly | Failure alarm, and an issue to `IT_ALERT_ASSIGNEES` when the refresh token nears expiry | None (auto-merged PR) |
| `lock-closed-issues.yml` | Daily | Failure alarm | None |
| `news-drift.yml` | PRs | Failure alarm (bot PRs only) | None |
| `news-preview.yml` | News PRs | Failure alarm (bot PRs only) | None |
| `news-publish.yml` | News issue filed or labelled | Failure alarm | PR to the news approvers |
| `notification-map-check.yml` | PRs | Failure alarm (bot PRs only) | None |
| `pages-deploy.yml` | Push to main, every 6 hours | Failure alarm | None |
| `python-tests.yml` | Push to main, PRs | Failure alarm | None |
| `roadmap-refresh.yml` | Daily | Failure alarm | None (auto-merged) |
| `search-drift.yml` | PRs | Failure alarm (bot PRs only) | None |
| `seo-asset-check.yml` | PRs | Failure alarm (bot PRs only) | None |
| `social-bluesky.yml` | Push to main | Failure alarm | None |
| `spotlight-rotate.yml` | Wednesdays | Failure alarm | Auto-merged PR, review requested from `NOTICE_ASSIGNEES` |
| `sync-bios.yml` | Daily | Failure alarm | PR to the profile approvers, review requested from `NOTICE_ASSIGNEES` |
| `sync-cost.yml` | Mondays | Failure alarm | PR, review requested from `NOTICE_ASSIGNEES` |
| `sync-indico.yml` | Daily, and on dispatch from Indico | Failure alarm | Data PR |
| `target-size.yml` | PRs | Failure alarm (bot PRs only) | None |

## Adding or changing a workflow

Before the PR is merged, the workflow:

- has its name in the list in `failure-alarm.yml`
- assigns any issue that reports a broken system (an expired token, a
  failed channel) to `IT_ALERT_ASSIGNEES`
- sends any notice meant for a person to `NOTICE_ASSIGNEES`, or to the
  people whose job it is
- has its row in the table above, and in the EISS DevOps handbook
  section "Notifications and failure alerts".
