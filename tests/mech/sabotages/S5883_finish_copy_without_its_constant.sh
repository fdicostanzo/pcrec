# S5883 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- A copy from register to register forgets the offset of its target.
# Red on `(.(a.|a)){0,3}b` (tests/captures/finish_pops.py).
SAB_ID="S5883-finish-copy-without-its-constant"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a copy from register to register forgets the offset of its target'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5883"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(.(a.|a)){0,3}b" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='o[3] = q + v - p;'
SAB_AFTER='o[3] = q + v;   /* SABOTAGE S5883 */'
