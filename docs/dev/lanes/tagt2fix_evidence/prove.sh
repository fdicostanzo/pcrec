#!/bin/bash
# prove.sh TREE(clean src+tests) MODE(now|then) ROWFILE : plant in a copy, build, run the row's suite, print red or green with its first red line
src=$1; mode=$2; row=$3; W=/home/pcrec/projects/pcrec/worktrees/tagt2fix
. $W/scripts/tmpdir.sh
. $row
d=$(mktemp -d /var/tmp/pcrec-pcrec/scratch/tagt2fix/pv.XXXXXX)
cp -a $src/. $d/ 2>/dev/null
printf '%s' "$SAB_BEFORE" >$d/b; printf '%s' "$SAB_AFTER" >$d/a
python3 $W/tests/mech/lib/replace.py $d/$SAB_FILE $d/b $d/a 1 >$d/log 2>&1 || { echo "$SAB_ID $mode: no such code there"; exit; }
if [ -n "$SAB_FILE2" ]; then printf '%s' "$SAB_BEFORE2" >$d/b; printf '%s' "$SAB_AFTER2" >$d/a
python3 $W/tests/mech/lib/replace.py $d/$SAB_FILE2 $d/b $d/a 1 >$d/log 2>&1 || { echo "$SAB_ID $mode: no second site there"; exit; }; fi
timeout 300 make -C $d -j2 all >$d/log 2>&1 || { echo "$SAB_ID $mode: BUILD FAILED $(grep -m1 error $d/log)"; exit; }
case $SAB_SUITES in
finish) p="named declined fields"; [ $mode = now ] && p="$p big"; POPS=$p ARTIFACTS= JOBS=2 timeout 900 bash $d/tests/captures/run_finish.sh >$d/out 2>&1;;
moving) p="named declined"; [ $mode = now ] && p="guard $p"; POPS= ARTIFACTS=$p JOBS=2 timeout 900 bash $d/tests/captures/run_finish.sh >$d/out 2>&1;;
fixedcaps) timeout 900 bash $d/tests/captures/run_fixed_captures.sh >$d/out 2>&1;;
core) timeout 900 bash $d/tests/core/run_core_tests.sh >$d/out 2>&1;;
esac
rc=$?
reach=$(cd $d && PCREC=$d/build/pcrec TREE=$d REACH_TMP=$d bash -c "$SAB_REACH" 2>/dev/null | tail -1)
echo "$SAB_ID $mode: $([ $rc = 0 ] && echo GREEN || echo RED) [${reach}] $(grep -aE '^(FAIL|RED|BAD|WRONG)|FAIL:|does not build|error:' $d/out | head -2 | cut -c1-230 | tr '\n' '~')"
