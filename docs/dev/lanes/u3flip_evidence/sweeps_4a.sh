#!/usr/bin/env bash
# u3flip step-4a identity sweeps (checkers.md U3 "Step 4. THE FLIP", 4a).
# BASE = main b95e667b9 (git archive, scratch build); 4A = the 4a commit's
# binaries (copied before 4b moved build/). Each sweep: one log + movers TSV.
#  X  4A default vs BASE `pcrec-harness --harness=product` (the lever as the
#     bench timed it): 0 movers expected (the flip IS the lever; identity).
#  M  4A default vs BASE default: the OBSERVED mover list (step 0(a)'s
#     comparison; manager R-1), streams 1-3, 6-8.
#  MD the same under `--extra --engine=dfa` (the two refusal-text classes).
#  MU the same under `--extra -e utf8`.
#  P  the -fprefilter yield: `--extra-base=-fprefilter`, 0 movers expected.
#  D  stream 5 (dumps): only --list-axes row 2's applies text expected.
set -u
W=/home/pcrec/projects/pcrec/worktrees/u3flip
S=/var/tmp/pcrec-pcrec/scratch/u3flip
B=$S/bin
printf '#!/bin/sh\nexec "%s/base/build/pcrec-harness" --harness=product "$@"\n' "$S" > "$B/lever.base"
chmod +x "$B/lever.base"
run() { # NAME ARGS...
    local n=$1; shift
    rm -rf "$S/sw_$n"
    ( builtin cd "$W" || exit 1; nice -n 19 python3 -I scripts/emit_sweep.py --tree "$W" \
        --out "$S/sw_$n" --movers-out "$S/movers_$n.tsv" "$@" ) > "$S/sweep_$n.log" 2>&1
    echo "rc=$?" >> "$S/sweep_$n.log"
}
run X  --ref-bin "$B/lever.base" --bin "$B/pcrec.4a" --streams c-default,c-vm,emit-ir,facts,stderr
run M  --ref-bin "$S/base/build/pcrec" --bin "$B/pcrec.4a" --streams c-default,c-vm,emit-ir,facts,emit-ir-auto,stderr
run MD --ref-bin "$S/base/build/pcrec" --bin "$B/pcrec.4a" --extra=--engine=dfa --streams c-default,stderr
run MU --ref-bin "$S/base/build/pcrec" --bin "$B/pcrec.4a" --extra="-e utf8" --streams c-default,stderr
run P  --ref-bin "$S/base/build/pcrec" --bin "$B/pcrec.4a" --extra-base=-fprefilter --streams c-vm,emit-ir,emit-ir-auto,stderr
run D  --ref-bin "$S/base/build/pcrec" --bin "$B/pcrec.4a" --streams dumps
echo ALLDONE > "$S/sweeps_4a.done"
