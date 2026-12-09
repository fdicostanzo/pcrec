#!/usr/bin/env bash
# builds: hd = counter tree at HEAD (lane base), pin = counter tree at 6a59f8296 (bench pin); plain HEAD build in the worktree
set -u
P=/home/pcrec/projects/pcrec; W=$P/worktrees/u3dial; S=/var/tmp/pcrec-pcrec/scratch/u3dial
E=$W/docs/dev/lanes/u3plan_evidence
for t in hd:HEAD pin:6a59f8296; do
  n=${t%%:*}; rev=${t##*:}
  rm -rf $S/$n; mkdir -p $S/$n
  git -C $W archive $rev | tar -x -C $S/$n
  python3 -I $E/patch_counter.py $S/$n || { echo "PATCH FAILED $n"; continue; }
  echo "== make $n"; (nice -n 19 make -C $S/$n -j8 build/pcrec-harness build/pcrec > $S/make_$n.log 2>&1; echo "rc=$? $n")
done
echo "== make worktree"; (nice -n 19 make -C $W -j8 build/pcrec-harness build/pcrec > $S/make_wt.log 2>&1; echo "rc=$? wt")
echo BUILD_DONE
