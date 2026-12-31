#!/usr/bin/env bash
# tests/mixed/run_mixed_tests.sh -- [FEATURE-MIX] `make test-mixed`: the shared set of patterns that mix the features is
# current, and reaches each of its readers with every kind it holds (mixed_check.py's header has the readers and the reds).
# Env: PCREC, CC, GENCFLAGS (the harness's), JOBS (default: the cores this process may use).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PCREC="${PCREC:-$HERE/../../build/pcrec}"
exec python3 -I "$HERE/mixed_check.py" "$@"
