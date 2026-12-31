#!/bin/bash
# suites.sh TREE LABEL -- the suites that count (R-23), one log each
T="$1"; L="$2"; S=/var/tmp/pcrec-claude/scratch/r64u3rb2; mkdir -p "$S/suites/$L"
export TMPDIR=$S/tmp PCREC_BOXLOCK=0
for t in test-registry test-codegen test-rxtsource test-memfn-rows test-memfn-g2 test-memfn-arch test-startset; do
  s=$(date +%s)
  (cd "$T" && timeout 3600 make -k CC=gcc-16 PROCS=6 $t > "$S/suites/$L/$t.log" 2>&1); rc=$?
  echo "$L $t rc=$rc $(( $(date +%s) - s ))s" >> "$S/suites/$L/summary.txt"
done
echo "$L DONE" >> "$S/suites/$L/summary.txt"
