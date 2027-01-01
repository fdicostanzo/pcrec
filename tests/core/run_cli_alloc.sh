#!/usr/bin/env bash
# tests/core/run_cli_alloc.sh -- [K99] builds the command line around the
# allocation-failure injector and runs cli_alloc_check.py on it. Two callers:
# run_alloc_tests.sh (`make test-alloc`) and tests/resource Section 2b, the
# sabotage matrix's `resource` arm.
#
# Usage: LIBPCREC=<path to an injected libpcrec.a> bash tests/core/run_cli_alloc.sh
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
: "${LIBPCREC:?an injected libpcrec.a}"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
trap 'rm -rf "$WORKDIR"' EXIT
CLI="$WORKDIR/cli_alloc"
if ! "$CC" -O1 -g -std=gnu11 "-I$ROOT_DIR/lib" "-I$ROOT_DIR/src" -include "$SCRIPT_DIR/alloc_inject.h" \
        -c -o "$CLI.main.o" "$ROOT_DIR/cli/main.c" ||
   ! "$CC" -O1 -g -std=gnu11 -o "$CLI" "$SCRIPT_DIR/cli_alloc_shim.c" "$CLI.main.o" "$LIBPCREC"; then
    echo "FAIL: cli alloc: the command line did not build against the injected library"
    exit 1
fi
python3 -I "$SCRIPT_DIR/cli_alloc_check.py" "$CLI" "$WORKDIR"
