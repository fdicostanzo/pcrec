#!/usr/bin/env bash
# S746 ([OPT-REVEND] L0, lane lfl0; docs/design/locate_finish.md rev 2.1 §5 L0; docs/dev/lanes/lfl0_report.md) -- the lowering's `A_LOOK` arm stops recording its erasure (LR-G3): a lookaround-bearing hybrid's prefilter reads EXACT, `Vm.mrl_win` arms the window ceiling over a superset's span end, and the 16 qualifying shapes of lookaround_design.md §5.5 lose matches. S140 is the same hazard at the READER (`pcrec_vm_prefilter_window` ignores the record's look member); this row is the WRITER.
# Detector: the corpus harness on tests/lookaround/prefilter.rxt (S140's detector). MEASURED by plant at landing: 6 of 53 cases fail. The census's C7 reads 478 disagreements.
# [CHECKERS] U1 re-check (review r143 F9, by hand): at U1 the plant moves 1 prefilter.rxt pattern, 4 cells (`((?:a(?*!q)|aq)(?:xy){0,4}q)`: nomatch vs match); the 6-of-53 figure above is the landing's. S1640 (the kind row's ERASE cell) was RETIRED at U1: nothing reads that cell for A_LOOK any more, and its re-aim onto `pcrec_look_erased` planted this row's mutation a second time.
# [INLINE-C] stage 1a (lane ic1a, 2026-10-26) RE-AIMED: the arm now reads the
# per-kind attribute row (src/core/kindrow.def); the anchor follows the arm's
# new text and the plant is unchanged in meaning: the arm now lowers through frag_row; the plant lowers to the epsilon without recording (S1640 flips the row instead)
# [CHECKERS] U1 (checkers.md §2.1, READYU1-4): the arm is `nfa_look`, recording its lowering row's derived erase (`pcrec_look_erased`); the anchor follows it.
SAB_ID='S746-look-erasure-unrecorded'
SAB_FILE='src/ir/nfa.c'
SAB_SUITES='harness'
SAB_DESC='the A_LOOK arm stops recording its erasure: lookaround hybrids read exact and mrl_win prunes to a superset'\''s window end'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/lfl0_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S746.'
SAB_HARNESS_TARGET='tests/lookaround/prefilter.rxt'
# re-aimed by u3s2 ([CHECKERS] U3 step 2, 2026-12-08): the probe means the VM path, so it carries the
# `product` row's deny (a default no-op until the flip; under a simulated flip the undenied probe misses)
SAB_REACH='"$PCREC" -fno-long-lookaround-dfa --features all -p rx -o "$REACH_TMP/o.c" --pattern "\\w{1,2}(?:(?=)|)$" && grep -qF "#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && echo REACH-LOOK-HYBRID'
SAB_REACH_EXPECT='REACH-LOOK-HYBRID'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    b->nfa->erased |= er;'
SAB_AFTER='    /* SABOTAGE S746: the erasure is not recorded */'
