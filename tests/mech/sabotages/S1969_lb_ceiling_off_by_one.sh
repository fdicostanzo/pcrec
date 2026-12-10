# S1969 ([VLOOKBEHIND] stage 1, design §7 W9b) -- THE CEILING BOUNDARY, 65535/65536.
#
# RE-AIMED by lane vlbfix5 (2026-12-02). Stage 2 made the ceiling TWO sites:
# the judging walk's running sum (`lj_check`, `f->sum > LA_LOOKBEHIND_BRANCH_MAX`)
# STOPS the walk at 65536, and then `la_widths` -- this row's line -- is asked
# for the REASON. So this plant no longer flips acceptance: (?<=a{65535}b)x is
# still refused, now with "internal error: a lookbehind's walk stopped with no
# rule to report" in place of the ceiling sentence, and the W9b `perr` cell
# reads it as a pass (UNDETECTED on vlbbuild, vlbfix, vlbfix2 and vlbfix4).
# The planted line is still the live decision of the sentence; the witness is
# now the reject table's boundary row (tests/reject/run_reject_tests.sh,
# "(this one has 65536)"), measured with tools/review/plant.sh. The walk's
# site is S3780's row, with its own boundary witness.
SAB_ID="S1969-lb-ceiling-off-by-one"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="harness reject"
SAB_HARNESS_TARGET="tests/lookaround/lookbehind_variable_witness.rxt"
SAB_DESC='the width table'\''s 65535 ceiling admits 65536: the walk still stops there, and the refusal loses its sentence (internal error)'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbfix5 2026-12-02 (tools/review/plant.sh): (?<=a{65535}b)x refused with the internal error, not the ceiling sentence; the reject boundary row fails, the harness W9b cells pass. Earlier: PREDICTED (vlookbehind.md §7, lane vlbbuild): W9b red ((?<=a{65535}b)x and (?<=(?:a{1000}){66})x... the first compiles; libpcre2 err 187).'
SAB_COUNT=1
SAB_BEFORE='        if (hi > LA_LOOKBEHIND_BRANCH_MAX) return LBW_CEILING;'
SAB_AFTER='        if (hi > LA_LOOKBEHIND_BRANCH_MAX + 1) return LBW_CEILING;   /* SABOTAGE S1969 */'
