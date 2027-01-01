#!/usr/bin/env bash
# r448fix item 7: emit_sweep 2e68a0b40 (ref) vs the fix tip binary, default and --memfn=no-walk-loop, portable + 3 vector targets.
set -u
W=/Users/claude/pcrec/worktrees/r69d
S=/var/tmp/pcrec-claude/scratch/r448fix
L=/Users/claude/pcrec/worktrees/.mac-suite.lock
export TMPDIR=$S/tmp PCREC_BOXLOCK=0 CC=gcc-16
if tail -1 "$L" | grep -q '^owner '; then echo "LOCK HELD: $(tail -1 $L)"; exit 3; fi
echo "owner r448fix $$ $(date +%Y-%m-%dT%H:%M) emit_sweep 2e68a0b40 vs fix tip (default, no-walk-loop; portable + 3 vector targets), jobs 4" >> "$L"
trap 'echo "released r448fix $(date +%Y-%m-%dT%H:%M)" >> "$L"' EXIT
run() { name=$1; shift
  echo "=== $name start $(date +%T)"
  timeout 3000 python3 -I $W/scripts/emit_sweep.py --tree $W --ref 2e68a0b40 --bin $S/pcrec.new --jobs 4 --out $S/sweep/out_$name "$@" > $S/sweep/$name.log 2>&1
  echo "=== $name rc=$? $(date +%T)"; grep -E 'movers=|DONE rc' $S/sweep/$name.log | tail -14
}
run default
run deny --extra=--memfn=no-walk-loop
for t in x86-64 x86-64-v3 armv8-a; do
  run von_$t --streams c-default,c-vm --extra=-fmemfn-simd=$t
  run deny_$t --streams c-default,c-vm --extra=-fmemfn-simd=$t --extra=--memfn=no-walk-loop
done
echo "ALL SWEEPS END $(date +%T)"
