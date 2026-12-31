#!/usr/bin/env bash
# R-16 selftest for r67time_job.sh's FIXED not-before: a past value reads ready, a future one does not, a missing or
# malformed one is refused, and the line the queue reads is exactly the given value (no clock computation).
# Usage: r67time_nb_selftest.sh [JOB]   (JOB defaults to the job beside this file; a scratch copy proves the test red)
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); J=${1:-$HERE/r67time_job.sh}; bad=0
chk() { if [ "$2" = "$3" ]; then echo "PASS: $1"; else echo "FAIL: $1 (got '$2', want '$3')"; bad=1; fi; }
env -u R67T_NOT_BEFORE bash "$J" --nb-ready --not-before 2020-01-01T01:00 >/dev/null 2>&1; chk "a past value reads ready" $? 0
env -u R67T_NOT_BEFORE bash "$J" --nb-ready --not-before 2099-01-01T01:00 >/dev/null 2>&1; chk "a future value reads not ready" $? 1
env -u R67T_NOT_BEFORE bash "$J" --nb-ready >/dev/null 2>&1; chk "no value is refused" $? 2
env -u R67T_NOT_BEFORE bash "$J" --nb-ready --not-before tomorrow >/dev/null 2>&1; chk "a relative value is refused" $? 2
R67T_NOT_BEFORE=2020-02-03T04:05 bash "$J" --nb-ready >/dev/null 2>&1; chk "R67T_NOT_BEFORE alone is read" $? 0
chk "the queue line is the given value" "$(env -u R67T_NOT_BEFORE bash "$J" --nb-line --not-before 2031-02-03T04:05 2>&1)" "boxqueue: not-before 2031-02-03T04:05"
env -u R67T_NOT_BEFORE bash "$J" --dry-run >/dev/null 2>&1; chk "--dry-run without a value is refused" $? 2
[ $bad = 0 ] && echo "r67time_nb_selftest: all passed"; exit $bad
