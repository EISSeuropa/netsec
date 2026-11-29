# Why the CLAUDE.md rules exist

`CLAUDE.md` holds the standing rules only. This page keeps the incidents
and reasoning behind them, so a future maintainer can see what a rule
protects against before changing it. Section numbers match `CLAUDE.md`.

## §2 Pull-request workflow

- **Branch first.** Starting a task with `git checkout main && git pull`
  leaves the session on `main`, and edits followed. The guard hook
  `.claude/hooks/guard-main-commit.sh`, wired in `.claude/settings.json`,
  is the backstop.
- **Stacking.** GitHub refuses `enablePullRequestAutoMerge` on a stacked
  PR, so stacking is only for work that was never going to auto-merge.
  Stacking removes the `?v=` collision, since each PR's base is the one
  below it, but every level still restamps every page. Trial findings in
  #1497.
- **Release notes carve-out.** Publication to GitHub Releases is harder
  to undo than a merge.
- **Checking a PR is open.** On 28 November 2026 a commit was pushed to
  the branch of workspace-ops#65 after it merged, and the closed PR's
  description was edited. GitHub accepted both without warning (#2287).

## §3 Issues

PR #117 fixed the libjpeg determinism symptom with a hash check. The
question of whether photos belong in git became #119. PRs #115 and #124
show the cross-reference pattern for audit docs.

## §7 Prose voice

- Em dashes and semicolons read as careful machine prose to this
  maintainer.
- Measured against the release notes of four projects from before 2020,
  index entries here ran at a median of 70 words and 3.2 sentences,
  against 8 for curl, 15 for Django and 20 for git. At that length the
  index repeats the themes.
- git's release notes have used "the command line parser learned
  --end-of-options" for twenty years. Personification is fine when the
  concrete change follows the verb.

## §11 Documentation currency

- The roadmap refresh was event-driven until §4 and §10 produced 36
  auto-PRs against 21 substantive ones in a day (#1720).
- PDF figures: without `--force-device-scale-factor=1` a Mac captures
  at DPR 2, and five figures arrived at 2560x6400. The PDF reached
  24.6 MB, 22.1 MB of it images, and `docs/pdf` was about 80% of the git
  history at 420 MB across 106 objects (#1727). It is 7.7 MB now. A
  full-resolution PNG adds about 20 MB per release.

## §15 Model and effort

The `low` effort setting produced output that looked right and broke a
downstream check (cache-bust restamp, i18n drift, generators, CI).

## §16 Standing checks

- **Bug siblings.** Home-page card deep links that scrolled to the
  wrong position and padding miscalculations each recurred on more than
  one page.
- **Locale triplet.** A copy change in `about.html`, `about.fr.html` and
  `about.de.html` meant reading 2,954 lines for three changed lines,
  resent on every turn (#1794).
- **Sitewide changes.** The `?v=` cache-bust changed every HTML file and
  silently failed the i18n drift checker until it learnt to strip `?v=`.
- **Scratch files.** `jprobe.html`, `rmm.html` and `swatch.html` slipped
  into commits.
- **Worktree agents.** An agent with `isolation: worktree` wrote
  `scripts/test-*.py` into the main checkout because its prompt held an
  absolute path.
- **`data-*` hooks.** A chip that borrowed a filter's pill class was
  swept into the filter's click handler, pushed `undefined` into its set
  and filtered out every member. The deep link still worked, so the bug
  looked data-related (#862). The CSS collision lint covers only the
  stylesheet side.
