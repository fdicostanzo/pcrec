#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# NEON V rev 2.1 (lane neonvd3, review r212 N0E-1 / N0E-2): the arm64 rules neon_v.md §8.4 gives
# memfn/tests/check_targets.sh, drilled with the compiler BEFORE they are written into the check. Design-time
# evidence, not a check: never run by `make`. Needs GNU gcc for aarch64 (TARGETS_GCC, default gcc-16).
#
#   floor (the check's own column, aarch64)  -march=armv8-a+nosimd   (x86's is -march=x86-64 -mno-sse)
#   enable one token (aarch64)               +<ext>, the check's vocabulary: neon -> simd   (x86: -m<token>)
#   (1) COMPILER CONTROL, a target with no needs (N0E-1): floor + enable(each FEATURE) defines exactly what
#       -march=<target> defines. A real comparison: the floor lacks __ARM_NEON. Plant: armv8-a's features empty.
#   (2) ADMISSION's floor cell (N0E-1): the floor is a target with no features; the table refuses a level with
#       needs there and the compiler agrees iff floor + enable(needs) defines more than the floor.
#   (3) NEEDS SUFFICE (N0E-2): the level's rendered text compiles at floor + enable(each NEED) and nothing else.
#       Plant: the level's needs empty -> the compile is the floor alone -> RED. Rev 2's rule (-march=<test_march>
#       alone) shown blind to the same plant.
# The level text is rev 2's §3.3 text as hoist_s.c carries it (§13 item 8).
#
# Usage: bash n0_drill.sh SCRATCHDIR    (prints one line per drill and a closing count line; exit 0 iff all hold)
set -u
here="$(cd "$(dirname "$0")" && pwd)"
S="${1:?usage: n0_drill.sh SCRATCHDIR}"
GCC="${TARGETS_GCC:-gcc-16}"
mkdir -p "$S"
FLOOR="-march=armv8-a+nosimd"
declare -A ext=([neon]=simd)
n=0 fails=0
row() { n=$((n + 1)); if [ "$2" = "$3" ]; then echo "ok    $1: $2  [want: $3]"; else fails=$((fails + 1)); echo "FAIL  $1: $2  [want: $3]"; fi; }
enable() { local s="" t; for t in ${1//,/ }; do s="$s+${ext[$t]}"; done; printf '%s' "$s"; }
dm() { "$GCC" "$@" -dM -E -x c /dev/null 2>&1 | LC_ALL=C sort; }
echo "n0_drill: $("$GCC" --version | head -1); floor $FLOOR; vocabulary neon -> +simd"

# (1) the compiler control for the no-needs target armv8-a (features: neon)
for feats in neon ""; do
    a="$(dm "$FLOOR$(enable "$feats")")"; b="$(dm -march=armv8-a)"
    if [ "$a" = "$b" ]; then got=EQUAL; else got="MISMATCH ($(diff <(echo "$a") <(echo "$b") | grep -c '^>') macro(s) only at -march=armv8-a)"; fi
    want=EQUAL; [ -z "$feats" ] && want="MISMATCH (2 macro(s) only at -march=armv8-a)"
    row "(1) compiler control, armv8-a features '$feats': $FLOOR$(enable "$feats") vs -march=armv8-a" "$got" "$want"
done
row "(1) the floor is not the baseline (it lacks __ARM_NEON)" \
    "$(dm "$FLOOR" | grep -c '^#define __ARM_NEON ')" 0

# (2) admission's floor cell: the floor admits no level with needs neon
if [ "$(dm "$FLOOR")" != "$(dm "$FLOOR$(enable neon)")" ]; then got="lacks: REFUSED"; else got="supplies: ADMITTED"; fi
row "(2) admission at the floor, level needs 'neon'" "$got" "lacks: REFUSED"

# (3) needs suffice, the rule and its plant
cc() { "$GCC" -O2 -Wno-unused-function -fkeep-inline-functions -c -o /dev/null "$@" "$here/hoist_s.c" >"$S/n0_cc.log" 2>&1 && echo GREEN || echo "RED ($(grep -m1 -oE "inlining failed in call to 'always_inline' '[a-z0-9_]+'" "$S/n0_cc.log"))"; }
row "(3) needs suffice, needs 'neon': $FLOOR$(enable neon)" "$(cc "$FLOOR$(enable neon)")" GREEN
red3="$(cc "$FLOOR$(enable "")")"
row "(3) PLANT needs '' on the arm64 row: $FLOOR$(enable "")" "${red3%% (*}" RED
row "(3) rev 2's rule under the same plant: -march=armv8-a alone (blind)" "$(cc -march=armv8-a)" GREEN
echo "n0_drill: $n drills, $fails failed; the needs-'' plant reads: $red3"
[ "$fails" = 0 ]
