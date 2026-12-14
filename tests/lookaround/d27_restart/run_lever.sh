#!/usr/bin/env bash
# tests/lookaround/d27_restart/run_lever.sh -- the D27 restart corpus's SECOND arm
# (lane restartland). The default arm is `make test-corpus` (every .rxt under
# tests/: since [CHECKERS] U3 step 4 the checker product hosts a lookaround
# body there by default); this runs the same six files with
# PCREC=build/pcrec-harness under the product row's public DENY
# `-fno-long-lookaround-dfa` (review r232 F1, lane u3fix: the deny's program,
# the pre-flip default's bytes, keeps an answer net in `make test`; until 4c
# this arm ran the test-only lever `--harness=product`, which the flip made
# the default), and adds the PINS below, which the corpus arm does not carry.
# The REACH pin reads the DEFAULT artifact (the product's primed reseed does
# not exist under the deny). Green = every case passes, at least one runs, no
# pattern fails to compile. NOT `--engine=dfa`: forced DFA declines 10 of the 76
# patterns by design (measured 2026-12-10), a refusal and not an answer.
# r219 F2: the arm also PINS what it ran. CASES (count of the six blind files + reach_r219.rxt) is
# exact: a dropped block or file goes red here, not three minutes later in rxtsource. REACH_FLOOR
# is the number of distinct (pattern, features) blocks whose artifact carries the primed
# NEXT-row reseed (`rx_prime_fwd(subject, subject_length, scan_position)`, 3d-B): half the
# corpus compiles to byte-identical artifacts with or without the product, so green answers
# alone cannot tell a working product row from a dropped one.
# Env: PCREC (default build/pcrec; the harness binary is the one beside it); D27_DIR (default
# tests/lookaround/d27_restart; the drills aim it at a scratch copy).
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
. "$ROOT/scripts/tmpdir.sh"
cd "$ROOT" || exit 2
. tests/lib/timeout_bin.sh
export PCREC="${PCREC_HARNESS:-$(dirname "${PCREC:-build/pcrec}")/pcrec-harness}"   # a PCREC= assignment invokes nothing (K37)
D27_DIR="${D27_DIR:-tests/lookaround/d27_restart}"
CASES="${CASES:-332}"   # env: drills only
REACH_FLOOR="${REACH_FLOOR:-15}"   # env: drills only
out="$(RXTFLAGS="-fno-long-lookaround-dfa" "$TIMEOUT_BIN" 1200 bash tests/harness/run.sh "$D27_DIR" 2>&1)"
pass=$(printf '%s\n' "$out" | sed -n 's/^cases passed: //p')
fail=$(printf '%s\n' "$out" | sed -n 's/^cases failed: //p')
cerr=$(printf '%s\n' "$out" | sed -n 's/^pattern-compile failures (distinct): //p')
# reach: compile every distinct (pattern, features) block at the DEFAULT (no deny), count the primed NEXT reseed
reach=0
art="$(mktemp -p "${PCREC_TMPDIR}" lever_art.XXXXXX)" || exit 2
trap 'rm -f "$art"' EXIT
while IFS=$'\t' read -r pat feat; do
    "$TIMEOUT_BIN" 120 "$PCREC" -p rx --features "${feat:-all}" -o "$art" --pattern "$pat" >/dev/null 2>&1 || continue
    grep -qF 'rx_prime_fwd(subject, subject_length, scan_position)' "$art" && reach=$((reach + 1))
done < <(awk '/^pattern /{p=substr($0,9); f=""; next} /^features /{f=substr($0,10); if(p!=""){print p "\t" f; p=""} next} /^[a-z]/{ if(p!=""){print p "\t"; p=""} }' "$D27_DIR"/*.rxt | LC_ALL=C sort -u)
rc=0
if [ "${pass:-0}" -eq "$CASES" ] && [ "${fail:-1}" -eq 0 ] && [ "${cerr:-1}" -eq 0 ] && [ "$reach" -ge "$REACH_FLOOR" ]; then
    echo "PASS d27_restart (deny arm, -fno-long-lookaround-dfa): $pass cases (pinned $CASES), $reach primed-reseed blocks (floor $REACH_FLOOR)"
else
    echo "FAIL d27_restart (deny arm, -fno-long-lookaround-dfa): passed ${pass:-?} (pinned $CASES) failed ${fail:-?} compile failures ${cerr:-?} primed-reseed blocks $reach (floor $REACH_FLOOR)"
    printf '%s\n' "$out" | grep -E '^FAIL' | head -5
    exit 1
fi
