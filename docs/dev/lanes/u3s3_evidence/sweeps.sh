#!/usr/bin/env bash
# u3s3 step-3 owed sweeps (checkers.md U3 step 3; brief OWED RUNS):
#  D  the DEFAULT arm: REF = main 2619c16e8, BIN = this branch's build/pcrec,
#     streams c-default,c-vm,emit-ir,facts (self-check on). Verdict rule: 0 movers.
#  D2 stream 5 (dumps): reported, not gated (the dial adds a limits row and a
#     CLI option, the decline adds an engine-route axlist row by design).
#  L  the LEVER arm: REF-BIN = main's harness under --harness=product, BIN =
#     this branch's harness under --harness=product, --decline-normalize,
#     same streams. Verdict rule: 0 movers; every moved key is a DECLINE.
#  M  R-1: the corpus declined population's cap margins (margin_corpus.py).
W=/home/pcrec/projects/pcrec/worktrees/u3s3
S=/var/tmp/pcrec-pcrec/scratch/u3s3
REF=2619c16e8
B=$S/bin; rm -rf "$B"; mkdir -p "$B"
cp "$W/build/pcrec-harness" "$B/pcrec-harness.step"
cp "$W/build/pcrec" "$B/pcrec.step"
cp "$S/base/build/pcrec-harness" "$B/pcrec-harness.base"
printf '#!/bin/sh\nexec "%s/pcrec-harness.step" --harness=product "$@"\n' "$B" > "$B/lever.step"
printf '#!/bin/sh\nexec "%s/pcrec-harness.base" --harness=product "$@"\n' "$B" > "$B/lever.base"
chmod +x "$B/lever.step" "$B/lever.base"
run() { # NAME ARGS...
    local n=$1; shift
    rm -rf "$S/sw_$n"
    ( builtin cd "$W" || exit 1; nice -n 19 python3 -I scripts/emit_sweep.py --tree "$W" \
        --out "$S/sw_$n" --movers-out "$S/movers_$n.tsv" "$@" ) > "$S/sweep_$n.log" 2>&1
    echo "rc=$?" >> "$S/sweep_$n.log"
}
run D  --ref "$REF" --bin "$B/pcrec.step" --streams c-default,c-vm,emit-ir,facts
run D2 --ref "$REF" --bin "$B/pcrec.step" --streams dumps
run L  --ref-bin "$B/lever.base" --bin "$B/lever.step" --decline-normalize --streams c-default,c-vm,emit-ir,facts
( J=12 nice -n 19 python3 "$S/margin_corpus.py" "$W" "$S/movers_L.tsv" "$B/lever.step" ) > "$S/margin_corpus.log" 2>&1
echo "rc=$?" >> "$S/margin_corpus.log"
echo ALLDONE > "$S/sweeps.done"
