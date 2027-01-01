#!/usr/bin/env bash
# r71fix plants.sh WORKTREE SCRATCH (review r451 FORM-1): S6030/31/32/34 planted IN PLACE in WORKTREE (borrowtree refuses on the
# Mac: /var/tmp is a link to /private/var/tmp), each built into build/plant-ID, the REACH run on it and on build/pcrec,
# the planted file restored after each build (and on exit). Output: plants.mac.txt.
set -u
W=${1:?WORKTREE}; S=${2:?SCRATCH}; F=$W/src/gen/emit_dfa.c; cp "$F" $S/emit_dfa.c.orig
trap 'cp $S/emit_dfa.c.orig "$F"' EXIT
for s in S6030 S6031 S6032 S6034; do
  row=$(ls $W/tests/mech/sabotages/${s}_*.sh); ( . "$row"; [ "$SAB_FILE" = src/gen/emit_dfa.c ] || { echo "$s not emit_dfa.c"; exit 1; }
  python3 -I -c 'import sys; f, a, b, n = sys.argv[1:]; s = open(f).read(); assert s.count(a) == int(n), (f, s.count(a)); open(f, "w").write(s.replace(a, b))' "$F" "$SAB_BEFORE" "$SAB_AFTER" "$SAB_COUNT" ) || { echo "$s plant failed"; continue; }
  timeout 900 make -C $W CC=gcc-16 BUILD_DIR=build/plant-$s -j8 build/plant-$s/pcrec >$S/plant-$s.build.log 2>&1 || echo "$s build failed"
  cp $S/emit_dfa.c.orig "$F"
  TMPDIR=$S/tmp bash $W/docs/dev/lanes/r71fix_evidence/reach.sh "$row" $W/build/plant-$s/pcrec | sed 's/ clean / plant /'
  TMPDIR=$S/tmp bash $W/docs/dev/lanes/r71fix_evidence/reach.sh "$row" $W/build/pcrec
done
cmp $S/emit_dfa.c.orig "$F" && echo "emit_dfa.c restored"
echo PLANTS-DONE
