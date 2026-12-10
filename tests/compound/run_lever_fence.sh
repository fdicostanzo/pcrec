#!/usr/bin/env bash
# tests/compound/run_lever_fence.sh -- [COMPOUND] G7, THE HARNESS LEVER'S
# FENCE (docs/design/compound.md §A.11, §E.3 G7; sabotage row CMP-17).
#
# The lever (`--harness=no-compound`, build/pcrec-harness only) force-declines
# the compound family. Hidden visibility does not fence the shipped static
# archive, so these three checks are the fence:
#   (a) `nm -g --defined-only build/libpcrec.a` lists EXACTLY ONE global
#       beginning with the reserved prefix (`pcrec_harness_`): the lever's
#       entry, and nothing else under it;
#   (b) no header under lib/ declares a name beginning with it;
#   (c) neither the option spelling (`--harness=`) nor the prefix appears in
#       the PUBLIC SURFACE a caller reads: docs/guide/, README*, examples/ and
#       lib/. In docs/spec/ (the contract, which must name a test-only lever
#       it lists) a mention is allowed only on a line carrying the
#       `harness-only` marker (a spec-side marker substring this check
#       itself requires; tests/registry/axes_registry_check.sh refuses the
#       lever on build/pcrec). tests/, scripts/, src/, cli/
#       and memfn/ are the harness's own side and OUT of scope: the fence
#       guards what a caller can learn of the lever, not where the harness
#       uses it, so a new test-only lever needs no allowlist row.
# Each check runs on the shipped inputs AND on a planted input that must
# FAIL it: a second global under the prefix, a lib/ declaration of it, and the
# lever's object removed (zero globals -- the lever demonstrably exists).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
LIB="$ROOT/build/libpcrec.a"
CC="${CC:-gcc}"
W="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-fence.XXXXXX")"
trap 'rm -rf "$W"' EXIT
PFX=pcrec_harness_
fails=0
pass() { echo "ok   $*"; }
fail() { echo "FAIL $*"; fails=$((fails + 1)); }

# (a) the globals of ARCHIVE under the prefix, one per line.
globals() { nm -g --defined-only "$1" 2>/dev/null | awk -v p="$PFX" '$2 ~ /^[A-Z]$/ && index($3, p) == 1 { print $3 }' | LC_ALL=C sort -u; }
# (b) the declarations of the prefix in the headers under DIR.
decls() { grep -rn "$PFX" "$1" --include='*.h' 2>/dev/null; }
# (c) the mentions under ROOT on the public surface: path:line text. No
# allowlist: the surface names none. A docs/spec line passes only with the
# `harness-only` marker.
mentions() {
    (cd "$1" && {
        grep -rnI -e '--harness=' -e "$PFX" docs/guide README* examples lib 2>/dev/null
        grep -rnI -e '--harness=' -e "$PFX" docs/spec 2>/dev/null | grep -v 'harness-only'
    })
}

[ -f "$LIB" ] || { echo "FAIL: $LIB is missing (run make)"; exit 1; }

g="$(globals "$LIB")"
n="$(printf '%s' "$g" | grep -c . || true)"
[ "$n" -eq 1 ] && pass "(a) exactly one global under $PFX: $g" ||
    fail "(a) $n globals under $PFX in libpcrec.a: $(echo $g)"
d="$(decls "$ROOT/lib")"
[ -z "$d" ] && pass "(b) no lib/ header declares $PFX" || fail "(b) lib/ declares it: $d"
m="$(mentions "$ROOT")"
[ -z "$m" ] && pass "(c) no unmarked mention of the lever on the public surface" ||
    fail "(c) the lever is mentioned on the public surface: $(echo "$m" | head -5)"

# controls: each planted input must fail its check
cp "$LIB" "$W/two.a"
printf 'int %sextra(void) { return 0; }\n' "$PFX" > "$W/extra.c"
"$CC" -c -o "$W/extra.o" "$W/extra.c" && ar rs "$W/two.a" "$W/extra.o" 2>/dev/null
[ "$(globals "$W/two.a" | grep -c .)" -eq 2 ] && pass "(a) control: a planted second global is seen" ||
    fail "(a) control: a planted second global under $PFX was not seen"
cp "$LIB" "$W/none.a"
member="$(ar t "$LIB" | while read -r o; do ar p "$LIB" "$o" > "$W/m.o"; nm -g --defined-only "$W/m.o" | grep -q " $PFX" && echo "$o"; done | head -1)"
if [ -n "$member" ]; then
    ar d "$W/none.a" "$member"
    [ "$(globals "$W/none.a" | grep -c . || true)" -eq 0 ] && pass "(a) control: the lever removed reads 0 globals (member $member)" ||
        fail "(a) control: the lever's member removed and a global remains"
else
    fail "(a) control: no archive member defines the lever"
fi
mkdir -p "$W/lib" && cp "$ROOT"/lib/*.h "$W/lib/" && printf 'int %scompile(void);\n' "$PFX" >> "$W/lib/pcrec.h"
[ -n "$(decls "$W/lib")" ] && pass "(b) control: a planted lib/ declaration is seen" ||
    fail "(b) control: a planted lib/ declaration was not seen"
mkdir -p "$W/tree/docs/spec" "$W/tree/docs/guide" "$W/tree/examples" "$W/tree/tests"
printf 'run pcrec --harness=no-compound
' > "$W/tree/docs/spec/x.md"
[ -n "$(mentions "$W/tree")" ] && pass "(c) control: a planted unmarked spec mention is seen" ||
    fail "(c) control: a planted spec mention was not seen"
printf 'run pcrec --harness=no-compound (harness-only)
' > "$W/tree/docs/spec/x.md"
[ -z "$(mentions "$W/tree")" ] && pass "(c) control: a harness-only marked spec line passes" ||
    fail "(c) control: a marked spec line was flagged"
printf 'run pcrec --harness=no-compound
' > "$W/tree/docs/guide/x.md"
[ -n "$(mentions "$W/tree")" ] && pass "(c) control: a planted unmarked docs/guide mention is seen" ||
    fail "(c) control: a planted docs/guide mention was not seen"
rm "$W/tree/docs/guide/x.md"
printf 'x --harness=no-compound
' > "$W/tree/tests/x.sh"
[ -z "$(mentions "$W/tree")" ] && pass "(c) control: a tests/ mention is out of scope" ||
    fail "(c) control: a tests/ mention was flagged"

[ "$fails" -eq 0 ] && echo "PASS: G7 lever fence (3 checks, 7 controls)" || echo "FAIL: G7 lever fence: $fails failures"
[ "$fails" -eq 0 ]
