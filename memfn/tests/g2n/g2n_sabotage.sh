#!/bin/sh
# g2n_sabotage.sh -- G2-N's self-test: every planted failure class must turn
# run_g2n.sh red (rc=1), and the clean run of the same size must be green.
#
#   g2n/g2n_sabotage.sh [--patterns N]     (default 12: small and quick)
#
# Prints, per class, the run's FAIL lines (first 3) and its trailer, then
#   g2n-sabotage: DONE rc=N classes=K red=R
# rc 0 iff the clean control is green and every sabotage class is red.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
N=12
[ "${1:-}" = --patterns ] && N=$2
[ -n "${PCREC_TMPDIR:-}" ] || PCREC_TMPDIR=/var/tmp/pcrec-$(id -un)
export PCREC_TMPDIR

rc=0; classes=0; red=0
for cls in clean expect fault noguard hang iff floor; do
    W=$PCREC_TMPDIR/scratch/g2n/sab.$cls.$$
    if [ $cls = clean ]; then
        out=$("$HERE/run_g2n.sh" --patterns "$N" --work "$W" 2>/dev/null); r=$?
    else
        out=$(G2N_SABOTAGE=$cls "$HERE/run_g2n.sh" --patterns "$N" --work "$W" 2>/dev/null); r=$?
    fi
    rm -rf "$W"
    echo "== $cls (exit $r)"
    printf "%s\n" "$out" | grep -E '^(FAIL|g2n: FAIL)' | head -3
    printf "%s\n" "$out" | tail -1
    if [ $cls = clean ]; then
        [ $r = 0 ] || { echo "   CONTROL NOT GREEN"; rc=1; }
    else
        classes=$((classes + 1))
        if [ $r = 1 ] && printf "%s\n" "$out" | tail -1 | grep -q 'g2n: DONE rc=1'; then
            red=$((red + 1))
        else
            echo "   SABOTAGE $cls DID NOT TURN THE RUN RED"; rc=1
        fi
    fi
done
echo "g2n-sabotage: DONE rc=$rc classes=$classes red=$red"
exit $rc
