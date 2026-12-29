# S5872 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A step whose target is remembered takes the origins of the step before it (the gate of design section 1).
# Meant for `(a*)(b*)` (tests/captures/finish_pops.py).
SAB_ID="S5872-finish-memo-hit-without-its-origins"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='a step whose target is remembered takes the origins of the step before it (the gate of design section 1)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5872"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(a*)(b*)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        sc->rec = *hit;\n        return *idtab_at(&sc->recs, *hit);'
SAB_AFTER='        return *idtab_at(&sc->recs, *hit);   /* SABOTAGE S5872 */'
