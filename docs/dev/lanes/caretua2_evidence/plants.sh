#!/usr/bin/env bash
# plants.sh -- run in a copy of the tree (scripts/borrowtree): plants each of S5490 to S5502 by its own row file and
# runs only the part that should see it: section (f) of run_fallback_table.sh, or alloc_check.c's W12 and W13.
# One line per row: how many checks failed, and the first.
set -u
ROOT="$PWD"; export PROCS=1; OUT="$BORROW_OUT"; C=src/core/compile.c; cp $C "$OUT/compile.c.good"
python3 -I - tests/codegen/run_fallback_table.sh tests/codegen/f_only.sh <<'P'
import re, sys
t = open(sys.argv[1]).read()
h = t[:t.index("# --- the decline's trace build")]
h = re.sub(r"    build_ref low(dfa|size|thr).*?&\n", "", h, flags=re.S).replace("for n in lowdfa lowsize lowthr", "for n in")
v = "".join(l + "\n" for l in re.findall(r"^W_\w+=.*", t, flags=re.M) if not l.startswith(("W_NODES", "W_NEST8R")))
open(sys.argv[2], "w").write(h + v + t[t.index("# (f) THE SECOND RUN"):])
P
sed -e 's/for (size_t i = 0; i < nw \&\& !w7_only; i++) {/for (size_t i = nw - 2; i < nw; i++) {/' \
    -e 's#    /\* \[ARENA-SCOPES\] W7, single-shot: the control first.*#    if (1) { printf("checks passed: %d\\nchecks failed: %d\\n", pass_n, fail_n); return fail_n; }  /* cut#' \
    tests/core/alloc_check.c > tests/core/ac2.c
part() {   # part ID SUITE
    if [ "$2" = resource ]; then
        nice -n 19 make BUILD_DIR="$OUT/ab" CFLAGS="-O1 -g -include $ROOT/tests/core/alloc_inject.h" "$OUT/ab/libpcrec.a" >"$OUT/$1.build" 2>&1 &&
        gcc -O1 -g -w -std=gnu11 -Ilib -Isrc -o "$OUT/ac2" tests/core/ac2.c "$OUT/ab/libpcrec.a" -Wl,--wrap=pcrec_arena_alloc -Wl,--wrap=pcrec_arena_free -Wl,--wrap=pcrec_build_dfa &&
        nice -n 19 "$OUT/ac2" >"$OUT/$1.log" 2>&1
    else nice -n 19 bash tests/codegen/f_only.sh >"$OUT/$1.log" 2>&1; fi
    echo "PLANT $1 $2: $(grep '^checks passed' "$OUT/$1.log"), $(grep '^checks failed' "$OUT/$1.log"); $(grep -m1 '^FAIL' "$OUT/$1.log" | cut -c1-170)"
}
part none fallbacktable; part none resource
for f in tests/mech/sabotages/S549[0-9]_*.sh tests/mech/sabotages/S550[0-2]_*.sh; do
    . "$ROOT/$f"
    B="$SAB_BEFORE" A="$SAB_AFTER" python3 -I -c 'import os,sys; t=open(sys.argv[1]).read(); b=os.environ["B"]; assert t.count(b)==1; open(sys.argv[2],"w").write(t.replace(b,os.environ["A"]))' "$OUT/compile.c.good" $C || exit 1
    part "$SAB_ID" "$SAB_SUITES"
done
echo "PLANTS COMPLETE"
