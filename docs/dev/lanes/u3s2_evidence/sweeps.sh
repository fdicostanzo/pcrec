#!/usr/bin/env bash
# u3s2 step-2 binding sweeps (checkers.md step 2 "THE INVOCATIONS"):
#  A  REF = base fedd02745 (archived build), BIN = lever + deny wrapper,
#     streams c-default,c-vm,emit-ir,facts (self-check on)
#  B  the same pair with --extra=-fprefilter, streams c-default,c-vm,emit-ir-auto,
#     --no-differ-floor (the design's literal "SAME pair")
#  B2 lever-only wrapper with --extra=-fprefilter, streams c-default,c-vm
#     (the binding sentence "lever + -fprefilter == today's -fprefilter": the
#     yield itself; the lever+deny pair cannot see it)
#  C  stream 5 (dumps): the step's plain build/pcrec vs base, the declared
#     --list-axes row ctx-node@2
W=/home/pcrec/projects/pcrec/worktrees/u3s2
S=/var/tmp/pcrec-pcrec/scratch/u3s2
REF=fedd02745
B=$S/bin; rm -rf "$B"; mkdir -p "$B"
cp "$W/build/pcrec-harness" "$B/pcrec-harness.step"
cp "$W/build/pcrec" "$B/pcrec.step"
printf '#!/bin/sh\nexec "%s/pcrec-harness.step" --harness=product -fno-long-lookaround-dfa "$@"\n' "$B" > "$B/levdeny"
printf '#!/bin/sh\nexec "%s/pcrec-harness.step" --harness=product "$@"\n' "$B" > "$B/lever"
chmod +x "$B/levdeny" "$B/lever"
run() { # NAME ARGS...
    local n=$1; shift
    rm -rf "$S/sw_$n"
    ( builtin cd "$W" && nice -n 19 python3 -I scripts/emit_sweep.py --ref "$REF" --tree "$W" \
        --out "$S/sw_$n" --movers-out "$S/movers_$n.tsv" "$@" ) > "$S/sweep_$n.log" 2>&1
    echo "rc=$?" >> "$S/sweep_$n.log"
}
run A  --bin "$B/levdeny" --streams c-default,c-vm,emit-ir,facts
run B  --bin "$B/levdeny" --no-self-check --extra=-fprefilter --streams c-default,c-vm,emit-ir-auto --no-differ-floor
run B2 --bin "$B/lever"   --no-self-check --extra=-fprefilter --streams c-default,c-vm --no-differ-floor
run C  --bin "$B/pcrec.step" --no-self-check --streams dumps --dumps-declared-rows=--list-axes:ctx-node@2
echo ALLDONE > "$S/sweeps.done"
