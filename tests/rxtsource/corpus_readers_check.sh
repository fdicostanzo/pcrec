#!/usr/bin/env bash
# tests/rxtsource/corpus_readers_check.sh [ROOT] -- K257: no script but the shared reader (scripts/emit_sweep.py,
# `corpus_rows`) lists the corpus itself: its own loop over --list-source can drop a file pcrec cannot list without a word.
# The one owner of the list of scripts allowed to name the option; run by run_rxtsource_tests.sh (every `make test`) and by
# scripts/tests/emit_sweep.py.test. Exit 0 when the scripts found are exactly the list, else 1; one line either way.
# The list: the shared reader, the oracle's include lookup (a failure there keeps the file), three that test the option.
set -u
root=${1:-$(dirname "$0")/../..}
want='scripts/emit_sweep.py tests/cli/message_check.py tests/core/cli_alloc_check.py tests/harness/verify_rxt.py tests/subst/cli_option_census.py '
got=$(cd "$root" && grep -rlE "\"--list-source\"|'--list-source'" --include='*.py' scripts tests | LC_ALL=C sort | tr '\n' ' ')
[ "$got" = "$want" ] || { echo "scripts that run --list-source: $got (allowed: $want)"; exit 1; }
echo "no script but the shared reader lists the corpus itself"
