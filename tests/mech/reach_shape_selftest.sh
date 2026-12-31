#!/usr/bin/env bash
# reach_shape_selftest.sh -- self-test of the "a reach probe that cannot fail"
# refusal (lib/reach_shape.py). Fake rows in temp definitions dirs: the bad
# shapes are refused by the all-rows check AND by the runner, the near misses
# are accepted; one of each is also put to the runner with VALIDATE_ONLY=1
# (nothing is built, no box lock). make test-codegen runs it ([REACHSHAPE]).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
T="$(mktemp -d "${TMPDIR:-/var/tmp}/reach-shape-selftest.XXXXXX")"
trap 'rm -rf "$T"' EXIT
bad=0
row() { # dir id probe expect
    mkdir -p "$T/$1"
    { printf "SAB_ID='%s-selftest'\nSAB_FILE='src/core/sb.c'\nSAB_SUITES='corpus'\n" "$2"
      printf "SAB_DESC='reach-shape self-test row'\nSAB_BEFORE='x'\nSAB_AFTER='y'\n"
      printf 'SAB_REACH=%q\nSAB_REACH_EXPECT=%q\n' "$3" "$4"; } > "$T/$1/$2_selftest.sh"
}
lint() { python3 -I "$HERE/lib/reach_shape.py" --all "$T/$1" > "$T/lint" 2>&1; lint_rc=$?; }
refused() { # id probe expect
    row "$1" "$1" "$2" "$3"; lint "$1"
    if [ "$lint_rc" = 1 ] && grep -q "^REFUSED $1_" "$T/lint"; then echo "ok   refused: $2"
    else echo "FAIL not refused (rc=$lint_rc): $2"; cat "$T/lint"; bad=1; fi
}
accepted() { # id probe expect
    row "$1" "$1" "$2" "$3"; lint "$1"
    if [ "$lint_rc" = 0 ] && grep -q 'reach-shape: 1 with a probe, 0 refused' "$T/lint"; then echo "ok   accepted: $2"
    else echo "FAIL not accepted (rc=$lint_rc): $2"; cat "$T/lint"; bad=1; fi
}
runner() { MECH_SAB_DIR="$T/$1" VALIDATE_ONLY=1 bash "$HERE/run_sabotage_matrix.sh" "$1" > "$T/out" 2>&1; run_rc=$?; }
refused Sb1 'if true; then echo X-OK; else echo NO-X-OK; fi' 'X-OK'
refused Sb2 'if true; then echo "X-OK"; else echo '\''NO X-OK'\''; fi' 'X-OK'
refused Sb3 'if true; then printf "X-OK\n"; else printf "NO-%s\n" NO-X-OK; fi' 'X-OK'
refused Sb4 'true && echo MARK; true || echo "rows $n of MARK" >&2' 'MARK'
refused Sb5 'echo A-OK; true || echo not B-OK' $'A-OK\nB-OK'
accepted Sg1 'for p in a b; do true && echo X-OK; true || echo miss; echo other; done' 'X-OK'
accepted Sg2 'if true; then printf "%s\n" "X-OK"; else echo "X-OK"; fi' 'X-OK'
accepted Sg3 'true && echo X-FOUND || echo X' 'X-FOUND'
accepted Sg4 'echo "no X-OK here" > in; echo "no X-OK" >> in; true && echo X-OK' 'X-OK'
accepted Sg5 'tool --pattern "echo X-OK!" | grep -q x && echo X-OK >&2' 'X-OK'
# review r438: a line continued, a quote in a comment, >&1, and the places a command can stand
refused Sb6 $'true || \\\n  echo NO-X-OK' 'X-OK'
refused Sb7 $'n=$(true # it\'s\n); true || echo NO-X-OK' 'X-OK'
refused Sb8 'true || echo NO-X-OK >&1' 'X-OK'
refused Sb9 'if true; then echo NO-X-OK; fi; true && echo X-OK' 'X-OK'
refused Sb10 'for a in b; do echo -e "a\nNO-X-OK"; done' 'X-OK'
refused Sb11 '{ echo NO-X-OK 2>/dev/null; }' 'X-OK'
# errs towards refusing: a piped echo is asked to word its text differently
refused Sb12 'printf "X-OK?" | cat; true && echo X-OK' 'X-OK'
# a definition whose source stops before its probe is not passed over
row whole Sl1 'true && echo X-OK' 'X-OK'; mkdir "$T/lost"
{ echo 'exit 0'; cat "$T/whole/Sl1_selftest.sh"; } > "$T/lost/Sl1_selftest.sh"; lint lost
if [ "$lint_rc" = 1 ] && grep -q '1 definitions name a probe, 0 loaded one' "$T/lint"; then echo "ok   a lost row is seen"
else echo "FAIL a lost row is not seen (rc=$lint_rc)"; cat "$T/lint"; bad=1; fi
# the runner reads the same definition: one bad row and one good one (~2.5 s each)
runner Sb1
if [ "$run_rc" != 0 ] && grep -q "FATAL\[Sb1_selftest.sh\]: a reach probe that cannot fail" "$T/out"; then echo "ok   the runner refuses Sb1"
else echo "FAIL the runner did not refuse Sb1 (rc=$run_rc)"; tail -5 "$T/out"; bad=1; fi
runner Sg1
if grep -q 'FIELDS OK' "$T/out" && ! grep -q 'cannot fail' "$T/out"; then echo "ok   the runner accepts Sg1"
else echo "FAIL the runner did not accept Sg1 (rc=$run_rc)"; tail -5 "$T/out"; bad=1; fi
[ "$bad" = 0 ] && echo "reach_shape_selftest: DONE rc=0" || echo "reach_shape_selftest: DONE rc=1"
exit "$bad"
