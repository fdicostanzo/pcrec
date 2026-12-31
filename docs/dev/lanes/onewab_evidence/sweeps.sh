#!/usr/bin/env bash
# sweeps.sh TREE BASE TIP OUT: the compiler of revision BASE against that of TIP over the whole corpus. Every stream of
# scripts/emit_sweep.py at the default; the streams an option reaches under each option of the brief; `--emit-facts` under the
# same options by finc3's facts_sweep.py. OUT is a fresh directory. JOBS (default 8).
set -u
TREE=$1 BASE=$2 TIP=$3 OUT=$4 J=${JOBS:-8} rc=0
sw() {
    echo "## emit_sweep $*"
    python3 -I "$TREE/scripts/emit_sweep.py" --ref "$BASE" --tree-rev "$TIP" --no-self-check --keep --jobs "$J" --out "$OUT" "$@" 2>&1 |
        grep -E '^=====|movers|MOVER|FAIL|error|elapsed|DONE'
    [ "${PIPESTATUS[0]}" = 0 ] || { rc=1; echo "NOT GREEN"; }
}
sw --streams c-default,c-vm,emit-ir,composition,dumps,facts,emit-ir-auto,stderr
for o in --engine=dfa "--engine=dfa --tune=-2"; do sw --no-differ-floor --streams c-default,stderr --extra="$o"; done
for o in --tune=-2 -fno-vm-free-search; do sw --no-differ-floor --streams c-default,c-vm,emit-ir,composition,stderr --extra="$o"; done
python3 -I "$TREE/docs/dev/lanes/finc3_evidence/facts_sweep.py" "$TREE" "$OUT/src_ref/build/pcrec" "$OUT/src_tree/build/pcrec" "$J" \
    "" --engine=dfa --tune=-2 -fno-vm-free-search || { rc=1; echo "NOT GREEN"; }
echo "sweeps: DONE rc=$rc"
exit $rc
