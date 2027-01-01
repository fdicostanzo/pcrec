#!/usr/bin/env bash
# r72 objcheck_cmd.sh: COMPILE ONLY, times nothing. R-72's CHECK FIRST (r72_rulings.md R-0): over the 684 timed rows of
# R-71 (docs/dev/lanes/r71_evidence/time/pop.tsv), gcc's object code for the NEW default must equal R-71's forced arm,
# and clang's must equal the pre-change default. objcheck72.py (beside this file) is the reader; its docstring says what
# is compared.
#
#   bash docs/dev/lanes/r72_evidence/objcheck_cmd.sh -j N OUTDIR NEW_PCREC BASE_PCREC R71_PCREC
#
#   NEW_PCREC   pcrec built at lane/memfn-r72's tip (the new default)
#   BASE_PCREC  pcrec built at main b7e963b89 (the pre-change default)
#   R71_PCREC   pcrec built at R-71's tip 59d2b693a; R-71's FORCED arm is the flag `--memfn=walk-rotated` on THIS build
#   OUTDIR      must not exist; everything the run writes goes under it (texts, objects, TMPDIR), nothing else
#   -j N        rows compiled in parallel
# Compilers: OBJ_LEGS (default `gcc=gcc clang=clang`; words of one compiler joined by `:`). OBJ_IDS=ID,.. limits the rows
# (a smoke only). No build, no lock: the caller builds the three binaries and runs it where it likes.
#
# Prints, per compiler, `objcheck LEG compared C equal E differ D`, then `  differ LEG ID` for each differing row, then
# the texts line (`objcheck texts rows .. text-fail T ..`), then `objcheck: COMPLETE ...`. PASS = every differ 0 and
# text-fail 0 (exit 0; else 1). OUTDIR/objcheck.tsv and OUTDIR/texts.tsv hold the per-row verdicts; a row that is ok
# everywhere has its texts deleted once read.
#
# The Mac direction run: OBJ_LEGS='gcc16=gcc-16 clangarm=clang clangx86=clang:-target:x86_64-apple-macos'.
set -u
J=
if [ "${1:-}" = -j ]; then J=${2:-}; shift 2; fi
[ $# = 4 ] && [ -n "$J" ] || { echo "usage: objcheck_cmd.sh -j N OUTDIR NEW_PCREC BASE_PCREC R71_PCREC" >&2; exit 2; }
OUT=$1 NEW=$2 BASE=$3 R71=$4
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
for b in "$NEW" "$BASE" "$R71"; do [ -x "$b" ] || { echo "objcheck: $b is not an executable pcrec" >&2; exit 2; }; done
[ -e "$OUT" ] && { echo "objcheck: $OUT exists; name a new directory" >&2; exit 2; }
mkdir -p "$OUT/tmp" || exit 2
export TMPDIR=$OUT/tmp J OBJ_IDS=${OBJ_IDS:-}
echo "objcheck: $(date) new $NEW base $BASE r71 $R71 (forced: --memfn=walk-rotated) legs ${OBJ_LEGS:-gcc=gcc clang=clang} -j $J"
# shellcheck disable=SC2086
exec python3 -I "$H/objcheck72.py" "$OUT" "$NEW" "$BASE" "$R71" ${OBJ_LEGS:-gcc=gcc clang=clang}
