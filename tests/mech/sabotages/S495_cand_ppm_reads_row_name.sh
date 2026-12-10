#!/usr/bin/env bash
# S495 ([START-SET] stage 0, K84; docs/design/startset.md §6.3) --
# `pcrec_dfa_cand_ppm` CLASSIFIES THE SELECTED PREFILTER ROW BY ITS NAME again,
# the K84 shape the stage-0 fix removed: the byte-class rows are recognised by
# `strcmp` on two names rather than by `DfaPf.scan`, so a new SET-scanning row
# with any other name would be priced at 1,000,000 ppm.
#
# Detector at stage 0: tests/codegen/run_cand_rows.sh's
# [cand-no-name-strcmp], the structural check this row exists to prove. It is
# ANSWER-INVISIBLE today and will stay answer-invisible on every existing row
# (the plant reads the same two names the field now encodes), so the corpus
# arm is not named. Stage 3 adds the answer-level detector the design names
# (the hybrid re-seed row stamp on the aws hybrid mover), once a SET row with
# another name exists to mis-price.
SAB_ID="S495-cand-ppm-reads-row-name"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="candrows dfahatstruct"
SAB_DESC="pcrec_dfa_cand_ppm recognises a byte-class row by strcmp on its NAME again (K84 regression), so a SET-scanning row with any other name is priced at 1,000,000 ppm"
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/ssbuild01_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S495."
# [MECH-REACH] the planted line is reached: a VM hybrid whose prefilter is a
# byte-class row prices its adaptive re-seed through the SET arm.
# re-aimed by u3s2 ([CHECKERS] U3 step 2, 2026-12-08): the probe means the VM path, so it carries the
# `product` row's deny (a default no-op until the flip; under a simulated flip the undenied probe misses)
SAB_REACH='"$PCREC" -fno-long-lookaround-dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''[a-z](?=[a-z][a-z])'\'' && grep -q '\''^#define RX_VM_RESEED "adaptive-dense"'\'' "$REACH_TMP/o.c" && grep -q '\''^#define RX_DFA_PREFILTER "byte-class"'\'' "$REACH_TMP/o.c" && echo REACH-HYBRID-RESEED'
SAB_REACH_EXPECT="REACH-HYBRID-RESEED"
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2026-10-07 (lane stc3, [START-TABLE] C3): the row is a
# `cand_rows[]` NEXT row since C3 and its scan kind is its payload's
# (`pf->u.pf.scan`, was `DfaPf.scan`); the plant is unchanged (the two
# byte-class rows recognised by `strcmp` on their identity, which C3 kept).
# RE-AIMED 2026-10-16 (lane fdb2, R17-b' B2, PR-9): R4 reads the memfn kit's
# CLASS of the start-search site (mf_ask), not the row, so the plant re-reads
# the row it no longer needs and classifies it by NAME: the K84 shape at the
# reader's new site; the detector ([cand-no-name-strcmp]) is unchanged.
SAB_BEFORE='        if (!cs.asked || !cs.cls.exists || cand_route_of(cx) == CAND_ROUTE_ATTEMPT)
            return 1000000u;'
SAB_AFTER='        UnanchStart s495_us;
        unanch_start(cx, &s495_us);
        if (!cs.asked || !cs.cls.exists || cand_route_of(cx) == CAND_ROUTE_ATTEMPT ||
            (strcmp(dfa_pf_read(cx, CAND_SLOT_RETRY, &s495_us)->c.name, "byte-class") &&
             strcmp(dfa_pf_read(cx, CAND_SLOT_RETRY, &s495_us)->c.name, "byte-class-bounded")))   /* SABOTAGE S495 */
            return 1000000u;'
# RE-AIMED 2026-12-01 (lane l2build, span_arms L2; reason restated by lane l2fix, review r140 RESEED-1):
# the old witness `[a-z](?=the)` moved ONE stamp this reach reads: L2 lists `[a-z]the`, so
# `RX_DFA_PREFILTER` moved `byte-class` -> `handoff` (`RX_VM_RESEED` stayed `adaptive-dense`). The re-aim
# was needed; `[a-z](?=[a-z][a-z])` (a body under the run floor) keeps the byte-class hybrid.
