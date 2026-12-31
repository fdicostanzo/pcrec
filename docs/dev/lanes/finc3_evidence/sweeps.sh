#!/usr/bin/env bash
# sweeps.sh TREE BASE TIP OUT: main (BASE) against the merged branch (TIP), the whole corpus, every setting of
# finc3's brief. Emitted text, messages and exit status by scripts/emit_sweep.py; --emit-facts by facts_sweep.py.
set -u
TREE=$1 BASE=$2 TIP=$3 OUT=$4 J=${JOBS:-14}
E=$TREE/docs/dev/lanes/finc3_evidence A=$TREE/docs/dev/lanes/finisher2_evidence rc=0
SETS=("" -fno-vm-free-search --engine=dfa --engine=vm --no-captures "-e utf8 --ucp" -fprefilter-collapse)
sw() {
    echo "## emit_sweep $*"
    python3 -I "$TREE/scripts/emit_sweep.py" --ref "$BASE" --tree-rev "$TIP" --no-self-check --keep --jobs "$J" "$@" 2>&1 |
        grep -E '^=====|movers|MOVER|FAIL|error|elapsed|DONE'
    [ "${PIPESTATUS[0]}" = 0 ] || { rc=1; echo "NOT GREEN"; }
}
facts() {
    python3 -I "$E/facts_sweep.py" "$TREE" "$1/build/pcrec" "$2/build/pcrec" "$J" "${@:3}" || { rc=1; echo "NOT GREEN"; }
}
sw --out "$OUT/plain"
for o in "${SETS[@]:1}"; do
    sw --out "$OUT/plain" --no-differ-floor --streams c-default,stderr --extra="$o"
done
facts "$OUT/plain/src_ref" "$OUT/plain/src_tree" "${SETS[@]}"
for v in lowboth code24000=-DPCREC_MAX_VM_EMIT_CODE_BYTES=24000 total32000=-DPCREC_MAX_EMIT_BYTES=32000 \
         auto60=-DPCREC_MAX_AUTO_DFA_ELEMS=60 mhere4=-DPCREC_ANCHORED_MAX_STATES=4; do
    for o in --engine=auto -fno-vm-free-search --engine=dfa; do
        sw --out "$OUT/low" --variant "$v" --bases byte --no-variant-floor --streams c-default,stderr --extra="$o"
    done
    n=${v%%=*}
    facts "$OUT/low/src_ref-$n" "$OUT/low/src_tree-$n" "" -fno-vm-free-search
done
for o in "" --engine=dfa --engine=vm "-e utf8 --ucp"; do
    sw --out "$OUT/plain" --no-differ-floor --streams c-default,stderr --no-corpus \
       --patterns-file "$A/and_patterns.txt" --extra="--features all,bool-ops $o"
done
echo "sweeps: DONE rc=$rc"
exit $rc
