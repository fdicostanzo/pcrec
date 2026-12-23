#!/usr/bin/env bash
# S5032 (lane smallfix) -- a run whose options declare no reach floor borrows the default engine's row.
SAB_ID='S5032-emit_sweep_borrows_reach_floor'
SAB_FILE='scripts/emit_sweep.py'
SAB_SUITES='emitsweep'
SAB_DESC='reach_of hands an undeclared --extra the default row of REACH_FLOORS, the borrow that read a clean --engine=dfa sweep red; scripts/tests/emit_sweep.py.test asserts no floor'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5032.'
SAB_REACH_POP='scripts/tests/emit_sweep.py.test|es\.reach_of\(|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    floors = REACH_FLOORS.get(tuple(run_extra))'
SAB_AFTER='    floors = REACH_FLOORS.get(tuple(run_extra), REACH_FLOORS[()])   # SABOTAGE S5032'
