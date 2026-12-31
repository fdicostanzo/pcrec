# scripts/Makefile — self-tests for the scripts in this directory, run ON
# CHANGE rather than per suite run (Frank's ruling, 2026-08-16, settling the
# queued "does test_watchdog.sh join make test?" question: it does not —
# docs/dev/decisions.md D48).
#
# THE WHOLE MECHANISM IS ONE DERIVED PATTERN RULE. A script's self-test lives
# at tests/<script-full-filename>.test and its report at
# tests/<script-full-filename>.testreport, depending on BOTH the test and the
# script — so `make test` here is a no-op when nothing changed and
# mandatory-cheap when something did, which is what makes "re-test on change"
# a property instead of a discipline. Adding a script's self-test requires
# ZERO lines here: drop the .test file in tests/ and the wildcard finds it.
# The stem is the script's FULL filename (extension included) — that is what
# lets one pattern rule serve `watchdog` and a future `mk_d27_cell.sh` alike.
#
# .DELETE_ON_ERROR is load-bearing, not hygiene: without it a failing run
# leaves yesterday's green report satisfying the dependency — a control that
# silently stopped controlling, this project's recorded check-design failure
# mode. A red run must leave NO report.
#
# A test needing files beyond its script adds a dependency-only line below
# the rule (e.g. `tests/foo.testreport: lib/helper.sh`) — the rule itself
# never changes.
#
# Each .test bounds its own runtime with coreutils `timeout` internally where
# it matters (watchdog.test must not be bounded BY watchdog); the recipe's
# outer timeout is the harness-level backstop, per the repo-wide rule.

TESTS   := $(wildcard tests/*.test)
REPORTS := $(TESTS:.test=.testreport)

.PHONY: test clean FORCE
test: $(REPORTS)

tests/%.testreport: tests/%.test %
	. ../tests/lib/timeout_bin.sh && "$$TIMEOUT_BIN" 600 bash $< > $@ 2>&1

# A test named after a TOPIC (tests/hookrole.test), not after a script here:
# make falls to this rule when no file of that name exists. It names no script
# to depend on, so it ALWAYS runs (FORCE); a report kept as current would be a
# control that silently stopped. Before 2026-12-21 such a test stopped the
# whole run ("No rule to make target"), and every test after it went unrun.
tests/%.testreport: tests/%.test FORCE
	. ../tests/lib/timeout_bin.sh && "$$TIMEOUT_BIN" 600 bash $< > $@ 2>&1
FORCE:

# regen_pins.py's d3 pin writer lives in tests/memfn/ (the test reads it)
tests/regen_pins.py.testreport: ../tests/memfn/d3_floor.py

clean:
	rm -f tests/*.testreport

# hooks.test covers scripts/hooks/ (no_cd_worktree.sh, pre-push-light) and the
# project .claude/settings.json that registers the no-cd hook; the pattern rule
# only sees the directory, so the files are named here.
tests/hooks.testreport: hooks/no_cd_worktree.sh hooks/pre-push-light ../.claude/settings.json

# boxqueue.test drives boxlock (the job lock), verdict (each job's verdict),
# chainrun (`batch` reuses its parser) and safekill (cleanup).
tests/boxqueue.testreport: boxlock verdict chainrun safekill

# lanecheck.test drives lanewatch too.
tests/lanecheck.testreport: lanewatch borrowtree

# fullsuite_job.sh.test drives the real battery.sh under --simulate.
tests/fullsuite_job.sh.testreport: battery.sh
# fullsuite_resume.test drives fullsuite_job.sh --resume (simulated) and the fullsuite_resume helper.
tests/fullsuite_resume.test.testreport: battery.sh fullsuite_job.sh fullsuite_resume

.DELETE_ON_ERROR:

tests/queuemon.testreport: monread hooks/monitor_unread.sh test_queuemon.sh

# hooks.test also runs the sibling hooks' fixture tests (hooks/test_*.sh)
tests/hooks.testreport: hooks/pcre2_ref_guard.sh hooks/test_pcre2_ref_guard.sh

# the remover (D226): four tests run it, and one reads all five tools' text. They run in `make test` too (test-remover).
tests/borrowtree.testreport: scratchprune saferemove.py lanecheck tests/borrowtree_cases.py tests/scratchprune_cases.py tests/wipe.py
tests/scratchprune.testreport: lanecheck saferemove.py tmpdir.sh wtprune borrowtree tests/scratchprune_cases.py tests/wipe.py
tests/tmpdir.sh.testreport: scratchprune saferemove.py tests/wipe.py
tests/wtprune.testreport: saferemove.py
