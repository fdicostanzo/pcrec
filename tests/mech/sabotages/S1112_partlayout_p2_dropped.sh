#!/usr/bin/env bash
# S1112 ([ENTRY-TABLE] E1, lane e1; compound_entries.md §3.4 P2, §2.1 H1) --
# THE NOT-COPYABLE ROW IS DROPPED. P2 holds a body gcc can never copy (the
# label table of a `^` walk over a list of words) ahead of every control row; planted, a
# `compound:inline` request writes always_inline on split's F part and the
# artifact no longer compiles ("can never be copied"). Seen by the evaluator
# (the controlled artifact refuses to build) and the held fixtures.
# The evaluator sees it by its witness `split-list`, a list of words in a compound:
# its part has two callers. In a prefilter (`attempt-list`) the one caller's row P3
# answers in P2's place and nothing is copied, so that witness compiles.
SAB_ID="S1112-partlayout-p2-dropped"
SAB_FILE="src/gen/part_layout.c"
SAB_SUITES="partlayout"
SAB_DESC='row P2 never holds, so an inline control writes always_inline on a label-table body (a list of words: split'"'"'s F part, a prefilter) and the artifact does not compile'
SAB_DOC_FIGURE="MEASURED by lane e1fix 2026-10-18 (one mech row, solo, Linux dev box, at c572e9570): partlayout:7fail/41pass, DETECTED, against a clean 0fail/48pass. Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S1112."
SAB_EXPECT=COMPILE-CATCH   # [MECH-NOCOMPILE] designed: the header says the artifact or check compile fails
SAB_COUNT=1
SAB_REACH='"$PCREC" --features all --part-layout=prefilter:inline --emit-facts --pattern "^.*(error|warning|fatal|panic|timeout|refused|denied|failed)" | tr "\t" " "'
SAB_REACH_EXPECT='byte prefilter prefilter 1 R3 no P2 not-copyable as-emitted 0'
SAB_BEFORE='{ (void)pl; return !p->copyable; }'
SAB_AFTER='{ (void)pl; (void)p; return false; }   /* SABOTAGE S1112 */'
