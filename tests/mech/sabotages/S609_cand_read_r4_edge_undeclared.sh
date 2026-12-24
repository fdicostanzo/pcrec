#!/usr/bin/env bash
# S609 ([START-TABLE] C6, lane stc67; docs/design/start_table.md §1.3, docs/dev/lanes/stc67_report.md) -- a SELECTION READ left undeclared: RETRY's read of NEXT (R4, `adaptive-dense` pricing the hybrid prefilter's scanned set through `pcrec_dfa_cand_ppm`) is dropped from the slot graph, keeping RETRY's BOUND read.
# Detector (arm candoracle): tests/codegen/run_cand_oracle.sh. Since C6 R4
# reads NEXT through `cand_read` (`dfa_cand_scan`/`dfa_pf_read`, reader
# RETRY), checked against `reads`. The `adaptive-dense` witness
# (`[a-z](?=[a-z][a-z])`, a VM hybrid whose byte-class prefilter the retry prices)
# aborts with `CANDORACLE undeclared-read RETRY NEXT`. The default build
# does not check the edge, so no artifact byte and no answer moves.
SAB_ID='S609-cand-read-r4-edge-undeclared'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='candoracle'
SAB_DESC='RETRY reads NEXT (R4, the adaptive-dense density) over an edge the slot graph no longer declares; the trace build read check must abort'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/stc67_report.md §2); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S609.'
# re-aimed by u3s2 ([CHECKERS] U3 step 2, 2026-12-08): the probe means the VM path, so it carries the
# `product` row's deny (a default no-op until the flip; under a simulated flip the undenied probe misses)
SAB_REACH='"$PCREC" -fno-long-lookaround-dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z](?=[a-z][a-z])" && grep -qF "#define RX_VM_RESEED \"adaptive-dense\"" "$REACH_TMP/o.c" && echo REACH-R4'
SAB_REACH_EXPECT='REACH-R4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                             .reads = { [CAND_SLOT_BOUND] = CAND_ON(CAND_ROUTE_VM),
                                        [CAND_SLOT_NEXT]  = CAND_ON(CAND_ROUTE_DFA) |
                                                            CAND_ON(CAND_ROUTE_ATTEMPT),
                                        /* [K249] R4'"'"'s'
SAB_AFTER='                             .reads = { [CAND_SLOT_BOUND] = CAND_ON(CAND_ROUTE_VM),   /* SABOTAGE S609 */
                                        /* [K249] R4'"'"'s'
# RE-AIMED 2026-12-24 (lane needbyte3, K249): RETRY gained its read of LOCATE, which the plant keeps. Intent unchanged.
# RE-AIMED 2026-12-01 (lane l2build, span_arms L2; reason restated by lane l2fix, review r140 RESEED-1):
# NOT NEEDED. The old witness `[a-z](?=the)` moved `RX_DFA_PREFILTER` `byte-class` -> `handoff` at L2 but
# kept `RX_VM_RESEED "adaptive-dense"`, the one stamp this reach reads; the new witness is equally good.
