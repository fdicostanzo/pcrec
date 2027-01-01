#!/usr/bin/env bash
# smoke_place.sh M BSHA: a Linux SMOKE of R-69 v2's new so and place steps (lane r69bt; main's R-3 (b), (c)), BEFORE 107 runs. NOT TIMED:
# it compiles and lists only (no driver, no cycle). It takes the generated C of a few rows from the 113 and 111 build dirs (today's O
# and N, already there), runs r69brun.sh's `so` and `place` steps from BSHA on them in a fresh scratch OUT, and prints place.txt.
# Expect: `r69 so COMPLETE objects 36` then `r69 place COMPLETE PLACE PROOF PASS rows 3`, with every arm's heads at four offsets.
# Writes only under /var/tmp/pcrec-pcrec/scratch/r69bt/.
set -u
M=${1:?usage: smoke_place.sh M BSHA} BSHA=${2:?usage: smoke_place.sh M BSHA}
R=/var/tmp/pcrec-pcrec/scratch
OUT=$(mktemp -d "$R/r69bt/smoke.XXXXXX") || exit 1
mkdir -p "$OUT/tools" "$OUT/c/O" "$OUT/c/O2" "$OUT/c/N" || exit 1
for f in r69brun.sh place69b.py; do git -C "$M" show "$BSHA:docs/dev/lanes/r69bt_evidence/$f" > "$OUT/tools/$f" || exit 1; done
for x in r69ztime:z0071 r69ztime:z0065 r69time:g0004; do
  d=${x%%:*} i=${x#*:}
  for a in O O2 N; do cp "$R/$d/build-2e68a0b40/c/$a/$i.c" "$R/$d/build-2e68a0b40/c/$a/$i.h" "$OUT/c/$a/" || exit 1; done
  printf '%s\tt/prose\n' "$i" >> "$OUT/texts.tsv"
done
echo "bO smoke" > "$OUT/builds.txt"
bash "$OUT/tools/r69brun.sh" so "$M" "$OUT" x x gcc 4 6 || exit 1
bash "$OUT/tools/r69brun.sh" place "$M" "$OUT" x x gcc 4 6; rc=$?
cat "$OUT/place.txt"
echo "smoke_place rc $rc OUT $OUT"
exit $rc
