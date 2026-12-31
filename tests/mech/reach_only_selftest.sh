#!/usr/bin/env bash
# reach_only_selftest.sh -- [MECH-REACHONLY] self-test of REACH_ONLY=1.
# Three fake rows in a temp definitions dir (MECH_SAB_DIR), so no plant lives
# in the ledger: Sx1 a probe that reaches, Sx2 a probe made to fail (must read
# UNREACHED and fail the run), Sx3 a failing probe DECLARED UNREACHED (must
# read declared-UNREACHED and not fail the run). Two runs: Sx1+Sx3 must exit 0
# and name both words; Sx1+Sx2 must exit 1. Builds the clean tree twice
# (~1 min each); take the box lock like any mech run (the runner does).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
T="$(mktemp -d "${TMPDIR:-/tmp}/reach-only-selftest.XXXXXX")"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/defs"
row() { # id probe expect-extra
    cat > "$T/defs/$1_selftest.sh" <<ROW
SAB_ID='$1-selftest'
SAB_FILE='src/core/sb.c'
SAB_SUITES='corpus'
SAB_DESC='reach-only self-test row'
SAB_BEFORE='x'
SAB_AFTER='y'
SAB_REACH='$2'
SAB_REACH_EXPECT='MARK-OK'
$3
ROW
}
row Sx1 'echo MARK-OK' ''
row Sx2 'echo something-else' ''
row Sx3 'echo something-else' "SAB_EXPECT=UNREACHED
SAB_EXPECT_REASON='self-test declared dead'"
# THE EXPECTED HOST FAMILY comes from an INDEPENDENT probe, `uname -m` mapped
# (the runner reads the kit's `host` row of `--list-cpu-targets`; a control that
# shared that source would pass whatever the row said, r229 F2b). The other
# family is the kit's other one.
case "$(uname -m)" in
    arm64|aarch64) host_fam=arm64 ;;
    x86_64|amd64)  host_fam=amd64 ;;
    *) echo "reach_only_selftest: FATAL unmapped host $(uname -m)"; exit 2 ;;
esac
case $host_fam in arm64) other_fam=amd64 ;; *) other_fam=arm64 ;; esac
# Sx4: a row whose REACH witness is host-bound (SAB_REACH_FAMILY, the S4505
# shape) of the OTHER family, its witness absent here: must read
# SKIPPED-other-family, counted, never UNREACHED, in REACH_ONLY and in a normal
# run alike.
row Sx4 'echo something-else' "SAB_FAMILY=$other_fam
SAB_REACH_FAMILY=$other_fam"
# Sx5: the OWN-FAMILY CONTROL: a row of the HOST family (host_fam, from uname)
# with a failing probe must read UNREACHED and fail the run, never SKIPPED.
row Sx5 'echo something-else' "SAB_FAMILY=$host_fam"
# Sx6 (r229 F1): an OTHER-family row with a host-independent text probe that
# FAILS must read UNREACHED (the family gate decides detection only); Sx7 the
# same row with a probe that reaches reads REACHED in REACH_ONLY.
row Sx6 'echo something-else' "SAB_FAMILY=$other_fam"
row Sx7 'echo MARK-OK' "SAB_FAMILY=$other_fam"
# Sx8: a probe that passes whatever the compiler says (refused); Sx9: one that
# passes under only one of the two fakes (a note, not a failure).
row Sx8 '"$PCREC" --list-schema; echo MARK-OK' ''
row Sx9 '"$PCREC" --list-schema && echo MARK-OK' ''
bad=0
chk() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; bad=1; fi; }
run() { MECH_SAB_DIR="$T/defs" REACH_ONLY=1 bash "$HERE/run_sabotage_matrix.sh" "$@" > "$T/out" 2>"$T/err"; echo $?; }
rc="$(run Sx1 Sx3)"
chk "declared-UNREACHED does not fail the run (rc=$rc)" '[ "$rc" = 0 ]'
chk "Sx1 reads REACHED" 'grep -qE "^Sx1-selftest.*REACHED" "$T/out"'
chk "Sx3 reads declared-UNREACHED" 'grep -q "declared-UNREACHED" "$T/out"'
chk "DONE trailer rc=0" 'grep -q "^mech-reach-only: DONE rc=0 " "$T/out"'
rc="$(run Sx1 Sx2)"
chk "failing probe fails the run (rc=$rc)" '[ "$rc" = 1 ]'
chk "Sx2 reads UNREACHED" 'grep -qE "^Sx2-selftest.*UNREACHED" "$T/out"'
chk "DONE trailer rc=1" 'grep -q "^mech-reach-only: DONE rc=1 " "$T/out"'
rc="$(run Sx1 Sx4)"
chk "other-family row does not fail REACH_ONLY (rc=$rc)" '[ "$rc" = 0 ]'
chk "Sx4 reads SKIPPED-other-family, not UNREACHED" 'grep -q "^Sx4-selftest.*SKIPPED-other-family" "$T/out" && ! grep -q "UNREACHED" "$T/out"'
chk "REACH_ONLY trailer counts it" 'grep -q "^mech-reach-only: DONE rc=0 .*other-family-skipped=1 " "$T/out"'
rc="$(run Sx1 Sx5)"
chk "own-family row with a failing probe fails REACH_ONLY (rc=$rc)" '[ "$rc" = 1 ]'
chk "Sx5 reads UNREACHED, never SKIPPED" 'grep -qE "^Sx5-selftest.*UNREACHED" "$T/out" && ! grep -q "^Sx5-selftest.*SKIPPED" "$T/out"'
chk "the runner's host family equals uname's ($host_fam)" 'grep -q "^host family (kit): $host_fam;" "$T/out"'
rc="$(run Sx1 Sx6)"
chk "other-family row with a failing text probe reads UNREACHED on this host (rc=$rc)" '[ "$rc" = 1 ] && grep -qE "^Sx6-selftest.*UNREACHED" "$T/out" && ! grep -q "^Sx6-selftest.*SKIPPED" "$T/out"'
rc="$(run Sx7)"
chk "other-family row with a reaching text probe reads REACHED, no skip (rc=$rc)" '[ "$rc" = 0 ] && grep -qE "^Sx7-selftest.*REACHED" "$T/out" && grep -q "other-family-skipped=0 " "$T/out"'
MECH_SAB_DIR="$T/defs" bash "$HERE/run_sabotage_matrix.sh" Sx7 > "$T/out" 2>"$T/err"; rc=$?
chk "normal run: Sx7 reached, then SKIPPED-other-family, counted, not UNREACHED (rc=$rc)" 'grep -q "SKIPPED-other-family" "$T/out" && ! grep -q "UNREACHED" "$T/out" && grep -q "unreached: 0.*other-family-skipped: 1" "$T/out"'
MECH_SAB_DIR="$T/defs" bash "$HERE/run_sabotage_matrix.sh" Sx4 > "$T/out" 2>"$T/err"; rc=$?
chk "normal run: Sx4 SKIPPED-other-family, counted, not UNREACHED (rc=$rc)" 'grep -q "SKIPPED-other-family" "$T/out" && ! grep -q "UNREACHED" "$T/out" && grep -q "unreached: 0.*other-family-skipped: 1" "$T/out"'
rc="$(run Sx1 Sx8)"
chk "a probe passing both fakes fails the run (rc=$rc)" '[ "$rc" = 1 ] && grep -qE "^Sx8-selftest.*VACUOUS-PROBE" "$T/out" && grep -q " vacuous=1 " "$T/out"'
rc="$(run Sx9)"
chk "a probe passing one fake is a note (rc=$rc)" '[ "$rc" = 0 ] && grep -qE "^Sx9-selftest.*fake:note\(true=pass,false=fail\).*REACHED" "$T/out"'
MECH_SAB_DIR="$T/defs" bash "$HERE/run_sabotage_matrix.sh" Sx8 > "$T/out" 2>"$T/err"; rc=$?
chk "normal run: Sx8 refused and counted an anomaly (rc=$rc)" '[ "$rc" = 1 ] && grep -q "VACUOUS-PROBE ANOMALY" "$T/out" && grep -q "anomalies: 1," "$T/out"'
[ "$bad" = 0 ] && echo "reach_only_selftest: DONE rc=0" || { echo "reach_only_selftest: DONE rc=1"; cat "$T/out" "$T/err" | tail -30; }
exit "$bad"
