#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (unit K0, R-36); its shape
#   is rev 0's withdrawn scripts/check_targets.sh (commit 171bdb343).
#
# memfn/tests/check_targets.sh -- THE TARGET TABLE CHECK (unit K0, request
# R-36; docs/design/memfn/target_seam_units.md §2 and §5, target_seam.md §2).
# Run by `make` (the build/targets.check stamp: a failure WARNS, R5-Q1) and
# failed on by `make strict` and `make test-memfn-targets`.
#
# The subject is memfn/src/targets.def (the FACTS) and targets_c.def (the C
# emitter's family spellings and the host chain), read through the C
# preprocessor (the same X-macro rows the kit compiles). THE CONTROL IS THE
# COMPILER (the lane's adopted choice, units.md §5): for every target of the
# building host's family, `gcc <family floor> + enable(each need)` must define
# exactly the macros `gcc -march=<name>` defines -- the whole `-dM` output,
# never a chosen ISA list (a list would be a name-keyed filter that cannot see
# a macro nobody listed: how `sahf` was found, R2); a target whose needs are
# EMPTY (armv8-a) is compared at floor + enable(each FEATURE) instead
# (neon_v.md §8.4 rule 1). Two per-family columns are THIS check's own, never
# the table's: the FLOOR (x86-64 `-march=x86-64 -mno-sse`, aarch64
# `-march=armv8-a+nosimd`, so `sse2` and `neon` are real comparisons, not the
# baseline against itself) and ENABLE ONE TOKEN (x86 `-m<token>`; aarch64
# `+<ext>` from the check's vocabulary, `neon` -> `simd`, appended to whichever
# `-march=` word is the base). The compiler is GNU gcc and comes from the
# CALLER (rule 8): `make` passes TARGETS_GCC="$(CC)" (the Mac's house build is
# CC=gcc-16; its bare `gcc` is Apple clang); clang's whole set differs by
# CPU-name macros alone (clang 21.1.8's -march=x86-64 defines `__k8`, its
# -march=x86-64-v3 does not), which a macro filter could only paper over. A
# target of another family is SKIPPED and counted. Any compiler exit status
# but 0 is a MISMATCH, never an empty listing.
#
# Structural rules (control: the rule, stated here): at least the literal
# floors of family and target rows; ONE token space for the whole table (the
# owner's ruling 2026-11-07: a `-fmemfn-simd` list mixes family and target
# tokens): every family and target name distinct from every other under the
# parser's matching rule (ASCII-case-blind, otherwise exact), so no token is
# both a family and a target and no row shadows another; every target's family exists; exactly ONE familyless (portable)
# target, with no needs and no features; needs and features sorted,
# unrepeated, needs a subset of features; every family's default list
# non-empty, unrepeated, each member a target of that family.
#
# FACTS CARRY NO SPELLING (the owner's ruling 2026-11-07, emitters for C or
# Rust): every field of a facts row is a list of tokens (`[a-z0-9][a-z0-9.-]*`,
# comma-separated, or empty), which no C (or Rust) text is -- a `(`, `#`,
# `_`, quote, `=` or blank fails it -- except the one `doc` column; targets.def holds no preprocessor
# directive; and targets_c.def has exactly one spelling row per family.
#
# LEVEL ADMISSION (unit U2): the kit admits a level (levels.def) at a target
# iff the level's family token is the target's family's and every one of the
# level's `needs` is among the target's `features`. For every target of the
# building host's family, AND the family's FLOOR as a target with no features
# (rule 2: it refuses every level with needs), and every level of that
# family, the table's answer is held to THE COMPILER's: a need is supplied at
# the target iff `gcc -march=<target>` + enable(need) defines exactly what
# `gcc -march=<target>` does (the whole -dM set again), so a feature the
# table forgets (how x86-64-v3 first lacked sse2 and dropped w16) and one it
# invents both fail. Every level's family token names a family, its
# test_march is a target token whose row admits it, and its stamp is a token
# (`[a-z0-9]+`) no other level's (rule 7). LEVELS_DEF points at another
# levels table.
#
# A HOST FAMILY WITH NO LEVEL, OR NO FLOOR (rule 3): admission and the needs
# suffice print one SKIPPED line each and count it in the ok line. The floors
# per host family (NEEDS_FLOOR, FLOOR_VOCAB: rule 6) are the check's own
# columns and apply UNCONDITIONALLY, so a SKIP on a family whose floor is
# above 0 is a MISMATCH. (aarch64 has no level before NEON V's N2: its floor
# is 0 until N2 adds the row and raises it to 1.)
#
# THE NEEDS SUFFICE ([XARCH-NEEDSOK]; rules 4-5): each of the HOST family's
# levels' RENDERED text must compile at the floor + enable(each need) alone,
# so a level that under-declares its needs (avx for avx2: S726) is red. The
# text is every G2 generator's (g2_simd_gen.c, g2_vspan_gen.c) at the widest
# host-family level's test_march, cut by markers, a name grammar and a
# callee fixpoint, and
# INSTANTIATED (the cell's own comment, below). Needs build/libpcrec.a
# (LIBPCREC overrides); G2_TEXT_DIR (drills only) supplies the two rendered
# files instead.
#
# THE HOST CHAIN (targets_c.def's MF_TARGET_HOST block, the kit's own #if) is
# held to the guard column under several preprocessor targets (gcc as is,
# -m32, -mx32; clang --target=aarch64-linux-gnu where clang exists): in each,
# the chain names the family whose guard holds, or none where none does, and
# at most one guard holds. A cell that cannot run is SKIPPED and counted.
#
# Usage: check_targets.sh [OUT]
#   prints `targets-check: ...` lines (the last `ok: ...` or the mismatches),
#   writes the same to OUT when given; exit 0 = ok, 1 = mismatch, 2 = could
#   not run (no gcc, an unreadable table). TARGETS_GCC names the compiler
#   (the caller's CC; default `gcc`).

set -u
GCC="${TARGETS_GCC:-gcc}"
here="$(cd "$(dirname "$0")" && pwd)"
. "$here/../../tests/lib/keep_tmpdir.sh"
def="${TARGETS_DEF:-$here/../src/targets.def}"
cdef="${TARGETS_C_DEF:-$here/../src/targets_c.def}"
ldef="${LEVELS_DEF:-$here/../src/levels.def}"
idef="${INCLUDES_C_DEF:-$here/../src/includes_c.def}"
out="${1:-}"
FLOOR_FAMILIES=2   # the design's two family rows (target_seam.md §2)
FLOOR_TARGETS=4    # generic, x86-64, x86-64-v3, armv8-a (units.md §2, K0)

msgs=()
bad=0
say() { msgs+=("targets-check: $*"); }
mismatch() { say "MISMATCH $*"; bad=1; }
finish() {
    printf '%s\n' "${msgs[@]}"
    [ -n "$out" ] && printf '%s\n' "${msgs[@]}" > "$out"
    exit "$1"
}

command -v "$GCC" >/dev/null 2>&1 || { say "no $GCC: the check could not run"; finish 2; }
[ -r "$def" ] && [ -r "$cdef" ] && [ -r "$ldef" ] && [ -r "$idef" ] ||
    { say "cannot read $def, $cdef, $ldef or $idef"; finish 2; }

# The rows, one per line:  F id|name|defaults   T id|name|family|needs|features
#                          C id|guard (targets_c.def)
rows="$(printf '%s\n' \
    '#define MF_FAMILY(id, name, defaults, doc) F id|name|defaults|doc' \
    '#define MF_TARGET(id, name, family, needs, features, doc) T id|name|family|needs|features|doc' \
    '#define MF_FAMILY_OF(id) id' '#define MF_NO_FAMILY NONE' \
    '#define MF_NEEDS(list) list' '#define MF_NO_NEEDS ""' \
    '#define MF_FAMILY_C(id, guard) C id|guard' \
    '#define MF_LEVEL(id, family, needs, inc, vw, test_march, forbid, stamp) L id|family|needs|test_march|stamp|inc|vw' \
    '#define MF_INCLUDE_C(bit, line) I bit|line' \
    "#include \"$def\"" "#include \"$cdef\"" "#include \"$ldef\"" "#include \"$idef\"" |
    "$GCC" -E -P -x c - 2>/dev/null | grep -E '^[FTCLI] ')" || {
    say "could not read $def, $cdef, $ldef and $idef through $GCC -E"; finish 2; }
directives="$(grep -nE '^[[:space:]]*#' "$def" | head -3 | tr '\n' ' ')"
[ -z "$directives" ] || mismatch "targets.def (the facts) holds a preprocessor directive: $directives"

# Strip one level of C string quoting and the surrounding blanks.
unq() { local s; s="$(printf '%s' "$1" | sed 's/^ *//; s/ *$//')"; s="${s#\"}"; s="${s%\"}"; printf '%s' "${s//\\\"/\"}"; }
# The parser's matching rule (memfn.h): ASCII-case-blind, otherwise exact.
fold() { printf '%s' "$1" | tr 'A-Z' 'a-z'; }
# The one prose column: a plain-English line, never C (no `#`, `_`, brace,
# semicolon, backslash, quote or `|`), non-empty, at most 100 bytes.
docline() { [ -n "$2" ] && [ "${#2}" -le 100 ] && ! printf '%s' "$2" | grep -q '[#_{};\\"|]' ||
    mismatch "$1: '$2' is not a plain-English line (empty, over 100 bytes, or C text)"; }
sorted_list() { printf '%s' "$1" | tr ',' '\n' | LC_ALL=C sort | paste -sd, -; }
repeats() { printf '%s\n' "$1" | tr ',' '\n' | LC_ALL=C sort | LC_ALL=C uniq -d | paste -sd, -; }

# A facts field: tokens, comma-separated, or empty -- never emitter text.
tokens() { [ -z "$2" ] || printf '%s' "$2" | grep -qxE '[a-z0-9][a-z0-9.-]*(,[a-z0-9][a-z0-9.-]*)*' ||
    mismatch "$1: '$2' is not a token list (emitter text in a facts row?)"; }

declare -A fam_name fam_guard fam_defs tgt_name tgt_fam tgt_attr tgt_feat seen_tok
declare -A lvl_fam lvl_needs lvl_march lvl_stamp lvl_inc lvl_vw inc_line
fams=() tgts=() lvls=()
while IFS= read -r line; do
    kind="${line%% *}"; body="${line#* }"
    IFS='|' read -r a b c d e f g <<<"$body"
    a="$(echo "$a" | tr -d ' ')"
    if [ "$kind" = L ]; then
        lvls+=("$a")
        lvl_fam[$a]="$(unq "$b")"; lvl_needs[$a]="$(unq "$c")"
        lvl_march[$a]="$(unq "$d")"; lvl_stamp[$a]="$(unq "$e")"
        lvl_inc[$a]="$(echo "$f" | tr -d ' ')"; lvl_vw[$a]="$(echo "$g" | tr -d ' ')"
        tokens "level $a needs" "${lvl_needs[$a]}"
        # rule 7: a stamp is a token, distinct from every other level's (the checks read stamps from the table)
        printf '%s' "${lvl_stamp[$a]}" | grep -qxE '[a-z0-9]+' || mismatch "level $a: stamp '${lvl_stamp[$a]}' is not a token ([a-z0-9]+)"
        for k in "${lvls[@]}"; do
            [ "$k" = "$a" ] || [ "${lvl_stamp[$k]}" != "${lvl_stamp[$a]}" ] || mismatch "levels $k and $a share the stamp '${lvl_stamp[$a]}'"
        done
    elif [ "$kind" = I ]; then
        [ -z "${inc_line[$a]+x}" ] || mismatch "include bit $a: more than one spelling row"
        inc_line[$a]="$(unq "$b")"
    elif [ "$kind" = C ]; then
        [ -z "${fam_guard[$a]+x}" ] || mismatch "family $a: more than one C spelling row"
        fam_guard[$a]="$(unq "$b")"
    elif [ "$kind" = F ]; then
        fams+=("$a")
        fam_name[$a]="$(unq "$b")"; fam_defs[$a]="$(unq "$c")"
        docline "family $a doc" "$(unq "$d")"
        tokens "family $a name" "${fam_name[$a]}"; tokens "family $a defaults" "${fam_defs[$a]}"
        k="$(fold "${fam_name[$a]}")"
        [ -z "${seen_tok[$k]+x}" ] || mismatch "family $a: token '${fam_name[$a]}' is also ${seen_tok[$k]}'s (one token space for families and targets)"
        seen_tok[$k]="family $a"
    else
        tgts+=("$a")
        tgt_name[$a]="$(unq "$b")"; tgt_fam[$a]="$(echo "$c" | tr -d ' ')"
        tgt_attr[$a]="$(unq "$d")"; tgt_feat[$a]="$(unq "$e")"
        docline "target $a doc" "$(unq "$f")"
        tokens "target $a name" "${tgt_name[$a]}"; tokens "target $a needs" "${tgt_attr[$a]}"
        tokens "target $a features" "${tgt_feat[$a]}"
        k="$(fold "${tgt_name[$a]}")"
        [ -z "${seen_tok[$k]+x}" ] || mismatch "target $a: token '${tgt_name[$a]}' is also ${seen_tok[$k]}'s (one token space for families and targets)"
        seen_tok[$k]="target $a"
        f="${tgt_feat[$a]}"
        if [ -n "$f" ]; then
            [ "$(sorted_list "$f")" = "$f" ] || mismatch "target $a: features not sorted ('$(sorted_list "$f")')"
            [ -z "$(repeats "$f")" ] || mismatch "target $a: feature $(repeats "$f") repeats in '$f'"
        fi
        n="${tgt_attr[$a]}"
        if [ -n "$n" ]; then
            [ "$(sorted_list "$n")" = "$n" ] || mismatch "target $a: needs not sorted ('$(sorted_list "$n")')"
            for m in $(printf '%s' "$n" | tr ',' ' '); do
                case ",$f," in *",$m,"*) ;; *) mismatch "target $a: need '$m' is not among its features '$f'" ;; esac
            done
        fi
    fi
done <<<"$rows"

# A FAMILY token equal to a TARGET token once `_` reads as `-` (x86_64 vs
# x86-64) is one typo from a different valid meaning: refused.
for f in "${fams[@]}"; do for t in "${tgts[@]}"; do
    [ "$(printf '%s' "${fam_name[$f]}" | tr 'A-Z_' 'a-z-')" != "$(printf '%s' "${tgt_name[$t]}" | tr 'A-Z_' 'a-z-')" ] ||
        mismatch "family $f: token '${fam_name[$f]}' equals target $t's '${tgt_name[$t]}' once _ reads as - (a typo would change its meaning)"
done; done

[ "${#fams[@]}" -ge "$FLOOR_FAMILIES" ] || mismatch "read ${#fams[@]} family rows (floor $FLOOR_FAMILIES)"
[ "${#tgts[@]}" -ge "$FLOOR_TARGETS" ] || mismatch "read ${#tgts[@]} target rows (floor $FLOOR_TARGETS)"

portable=0
for t in "${tgts[@]}"; do
    f="${tgt_fam[$t]}"
    if [ "$f" = NONE ]; then
        portable=$((portable + 1))
        [ -z "${tgt_attr[$t]}" ] && [ -z "${tgt_feat[$t]}" ] ||
            mismatch "target $t: the portable target has needs or features"
    elif [ -z "${fam_name[$f]+x}" ]; then
        mismatch "target $t: family $f has no family row"
    fi
done
[ "$portable" = 1 ] || mismatch "$portable targets have no family (want exactly 1, the portable target)"

for f in "${!fam_guard[@]}"; do
    [ -n "${fam_name[$f]+x}" ] || mismatch "targets_c.def spells family $f, which has no facts row"
done
for f in "${fams[@]}"; do
    [ -n "${fam_guard[$f]+x}" ] || mismatch "family $f: no C spelling row in targets_c.def"
    l="${fam_defs[$f]}"
    [ -n "$l" ] || { mismatch "family $f: an empty default list"; continue; }
    [ -z "$(repeats "$l")" ] || mismatch "family $f: default $(repeats "$l") repeats in '$l'"
    for m in $(printf '%s' "$l" | tr ',' ' '); do
        hit=""
        for t in "${tgts[@]}"; do [ "${tgt_name[$t]}" = "$m" ] && hit="$t"; done
        if [ -z "$hit" ]; then mismatch "family $f: default '$m' is no target row"
        elif [ "${tgt_fam[$hit]}" != "$f" ]; then mismatch "family $f: default '$m' is of family ${tgt_fam[$hit]}"; fi
    done
done

# THE HOST CHAIN against the guards, per preprocessor cell.
probe="$(printf '%s\n' '#define MF_FAMILY_C(id, guard)' '#define MF_TARGET_HOST' \
    "#include \"$cdef\"" 'H MF_HOST_FAMILY'
    for f in "${fams[@]}"; do [ -n "${fam_guard[$f]:-}" ] && printf '#if %s\nG %s\n#endif\n' "${fam_guard[$f]}" "$f"; done)"
cells=0 cskip=0 host=""
cell() {   # cell LABEL COMPILER FLAGS...
    local label="$1" cc="$2"; shift 2
    command -v "$cc" >/dev/null 2>&1 || { cskip=$((cskip + 1)); say "host cell $label SKIPPED (no $cc)"; return; }
    local o; o="$(printf '%s\n' "$probe" | "$cc" "$@" -E -P -x c - 2>/dev/null)" ||
        { cskip=$((cskip + 1)); say "host cell $label SKIPPED ($cc $* -E failed)"; return; }
    local h g; h="$(printf '%s\n' "$o" | sed -n 's/^H //p' | tr -d ' ')"
    g="$(printf '%s\n' "$o" | sed -n 's/^G //p' | tr -d ' ' | paste -sd, -)"
    cells=$((cells + 1))
    case "$g" in *,*) mismatch "host cell $label: more than one family guard holds ($g)"; return ;; esac
    if [ "$h" = MF_NFAMILY ]; then
        [ -z "$g" ] || mismatch "host cell $label: the host chain names no family, but $g's guard holds"
    else
        [ "$g" = "$h" ] || mismatch "host cell $label: the host chain names $h, the guard that holds is ${g:-none}"
    fi
    [ "$label" = gcc ] && host="$h"
}
cell gcc "$GCC"
cell gcc-m32 "$GCC" -m32
cell gcc-mx32 "$GCC" -mx32
cell clang-aarch64 clang --target=aarch64-linux-gnu
[ "$cells" -ge 1 ] || mismatch "no host cell ran"

# THE CHECK'S PER-FAMILY COLUMNS (neon_v.md §8.4; never the table's): the
# FLOOR, and ENABLE ONE TOKEN (x86: -m<token>; aarch64: +<ext> from this
# vocabulary, appended to the base's -march= word: -march=armv8-a+simd at a
# target, -march=armv8-a+nosimd+simd at the floor).
declare -A floor=( [MF_FAM_X86_64]="-march=x86-64 -mno-sse" [MF_FAM_AARCH64]="-march=armv8-a+nosimd" )
declare -A ext=( [MF_FAM_AARCH64:neon]=simd )
# enable FAM "BASE" TOKENS -> the base flags with each token enabled; fails
# (status 1) on a token with no spelling or an aarch64 base with no -march=.
enable() {
    local fam="$1" base="$2" t s="" w out="" hit=0
    case "$fam" in
        MF_FAM_AARCH64)
            for t in ${3//,/ }; do [ -n "${ext[$fam:$t]+x}" ] || return 1; s="$s+${ext[$fam:$t]}"; done
            for w in $base; do
                case "$w" in -march=*) [ "$hit" = 0 ] && w="$w$s" && hit=1 ;; esac
                out="$out $w"
            done
            [ "$hit" = 1 ] || return 1
            printf '%s' "${out# }" ;;
        *)  for t in ${3//,/ }; do s="$s -m$t"; done
            printf '%s' "$base$s" ;;
    esac
}
# dm FLAGS... -> gcc's -dM set, sorted; status 1 when gcc exits non-zero.
dm() {
    local o
    o="$("$GCC" "$@" -dM -E -x c /dev/null 2>&1)" || return 1
    printf '%s\n' "$o" | LC_ALL=C sort
}

# THE COMPILER CONTROL: the host family's region targets against -march
# (rule 1: a target with no needs is compared at its features).
ran=0 skipped=0
for t in "${tgts[@]}"; do
    f="${tgt_fam[$t]}"
    [ "$f" = NONE ] && continue
    if [ "$f" != "$host" ] || [ -z "${floor[$f]+x}" ]; then
        skipped=$((skipped + 1)); continue
    fi
    col="${tgt_attr[$t]}" what=needs
    [ -n "$col" ] || { col="${tgt_feat[$t]}"; what="features (no needs)"; }
    fl="$(enable "$f" "${floor[$f]}" "$col")" ||
        { mismatch "$t: the check has no enable spelling for its $what '$col' (family $f)"; continue; }
    # shellcheck disable=SC2086
    a="$(dm $fl)" || { mismatch "$t: $GCC refuses $fl"; continue; }
    b="$(dm -march="${tgt_name[$t]}")" || { mismatch "$t: $GCC refuses -march=${tgt_name[$t]}"; continue; }
    if [ "$a" = "$b" ]; then ran=$((ran + 1))
    else
        d="$(diff <(echo "$a") <(echo "$b") | grep -E '^[<>]' | head -4 | tr '\n' ' ')"
        mismatch "$t: the floor plus its $what ($fl) does not define what -march=${tgt_name[$t]} does: $d"
    fi
done
case "$host" in
    ""|MF_NFAMILY) say "the host matches no family row: every target SKIPPED by the compiler control" ;;
    *) [ "$ran" -ge 1 ] || mismatch "the host family $host compared no target against $GCC -march" ;;
esac

in_list() { case ",$2," in *",$1,"*) return 0 ;; esac; return 1; }
# THE FEATURES COLUMN IS COMPLETE (the kit manager's ruling, unit U2): over
# THIS check's feature vocabulary (token -> the macro gcc defines when the
# feature is enabled; a column of the check, sharing no source with the
# table), every token a host-family target lists is in the vocabulary and
# its macro is defined at `gcc -march=<name>`, and every vocabulary token
# whose macro is defined there is listed. Not in the vocabulary: features no
# kit level or target row names (crc32 among them, whose macro gcc 14 added).
declare -A vocab=(
    [MF_FAM_X86_64:fxsr]=__FXSR__ [MF_FAM_X86_64:mmx]=__MMX__ [MF_FAM_X86_64:sse]=__SSE__
    [MF_FAM_X86_64:sse2]=__SSE2__ [MF_FAM_X86_64:sse3]=__SSE3__ [MF_FAM_X86_64:ssse3]=__SSSE3__
    [MF_FAM_X86_64:sse4.1]=__SSE4_1__ [MF_FAM_X86_64:sse4.2]=__SSE4_2__ [MF_FAM_X86_64:popcnt]=__POPCNT__
    [MF_FAM_X86_64:sahf]=__LAHF_SAHF__ [MF_FAM_X86_64:cx16]=__GCC_HAVE_SYNC_COMPARE_AND_SWAP_16
    [MF_FAM_X86_64:avx]=__AVX__ [MF_FAM_X86_64:avx2]=__AVX2__ [MF_FAM_X86_64:bmi]=__BMI__
    [MF_FAM_X86_64:bmi2]=__BMI2__ [MF_FAM_X86_64:f16c]=__F16C__ [MF_FAM_X86_64:fma]=__FMA__
    [MF_FAM_X86_64:lzcnt]=__LZCNT__ [MF_FAM_X86_64:movbe]=__MOVBE__ [MF_FAM_X86_64:xsave]=__XSAVE__
    [MF_FAM_AARCH64:neon]=__ARM_NEON
)
# rule 6: the vocabulary's literal floor PER HOST FAMILY (x86-64's 20 tokens,
# aarch64's 1, above), applied to the host family unconditionally
declare -A FLOOR_VOCAB=( [MF_FAM_X86_64]=20 [MF_FAM_AARCH64]=1 )
nv=0; for k in "${!vocab[@]}"; do [ "${k%%:*}" = "$host" ] && nv=$((nv + 1)); done
[ -z "${FLOOR_VOCAB[$host]+x}" ] || [ "$nv" -ge "${FLOOR_VOCAB[$host]}" ] ||
    mismatch "feature vocabulary of $host: $nv < floor ${FLOOR_VOCAB[$host]}"
fcomp=0
for t in "${tgts[@]}"; do
    f="${tgt_fam[$t]}"
    [ "$f" != NONE ] && [ "$f" = "$host" ] && [ "$nv" -ge 1 ] || continue
    m="$(dm -march="${tgt_name[$t]}")" || { mismatch "$t: $GCC refuses -march=${tgt_name[$t]}"; continue; }
    for x in ${tgt_feat[$t]//,/ }; do
        if [ -z "${vocab[$f:$x]+x}" ]; then mismatch "$t: feature '$x' is not in the check's vocabulary"
        elif ! printf '%s\n' "$m" | grep -q "^#define ${vocab[$f:$x]} "; then
            mismatch "$t: lists '$x', but $GCC -march=${tgt_name[$t]} does not define ${vocab[$f:$x]}"
        fi
    done
    for k in "${!vocab[@]}"; do
        [ "${k%%:*}" = "$f" ] || continue
        x="${k#*:}"
        printf '%s\n' "$m" | grep -q "^#define ${vocab[$k]} " || continue
        in_list "$x" "${tgt_feat[$t]}" ||
            mismatch "$t: $GCC -march=${tgt_name[$t]} enables '$x' (${vocab[$k]}), which its features do not list"
    done
    fcomp=$((fcomp + 1))
done
case "$host" in
    ""|MF_NFAMILY) ;;
    *) [ "$fcomp" -ge 1 ] || mismatch "the features control compared no target" ;;
esac

# LEVEL ADMISSION: the table's answer against the compiler's.
FLOOR_LEVELS=2     # w16, w32 (R-13)
[ "${#inc_line[@]}" -ge 3 ] || mismatch "${#inc_line[@]} include spelling rows < floor 3 (string.h, w16, w32)"
[ "${#lvls[@]}" -ge "$FLOOR_LEVELS" ] || mismatch "${#lvls[@]} level rows < floor $FLOOR_LEVELS"
table_admits() {   # table_admits TARGET LEVEL  (TARGET `floor:FAM`: the family's floor, no features)
    local n f feats
    case "$1" in
        floor:*) f="${1#floor:}" feats="" ;;
        *) f="${tgt_fam[$1]}" feats="${tgt_feat[$1]}" ;;
    esac
    [ "$f" != NONE ] && [ "${fam_name[$f]}" = "${lvl_fam[$2]}" ] || return 1
    for n in ${lvl_needs[$2]//,/ }; do in_list "$n" "$feats" || return 1; done
}
# the host family's levels (rules 3-5 iterate these only)
hostlv=()
[ -n "$host" ] && [ -n "${fam_name[$host]+x}" ] &&
    for l in "${lvls[@]}"; do [ "${lvl_fam[$l]}" = "${fam_name[$host]}" ] && hostlv+=("$l"); done
famskip=0          # rule 3's SKIPPED cells, carried by the ok line
admitted=0 refused=0
for l in "${lvls[@]}"; do
    lf="" mt=""
    for f in "${fams[@]}"; do [ "${fam_name[$f]}" = "${lvl_fam[$l]}" ] && lf="$f"; done
    [ -n "$lf" ] || mismatch "level $l: family token '${lvl_fam[$l]}' names no family"
    for t in "${tgts[@]}"; do [ "${tgt_name[$t]}" = "${lvl_march[$l]}" ] && mt="$t"; done
    if [ -z "$mt" ]; then mismatch "level $l: test_march '${lvl_march[$l]}' is no target token"
    elif ! table_admits "$mt" "$l"; then mismatch "level $l: its test_march ${lvl_march[$l]} does not admit it"
    fi
    # its header is a FACT with one C spelling (review 2026-11-08 r5 X-1)
    i="${lvl_inc[$l]}"
    if [ -z "${inc_line[$i]+x}" ]; then mismatch "level $l: include bit '$i' has no spelling row in includes_c.def"
    elif ! printf '%s' "${inc_line[$i]}" | grep -qxE '#include <[A-Za-z0-9_./]+>\\n'; then
        mismatch "level $l: include bit $i's spelling '${inc_line[$i]}' is not one #include line"
    fi
    for k in "${lvls[@]}"; do
        [ "$k" = "$l" ] || [ "${lvl_inc[$k]}" != "$i" ] || mismatch "levels $l and $k share include bit $i (one bit per level)"
    done
    [ -n "$lf" ] && [ "$lf" = "$host" ] && [ -n "${floor[$lf]+x}" ] || continue
    # every target of the family, then the family's FLOOR as a target with no features (rule 2)
    cands=()
    for t in "${tgts[@]}"; do [ "${tgt_fam[$t]}" = "$lf" ] && cands+=("$t"); done
    cands+=("floor:$lf")
    for t in "${cands[@]}"; do
        case "$t" in floor:*) bf="${floor[$lf]}" tn="the $lf floor ($bf)" ;;
                     *) bf="-march=${tgt_name[$t]}" tn="${tgt_name[$t]}" ;; esac
        # shellcheck disable=SC2086
        base="$(dm $bf)" || { mismatch "$tn: $GCC refuses $bf"; continue; }
        truth=1
        for n in ${lvl_needs[$l]//,/ }; do
            wf="$(enable "$lf" "$bf" "$n")" || { mismatch "level $l at $tn: the check has no enable spelling for '$n'"; truth=x; break; }
            # shellcheck disable=SC2086
            w="$(dm $wf)" || { mismatch "level $l at $tn: $GCC refuses $wf"; truth=x; break; }
            [ "$w" = "$base" ] || truth=0
        done
        [ "$truth" = x ] && continue
        if table_admits "$t" "$l"; then got=1; else got=0; fi
        if [ "$got" != "$truth" ]; then
            mismatch "level $l at $tn: the table $([ "$got" = 1 ] && echo admits || echo refuses) it, $GCC $bf $([ "$truth" = 1 ] && echo supplies || echo lacks) its needs (${lvl_needs[$l]}): a feature is $([ "$got" = 1 ] && echo invented || echo missing)"
        elif [ "$got" = 1 ]; then admitted=$((admitted + 1))
        else refused=$((refused + 1)); fi
    done
done
# rule 6's floor per host family (levels of the family the check must reach); rule 3
declare -A NEEDS_FLOOR=( [MF_FAM_X86_64]=2 [MF_FAM_AARCH64]=1 )   # x86: w16, w32; aarch64: q16 (N2's row; was 0 before it)
case "$host" in
    ""|MF_NFAMILY) ;;
    *)  if [ -n "${floor[$host]+x}" ] && [ "${#hostlv[@]}" -ge 1 ]; then
            [ "$admitted" -ge 1 ] && [ "$refused" -ge 1 ] ||
                mismatch "level admission compared $admitted admitted and $refused refused (both must be >= 1)"
        else
            why="has no level"; [ -n "${floor[$host]+x}" ] || why="has no floor column"
            famskip=$((famskip + 1)); say "level admission SKIPPED: host family $host $why"
            [ "${NEEDS_FLOOR[$host]:-0}" = 0 ] ||
                mismatch "level admission SKIPPED on host family $host, whose floor is ${NEEDS_FLOOR[$host]} levels"
        fi ;;
esac

# THE NEEDS SUFFICE (review 2026-11-08 r5 checks-7, [XARCH-NEEDSOK]; the S726
# closer; neon_v.md §8.4 rules 4-5): admission above proves the table agrees
# with the compiler about which targets SUPPLY a level's needs; it cannot see a
# level whose needs are too weak for its own intrinsics (avx declared for avx2
# text), because every target that carries the one carries the other. So each
# HOST-family level's RENDERED text is compiled at this check's floor +
# enable(each need) and nothing else (the control is the compiler): it must
# compile. Another family's level is SKIPPED and counted.
#
# THE CELL. Every G2 generator renders at `top`, the widest host-family
# level's test_march: g2_simd_gen.c (vrun/mfind) and g2_vspan_gen.c (the
# vector span, on the one-stretch spec line `1 31 none <SET>`: NPOS 31 renders
# K 30, LO 1). From each, the cell keeps (a) the `#include` lines above its
# first `G2V KIT TEXT BEGIN` marker (never the rest: on x86 that holds the
# region's `#pragma GCC target`, which would compile every cell under avx2) and
# (b) the `^static` blocks between its BEGIN/END markers, read by the NAME
# GRAMMAR: strip every `__attribute__((...))`, the name is the identifier
# before the parameter list, a STAMPED helper's name ends `__<stamp>` or
# `__<stamp>_b`. A level's cell keeps a stamped helper iff its stamp is the
# level's own or a lesser width's of its family (and `__body`), and keeps an
# UNSTAMPED block (loaders, selectors, wrappers) iff every function defined in
# the same text that its body names is kept: a dropped callee drops its
# callers, computed as a FIXPOINT (R-12, r64u3fix2). No selector name list:
# the earlier two (`g2v_[fc]<N>`, `<pfx>_mf<N>_vs<i>`) missed U3's walk
# selector `<H>wv`, so the x86 w16 cell kept it over a dropped `__w32` (K35).
# A stamped helper is judged by its stamp alone, so one that calls a wider
# helper stays in and the compile reds it. cut_control holds the cut on a
# synthetic text (a new selector name, a wrapper before it) on every host.
# Then ONE EXTERN USE PER KEPT FUNCTION,
# `__typeof__(&f) g2n_use_f = &f;`, so the compiler INSTANTIATES what the cell
# keeps (gcc and clang never instantiate an unused always_inline chain, every
# V helper: without it the compile cannot fail on V text, r214 N0-1). A level
# NO generator renders a helper of its own stamp for is a MISMATCH.
#
# A CATCH IS A CHECK FAILURE, NEVER A COMPILER ERROR ON THIS CHECK'S OUTPUT
# (lane xarchfix, 2026-11-12): each compile's output stays in its own file in
# the cell's scratch directory (kept, and named, when the cell fails), and the
# mismatch line carries the first diagnostic's SUMMARY in words, never the
# compiler's own error line; a level the kit rendered no helper for is found
# by the extraction itself and never compiled. A mech arm reads a compiler
# error in its log as a plant that does not compile ([MECH-NOCOMPILE]).
V_SET=000000000000ff037e0000007e00000000000000000000000000000000000000   # [0-9A-Fa-f]
needsok=0 needsskip=0 needskeep=0
# The first diagnostic of a compiler log, in words (first match wins).
diag_summary() {
    local d fn
    d="$(grep -m1 -E '(error|warning): ' "$1")"
    [ -n "$d" ] || { printf 'no diagnostic line (exit status only)'; return; }
    fn="$(printf '%s' "$d" | sed -n "s/.*inlining failed in call to .always_inline. .\([A-Za-z0-9_]*\).: target specific option mismatch.*/\1/p")"
    [ -n "$fn" ] || fn="$(printf '%s' "$d" | sed -n "s/.*always_inline function .\([A-Za-z0-9_]*\). requires target feature.*/\1/p")"
    [ -n "$fn" ] || fn="$(printf '%s' "$d" | sed -n "s/.*error: .\([A-Za-z0-9_]*\). needs target feature.*/\1/p")"
    if [ -n "$fn" ]; then
        printf 'the intrinsic %s needs an ISA feature these flags do not enable (always_inline target mismatch)' "$fn"
    else
        printf 'the compiler refused the text: %s' "$(printf '%s' "$d" | sed -E 's/^.*(error|warning): //; s/(error|warning):/\1 -/g' | head -c 160)"
    fi
}
# cut_cell SRC ALLOWED NAMES: rule 5's extraction of one generator's text to
# stdout; the kept function names, one per line, to NAMES.
cut_cell() {
    sed '/G2V KIT TEXT BEGIN/q' "$1" | grep '^#include'
    awk -v allowed="$2" -v names="$3" '
        BEGIN { n = split(allowed, a, ","); for (i = 1; i <= n; i++) ok[a[i]] = 1; ok["body"] = 1 }
        /^\/\* G2V KIT TEXT BEGIN/ { on = 1; next }
        /^\/\* G2V KIT TEXT END/ { on = 0 }
        !on { next }
        { if (!d) { if ($0 !~ /^static/) next; d = 1; buf = ""; nm = ""; l = $0
              gsub(/__attribute__\(\([^()]*(\([^()]*\))*[^()]*\)\)/, "", l)
              if (match(l, /[A-Za-z_][A-Za-z0-9_]*\(/)) nm = substr(l, RSTART, RLENGTH - 1)
              one = ($0 ~ /\{.*\}[ \t]*$/) }
          buf = buf $0 "\n"
          if (one || $0 ~ /^}/) { d = 0; nb++; txt[nb] = buf; bn[nb] = nm; st[nb] = 0; keep[nb] = 1
              if (nm != "") def[nm] = nb
              if (match(nm, /__[a-z0-9]+(_b)?$/)) { s = substr(nm, RSTART + 2); sub(/_b$/, "", s); st[nb] = 1; keep[nb] = (s in ok) } } }
        END {
            # THE CALLEE FIXPOINT (R-12): an unstamped block is kept iff every
            # function DEFINED IN THIS TEXT that its body names is kept; a
            # dropped callee drops its callers, to a fixpoint. No name list.
            for (i = 1; i <= nb; i++) { b = txt[i]
                gsub(/"([^"\\]|\\.)*"/, "", b); gsub(/\/\*([^*]|\*+[^*\/])*\*+\//, "", b); ids[i] = " "
                while (match(b, /[A-Za-z_][A-Za-z0-9_]*/)) { t = substr(b, RSTART, RLENGTH); b = substr(b, RSTART + RLENGTH)
                    if ((t in def) && t != bn[i]) ids[i] = ids[i] t " " } }
            do { ch = 0
                for (i = 1; i <= nb; i++) { if (st[i] || !keep[i]) continue
                    m = split(ids[i], c, " ")
                    for (j = 1; j <= m; j++) if (!keep[def[c[j]]]) { keep[i] = 0; ch = 1; break } } } while (ch)
            for (i = 1; i <= nb; i++) if (keep[i]) { printf "%s", txt[i]; if (bn[i] != "") kept[++nk] = bn[i] }
            for (i = 1; i <= nk; i++) { printf "__typeof__(&%s) g2n_use_%s = &%s;\n", kept[i], kept[i], kept[i]; print kept[i] > names } }' "$1"
}
# THE CUT'S OWN CONTROL (R-12; runs on every host, the cut is plain awk): a
# synthetic text whose selector has a name no generator uses (`ctlq_pick7`),
# called by a wrapper written BEFORE it (`ctlq_outer`, so one forward pass is
# not enough), over a wider
# stamped helper. The w16 cell must drop both and keep the rest; the w16,w32
# cell keeps all five. A name-list cut keeps the selector at w16 (red).
cut_control() {
    local cd; cd="$(mktemp -d "${TMPDIR:-/var/tmp}/targets-cutctl.XXXXXX")" || { mismatch "cut control: no scratch directory"; return; }
    printf '%s\n' '#include <stddef.h>' '/* G2V KIT TEXT BEGIN */' \
        'static int ctl__w16(int x) { return x; }' \
        'static int ctl__w32(int x) { return x + 1; }' \
        'static int ctlq_outer(int x)' '{' '    return ctlq_pick7(x) + 1;' '}' \
        'static int ctlq_pick7(int x) { return ctl__w32(x); }' \
        'static int ctlq_free(int x) { return ctl__w16(x); }' '/* G2V KIT TEXT END */' > "$cd/t.c"
    local got16 got32
    cut_cell "$cd/t.c" w16 "$cd/n16" > /dev/null; got16="$(LC_ALL=C sort "$cd/n16" | paste -sd, -)"
    cut_cell "$cd/t.c" w16,w32 "$cd/n32" > /dev/null; got32="$(LC_ALL=C sort "$cd/n32" | paste -sd, -)"
    [ "$got16" = "ctl__w16,ctlq_free" ] ||
        mismatch "cut control: the w16 cell of the synthetic text kept '$got16', not 'ctl__w16,ctlq_free' (a selector over a dropped wider helper must drop, with its callers)"
    [ "$got32" = "ctl__w16,ctl__w32,ctlq_free,ctlq_outer,ctlq_pick7" ] ||
        mismatch "cut control: the w16,w32 cell of the synthetic text kept '$got32', not all five"
    rm -rf "$cd"
}
cut_control
for l in "${lvls[@]}"; do
    [ -n "$host" ] && [ -n "${fam_name[$host]+x}" ] && [ "${lvl_fam[$l]}" = "${fam_name[$host]}" ] && continue
    needsskip=$((needsskip + 1))   # another family's level (N0-7 (a))
done
if [ -z "$host" ] || [ "$host" = MF_NFAMILY ]; then
    :
elif [ -z "${floor[$host]+x}" ] || [ "${#hostlv[@]}" = 0 ]; then
    why="has no level"; [ -n "${floor[$host]+x}" ] || why="has no floor column"
    needsskip=$((needsskip + 1)); famskip=$((famskip + 1)); say "needs suffice SKIPPED: host family $host $why"
else
    lib="${LIBPCREC:-$here/../../build/libpcrec.a}"
    inc="$here/../include"; g2d="$here/g2"
    nd="$(mktemp -d "${TMPDIR:-/var/tmp}/targets-needs.XXXXXX")" || { say "no scratch directory"; finish 2; }
    top="" tw=0
    for l in "${hostlv[@]}"; do [ "${lvl_vw[$l]}" -gt "$tw" ] && { tw="${lvl_vw[$l]}"; top="${lvl_march[$l]}"; }; done
    mkdir -p "$nd/v"
    if [ -n "${G2_TEXT_DIR:-}" ]; then
        cp "$G2_TEXT_DIR/g2v_sites.c" "$nd/g2v_sites.c" && cp "$G2_TEXT_DIR/vsites.c" "$nd/v/vsites.c" ||
            { needskeep=1; mismatch "needs-suffice: G2_TEXT_DIR $G2_TEXT_DIR lacks g2v_sites.c or vsites.c"; }
    elif [ ! -r "$lib" ] || [ ! -r "$g2d/g2_simd_gen.c" ] || [ ! -r "$g2d/g2_vspan_gen.c" ]; then
        needsskip=$((needsskip + 1)); say "needs-suffice cell SKIPPED (cannot read $lib or the G2 generators)"
    elif ! "$GCC" -O0 -I "$inc" -o "$nd/gen" "$g2d/g2_simd_gen.c" "$lib" >"$nd/gen.log" 2>&1 ||
         ! "$nd/gen" 1 24 "$nd" "$top" >>"$nd/gen.log" 2>&1; then
        needskeep=1
        mismatch "needs-suffice: the G2 SIMD generator did not build or run at $top: $(diag_summary "$nd/gen.log") (output: $nd/gen.log)"
    elif ! "$GCC" -O0 -I "$inc" -I "$g2d" -o "$nd/vgen" "$g2d/g2_vspan_gen.c" "$lib" >"$nd/vgen.log" 2>&1 ||
         ! { echo "1 31 none $V_SET" > "$nd/v/spec"; "$nd/vgen" "$nd/v/spec" "$nd/v" "$top" >>"$nd/vgen.log" 2>&1; }; then
        needskeep=1
        mismatch "needs-suffice: the G2 vector span generator did not build or run at $top: $(diag_summary "$nd/vgen.log") (output: $nd/vgen.log)"
    fi
    if [ -r "$nd/g2v_sites.c" ] && [ -r "$nd/v/vsites.c" ]; then
        for l in "${hostlv[@]}"; do
            allowed=""
            for k in "${hostlv[@]}"; do
                [ "${lvl_vw[$k]}" -le "${lvl_vw[$l]}" ] && allowed="$allowed,${lvl_stamp[$k]}"
            done
            : > "$nd/lv_$l.names"
            { cut_cell "$nd/g2v_sites.c" "${allowed#,}" "$nd/lv_$l.names.s"
              cut_cell "$nd/v/vsites.c" "${allowed#,}" "$nd/lv_$l.names.v"; } > "$nd/lv_$l.c"
            cat "$nd/lv_$l.names.s" "$nd/lv_$l.names.v" > "$nd/lv_$l.names" 2>/dev/null
            if ! grep -qE "__${lvl_stamp[$l]}(_b)?\$" "$nd/lv_$l.names"; then
                needskeep=1
                mismatch "level $l (stamp ${lvl_stamp[$l]}, needs '${lvl_needs[$l]}'): no G2 generator rendered a helper of stamp ${lvl_stamp[$l]} at $top, so the level cannot be compiled (the kit refuses it at the widest level's target?)"
                continue
            fi
            fl="$(enable "$host" "${floor[$host]}" "${lvl_needs[$l]}")" ||
                { mismatch "level $l: the check has no enable spelling for its needs '${lvl_needs[$l]}'"; continue; }
            # shellcheck disable=SC2086
            if "$GCC" -I "$g2d" -O2 -Wno-unused-function $fl -c -o /dev/null "$nd/lv_$l.c" >"$nd/lv_$l.log" 2>&1; then
                needsok=$((needsok + 1)); say "needs suffice: level $l (stamp ${lvl_stamp[$l]}) compiled at $fl"
            else
                needskeep=1
                mismatch "level $l (stamp ${lvl_stamp[$l]}, needs '${lvl_needs[$l]}'): its rendered text does not compile at $fl, so the needs are too weak for its intrinsics: $(diag_summary "$nd/lv_$l.log") (compiler output: $nd/lv_$l.log)"
            fi
        done
    fi
    if [ "$needskeep" = 1 ]; then rm -f "$nd/gen" "$nd/vgen"; say "needs-suffice scratch kept: $nd"; else rm -rf "$nd"; fi
fi
# rule 6: the floor applies to the host family UNCONDITIONALLY (a SKIP under a floor > 0 is a MISMATCH)
case "$host" in
    ""|MF_NFAMILY) ;;
    *) [ "$needsok" -ge "${NEEDS_FLOOR[$host]:-0}" ] ||
           mismatch "the needs-suffice control compiled $needsok levels of host family $host (floor ${NEEDS_FLOOR[$host]:-0})" ;;
esac

[ "$bad" = 0 ] && say "ok: ${#fams[@]} families, ${#tgts[@]} targets, $ran compared against $GCC -march, $skipped skipped (another family), host ${host:-none}, $cells host cells ($cskip skipped), level admission $admitted admitted + $refused refused against $GCC, features complete at $fcomp targets over $nv vocabulary tokens, needs suffice at $needsok levels ($needsskip skipped), $famskip host-family legs SKIPPED (rule 3)"
finish "$bad"
