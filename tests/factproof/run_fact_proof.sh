#!/usr/bin/env bash
# tests/factproof/run_fact_proof.sh -- [FACT-PROOF] `make test-factproof`: each fact pcrec states about a corpus pattern is
# proved for every text with `A&~CLAIM` (fact_proof.py's header: the method, the reds, what it cannot judge).
# Env: PCREC, FACTS_PCREC, JOBS (default: the cores this process may use), EVERY, ONLY.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PCREC="${PCREC:-$HERE/../../build/pcrec}"
exec python3 -I "$HERE/fact_proof.py" "$@"
