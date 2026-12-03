# S3780 ([VLOOKBEHIND] stage 2, lane vlbfix5) -- THE WALK'S CEILING STOP at the
# 65535/65536 boundary, S1969's other site. Stage 2's judging walk adds each
# item's `hi` to its branch frame's running sum and STOPS on the item that
# takes the sum past LA_LOOKBEHIND_BRANCH_MAX (`lj_check`), before it meets
# whatever follows; the width table (`la_widths`, S1969's line) then names
# the reason. With the stop one late, `(?<=a{65535}b(?<=c+))x` walks on into
# the inner lookbehind and is refused for the INNER's unbounded length @13
# instead of the outer's ceiling @0 (HAND-MEASURED by lane vlbfix5 2026-12-02,
# tools/review/plant.sh). At the boundary with nothing after it,
# `(?<=a{65535}b)x`, the plant is invisible by construction: the full walk
# ends and the width table refuses with the same sentence. Detector: the
# reject table's boundary row ("(this one has 65536) (pattern offset 0)").
SAB_ID="S3780-lb-walk-ceiling-off-by-one"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC='the judging walk'\''s running-sum ceiling stop admits 65536, so a later fault inside the lookbehind is reported in place of the ceiling'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbfix5 2026-12-02 (tools/review/plant.sh): (?<=a{65535}b(?<=c+))x refused "bounded length (this one is unbounded)" @13 instead of the ceiling sentence @0; (?<=a{65535}b)x and (?<=a{60000}b{6000}(?<=c+))x unchanged. Canonical figure owed from run_sabotage_matrix.sh S3780.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return f->sum > LA_LOOKBEHIND_BRANCH_MAX;'
SAB_AFTER='    return f->sum > LA_LOOKBEHIND_BRANCH_MAX + 1;   /* SABOTAGE S3780 */'
