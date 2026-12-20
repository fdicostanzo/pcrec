#!/bin/bash
# usage: run.sh OUTDIR ENGINEFLAGS PATTERN...  -> per pattern: base/proto emit diff summary + answer hashes
S=/var/tmp/pcrec-claude/scratch/spansdes3; D=$S/ev/drv; OUT=$1; shift; FL=$1; shift
mkdir -p $OUT; i=0
for p in "$@"; do
  i=$((i+1)); r=""
  for t in base proto; do
    $S/$t/build/pcrec -p rx $FL -o $OUT/$t.$i.c --pattern "$p" 2>$OUT/$t.$i.err || { r="$r $t:refused"; continue; }
    gcc-16 -O2 -w -DTFILE="\"$OUT/$t.$i.c\"" -DMAXLEN=8 -o $OUT/$t.$i $D/drv.c || { r="$r $t:ccfail"; continue; }
    r="$r $t:$(timeout 300 $OUT/$t.$i)"
  done
  m=$(grep -c memchr $OUT/proto.$i.c 2>/dev/null); mb=$(grep -c memchr $OUT/base.$i.c 2>/dev/null)
  d=$(diff $OUT/base.$i.c $OUT/proto.$i.c >/dev/null 2>&1 && echo IDENT || echo DIFFER)
  echo "pat=$(printf %q "$p") flags=[$FL] emit=$d memchr base/proto=$mb/$m |$r"
done
