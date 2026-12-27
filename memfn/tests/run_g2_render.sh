#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (R-64 U1, lane r64u1).
#
# memfn/tests/run_g2_render.sh -- THE RENDER DIFF's runner (walk_vector.md
# §9.1's Check, R-64 U1): renders REF and TREE with g2_gen_render.sh and
# diffs the two renderings (the generator binaries aside).
#   run_g2_render.sh REF TREE          PASS iff the diff is EMPTY (0 bytes)
#   run_g2_render.sh --reach REF TREE  TREE is REF's planted copy
#       (g2_render_plant.py): PASS iff the diff names files of all four
#       members (any-, simd-, mfind-, v/) and none of a generic-target
#       directory or a default-target V file (where no level renders)
# REF and TREE are BUILT trees (build/libpcrec.a, build/pcrec); the
# reference is typically a `git archive` of the parent commit, built.
# Writes only RENDER_OUT (default $PCREC_TMPDIR/scratch/render/, under
# scripts/tmpdir.sh's root; a lane sets its own scratch/<lane>/ dir).
# Last line: `g2-render: DONE rc=N` (PASS 0, FAIL 1, usage/setup 2; a side
# whose renderer failed or rendered under RENDER_FILES_FLOOR files is setup).
# Hosted by `make test-memfn-render RENDER_REF=<built tree>` (opt-in; a run
# without RENDER_REF prints SKIP). Env: CC (tests/lib/cc_resolve.sh's),
# RENDER_OUT.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
reach=0
[ "${1:-}" = --reach ] && { reach=1; shift; }
[ $# -eq 2 ] || { echo "usage: run_g2_render.sh [--reach] REF TREE"; echo "g2-render: DONE rc=2"; exit 2; }
ref="$(cd "$1" && pwd)"; tree="$(cd "$2" && pwd)"
for t in "$ref" "$tree"; do
    [ -f "$t/build/libpcrec.a" ] && [ -x "$t/build/pcrec" ] \
        || { echo "g2-render: $t is not built"; echo "g2-render: DONE rc=2"; exit 2; }
done
root="${RENDER_OUT:-${PCREC_TMPDIR:-/var/tmp/pcrec-$(id -un)}/scratch/render}"
mkdir -p "$root"
out="$(mktemp -d "$root/run.XXXXXX")"
# Each side must render in full before its diff means anything (r391
# CHECKS-1/PAR-1/PAR-2): the renderer's rc is read (a unit failing on BOTH
# trees left an empty diff), its file count is held to RENDER_FILES_FLOOR
# (this literal, sharing no source with the renderer: K35), and a file on one
# side only counts as moved.
RENDER_FILES_FLOOR=96
set -o pipefail
setup=0
for side in ref tree; do
    if [ $side = ref ]; then t="$ref"; else t="$tree"; fi
    bash "$here/g2_gen_render.sh" "$t" "$out/$side" | sed "s/^/$side: /"
    src=$?
    [ $src = 0 ] || { echo "g2-render: the $side rendering failed (rc $src; its unit lines above)"; setup=1; }
    nf=$(find "$out/$side" -type f ! -path "$out/$side/bin/*" | wc -l | tr -d ' ')
    [ "$nf" -ge $RENDER_FILES_FLOOR ] \
        || { echo "g2-render: the $side rendering has $nf file(s), under the floor $RENDER_FILES_FLOOR"; setup=1; }
done
set +o pipefail
if [ $setup = 1 ]; then echo "FAIL: a side did not render in full"; echo "g2-render: DONE rc=2"; exit 2; fi
diff -r -x bin "$out/ref" "$out/tree" > "$out/render.diff"
moved="$(diff -rq -x bin "$out/ref" "$out/tree" | sed -nE \
    -e "s#^Files $out/ref/([^ ]*) and .*#\1#p" \
    -e "s#^Only in $out/(ref|tree): (.*)#\2 (only in \1)#p" \
    -e "s#^Only in $out/(ref|tree)/([^:]*): (.*)#\2/\3 (only in \1)#p")"
n=$(printf '%s\n' "$moved" | grep -c .)
echo "g2-render: $n file(s) differ, diff $(wc -l < "$out/render.diff" | tr -d ' ') line(s): $out/render.diff"
rc=0
if [ $reach = 0 ]; then
    [ "$n" = 0 ] && echo "PASS: 0 bytes moved" || { printf '%s\n' "$moved" | head -20; echo "FAIL: bytes moved"; rc=1; }
else
    for m in any- simd- mfind- v/; do
        c=$(printf '%s\n' "$moved" | grep -c "^$m")
        echo "reach $m files=$c"
        [ "$c" -gt 0 ] || { echo "FAIL: the plant did not reach $m"; rc=1; }
    done
    stray=$(printf '%s\n' "$moved" | grep -E -e '-generic' -e '^v/w[0-9]+-default\.' | head -5)
    [ -z "$stray" ] || { echo "FAIL: a target with no level moved: $stray"; rc=1; }
    [ $rc = 0 ] && echo "PASS: the plant reaches all four members, and no level-less target"
fi
echo "g2-render: DONE rc=$rc"
exit $rc
