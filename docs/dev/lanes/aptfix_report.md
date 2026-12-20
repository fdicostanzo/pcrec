# aptfix report

## Summary
Shard setup no longer dies on the hosted image's dead packages.microsoft.com apt source. The fix is commit 0fc1331dc on lane/aptfix.

## Fix
`.github/actions/shard-setup/action.yml`, step "Install build tools": before `apt-get update` it deletes any file under /etc/apt/sources.list.d (one-line or deb822) that names packages.microsoft.com, and any such line in /etc/apt/sources.list. It logs each removal. `apt-get update` and `apt-get install -y pkg-config` stay strict (set -eu, no `|| true`), and a `command -v pkg-config` check follows. A needed package that fails to install still fails the shard. Doc: docs/testing.md "CI" gained an "apt in shard setup" paragraph.

## Sibling sites
`grep -rn "apt-get\|apt " .github` outside shard-setup finds nothing. ci.yml and cloud-test.yml both use shard-setup, so one site covers both.

## Cloud runs
Branch cloud/main/test/aptfix at 0fc1331dc (confirmed with git ls-remote); run 49778426831. The first push was blocked by the pre-push strict check because the worktree had no build. I ran `make` and re-dispatched. Observed about 6 min after dispatch: 18 of 18 shards had "Run ./.github/actions/shard-setup" completed success and were in "Run the shard". A setup log excerpt is OWED: GitHub serves job logs only after the job completes, so the Microsoft-skipped line (if the image still carries that source) could not be quoted. The log of any shard in run 49778426831 shows it. Full-run verdict arrives as CLOUD-DONE.

## STATE AT HANDOFF
Rulings applied: none (file absent/empty). Committed: fix + testing.md; report committed next.
OWED: none (setup-log excerpt readable only after run 49778426831 completes; not a gate)
