#!/usr/bin/env bash
# S4463 -- [CHECKERS] U3 step 3d-A SYNC-PRIME (lane u3ba, 2026-12-09; design S-NEW-2): the walk resumes after the latest synchronizing byte from ROW 0, not from that class's row
# Detector: tests/lookaround/product_walk.rxt under run_product_emit.sh's levers: `(?<=ab)c` on "xxabc" from 0 -> libpcre2 `4 5` (the class of `a` synchronizes to a row that is not row 0; from row 0 the `b` loses the look-behind: nomatch).
# REACH: the witness's forward priming table is `prime=sync` on PCREC_DFA_BUILD_TRACE and its artifact calls the one walk at the handoff.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4463
SAB_ID='S4463-prime-sync-row-zero'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='SYNC-PRIME restarts the walk at row 0 after the synchronizing byte (3d-A, S-NEW-2)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4463.'
SAB_REACH='PCREC_DFA_BUILD_TRACE=1 "$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features lookaround -o r.c --pattern "(?<=ab)c" 2>&1 | grep "site=priming-forward" | grep -o "prime=sync"; grep -o "rx_prime_fwd(subject, subject_length, handoff_position)" r.c'
SAB_REACH_EXPECT='prime=sync
rx_prime_fwd(subject, subject_length, handoff_position)'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pcrec_sb_printf(c, "    if (position > low) row = %s[subject[position - 1]] - 1u;\n",'
SAB_AFTER='        pcrec_sb_printf(c, "    if (position > low) row = 0u * %s[subject[position - 1]];\n",   /* SABOTAGE S4463 */'
