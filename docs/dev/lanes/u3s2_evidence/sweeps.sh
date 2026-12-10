#!/usr/bin/env bash
# u3s2 step-2 binding sweeps (checkers.md step 2 "THE INVOCATIONS"):
#  A  REF = base fedd02745 (archived build), BIN = lever + deny wrapper,
#     streams c-default,c-vm,emit-ir,facts (self-check on)
#  Y  (r196 IDENTITY-2/3/4, replaces the committed rc=1 B and B2 runs) the yield's
#     binding: lever-only wrapper, `--extra-base=-fprefilter` (both sides, no
#     arms family), streams c-vm,emit-ir,emit-ir-auto,stderr, full corpus. B (lever + deny
#     + -fprefilter) cannot see the yield (r196 IDENTITY-1); c-default is not run
#     (its reach floor is the plain run's pin, IDENT_AXIS_STREAMS)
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
run Y  --bin "$B/lever"   --no-self-check --extra-base=-fprefilter --streams c-vm,emit-ir,emit-ir-auto,stderr --no-differ-floor
run C  --bin "$B/pcrec.step" --no-self-check --streams dumps --dumps-declared-rows=--list-axes:ctx-node@2
echo ALLDONE > "$S/sweeps.done"
