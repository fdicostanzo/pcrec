#!/usr/bin/env bash
# S5333 (lane smallchecks) -- a corpus file the binary cannot list leaves the sweep's population silently.
SAB_ID='S5333-emit_sweep_drops_unlistable_file'
SAB_FILE='scripts/emit_sweep.py'
SAB_SUITES='emitsweep'
SAB_DESC='list_source_patterns answers no rows for a file --list-source refuses, so every block of it leaves the population and reads as a fallen tag floor'
SAB_REACH_POP='scripts/tests/emit_sweep.py.test|CANNOT LIST|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        raise SystemExit(f"emit_sweep: CANNOT LIST {rxt_file} with {pcrec_bin} (rc={rc}): "'
SAB_AFTER='        return []   # SABOTAGE S5333
        raise SystemExit(f"emit_sweep: CANNOT LIST {rxt_file} with {pcrec_bin} (rc={rc}): "'
