#!/usr/bin/env bash
# plants.sh -- run in a copy of the tree (scripts/borrowtree): plants S5520 to S5530 one by one by their own row files and runs
# [facts-scan] of run_facts_checks.sh on each. One line a row: how many checks failed, and the first in full. `none` has 0.
set -u
export PROCS=1; OUT="$BORROW_OUT"
python3 -I - <<'P'
t = open("tests/codegen/run_facts_checks.sh").read()
a, b = t.index("# [facts-choice] the run choice's rows"), t.index("# [REPEAT-RUN] the lever's REACH on a")
head = t[:t.index('\nDEF="$TREE/')] + '\nHBIN="$ROOT_DIR/build/pcrec-harness"\n'
open("tests/codegen/scan_only.sh", "w").write(head + t[a:b] + 'echo "checks passed: $pass"; echo "checks failed: $fail"\n')
P
part() {
    nice -n 19 make -j2 >"$OUT/$1.build" 2>&1 || { echo "PLANT $1: DOES NOT BUILD"; return; }
    nice -n 19 bash tests/codegen/scan_only.sh >"$OUT/$1.log" 2>&1
    echo "PLANT $1: $(grep -c '^PASS' "$OUT/$1.log") passed, $(grep -c '^FAIL' "$OUT/$1.log") failed; $(grep -m1 '^FAIL' "$OUT/$1.log")"
}
part none
for f in tests/mech/sabotages/S55[23][0-9]_*.sh; do
    . "./$f"
    cp "$SAB_FILE" "$OUT/good"
    B="$SAB_BEFORE" A="$SAB_AFTER" python3 -I -c 'import os,sys; t=open(sys.argv[1]).read(); b=os.environ["B"]; assert t.count(b)==1; open(sys.argv[2],"w").write(t.replace(b,os.environ["A"]))' "$OUT/good" "$SAB_FILE" || exit 1
    part "$SAB_ID"
    cp "$OUT/good" "$SAB_FILE"
done
echo "PLANTS COMPLETE"
