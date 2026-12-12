#!/usr/bin/env bash
# Builds the two SCRATCH compilers min_fast.md cites, from a built tree, writing only under OUT.
#   usage: mkprobe.sh TREE OUT     (TREE has build/obj from `make`; OUT under $PCREC_TMPDIR/scratch/)
#   OUT/pcrec_probe : base minimizer + one MINPROBE stderr line per call (n, ncls, natoms, has_end,
#                     tagged, keys0, rounds, final, defined cells, cells)
#   OUT/pcrec_vl    : prototype refinement (vl_prototype_block.c); MINFAST_MOORE=1 runs the base loop
set -eu
TREE=$1; OUT=$2; HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT"
cp "$TREE/src/opt/minimize.c" "$OUT/minimize_probe.c"; cp "$TREE/src/opt/minimize.c" "$OUT/minimize_vl.c"
python3 -I - "$OUT/minimize_probe.c" "$OUT/minimize_vl.c" "$HERE/vl_prototype_block.c" <<'PY'
import sys
p, v, blk = sys.argv[1], sys.argv[2], open(sys.argv[3]).read()
loop = '    for (;;) {\n        memset(htab, -1, hcap * sizeof(int));'
reb = '    if (nparts < n) {\n        /* renumber'
s = open(p).read()
s = s.replace('#include "core/internal.h"', '#include "core/internal.h"\n#include <stdio.h>', 1)
s = s.replace(loop, '    int rounds = 0; int nkeys0 = nparts;\n    for (;;) {\n        rounds++;\n        memset(htab, -1, hcap * sizeof(int));', 1)
s = s.replace(reb, '    { long defd=0; for (int i=0;i<n;i++) for(int cl=0;cl<d->ncls;cl++) if (d->st[i].tr[cl]>=0) defd++;\n      fprintf(stderr,"MINPROBE n=%d ncls=%d natoms=%d has_end=%d tagged=%d keys0=%d rounds=%d final=%d defined=%ld cells=%ld\\n", n,d->ncls,d->natoms,(int)has_end,(int)d->tagged,nkeys0,rounds,nparts,defd,(long)n*d->ncls); }\n' + reb, 1)
open(p, 'w').write(s)
s = open(v).read()
assert s.count(loop) == 1 and s.count(reb) == 1
s = s.replace(loop, blk + loop, 1).replace(reb, 'refined:\n' + reb, 1)
open(v, 'w').write(s)
PY
OBJS=$(ls "$TREE"/build/obj/*/*.o | grep -v '/opt/minimize.o')
for k in probe vl; do
  (cd "$TREE" && gcc -O2 -g -std=gnu11 -Ilib -Isrc -c "$OUT/minimize_$k.c" -o "$OUT/minimize_$k.o" \
     && gcc -O2 -std=gnu11 -Ilib -Isrc -o "$OUT/pcrec_$k" cli/main.c "$OUT/minimize_$k.o" $OBJS -lm)
done
echo "mkprobe: DONE rc=0"
