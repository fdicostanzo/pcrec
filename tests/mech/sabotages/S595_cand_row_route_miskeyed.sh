#!/usr/bin/env bash
# S595 ([START-TABLE] C2, lane stc2; docs/design/start_table.md §3.3 item 6, docs/dev/lanes/stc2_report.md) -- a route mis-key: N12 pred-memchr is routed on the DFA route instead of the ATTEMPT route, so the ATTEMPT walk falls to none where attempt_cand takes the predecessor-byte memchr.
# Detector (arm candoracle): tests/codegen/run_cand_oracle.sh, the both-walks
# oracle over named witnesses. cand_rows[] has no reader in a default build
# until C3, so no artifact byte and no answer moves: the corpus arm is not
# named, by design.
# RE-HOMED 2026-10-07 (lane stc3, [START-TABLE] C3; stc2_report.md §4 item 9):
# since C3 N12's four readers ask `cand_select(NEXT)` on CAND_ROUTE_ATTEMPT
# (`attempt_next_of`), so under the plant the ATTEMPT walk decides `none` and
# the predecessor-byte memchr is no longer emitted (the artifact moves). The
# detector is the same arm's hit counter: `pred-memchr`'s witness no longer
# reaches its row. Anchor unchanged (count 1).
SAB_ID='S595-cand-row-route-miskeyed'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='candoracle'
SAB_DESC='a route mis-key: N12 pred-memchr is routed on the DFA route instead of the ATTEMPT route, so the ATTEMPT walk falls to none where attempt_cand takes the predecessor-byte memchr'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/stc2_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S595.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      SAYS_NEXT(PF_SCAN_BYTE), .routes = CR_ATTEMPT, .tok = "pred-memchr",'
SAB_AFTER='      SAYS_NEXT(PF_SCAN_BYTE), .routes = CR_DFA, .tok = "pred-memchr",   /* SABOTAGE S595 */'
