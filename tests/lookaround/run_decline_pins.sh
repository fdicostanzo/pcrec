#!/usr/bin/env bash
# tests/lookaround/run_decline_pins.sh -- [TT-9] shim (r197 F12): the san
# manifest (tests/lib/san_scripts.txt) runs `bash SCRIPT`, so the decline
# pins ride `make ubsan`/`asan`/`san` through this. `make test-lookaround`
# calls the .py directly. Env: PCREC (its pcrec-harness sibling is used
# unless PCREC_HARNESS is set), PROCS.
exec python3 -I "$(dirname "$0")/run_decline_pins.py" "$@"
