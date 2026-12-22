#!/usr/bin/env bash
# S4766 ([K192], lane k192fix) -- A STALE MEMORY BELIEVED, the WRONG ANSWER
# row: once the scan has passed the byte's kept position the search answers no
# match without asking for a later occurrence. tests/litscan/gates.rxt puts a
# further gate byte and a match after a passed one (arm harness): each of its
# nine blocks reds alone (docs/dev/lanes/k192fix2_report.md, F1).
SAB_ID='S4766-kept-gate-stale-believed'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/litscan/gates.rxt'
SAB_DESC='a kept gate position the scan has passed answers no match without being asked again'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k192fix_report.md, Tests); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4766.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?<=ab)ab[a-z]*q" && grep -q "if (gate_113_position < scan_position)" "$REACH_TMP/o.c" && echo REACH-KEPT-GATE'
SAB_REACH_EXPECT='REACH-KEPT-GATE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pcrec_memfn_use(cx, g->handle, &h, c);
        if (!decl) pcrec_sb_printf(c, "%s}\n", indent);'
SAB_AFTER='        if (decl) pcrec_memfn_use(cx, g->handle, &h, c);
        else pcrec_sb_printf(c, "%s" REQ_ON_MISS "\n", in);   /* SABOTAGE S4766 */
        if (!decl) pcrec_sb_printf(c, "%s}\n", indent);'
