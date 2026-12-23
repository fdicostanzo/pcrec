#!/usr/bin/env bash
# tests/core/run_alloc_tests.sh — [REVW.U] runs the allocation-failure
# INJECTOR's check (alloc_check.c) against an already-built INJECTED
# library.
#
# THIS SCRIPT DOES NOT BUILD THE INJECTED TREE ITSELF — that is `make
# alloc`'s job (Makefile: `ALLOC_DIR := build-alloc`,
# `$(MAKE) BUILD_DIR=$(ALLOC_DIR) CFLAGS="-O1 -g -include
# tests/core/alloc_inject.h" all`), and `tests/resource/run_resource_
# tests.sh`'s darwin-viable positive control (F6(b)) builds its OWN
# scratch injected tree in its own `$WORKDIR` and points `LIBPCREC` at
# that instead — two callers, one mechanism, never two build recipes.
#
# `alloc_check.c` itself is compiled through `unit_cc.sh`'s `unit_build`
# — same policy as every other unit-tier check — but deliberately WITHOUT
# `-include alloc_inject.h`: the check driver DEFINES the four
# `pcrec_inject_*` functions the injected LIBRARY calls, and if this
# file's own `malloc`/`realloc` calls were redirected too the injector
# would have nothing real left to delegate to.
#
# Usage: LIBPCREC=<path to an injected libpcrec.a> bash tests/core/run_alloc_tests.sh
# Env: LIBPCREC (default <root>/build-alloc/libpcrec.a — `make alloc`'s
#      own output), CC, KEEP=1, ALLOC_ARGS
#
# [K60MEAS] ALLOC_ARGS defaults to `--both`, so `make alloc` runs the
# SINGLE-SHOT sweep (what K60 was found with) and the SUSTAINED sweep
# (fail the Nth allocation and every one after it) and prints the
# comparison table. `tests/resource/run_resource_tests.sh`'s section 2b,
# which rides `make test`, builds and runs the same binary with NO
# arguments and is deliberately left on the single-shot sweep alone —
# its claim is K7's abort/signal outcome, which needs one sweep, and
# doubling a `make test` section for a claim it does not make would be
# paying for someone else's measurement.

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
# THIS DEFAULT MUST BE SET BEFORE unit_cc.sh IS SOURCED: that file's own
# `LIBPCREC="${LIBPCREC:-.../build/libpcrec.a}"` line only fires when the
# variable is UNSET, so setting it after sourcing would be a silent no-op
# once unit_cc.sh's own (wrong, plain-build) default had already won.
LIBPCREC="${LIBPCREC:-$ROOT_DIR/build-alloc/libpcrec.a}"
. "$ROOT_DIR/tests/lib/unit_cc.sh"   # [REVW.U L5-R0] unit_build; also cc_resolve.sh
KEEP="${KEEP:-0}"

if [ ! -f "$LIBPCREC" ]; then
    echo "alloc: $LIBPCREC not built — run 'make alloc' first (or point LIBPCREC at an injected build)" >&2
    exit 1
fi

WORKDIR="$(mktemp -d)"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "alloc: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

BIN="$WORKDIR/alloc_check"
# [ARENA-SCOPES] W7: the arena-window hook is this link's alone (alloc_check.c
# defines __wrap_pcrec_arena_alloc/_free; the resource arm links the same way)
if ! unit_build "$BIN" "$SCRIPT_DIR/alloc_check.c" -Wl,--wrap=pcrec_arena_alloc -Wl,--wrap=pcrec_arena_free -Wl,--wrap=pcrec_build_dfa; then
    echo "alloc: FAILED TO BUILD alloc_check.c" >&2
    exit 1
fi

OUT="$WORKDIR/alloc_check.out"
ALLOC_ARGS="${ALLOC_ARGS:---both}"
# Unquoted on purpose: ALLOC_ARGS is a word list of flags, not one argument.
# `2>&1` BEFORE the pipe, because alloc_check.c writes its PASS lines to
# stdout and its FAIL lines to stderr: without it the FAIL lines never reach
# "$OUT" and the failure message below counted them out of a file that
# structurally could not contain any, reporting "0 witness(es) misbehaved"
# on every red run (found while validating D105, 2026-09-18).
# shellcheck disable=SC2086
"$BIN" $ALLOC_ARGS 2>&1 | tee "$OUT"
bin_rc="${PIPESTATUS[0]}"   # a pipeline's own $? is tee's, never $BIN's
if [ "$bin_rc" -eq 0 ]; then
    ok "alloc_check: $(grep -c '^PASS' "$OUT") witness(es) — every forced allocation failure was diagnosed"
else
    bad "alloc_check: $(grep -c '^FAIL' "$OUT") witness(es) misbehaved — see above"
fi

# [K99] the command line's half: the same injector around cli/main.c
CLI="$WORKDIR/cli_alloc"
INC="-I$ROOT_DIR/lib -I$ROOT_DIR/src"
# shellcheck disable=SC2086
if "$CC" -O1 -g -std=gnu11 $INC -include "$SCRIPT_DIR/alloc_inject.h" -c -o "$CLI.main.o" "$ROOT_DIR/cli/main.c" &&
   "$CC" -O1 -g -std=gnu11 -o "$CLI" "$SCRIPT_DIR/cli_alloc_shim.c" "$CLI.main.o" "$LIBPCREC"; then
    if python3 -I "$SCRIPT_DIR/cli_alloc_check.py" "$CLI" "$WORKDIR"; then
        ok "cli_alloc_check: every forced allocation failure of the command line was diagnosed"
    else
        bad "cli_alloc_check — see above"
    fi
else
    bad "cli_alloc_check: the command line did not build against the injected library"
fi

echo
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ] || exit 1
