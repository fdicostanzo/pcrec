# S3711 — [VLOOKBEHIND] stage 2's sabotage SV20 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: the zero-width doubling chain at k = 2000 does not finish
# Detector: gate 10 (a) (run_lookaround_diff.sh §8(c)): its timeout is the red
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3711-lb-clean-test-removed"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround"
SAB_DESC='the CLEAN test removed: every group is entered at every reference (rev 5.2'\''s walk), exponential on a doubling chain'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV20): the zero-width doubling chain at k = 2000 does not finish. Detector: gate 10 (a) (run_lookaround_diff.sh §8(c)): its timeout is the red. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): not hand-measured (the red is a timeout of gate 10 (a)); the matrix measures it. Canonical figure owed from run_sabotage_matrix.sh S3711.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (j->clean[rid])
        return lj_check(j, &j->fr[j->nfr - 1], item) ? JS_FAULT : JS_NONE;'
SAB_AFTER='    /* SABOTAGE S3711: the CLEAN test removed */'
