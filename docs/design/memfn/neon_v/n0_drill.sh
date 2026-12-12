#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# NEON V rev 2.2 (lane neonvd4, review r214 N0-1 / N0-2; rev 2.1 lane neonvd3, review r212 N0E-1 / N0E-2): the arm64 rules neon_v.md §8.4 gives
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
# The level text of (1)-(3) is rev 2's §3.3 text as hoist_s.c carries it (§13 item 8): a PROBE file with extern
# callers. r214 N0-1 showed that is not the check's population, so rev 2.2 adds:
#   (4) NEEDS SUFFICE ON THE GENERATOR-RENDERED TEXT (r214 N0-1): g2_vspan_gen (built from this tree against
#       LIBPCREC) renders a one-stretch spec, and rule 5's cell is cut from it by rule 5's OWN extraction, written
#       here as rev 2.2 words it (markers; `#include` lines above BEGIN; `^static` blocks; the name grammar; the
#       stamp keep rule; the selector dropped; ONE extern use per kept function, `__typeof__(&f) g2n_use_f = &f;`,
#       so the compiler instantiates what the cell keeps). Only the needs-suffice compile runs: admission is not in
#       the drill, so a RED is rule 4's. arm64: the generator's REAL armv8-a text (today: __body, selector, caller)
#       with N2's q16 helpers spliced in from neon_v.md §3.3's fenced block (the only part N2 adds; read from the
#       note itself), compiled by gcc-16 AND Apple clang (`gcc`). x86: the generator's REAL x86-64-v3 text
#       (`__w32_b`, `__w32`), compiled by Apple clang `-target x86_64-apple-macos11` (no x86 gcc on the Mac).
#       Control: rev 2.1's cell (no instantiation, -fkeep-*) under the same plant reads GREEN: blind (r214 N0-1).
#   (5) THE NAME GRAMMAR AND THE SELECTOR (r214 N0-2): the names rule 5 reads off the V lines; the plant "today's
#       capture" (first `[A-Za-z0-9_]+(` on the line: `__attribute__`) reads the q16 cell MISMATCH (no helper of
#       stamp q16); the plant "selector kept" reads the x86 w16 cell RED (the selector calls the dropped __w32).
#
# Usage: bash n0_drill.sh SCRATCHDIR   (LIBPCREC: default TREE/build/libpcrec.a; `make CC=gcc-16 build/libpcrec.a`)    (prints one line per drill and a closing count line; exit 0 iff all hold)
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

# ---- (4)/(5) rule 5's cell on the GENERATOR-RENDERED text (r214 N0-1, N0-2) --------------------------------------
TREE="$(cd "$here/../../../.." && pwd)"
LIB="${LIBPCREC:-$TREE/build/libpcrec.a}"
CLANG="${TARGETS_CLANG:-gcc}"                      # Apple clang on the Mac
"$CLANG" --version 2>/dev/null | grep -q clang || { echo "n0_drill: $CLANG is not clang"; exit 2; }
[ -r "$LIB" ] || { echo "n0_drill: no $LIB (make CC=$GCC build/libpcrec.a)"; exit 2; }
G="$S/g2v"; mkdir -p "$G/x" "$G/a"
"$GCC" -O0 -I "$TREE/memfn/include" -I "$TREE/memfn/tests/g2" -o "$G/gen" "$TREE/memfn/tests/g2/g2_vspan_gen.c" "$LIB" \
    >"$G/gen.log" 2>&1 || { echo "n0_drill: g2_vspan_gen did not build: $G/gen.log"; exit 2; }
SET=000000000000ff037e0000007e00000000000000000000000000000000000000     # [0-9A-Fa-f]: K 30, LO 1 at NPOS 31 (N0-7 (c))
echo "1 31 none $SET" > "$G/spec"
"$G/gen" "$G/spec" "$G/x" x86-64-v3 >>"$G/gen.log" 2>&1 && "$G/gen" "$G/spec" "$G/a" armv8-a >>"$G/gen.log" 2>&1 ||
    { echo "n0_drill: g2_vspan_gen did not run: $G/gen.log"; exit 2; }
# The markers N0 adds (BEGIN before the kit's first function, END after its selector, before the generator's own
# caller), and at arm64 N2's text: the include fact, the two §3.3 helpers, the selector's call.
python3 -I - "$G" "$here/../neon_v.md" "$SET" <<'PY' || { echo "n0_drill: the N2 splice failed"; exit 2; }
import re, sys
g, note, sethex = sys.argv[1:4]
def mark(t):
    t = re.sub(r"^(static inline )", r"/* G2V KIT TEXT BEGIN */\n\1", t, count=1, flags=re.M)
    return re.sub(r"^(__attribute__\(\(noinline\)\) int g2vu_call)", r"/* G2V KIT TEXT END */\n\1", t, count=1, flags=re.M)
open(g + "/x/cell_src.c", "w").write(mark(open(g + "/x/vsites.c").read()))
md = open(note).read()
blk = re.search(r"### 3\.3 .*?```c\n(.*?)```", md, re.S).group(1)
k = blk.index("static inline __attribute__((always_inline)) int rx_mf1_vs0__<s>(")
blk = blk[:k] + blk[k:].split("\n}\n")[0] + "\n}\n"                 # the two helpers, the fenced block's own text
m = ", ".join(str(int(sethex[2 * i:2 * i + 2], 16)) for i in range(32))
blk = (blk.replace("rx_mf1", "g2vu1_mf1").replace("<s>", "q16").replace("<the set's bitmap, index order>", m))
blk = re.sub(r"\bLO\b", "1", re.sub(r"\bK\b", "30", blk))
a = open(g + "/a/vsites.c").read()
assert "g2vu1_mf1_vs0__body(g2vu1_mf1_s, g2vu1_mf1_c);" in a
a = a.replace("#endif\n", "#endif\n#include <arm_neon.h>\n", 1)
a = a.replace("static inline __attribute__((always_inline)) int g2vu1_mf1_vs0(", blk + "\nstatic inline __attribute__((always_inline)) int g2vu1_mf1_vs0(", 1)
a = a.replace("return g2vu1_mf1_vs0__body(g2vu1_mf1_s, g2vu1_mf1_c);", "return g2vu1_mf1_vs0__q16(g2vu1_mf1_s, g2vu1_mf1_c);")
open(g + "/a/cell_src.c", "w").write(mark(a))
PY
# cell SRC OUT ALLOWED OWN [CAPTURE today|grammar] [SEL keep|drop] [INST 1|0] -> writes OUT; prints the kept names
cell() {
    { grep '^#include' <(sed '/G2V KIT TEXT BEGIN/q' "$1")
      awk -v allowed="$3" -v own="$4" -v cap="${5:-grammar}" -v sel="${6:-drop}" -v inst="${7:-1}" -v miss="$2.nohelper" '
        BEGIN { n = split(allowed, a, ","); for (i = 1; i <= n; i++) ok[a[i]] = 1; ok["body"] = 1 }
        /^\/\* G2V KIT TEXT BEGIN/ { on = 1; next }
        /^\/\* G2V KIT TEXT END/ { on = 0 }
        !on { next }
        { if (!d) { if ($0 !~ /^static/) next; d = 1; buf = ""; nm = ""; l = $0
              if (cap == "grammar") gsub(/__attribute__\(\([^()]*(\([^()]*\))*[^()]*\)\)/, "", l)   # the name grammar
              if (match(l, /[A-Za-z_][A-Za-z0-9_]*\(/)) nm = substr(l, RSTART, RLENGTH - 1)
              one = ($0 ~ /\{.*\}[ \t]*$/) }
          buf = buf $0 "\n"
          if (one || $0 ~ /^}/) { d = 0; keep = 1
              if (match(nm, /__[a-z0-9]+(_b)?$/)) { s = substr(nm, RSTART + 2); sub(/_b$/, "", s); keep = (s in ok); if (s == own) own_n++ }
              else if (nm ~ /^g2v_[fc][0-9]+$/) keep = 0
              else if (sel == "drop" && nm ~ /_mf[0-9]+_vs[0-9]+$/) keep = 0      # the kit V selector (block_span.md §4.1)
              if (keep) { printf "%s", buf; kept[++nk] = nm } } }
        END { if (inst) for (i = 1; i <= nk; i++) if (kept[i] != "") printf "__typeof__(&%s) g2n_use_%s = &%s;\n", kept[i], kept[i], kept[i]
              for (i = 1; i <= nk; i++) printf "%s ", kept[i] > "/dev/stderr"
              if (!own_n && own != "-") print own > miss }' "$1"; } > "$2" 2>"$2.names"
}
# cc4 CC FLAGS... FILE -> GREEN | RED (first diagnostic) | MISMATCH (no helper of the cell's own stamp)
cc4() {
    local c="$1" f="${*: -1}"; shift
    [ -e "$f.nohelper" ] && { echo "MISMATCH (rendered no helper of stamp $(cat "$f.nohelper"))"; rm -f "$f.nohelper"; return; }
    if "$c" -O2 -Wno-unused-function -c -o /dev/null "${@:1:$#-1}" "$f" >"$f.log" 2>&1; then echo GREEN
    else echo "RED ($(grep -m1 -oE "(inlining failed in call to 'always_inline' '[a-z0-9_]+'|always_inline function '[a-z0-9_]+' requires target feature '[a-z0-9.]+'|call to undeclared function '[A-Za-z0-9_]+'|implicit declaration of function '[A-Za-z0-9_]+')" "$f.log" | head -1))"; fi
}
X86="-target x86_64-apple-macos11"; XFLOOR="-march=x86-64 -mno-sse"
cell "$G/a/cell_src.c" "$G/q16.c" q16 q16
row "(5) names rule 5's grammar reads off the arm64 V text" "$(cat "$G/q16.c.names")" \
    "g2vu1_mf1_vs0__body g2vu1_mf1_vs0__q16_b g2vu1_mf1_vs0__q16 "
row "(4) q16 cell, needs 'neon', gcc-16: $FLOOR$(enable neon)" "$(cc4 "$GCC" "$FLOOR$(enable neon)" "$G/q16.c")" GREEN
red4="$(cc4 "$GCC" "$FLOOR$(enable "")" "$G/q16.c")"
row "(4) PLANT needs '' on the q16 row, gcc-16: $FLOOR" "${red4%% (*}" RED
row "(4) q16 cell, needs 'neon', Apple clang: $FLOOR$(enable neon)" "$(cc4 "$CLANG" "$FLOOR$(enable neon)" "$G/q16.c")" GREEN
r="$(cc4 "$CLANG" "$FLOOR" "$G/q16.c")"; row "(4) PLANT needs '' on the q16 row, Apple clang: $FLOOR" "${r%% (*}" RED
cell "$G/a/cell_src.c" "$G/q16_r21.c" q16 q16 grammar drop 0
row "(4) control: rev 2.1's cell (no instantiation; -fkeep-*) under the plant, gcc-16" \
    "$(cc4 "$GCC" -fkeep-inline-functions -fkeep-static-functions "$FLOOR" "$G/q16_r21.c")" GREEN
cell "$G/x/cell_src.c" "$G/w32.c" w16,w32 w32
row "(4) x86 w32 cell on the REAL x86-64-v3 text, needs 'avx2', Apple clang x86_64" "$(cc4 "$CLANG" $X86 $XFLOOR -mavx2 "$G/w32.c")" GREEN
r="$(cc4 "$CLANG" $X86 $XFLOOR "$G/w32.c")"; row "(4) PLANT needs '' on the w32 row, Apple clang x86_64" "${r%% (*}" RED
cell "$G/x/cell_src.c" "$G/w32_r21.c" w16,w32 w32 grammar drop 0
row "(4) control: rev 2.1's cell (no instantiation) under the w32 plant, Apple clang x86_64" \
    "$(cc4 "$CLANG" $X86 $XFLOOR "$G/w32_r21.c")" GREEN
cell "$G/a/cell_src.c" "$G/q16_cap.c" q16 q16 today
row "(5) PLANT today's capture: the names it reads" "$(cat "$G/q16_cap.c.names")" "__attribute__ __attribute__ __attribute__ __attribute__ "
red5="$(cc4 "$GCC" "$FLOOR$(enable neon)" "$G/q16_cap.c")"
row "(5) PLANT today's capture: the q16 cell" "$red5" "MISMATCH (rendered no helper of stamp q16)"
# the w16 cell: V renders no w16 helper (g2_simd_gen supplies them in the check), so own "-" here
cell "$G/x/cell_src.c" "$G/w16.c" w16 -
row "(5) x86 w16 cell (REAL text): kept names, needs 'sse2', Apple clang x86_64" \
    "$(cat "$G/w16.c.names")| $(cc4 "$CLANG" $X86 $XFLOOR -msse2 "$G/w16.c")" "g2vu1_mf1_vs0__body | GREEN"
cell "$G/x/cell_src.c" "$G/w16_sel.c" w16 - grammar keep
r="$(cc4 "$CLANG" $X86 $XFLOOR -msse2 "$G/w16_sel.c")"
row "(5) PLANT the selector kept: the x86 w16 cell" "${r%% (*}" RED
# the whole x86 cell as rule 5 builds it: g2_simd_gen's text (vrun/mfind) AND g2_vspan_gen's, one extraction
"$GCC" -O0 -I "$TREE/memfn/include" -o "$G/sgen" "$TREE/memfn/tests/g2/g2_simd_gen.c" "$LIB" >>"$G/gen.log" 2>&1 &&
    mkdir -p "$G/s" && "$G/sgen" 1 24 "$G/s" x86-64-v3 >>"$G/gen.log" 2>&1 || { echo "n0_drill: g2_simd_gen failed: $G/gen.log"; exit 2; }
for l in "w16 w16 -msse2" "w32 w16,w32 -mavx2"; do
    set -- $l
    cell "$G/s/g2v_sites.c" "$G/s_$1.c" "$2" "$1"; cell "$G/x/cell_src.c" "$G/v_$1.c" "$2" -
    cat "$G/s_$1.c" "$G/v_$1.c" > "$G/all_$1.c"
    row "(4) x86 $1 cell, BOTH generators' REAL text ($(wc -w < "$G/s_$1.c.names" | tr -d ' ') + $(wc -w < "$G/v_$1.c.names" | tr -d ' ') functions kept), needs, Apple clang x86_64"         "$(cc4 "$CLANG" $X86 -I "$TREE/memfn/tests/g2" $XFLOOR $3 "$G/all_$1.c")" GREEN
done
r="$(cc4 "$CLANG" $X86 -I "$TREE/memfn/tests/g2" $XFLOOR "$G/all_w32.c")"
row "(4) PLANT needs '' on the w32 row, both generators' text" "${r%% (*}" RED
echo "n0_drill: $n drills, $fails failed; the needs-'' plant reads: $red3; on the generator-rendered q16 text: $red4; today's capture: $red5"
[ "$fails" = 0 ]
