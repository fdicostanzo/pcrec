#!/usr/bin/env bash
# u3flip step-4c identity sweeps (checkers.md U3 "Step 4. THE FLIP", 4c: 0 DIFF vs 4b).
# 4B = the 4b tip's binaries (329ac6ac8), 4C = the 4c tree's (copied to $S/bin before
# the run). Expected: 0 movers on every stream, every arm.
#  C   default streams 1-3, 6-8 + dumps
#  CD  --extra --engine=dfa;  CU  --extra -e utf8;  CN  --extra -fno-long-lookaround-dfa
# Then the OBSERVED classes of 4a's c-default movers (classify_movers.py, base vs 4a).
set -u
W=/home/pcrec/projects/pcrec/worktrees/u3flip
S=/var/tmp/pcrec-pcrec/scratch/u3flip
B=$S/bin
run() { # NAME ARGS...
    local n=$1; shift
    rm -rf "$S/sw_$n"
    ( builtin cd "$W" || exit 1; nice -n 19 python3 -I scripts/emit_sweep.py --tree "$W" \
        --out "$S/sw_$n" --movers-out "$S/movers_$n.tsv" "$@" ) > "$S/sweep_$n.log" 2>&1
    echo "rc=$?" >> "$S/sweep_$n.log"
}
run C  --ref-bin "$B/pcrec.4b" --bin "$B/pcrec.4c" --streams c-default,c-vm,emit-ir,facts,emit-ir-auto,stderr,dumps
run CD --ref-bin "$B/pcrec.4b" --bin "$B/pcrec.4c" --extra=--engine=dfa --streams c-default,stderr
run CU --ref-bin "$B/pcrec.4b" --bin "$B/pcrec.4c" --extra="-e utf8" --streams c-default,stderr
run CN --ref-bin "$B/pcrec.4b" --bin "$B/pcrec.4c" --extra=-fno-long-lookaround-dfa --streams c-default,stderr
for m in M MU; do
    extra=(); [ "$m" = MU ] && extra=(-e utf8)
    TMPDIR=$S/cls nice -n 19 python3 -I "$W/docs/dev/lanes/u3flip_evidence/classify_movers.py" "$W" \
        "$S/base/build/pcrec" "$B/pcrec.4a" "$S/movers_$m.tsv" "${extra[@]}" > "$S/classes_$m.txt" 2>&1
done
echo ALLDONE > "$S/sweeps_4c.done"
