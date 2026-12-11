#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# NEON V N0 (lane neonn0): n0_drill.sh's rules re-run against the BUILT check, memfn/tests/check_targets.sh
# (neon_v.md §11's N0 gate: "§13 item 11's rows (4)-(5) re-run against the built check"). Evidence, not a check:
# never run by `make`. Mac only (aarch64 host, gcc-16 = GNU gcc, bare `gcc` = Apple clang). Each row runs the
# check (or a planted copy of it, or of a table it reads) and reads ONE of its lines: the defect planted goes RED,
# the unplanted tree GREEN.
#   (1) rule 1, the no-needs compiler control: armv8-a's features planted empty -> its compare MISMATCHes.
#   (3) rules 3/6: at N0 the arm64 legs read SKIPPED, green; the aarch64 floor planted 1 -> the SKIP is a MISMATCH.
#   (2)/(4)/(5) rules 2, 4, 5 on a PROTOTYPE arm64 row (levels.def + includes_c.def copies: q16, needs neon,
#       <arm_neon.h>) over the GENERATOR-RENDERED armv8-a text with N2's two §3.3 helpers spliced in from the note
#       (G2_TEXT_DIR; N2 adds exactly those), by gcc-16 and by Apple clang: admission 1 + 1 (the floor cell
#       refuses), needs suffice GREEN; needs planted "" -> the needs-suffice line RED; today's capture (the name
#       grammar's attribute strip removed) -> the q16 cell MISMATCH.
#   (4x)/(5x) the x86 cells on the generators' REAL x86-64-v3 text, compiled by Apple clang -target x86_64 (a
#       TARGETS_GCC wrapper; the check's x86 compiler-control lines are clang's and are not read): w16 and w32
#       GREEN; w32 needs planted "" -> RED; the V selector kept (its drop removed) -> the w16 cell RED.
# Usage: bash n0_built_drill.sh SCRATCHDIR   (LIBPCREC: default TREE/build/libpcrec.a; `make CC=gcc-16`)
set -u
here="$(cd "$(dirname "$0")" && pwd)"
TREE="$(cd "$here/../../../.." && pwd)"
S="${1:?usage: n0_built_drill.sh SCRATCHDIR}"
GCC="${TARGETS_GCC:-gcc-16}"
LIB="${LIBPCREC:-$TREE/build/libpcrec.a}"
CHK="$TREE/memfn/tests/check_targets.sh"
mkdir -p "$S"
[ -r "$LIB" ] || { echo "n0_built_drill: no $LIB (make CC=$GCC)"; exit 2; }
gcc --version 2>/dev/null | grep -q clang || { echo "n0_built_drill: bare gcc is not Apple clang"; exit 2; }
n=0 fails=0
row() { n=$((n + 1)); if [ "$2" = "$3" ]; then echo "ok    $1: $2  [want: $3]"; else fails=$((fails + 1)); echo "FAIL  $1: $2  [want: $3]"; fi; }
# verdict LOG PATTERN -> GREEN (the check's ok line), or RED/MISMATCH by the first line matching PATTERN
verdict() { if grep -q '^targets-check: ok:' "$1"; then echo GREEN
            elif grep -qE "$2" "$1"; then echo RED; else echo "other ($(grep -m1 MISMATCH "$1" | cut -c1-120))"; fi; }
line() { grep -m1 -E "$2" "$1" | cut -c1-200; }
run() { local log="$1"; shift; env TMPDIR="$S/tmp" "$@" bash "${CHK_COPY:-$CHK}" > "$log" 2>&1; }
mkdir -p "$S/tmp"

# ---- the generators' REAL text: armv8-a (+ N2's spliced helpers) and x86-64-v3 --------------------------------
G="$S/gen"; mkdir -p "$G/a64/v" "$G/x86/v"
"$GCC" -O0 -I "$TREE/memfn/include" -o "$G/sgen" "$TREE/memfn/tests/g2/g2_simd_gen.c" "$LIB" >"$G/gen.log" 2>&1 &&
"$GCC" -O0 -I "$TREE/memfn/include" -I "$TREE/memfn/tests/g2" -o "$G/vgen" "$TREE/memfn/tests/g2/g2_vspan_gen.c" "$LIB" >>"$G/gen.log" 2>&1 ||
    { echo "n0_built_drill: the generators did not build: $G/gen.log"; exit 2; }
SET=000000000000ff037e0000007e00000000000000000000000000000000000000      # the check's own V_SET
echo "1 31 none $SET" > "$G/spec"
for t in a64:armv8-a x86:x86-64-v3; do
    d="$G/${t%%:*}"
    "$G/sgen" 1 24 "$d" "${t#*:}" >>"$G/gen.log" 2>&1 && "$G/vgen" "$G/spec" "$d/v" "${t#*:}" >>"$G/gen.log" 2>&1 ||
        { echo "n0_built_drill: a generator did not run at ${t#*:}: $G/gen.log"; exit 2; }
    cp "$d/v/vsites.c" "$d/vsites.c"
done
grep -q 'G2V KIT TEXT BEGIN' "$G/a64/vsites.c" || { echo "n0_built_drill: g2_vspan_gen wrote no markers"; exit 2; }
python3 -I - "$G/a64/vsites.c" "$here/../neon_v.md" "$SET" <<'PY' || { echo "n0_built_drill: the N2 splice failed"; exit 2; }
import re, sys
path, note, sethex = sys.argv[1:4]
md = open(note).read()
blk = re.search(r"### 3\.3 .*?```c\n(.*?)```", md, re.S).group(1)
k = blk.index("static inline __attribute__((always_inline)) int rx_mf1_vs0__<s>(")
blk = blk[:k] + blk[k:].split("\n}\n")[0] + "\n}\n"
m = ", ".join(str(int(sethex[2 * i:2 * i + 2], 16)) for i in range(32))
blk = blk.replace("rx_mf1", "g2vu1_mf1").replace("<s>", "q16").replace("<the set's bitmap, index order>", m)
blk = re.sub(r"\bLO\b", "1", re.sub(r"\bK\b", "30", blk))
a = open(path).read()
assert "g2vu1_mf1_vs0__body(g2vu1_mf1_s, g2vu1_mf1_c);" in a
a = a.replace("#endif\n", "#endif\n#include <arm_neon.h>\n", 1)
sel = "static inline __attribute__((always_inline)) int g2vu1_mf1_vs0("
assert a.index("G2V KIT TEXT BEGIN") < a.index(sel) < a.index("G2V KIT TEXT END")
a = a.replace(sel, blk + "\n" + sel, 1)
a = a.replace("return g2vu1_mf1_vs0__body(g2vu1_mf1_s, g2vu1_mf1_c);", "return g2vu1_mf1_vs0__q16(g2vu1_mf1_s, g2vu1_mf1_c);")
open(path, "w").write(a)
PY

# ---- planted tables and check copies ---------------------------------------------------------------------------
P="$S/plant"; mkdir -p "$P"
sed 's/MF_NO_NEEDS, "neon",/MF_NO_NEEDS, "",/' "$TREE/memfn/src/targets.def" > "$P/targets_nofeat.def"
cmp -s "$P/targets_nofeat.def" "$TREE/memfn/src/targets.def" && { echo "n0_built_drill: plant (1) did not apply"; exit 2; }
proto() {   # proto OUT NEEDS -> levels.def + the prototype arm64 row
    cp "$TREE/memfn/src/levels.def" "$1"
    printf 'MF_LEVEL(LV_A64_Q16, "arm64", "%s", MF_INC_LEVEL_Q16, 16, "armv8-a",\n         0, "q16")\n' "$2" >> "$1"
}
proto "$P/levels_q16.def" neon; proto "$P/levels_q16_noneeds.def" ""
cp "$TREE/memfn/src/includes_c.def" "$P/includes_q16.def"
printf 'MF_INCLUDE_C(MF_INC_LEVEL_Q16, "#include <arm_neon.h>\\n")\n' >> "$P/includes_q16.def"
sed 's/^MF_LEVEL(LV_X86_W32, "amd64", "avx2",/MF_LEVEL(LV_X86_W32, "amd64", "",/' "$TREE/memfn/src/levels.def" > "$P/levels_w32_noneeds.def"
cmp -s "$P/levels_w32_noneeds.def" "$TREE/memfn/src/levels.def" && { echo "n0_built_drill: the w32 plant did not apply"; exit 2; }
# check copies keep the tree's layout (the check reads its defs, generators and library relative to itself)
copy() {   # copy NAME SED-EXPR -> $P/NAME/memfn/tests/check_targets.sh, planted by SED-EXPR
    mkdir -p "$P/$1/memfn/tests" "$P/$1/build"
    ln -sfn "$TREE/memfn/src" "$P/$1/memfn/src"; ln -sfn "$TREE/memfn/include" "$P/$1/memfn/include"
    ln -sfn "$TREE/memfn/tests/g2" "$P/$1/memfn/tests/g2"; ln -sfn "$LIB" "$P/$1/build/libpcrec.a"
    sed "$2" "$CHK" > "$P/$1/memfn/tests/check_targets.sh"
    cmp -s "$P/$1/memfn/tests/check_targets.sh" "$CHK" && { echo "n0_built_drill: plant $1 did not apply"; exit 2; }
}
copy floor1 's/\[MF_FAM_AARCH64\]=0 )/[MF_FAM_AARCH64]=1 )/'
copy capture '/gsub(\/__attribute__/d'
copy selkept '/else if (nm ~ \/_mf\[0-9\]+_vs\[0-9\]+\$\/) keep = 0/d'
printf '#!/bin/sh\nexec gcc -target x86_64-apple-macos11 "$@"\n' > "$P/x86cc"; chmod +x "$P/x86cc"

# ---- (1) rule 1 --------------------------------------------------------------------------------------------------
run "$S/r1.log" TARGETS_GCC="$GCC"
row "(1) the tree at N0, gcc-16: the check" "$(verdict "$S/r1.log" x)" GREEN
row "(1)   its compiler control compared armv8-a" "$(grep -c '1 compared against' "$S/r1.log")" 1
run "$S/r1p.log" TARGETS_GCC="$GCC" TARGETS_DEF="$P/targets_nofeat.def"
row "(1) PLANT armv8-a features empty: the compiler control" "$(verdict "$S/r1p.log" 'MISMATCH MF_TGT_ARMV8_A: the floor plus its features')" RED
echo "      $(line "$S/r1p.log" 'MISMATCH MF_TGT_ARMV8_A: the floor plus its features')"

# ---- (3) rules 3/6 -----------------------------------------------------------------------------------------------
row "(3) the tree at N0: admission SKIPPED, counted" "$(line "$S/r1.log" 'level admission SKIPPED')" \
    "targets-check: level admission SKIPPED: host family MF_FAM_AARCH64 has no level"
CHK_COPY="$P/floor1/memfn/tests/check_targets.sh" run "$S/r3p.log" TARGETS_GCC="$GCC"
row "(3) PLANT the aarch64 floor 1 with no level: the SKIP" "$(verdict "$S/r3p.log" 'SKIPPED on host family MF_FAM_AARCH64, whose floor is 1')" RED
echo "      $(line "$S/r3p.log" 'SKIPPED on host family')"

# ---- (2)/(4)/(5) the prototype arm64 row -------------------------------------------------------------------------
A64=(INCLUDES_C_DEF="$P/includes_q16.def" G2_TEXT_DIR="$G/a64")
for cc in "$GCC" gcc; do
    run "$S/r4_$cc.log" TARGETS_GCC="$cc" LEVELS_DEF="$P/levels_q16.def" "${A64[@]}"
    row "(2)(4) prototype q16 row, needs 'neon', $cc: the check" "$(verdict "$S/r4_$cc.log" x)" GREEN
    row "(2)    its admission: 1 admitted (armv8-a) + 1 refused (the floor)" \
        "$(grep -c 'level admission 1 admitted + 1 refused' "$S/r4_$cc.log")" 1
    row "(4)    its needs suffice compiled the q16 cell" "$(grep -c 'needs suffice at 1 levels' "$S/r4_$cc.log")" 1
    run "$S/r4p_$cc.log" TARGETS_GCC="$cc" LEVELS_DEF="$P/levels_q16_noneeds.def" "${A64[@]}"
    row "(4) PLANT q16 needs '', $cc: the needs-suffice line" \
        "$(verdict "$S/r4p_$cc.log" "MISMATCH level LV_A64_Q16 .stamp q16, needs ''.: its rendered text does not compile")" RED
    echo "      $(line "$S/r4p_$cc.log" 'MISMATCH level LV_A64_Q16')"
done
CHK_COPY="$P/capture/memfn/tests/check_targets.sh" run "$S/r5p.log" TARGETS_GCC="$GCC" LEVELS_DEF="$P/levels_q16.def" "${A64[@]}"
row "(5) PLANT today's capture (no attribute strip): the q16 cell" \
    "$(verdict "$S/r5p.log" 'no G2 generator rendered a helper of stamp q16')" RED
echo "      $(line "$S/r5p.log" 'MISMATCH level LV_A64_Q16')"

# ---- (4x)/(5x) the x86 cells, Apple clang -target x86_64 ---------------------------------------------------------
X86=(TARGETS_GCC="$P/x86cc" G2_TEXT_DIR="$G/x86")
run "$S/r4x.log" "${X86[@]}"
row "(4x) x86 host (clang x86_64): needs suffice compiled w16 and w32" "$(grep -cE 'needs suffice: level LV_X86_W(16|32) .stamp w(16|32). compiled at' "$S/r4x.log")" 2
row "(4x)   and no needs-suffice MISMATCH" "$(grep -c 'MISMATCH level LV_X86' "$S/r4x.log")" 0
run "$S/r4xp.log" "${X86[@]}" LEVELS_DEF="$P/levels_w32_noneeds.def"
row "(4x) PLANT w32 needs '': the needs-suffice line" "$(grep -c "MISMATCH level LV_X86_W32 (stamp w32, needs ''): its rendered text does not compile" "$S/r4xp.log")" 1
echo "      $(line "$S/r4xp.log" 'MISMATCH level LV_X86_W32')"
CHK_COPY="$P/selkept/memfn/tests/check_targets.sh" run "$S/r5xp.log" "${X86[@]}"
row "(5x) PLANT the V selector kept: the w16 cell" "$(grep -c 'MISMATCH level LV_X86_W16 (stamp w16, needs .sse2.): its rendered text does not compile' "$S/r5xp.log")" 1
echo "      $(line "$S/r5xp.log" 'MISMATCH level LV_X86_W16')"

echo "n0_built_drill: $n drills, $fails failed"
[ "$fails" = 0 ]
