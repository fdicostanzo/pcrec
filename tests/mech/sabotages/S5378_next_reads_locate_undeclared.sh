#!/usr/bin/env bash
# S5378 (K249, lane needbyte3) -- NEXT'S READ OF LOCATE LEFT UNDECLARED. NEXT's `handoff-reentry` reads
# the landmark's K off the pre-check's site, whose spans depend on the body's locator (`req_walk_set`).
# Detector (arm candoracle): tests/codegen/run_cand_oracle.sh, whose trace build aborts
# (`CANDORACLE undeclared-read NEXT LOCATE`). The default build does not check the edge, so no
# artifact byte and no answer moves.
SAB_ID='S5378-next_reads_locate_undeclared'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='candoracle'
SAB_DESC='NEXT reads LOCATE (the handoff re-entry asking for the landmark K) over an edge the slot graph no longer declares'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5378.'
SAB_REACH='"$PCREC" --memfn=no-window-search --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]{2,6}ing" && grep -q "define RX_DFA_PREFILTER \"handoff\"" "$REACH_TMP/o.c" && echo REACH-S5378'
SAB_REACH_EXPECT='REACH-S5378'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                                        [CAND_SLOT_LOCATE] = CAND_ON(CAND_ROUTE_DFA) },
                             .under = { [CAND_SLOT_NEXT] = PCREC_NO_REQ_HANDOFF },
                             .by = { [CAND_SLOT_FIRST] = PCREC_NO_REQ_HANDOFF,'
SAB_AFTER='                                        /* SABOTAGE S5378 */ },
                             .under = { [CAND_SLOT_NEXT] = PCREC_NO_REQ_HANDOFF },
                             .by = { [CAND_SLOT_FIRST] = PCREC_NO_REQ_HANDOFF,'
