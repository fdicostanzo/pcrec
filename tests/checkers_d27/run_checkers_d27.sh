#!/usr/bin/env bash
# tests/checkers_d27/run_checkers_d27.sh -- `make test-checkers-d27`: the D27 blinded spec-first
# cells for [CHECKERS]' caller-visible promises (docs/design/checkers/checkers_d27_extract.md).
#
# Runs gen.py (~140k cells; every cell compares pcrec's artifact or refusal with libpcre2 or with
# the extract's stated engine/diagnostic) and fails if any cell does not hold, printing findings.tsv.
# Output (cells.tsv, findings.tsv, summary.txt) goes under the pcrec temp root, never the source tree.
#
# SKIPS LOUDLY without libpcre2-8 (lib.py dlopens libpcre2-8.so.0; the probe loads the same name), and
# when that library is not the version the cells were verified against (lib.ORACLE_VERSION, read from
# pcre2_config), like PC-3: a stranger's clone stays green and the skip lines say what stopped being checked.
#
# Exit codes of gen.py: 1 = cells not holding or a promise group below its committed cell-count floor
# (tests/checkers_d27/summary.txt; re-pin with `gen.py --record`), 2 = a HARNESS error (a unit raised; the
# findings name it), 124 = wall bound. Python runs with -I -B: nothing is written into the source tree.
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

export PYTHONDONTWRITEBYTECODE=1
if ! "$TIMEOUT_BIN" 30 python3 -I -B -c 'import ctypes; ctypes.CDLL("libpcre2-8.so.0")' 2>/dev/null; then
    echo "SKIP: checkers-d27: libpcre2-8.so.0 not loadable (the oracle for every answer cell)." >&2
    echo "SKIP: checkers-d27: the [CHECKERS] D27 promise cells (~140k) were NOT checked." >&2
    echo "checkers-d27: 0 cells checked (oracle: unavailable)"
    exit 0
fi
# the oracle's own version: the cells were verified against ONE libpcre2; another one is a different oracle
oracle_have="$("$TIMEOUT_BIN" 30 python3 -I -B -c 'import sys; sys.path.insert(0, sys.argv[1]); import lib; print(lib.oracle_version() or "unknown"); sys.exit(0 if lib.oracle_ok() else 3)' "$SCRIPT_DIR" 2>/dev/null)"
oracle_rc=$?
if [ "$oracle_rc" -ne 0 ]; then
    oracle_want="$("$TIMEOUT_BIN" 30 python3 -I -B -c 'import sys; sys.path.insert(0, sys.argv[1]); import lib; print(lib.ORACLE_VERSION)' "$SCRIPT_DIR" 2>/dev/null)"
    echo "SKIP: checkers-d27: libpcre2 is '${oracle_have:-unknown}', the cells were verified against ${oracle_want:-?}; the oracle differs." >&2
    echo "SKIP: checkers-d27: the [CHECKERS] D27 promise cells (~140k) were NOT checked." >&2
    echo "checkers-d27: 0 cells checked (oracle: version differs)"
    exit 0
fi
for f in "$BUILD/pcrec" "$BUILD/pcrec-harness"; do
    [ -x "$f" ] || { echo "FAIL: checkers-d27: $f missing (run make first)" >&2; exit 1; }
done

OUT="$(mktemp -d "${TMPDIR:-/var/tmp}/pcrec-checkers-d27.XXXXXX")" || exit 1
trap 'rm -rf "$OUT"' EXIT
mkdir -p "$OUT/work"
U2F_SCRATCH="$OUT/work" "$TIMEOUT_BIN" "$WALL" python3 -I -B "$SCRIPT_DIR/gen.py" "$BUILD" -j "$JOBS" --out "$OUT"
rc=$?
if [ "$rc" -ne 0 ]; then
    case "$rc" in
        1) why="cells not holding, or a promise group below its committed cell-count floor" ;;
        2) why="HARNESS ERROR: a unit raised (rows noted HARNESS below), not a compiler finding" ;;
        124) why="wall bound $WALL s" ;;
        *) why="unexpected" ;;
    esac
    echo "FAIL: checkers-d27: gen.py exit $rc ($why)" >&2
    if [ -f "$OUT/findings.tsv" ]; then
        echo "FAIL: checkers-d27: findings (first 60 rows; promise pattern flags subject from mode expected observed engine holds note):" >&2
        head -61 "$OUT/findings.tsv" >&2
        [ -f "$OUT/summary.txt" ] && cat "$OUT/summary.txt" >&2
    fi
    exit 1
fi
grep -a "^cells\|^TOTAL" "$OUT/summary.txt" | tail -n 1; grep -a "^# P9" "$OUT/summary.txt"
echo "checkers-d27: OK"
