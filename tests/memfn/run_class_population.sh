#!/usr/bin/env bash
# tests/memfn/run_class_population.sh -- the kit's deny rows (`pcrec --list-axes`,
# its `memfn` section = memfn/src/options.def) must equal the keys of
# tests/axes/memfn_arm.py's MEMFN_CLASS, in `make test` (`make test-memfn-rows`).
# Seconds, no corpus compile. Before this the same comparison ran only in the opt-in
# axes tier, so R-62's `byte-table` row went red in 17 cloud axes shards (r62axfix).
# Prints `checks passed:` / `checks failed:`; rc 1 on a failure.
set -u
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
if [ ! -x "$PCREC" ]; then
    echo "FAIL: $PCREC is absent: run make first"; echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi
. "$ROOT_DIR/tests/lib/timeout_bin.sh"   # [K37] every compiler call bounded
exec "$TIMEOUT_BIN" 300 python3 -I "$ROOT_DIR/tests/axes/memfn_arm.py" --pcrec "$PCREC" --root "$ROOT_DIR" --population-only
