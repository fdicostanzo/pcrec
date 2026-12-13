#!/bin/bash
# kit/emit.sh ARM OUTDIR PATTERN [extra pcrec flags...]
# Compiles PATTERN (passed as ONE argv word) with -p rx --features all into OUTDIR/rx.c (+rx.h).
# Prints "rc=N" and leaves stderr in OUTDIR/stderr. Normalized copy in OUTDIR/rx.norm.c.
R=/var/tmp/pcrec-pcrec/scratch/crit-u3flip
arm=$1; out=$2; pat=$3; shift 3
mkdir -p "$out"; rm -f "$out"/rx.c "$out"/rx.h "$out"/rx.norm.c
$($R/kit/arm.sh "$arm") -p rx --features all "$@" -o "$out/rx.c" --pattern "$pat" 2>"$out/stderr"; rc=$?
echo "rc=$rc"
[ -f "$out/rx.c" ] && { $R/kit/norm.sh "$out/rx.c"; [ -f "$out/rx.h" ] && $R/kit/norm.sh "$out/rx.h"; } > "$out/rx.norm.c"
exit 0
