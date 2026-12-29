# S5861 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A state's ends all read what its end at the text's end reads (design plant `oneread`).
# Meant for `a(?:$()|)` (tests/captures/finish_pops.py).
SAB_ID="S5861-finish-one-reading-whatever-stands-at-E"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC=$'a state\'s ends all read what its end at the text\'s end reads (design plant `oneread`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5861"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "a(?:\$()|)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='b->read[c] = reading(g, s, d->catom[c], val);'
SAB_AFTER=$'b->read[c] = reading(g, s, reads(g, s, d->natoms + 1) ? d->natoms + 1   /* SABOTAGE S5861 */\n                                       : d->catom[c], val);'
