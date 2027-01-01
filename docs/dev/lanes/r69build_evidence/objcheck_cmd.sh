#!/usr/bin/env bash
# r69build objcheck_cmd.sh: COMPILE ONLY, times nothing. walk_bound.md rev 3 §4.2's object check, on R-72's model
# (docs/dev/lanes/r72_evidence/objcheck_cmd.sh). objcheck69.py (beside this file) is the reader; its docstring says the rest.
#   clang, -O2 and -O3: NEW default .o == NEW --memfn=no-walk-loop .o == BASE default .o, every row;
#   text: NEW deny == BASE (abi digits normalised); the default's arms resolved == deny's (gcc -E -P -D__clang__ both
#         sides; clang -E -P both sides; never one against the other);
#   gcc, rows the text does not cover (no `_WL(`): NEW default .o == BASE .o.
#
#   bash docs/dev/lanes/r69build_evidence/objcheck_cmd.sh -j N OUTDIR NEW_PCREC BASE_PCREC ROWS.tsv[,ROWS.tsv..]
#
#   NEW_PCREC   pcrec built at lane/memfn-r69's tip
#   BASE_PCREC  pcrec built at main at the lane's MERGE BASE (`git merge-base origin/main lane/memfn-r69`), built for this
#   ROWS        R-67's census tests/memfn/timing/u2time_pop.tsv (606) and, once frozen, the draw's TSV (§3.2), comma-joined
#   OUTDIR      must not exist; everything the run writes goes under it (texts, objects, TMPDIR)
# Compilers: OBJ_LEGS (default `gcc=gcc clang=clang`; words of one compiler joined by `:`); TEXT_GCC (default gcc),
# TEXT_CLANG (default clang) for the -E legs. OBJ_IDS=ID,.. limits the rows (a smoke only). No build, no lock.
# The Mac direction run: OBJ_LEGS='gcc16=gcc-16 clangarm=clang clangx86=clang:-target:x86_64-apple-macos' TEXT_GCC=gcc-16.
# Prints per leg and level `objcheck LEG LEVEL compared C equal E differ D ...`, then `objcheck: COMPLETE ...`; exit 0 iff
# every differ, text-fail and red count is 0.
set -u
J=
if [ "${1:-}" = -j ]; then J=${2:-}; shift 2; fi
[ $# = 4 ] && [ -n "$J" ] || { echo "usage: objcheck_cmd.sh -j N OUTDIR NEW_PCREC BASE_PCREC ROWS.tsv[,..]" >&2; exit 2; }
OUT=$1 NEW=$2 BASE=$3 ROWS=$4
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
for b in "$NEW" "$BASE"; do [ -x "$b" ] || { echo "objcheck: $b is not an executable pcrec" >&2; exit 2; }; done
[ -e "$OUT" ] && { echo "objcheck: $OUT exists; name a new directory" >&2; exit 2; }
mkdir -p "$OUT/tmp" || exit 2
export TMPDIR=$OUT/tmp J OBJ_IDS=${OBJ_IDS:-}
echo "objcheck: $(date) new $NEW base $BASE rows $ROWS legs ${OBJ_LEGS:-gcc=gcc clang=clang} text ${TEXT_GCC:-gcc}/${TEXT_CLANG:-clang} -j $J"
# shellcheck disable=SC2086
exec python3 -I "$H/objcheck69.py" "$OUT" "$NEW" "$BASE" "$ROWS" ${OBJ_LEGS:-gcc=gcc clang=clang}
