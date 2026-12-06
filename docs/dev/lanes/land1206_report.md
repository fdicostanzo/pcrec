# land1206 report

STATE: stopped

## Summary
Landing branch lane/land1206 holds both merges, but test-gentimeout is RED on the merged tree, so per the stop rule no ledger line was added and nothing was queued. The failure is an integration seam between the two branches, not a fault in either alone.

## Merges
- `git merge lane/tmpfix`: clean (259 files; it carries lane/tmporphan).
- `git merge lane/slowfix`: one conflict, docs/dev/plan.md. HEAD side added rows [TMP-ROOT-KIT] and [WD-SETSID-TIE]; the slowfix side deleted the [CLOUD-SLOW] row (it is STATE:completed in plan_completed.md). Resolution: kept both new rows, dropped [CLOUD-SLOW]. Committed bb2576710 (after 1d90a9ef8).

## Gates
- make strict: rc 0
- make -s test-plan-lint: rc 0 (checks passed 2, failed 0)
- scripts/tests/watchdog.test: 21/21 passed
- scripts/tests/cloud_slow.test: rc 0
- make test-gentimeout: RED, `make: *** [Makefile:968: test-gentimeout] Error 1`, checks passed 23, failed 1. Failing check: "temp-root census: unrooted temp sites": `scripts/tests/cloud_slow.test:13: $(mktemp -d "${TMPDIR:-/var/tmp}/cloud_slow.test.XXXXXX"` (no scripts/tmpdir.sh rooting before it). Log: /var/tmp/pcrec-pcrec/scratch/land1206/gt.log
- Cause: slowfix's new scripts/tests/cloud_slow.test predates tmpfix's temp-root census (tests/lib/scan_bare_tmp.py). Fix shape (not applied): source scripts/tmpdir.sh before line 13 and use the rooted dir (or an allowlist row), by a fix lane.
- D177 triggers: not checked (stopped at the red gate).

## Queued
Nothing. land1206-test was NOT queued (red gate).

## STATE AT HANDOFF
Rulings: none (R-n none). Branch lane/land1206 at the slowfix merge commit plus this report. Owed: land1206-test not queued; a fix to scripts/tests/cloud_slow.test is needed first, then the ledger line, D177 check and the queue.
