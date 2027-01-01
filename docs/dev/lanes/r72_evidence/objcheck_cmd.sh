#!/usr/bin/env bash
# r72 objcheck_cmd.sh: COMPILE ONLY, times nothing. R-72's CHECK FIRST, RE-BASED by ruling R-2 (lane r72merge,
# 2027-01-01) on main d1e7c3b83 (K290, abi 123) merged into the lane. Over the 684 timed rows of R-71
# (docs/dev/lanes/r71_evidence/time/pop.tsv):
#   gcc:   NEW default .o == NEW's own forced arm .o (--memfn=walk-rotated: R-71's timed line in today's surroundings);
#   clang: NEW default .o == NEW deny .o (--memfn=no-walk-rotated) == main d1e7c3b83's default .o;
#   TEXT:  main's rule (binding): K290's line `    if (search_from > subject_length) return 0;` removed from BOTH sides
#          (NEW forced, R-71 forced), then equal with the abi numbers normalised, any other difference FAILS; the
#          lines removed are counted per row PER BODY on each side (body = RX_DFA_SCAN form + function). Expected:
#          scan body `unanchored` NEW 1 / R71 1, attempt body NEW 1 / R71 0; any other count FAILS, and a body form
#          the rule does not name (`landmark-walk`: all 684 timed rows) is UNRULED, which fails until main rules it. Plus NEW deny == BASE (abi normalised) and the default's
#          two #if arms, resolved, == NEW forced / NEW deny.
# WHY NEW-internal: K290 put a range test at the front of both default DFA search bodies, so NEW's gcc code can no longer
# equal R-71's binary's; the TEXT check is what ties NEW's forced arm back to the line R-71 timed. objcheck72.py
# (beside this file) is the reader; its docstring says the rest.
#
#   bash docs/dev/lanes/r72_evidence/objcheck_cmd.sh -j N OUTDIR NEW_PCREC BASE_PCREC R71_PCREC
#
#   NEW_PCREC   pcrec built at lane/memfn-r72's tip (the new default; forced and deny are its flags)
#   BASE_PCREC  pcrec built at main d1e7c3b83 (the pre-change default, K290 in it)
#   R71_PCREC   pcrec built at R-71's tip 59d2b693a (or a named stand-in); `--memfn=walk-rotated` on it is R-71's forced,
#               timed arm; used for the TEXT check only
#   OUTDIR      must not exist; everything the run writes goes under it (texts, objects, TMPDIR), nothing else
#   -j N        rows compiled in parallel
# Compilers: OBJ_LEGS (default `gcc=gcc clang=clang`; words of one compiler joined by `:`). OBJ_IDS=ID,.. limits the rows
# (a smoke only). No build, no lock: the caller builds the three binaries and runs it where it likes.
#
# Prints, per compiler, `objcheck LEG compared C equal E differ D`, then `  differ LEG ID` for each differing row, then
# the texts line, the K290 per-body histogram, then `objcheck: COMPLETE ...`. PASS = every differ 0, text-fail 0, red 0
# (exit 0; else 1). OUTDIR/objcheck.tsv and OUTDIR/texts.tsv hold the per-row verdicts (texts.tsv: one line per row
# and body: k290_new, k290_r71, k290_verdict); a row that is ok everywhere has its texts deleted once read.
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
echo "objcheck: $(date) new $NEW base $BASE r71 $R71 (forced and deny: NEW flags; R71 text only) legs ${OBJ_LEGS:-gcc=gcc clang=clang} -j $J"
# shellcheck disable=SC2086
exec python3 -I "$H/objcheck72.py" "$OUT" "$NEW" "$BASE" "$R71" ${OBJ_LEGS:-gcc=gcc clang=clang}
