# S1981 ([VLOOKBEHIND] review r4 F1) -- THE REFUSAL TIER OF A MATCH-TIME LENGTH.
# A lookbehind holding a backreference or a variable is pcrec's capability
# limit (shape 5, "not implemented"); libpcre2 accepts `(a)(?<=\1)x`. Planted,
# the rule never asks `pcrec_cwmax_static`, so every such lookbehind reads
# "unbounded" again: true refusal, false fact about PCRE2.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored to la_widths' order-4 test on the lookbehind entry's hs
# (pcrec_cwmax_static folded into it, §6.2.1). Its (a)(?<=\1)x row compiles
# now; the reach falls to the variable row (its length known only when
# matching), which the plant refuses as unbounded instead of not implemented.
SAB_ID="S1981-lb-backref-reads-unbounded"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC='a lookbehind whose length is known only when matching (a variable or a consuming callout, directly or through a backreference or a call) is refused as unbounded (shape 7) instead of not implemented (shape 5)'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 at the stage-2 re-anchor (tools/review/plant.sh, then the harness target or the witness on the planted compiler): (?<=${v})x prints the unbounded sentence @0 (clean: the not-implemented sentence @0). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_lbw_hs(br[i], tab) >= PCREC_W_UNBOUNDED) {'
SAB_AFTER='        if (pcrec_lbw_hs(br[i], tab) >= PCREC_W_UNBOUNDED || pcrec_lbw_hi(br[i], tab) >= PCREC_W_UNBOUNDED) {   /* SABOTAGE S1981 */'
