#!/usr/bin/env bash
# S701 ([MEMFN] RQ-3, lane rq3, 2026-10-09; re-aimed by lane ledgerfix, 2026-12-22, K196) -- the size stop counts SIMD-guarded bytes.
#
# WHAT IT BREAKS. No emitted-size limit counts guarded text, so a stop that does ends an attempt the limits admit: a
# pattern that ships is refused, or the ladder moves its K. The property lived in the ladder's scratch abort (sb.c)
# until K196 made the stop a floor asked at each statement.
#
# WHERE IT IS SEEN. tests/memfn/simd_guarded_check.py: a witness artifact's guarded blocks (3.24 MB) are past three
# times each limit, so every VM witness is refused ("rc differs: plain 0, witness 1").
SAB_ID="S701-size-stop-counts-guarded"
SAB_FILE="src/gen/vm_stmt.c"
SAB_SUITES="simdguarded"
SAB_DESC='the size stop counts the bytes inside SIMD guards, so an attempt stops on text no limit counts'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S701."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    size_t less = z.prose + (b->simd_size.total - simd0->total);'
SAB_AFTER='    size_t less = z.prose;   (void)simd0;   /* SABOTAGE S701 */'
