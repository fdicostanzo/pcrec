#!/bin/bash
# mkrow.sh WORKTREE OUTDIR FACTOR(3|1) EXTRA_CFLAGS: a low-limit build whose recovery point prints each row it takes, for ladderdiff.py
set -e
W=$1 O=$2 F=$3 X=$4; T=$O/tree
mkdir -p "$O"; [ -d "$T" ] && find "$T" -mindepth 1 -delete; mkdir -p "$T"
tar -C "$W" -c Makefile lib src cli memfn shared third_party measure_store analyze scripts 2>/dev/null | tar -x -C "$T"
python3 -I - "$T/src/core/compile.c" "$F" <<'P'
import sys
p,f=sys.argv[1:]; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
r('const FitRung *rung = fit_walk(&fs, fit_labels(&cx));','const FitRung *rung = fit_walk(&fs, fit_labels(&cx)); fprintf(stderr, "ROW %s %d %d %d\\n", rung->name, (int)cx.size_floor_refused, (int)stopped_early, (int)early);')
r('#ifndef PCREC_SIZE_FLOOR_CHECK   /* the check','#if 1   /* the check')
if f=='1': r('cx.size_floor_bound = size_stop_bound(','cx.size_floor_bound = (uint64_t)(')
open(p,'w').write(s)
P
nice make -s -C "$T" -j2 BUILD_DIR="$O/b" CFLAGS="-O2 -g -DPCREC_MAX_VM_EMIT_CODE_BYTES=30000 -DPCREC_MAX_EMIT_BYTES=60000 -DPCREC_SIZE_TERM_THRESHOLD=10000 -DPCREC_SIZE_FLOOR_CHECK $X" "$O/b/pcrec"
