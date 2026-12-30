#!/usr/bin/env bash
# S5983 -- R-64 U3 (r424 CHECKS-2 (i)): rows_check's GRANT_OPEN hold (the kit's R-2: walk-vector-q16's m1max-p class DECLARED, NOT GRANTED) reads no line as past CANDIDATE, so a lifted q16 acceptance line would pass. Net: memfnrows, the hold's in-script control (`GRANT_OPEN control: walk-vector-q16 at q16 with a line lifted to ACCEPTED is NOT refused by the hold`).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5983-rows-grant-open-hold-blind'
SAB_FILE='tests/memfn/rows_check.py'
SAB_SUITES='memfnrows'
SAB_DESC='the GRANT_OPEN hold compares each line'"'"'s state with itself, so no line is ever past CANDIDATE'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5983. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
SAB_REACH='if grep -qF "GRANT_OPEN = {(\"walk-vector-q16\", \"q16\"): \"vector-loop-mac-verdict\"}" "$(dirname "$PCREC")/../tests/memfn/rows_check.py"; then echo HOLD-DECLARED; else echo NO-HOLD; fi'
SAB_REACH_EXPECT='HOLD-DECLARED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        past = sorted({c[3] for c in acc if c[0] == r and c[1] == l and c[3] != "CANDIDATE"})'
SAB_AFTER='        past = sorted({c[3] for c in acc if c[0] == r and c[1] == l and c[3] != c[3]})   # SABOTAGE S5983'
