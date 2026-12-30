W=/home/pcrec/projects/pcrec/worktrees/tagt1; S=/var/tmp/pcrec-pcrec/scratch/tagt1; T=$S/pl
make -C $T -j16 >/dev/null 2>&1
for f in ${ROWS:-$W/tests/mech/sabotages/S58[5-7]?_finish_*.sh}; do
  . $f
  printf '%s' "$SAB_BEFORE" > $S/b.txt; printf '%s' "$SAB_AFTER" > $S/a.txt
  cp $T/$SAB_FILE $S/orig.keep
  python3 $W/tests/mech/lib/replace.py $T/$SAB_FILE $S/b.txt $S/a.txt 1 >/dev/null || echo REPLACE-FAILED
  make -C $T -j16 2>&1 | grep -E "error|warning" | head -3
  echo "== $SAB_ID reach: $(PCREC=$T/build/pcrec bash -c "$SAB_REACH")"
  mkdir -p $S/pw; timeout 300 python3 $W/tests/captures/finish_check.py $T/build/pcrec-harness $S/pw -j 8 named declined fields > $S/pl.log 2>&1
  grep -E "^checks|^RED|Error" $S/pl.log | tr '\n' ' '; echo; grep ^WRONG $S/pl.log | cut -f2 | cut -c1-30 | tr '\n' '~'; echo
  cp $S/orig.keep $T/$SAB_FILE; touch $T/$SAB_FILE
done
