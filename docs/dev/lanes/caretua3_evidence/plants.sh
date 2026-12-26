#!/usr/bin/env bash
# plants.sh [FIRST LAST] -- run in a copy of the tree (scripts/borrowtree --build): plants each of S5535 to S5553 by its own
# row file, builds, and runs the check that should see it, section (g) of run_fallback_table.sh. One line a row: how
# many cases failed, and the first. The first line is the unplanted tree.
set -u
OUT="$BORROW_OUT"; export PROCS="${PROCS:-1}"
part() {
    nice -n 19 make -j2 build/pcrec-harness >"$OUT/$1.build" 2>&1 || { echo "PLANT $1: DOES NOT BUILD: $(grep -m1 error "$OUT/$1.build")"; return; }
    nice -n 19 python3 tests/codegen/one_pass_caret_check.py build/pcrec-harness >"$OUT/$1.log" 2>&1
    echo "PLANT $1: $(grep -c '^PASS' "$OUT/$1.log") pass, $(grep -c '^FAIL' "$OUT/$1.log") fail; $(grep -m1 -E '^FAIL|Error' "$OUT/$1.log" | cut -c1-210)"
}
[ $# -gt 0 ] || part none
for n in $(seq "${1:-5535}" "${2:-5553}"); do
    . "$PWD/$(ls tests/mech/sabotages/S${n}_*.sh)"
    cp -p "$SAB_FILE" "$OUT/good"
    B="$SAB_BEFORE" A="$SAB_AFTER" python3 -I -c 'import os,sys; t=open(sys.argv[1]).read(); b=os.environ["B"]; assert t.count(b)==1; open(sys.argv[1],"w").write(t.replace(b,os.environ["A"]))' "$SAB_FILE" || exit 1
    part "$SAB_ID"
    cat "$OUT/good" > "$SAB_FILE"
done
echo "PLANTS COMPLETE"
