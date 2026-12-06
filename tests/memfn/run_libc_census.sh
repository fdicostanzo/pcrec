#!/usr/bin/env bash
# tests/memfn/run_libc_census.sh — C11, THE STAMPS' CENSUS ([MEMFN] R4a′;
# docs/design/memfn/integration.md §R4.3.3, §18.2; D147 addendum 10, Q53/Q55).
# `make test-memfn-stamps`.
#
# WHAT IT CHECKS: over a deterministic, corpus-wide sample of artifacts (five
# streams: default engine, --engine=vm, --emit-main, --trace, and every
# composition file's artifacts), every artifact carries both
# `<PREFIX>_MEMFN_FORMS` and `<PREFIX>_MEMFN_LIBC`; FORMS reads "none";
# every offset-skip/pre-check function is routed (R4e'.0b, D155: its loop
# under `<fn>__body`, `<fn>` a selector of one call per arm, no `#if` in a
# function that does work; tests/memfn/routing_shape.py); and
# the LIBC line's names EQUAL the libc functions the compiled object calls
# (`nm -u` of `-O0 -fno-builtin -c`, minus constant 1-8 byte `memcpy` loads).
# FORMS's identity clause compiles each pattern-stream artifact again at
# -fno-memfn-simd AND at -fmemfn-simd (both layers, R4c′ (e)), each byte-equal
# to the default; its movers half is printed UNREACHED (Q55). Details and
# the control's independence: libc_census.py's header.
#
# THE FLOORS are literals here (K35), not counts of anything the check reads:
# measured 2026-10-05 on the Mac (gcc-16) at lane memfnstamp's tip, rounded
# down by ~10%. A population that collapses (a stream that stops compiling,
# a sample that misses the idiom loads) is red, never a quiet pass.
#   measured: artifacts 918, dfa 353, vm 565, composition 51, none 344,
#   idiom 95, calls-memchr 529, calls-memcmp 48, calls-strlen 47,
#   calls-printf 44, calls-fprintf 96.
# R4e'.0b (lane r4e0b, 2026-10-09, Linux dev box, gcc 15.2) adds the ROUTING
# leg (routing_shape.py) and its population `funcs`, the offset-skip/pre-check
# functions seen: measured 188 (full) / 119 (--quick), floors ~90% (then; the
# current measures and floors are beside FLOORS below, 281 / 150 since R-47 U4).
# ic2fix triage (2026-10-28): composition 45 -> 38 (measured 43). A file build
# now compiles every target before writing any (cli.md §1.1.1¶4, review
# 2026-10-27-r1-ic2 F7), so the two rxtsource fixtures that carry a refused
# target (bench_altwide_0_2: an oversized target, compose_encoding_clash)
# write none of their targets (11 + 1 artifacts they wrote before).
# No corpus artifact calls `memcpy` with a non-constant length, so a
# dropped non-idiom `memcpy` is UNREACHED (integration.md §17.6, declared).
#
# Usage: bash tests/memfn/run_libc_census.sh [ROOT] [--quick]
#   ROOT defaults to the tree this script sits in; its build/pcrec is read.
#   --quick runs the default-engine stream alone, under its own floors (the
#   mech sabotage solos use it).
#   CC (default gcc) is the compiler of the control's compile.

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
quick=""
for a in "$@"; do
    case "$a" in
        --quick) quick=--quick ;;
        *) root="$(cd "$a" && pwd)" ;;
    esac
done

if [ -n "$quick" ]; then
    # measured: artifacts 533, dfa 293, vm 240, idiom 42, calls-memchr 305,
    # calls-memcmp 26
    # funcs 107 -> 150, AT the measure (lane bsu4fix, r78 C18WIRE-8, 2026-11-22): 144
    # offset-skip/pre-check functions (slack since the 107 was set, closed) + the 6 vector
    # span selectors of span_seed.rxt's default-stream sample
    FLOORS=(artifacts=480 dfa=260 vm=215 idiom=37 calls-memchr=275
            calls-memcmp=23 funcs=150)
else
    # D172 S3 (lane s3): funcs 169 -> 141, pinned AT the measure: the cover row
    # took the fixed-width patterns, whose search defines no offset-skip function
    FLOORS=(artifacts=820 dfa=310 vm=500 composition=38 none=300 idiom=80
            calls-memchr=470 calls-memcmp=40 calls-strlen=40 calls-printf=38
            calls-fprintf=85 funcs=281)
    # R-47 U4 (lane bsu4p): funcs 141 -> 281, pinned AT the measure: 275 offset-skip/pre-check
    # functions (BASE's own checker already read 275: slack since S3, closed) + 6 vector span
    # selectors (the `_mf<h>_vs<j>` name rule; span_seed.rxt's patterns in the default-stream
    # sample). Corrected by lane bsu4fix (r78 C18WIRE-4).
fi
fl=()
for f in "${FLOORS[@]}"; do fl+=(--floor "$f"); done

scratch="$(mktemp -d "${TMPDIR:-/var/tmp}/c11run.XXXXXX")"
# the kit's target table and its C text (target_text.py reads it): the ON
# artifact's own target text is set aside by the kit's declared spellings
if ! "${CC:-gcc}" -O2 -I "$root/memfn/include" -o "$scratch/simd_levels" \
        "$here/simd_levels.c" "$root/build/libpcrec.a" 2> "$scratch/cc.log"; then
    echo "FAIL: [c11-levels-build] the levels dumper did not build"; cat "$scratch/cc.log"
    echo "checks passed: 0"; echo "checks failed: 1"; rm -rf "$scratch"; exit 1
fi
TMPDIR="$scratch" python3 "$here/libc_census.py" --pcrec "$root/build/pcrec" \
    --tree "$root" --cc "${CC:-gcc}" --levels "$scratch/simd_levels" $quick "${fl[@]}"
rc=$?
rm -rf "$scratch"
if [ "$rc" -ne 0 ] && [ "$rc" -ne 1 ]; then
    echo "FAIL: libc_census.py exited $rc before reporting"
    echo "checks passed: 0"
    echo "checks failed: 1"
    exit 1
fi
exit "$rc"
