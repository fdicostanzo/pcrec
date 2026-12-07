#!/usr/bin/env bash
# tests/checkers_d27/run_checkers_d27.sh -- `make test-checkers-d27`: the D27 blinded spec-first
# cells for [CHECKERS]' caller-visible promises (docs/design/checkers_d27_extract.md).
#
# Runs gen.py (~140k cells; every cell compares pcrec's artifact or refusal with libpcre2 or with
# the extract's stated engine/diagnostic) and fails if any cell does not hold, printing findings.tsv.
# Output (cells.tsv, findings.tsv, summary.txt) goes under the pcrec temp root, never the source tree.
#
# SKIPS LOUDLY without libpcre2-8 (lib.py dlopens libpcre2-8.so.0; the probe loads the same name),
# like PC-3: a stranger's clone stays green and the skip lines say what stopped being checked.
#
# Env: PCREC_BUILD (default build), PROCS (workers; default tests/lib/procs_default.sh),
#   CHECKERS_D27_WALL (wall bound in seconds, default 3600).
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/scripts/tmpdir.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
. "$ROOT_DIR/tests/lib/procs_default.sh"
BUILD="${PCREC_BUILD:-$ROOT_DIR/build}"
JOBS="${PROCS:-$PROCS_DEFAULT}"
WALL="${CHECKERS_D27_WALL:-3600}"

if ! "$TIMEOUT_BIN" 30 python3 -I -c 'import ctypes; ctypes.CDLL("libpcre2-8.so.0")' 2>/dev/null; then
    echo "SKIP: checkers-d27: libpcre2-8.so.0 not loadable (the oracle for every answer cell)." >&2
    echo "SKIP: checkers-d27: the [CHECKERS] D27 promise cells (~140k) were NOT checked." >&2
    echo "checkers-d27: 0 cells checked (oracle: unavailable)"
    exit 0
fi
for f in "$BUILD/pcrec" "$BUILD/pcrec-harness"; do
    [ -x "$f" ] || { echo "FAIL: checkers-d27: $f missing (run make first)" >&2; exit 1; }
done

OUT="$(mktemp -d "${TMPDIR:-/var/tmp}/pcrec-checkers-d27.XXXXXX")" || exit 1
trap 'rm -rf "$OUT"' EXIT
mkdir -p "$OUT/work"
U2F_SCRATCH="$OUT/work" "$TIMEOUT_BIN" "$WALL" python3 -I "$SCRIPT_DIR/gen.py" "$BUILD" -j "$JOBS" --out "$OUT"
rc=$?
if [ "$rc" -ne 0 ]; then
    echo "FAIL: checkers-d27: gen.py exit $rc (1 = cells not holding; 124 = wall bound $WALL s)" >&2
    if [ -f "$OUT/findings.tsv" ]; then
        echo "FAIL: checkers-d27: findings (first 60 rows; promise pattern flags subject from mode expected observed engine holds note):" >&2
        head -61 "$OUT/findings.tsv" >&2
        [ -f "$OUT/summary.txt" ] && cat "$OUT/summary.txt" >&2
    fi
    exit 1
fi
cat "$OUT/summary.txt" | tail -1
echo "checkers-d27: OK"
