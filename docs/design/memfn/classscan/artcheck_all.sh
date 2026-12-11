#!/bin/bash
# artcheck_all.sh RDIR TAG CASES -- every timed binary (k_*) of build.sh against the oracle cases.
R=$1; TAG=$2; CASES=$3; fail=0; tot=0
for k in "$R/$TAG"/k_*; do
  b=$(basename "$k"); cell=${b##*_}; [ "$b" = k_nv_on ] || [ "$b" = k_nv_neon2 ] && cell=d32
  case $cell in d*) cid=0;; h*) cid=1;; w*) cid=2;; esac; K=${cell#?}
  out=$(timeout 300 "$k" "$CASES" $cid $K); rc=$?
  echo "$b: $out rc=$rc"; tot=$((tot+1)); [ $rc = 0 ] || fail=$((fail+1))
  case $out in *": cases 0 x"*) echo "$b: VACUOUS (cases 0)"; fail=$((fail+1));; esac   # no vacuous pass
done
echo "artcheck_all $TAG: $tot binaries, $fail failing"
