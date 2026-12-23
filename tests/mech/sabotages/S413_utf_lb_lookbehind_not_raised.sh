# S413 — [UTF-VALID] A PARSE-TIME LOOKBEHIND STOPS RAISING LB
# (src/parse/mod_lookaround.c, `lj_walk`'s JF_LOOK arm, parse timing): a call-free
# lookbehind's width table is settled but never raised into `Ctx.lb_max`,
# so `(?<=..)b` steps back 0 characters instead of PCRE2's 2. The check then
# starts AT startpos and misses an ill-formed byte in the lookbehind's
# window: `(?<=..)b` on `\xffab` from 2 answers where libpcre2 10.46 refuses
# at 0. (One-character lookbehinds, which T3 turns into a context node, and
# deferred ones raise LB elsewhere and are unaffected — which is why this is
# the construct's own site and not a shared one.)
#
# WHAT SEES IT: tests/utfcheck's LB table (rx_VALID_LB vs
# PCRE2_INFO_MAXLOOKBEHIND per pattern) and the `lb` set's refuse/answer
# pairs at startpos LB and LB + 1.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move"): re-anchored (review r124 V3-7): the one remaining raise is at the end
# of the judging walk (lj_walk's JF_LOOK arm), at parse and at postresolve; the
# reach (?<=..)b still reads LB 2.
#
# r156 F3 (vlbtidy): the plant is the PARSE-TIME mirror of S3687: `if (j->tab)` skips the
# raise exactly when the walk runs at parse (j->tab is NULL there: a fresh judge per
# lj_judge_pending call, only the postresolve ask sets it), so a deferred lookbehind
# keeps its raise and S3687's witness is not this row's.
#
# vlbmerge (main's [CHECKERS] U1 merged into stage 2, 2026-12-03): main had
# moved this row to the lowering row's raise in src/parse/ctxnode.c. On the
# merged tree the row builds a lookbehind's A_LOOK on its PENDING table, whose
# reach column reads 0, so that raise is no lookbehind's contribution; the
# judging walk's raise through the same column (lj_walk) is, and the row is
# anchored there again.
# lbcount (K168, 2026-12-23): re-anchored; the raise is `lj_count`, same place, same plant.
SAB_ID="S413-utf-lb-lookbehind-not-raised"
SAB_FILE='src/parse/mod_lookaround.c'
SAB_SUITES="utfcheck"
SAB_DESC="a multi-character lookbehind no longer raises the LB fact at parse time, so <prefix>_valid_upto steps back too little and -futf-check misses ill-formed bytes in the lookbehind's window that PCRE2_UTF refuses"
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbtidy 2026-12-03 at the r156 F3 re-plant (`if (j->tab)`; tools/review/plant.sh, then tests/utfcheck/run_utfcheck.sh on the planted compiler): 3 checks pass, 934 fail; (?<=..)b under -e utf8 -futf-check no longer defines rx_VALID_LB 2; the deferred witness (?<=x(?&n))b(?<n>ab) is not among the failures. The matrix figure is owed at the slot.'
SAB_REACH='"$PCREC" -p rx -e utf8 -futf-check --features all -o "$REACH_TMP/o.c" --pattern "(?<=..)b" && grep -qF "#define rx_VALID_LB 2" "$REACH_TMP/o.c" && echo REACH-LB2'
SAB_REACH_EXPECT="REACH-LB2"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                lj_count(j, x);'
SAB_AFTER='                if (j->tab) lj_count(j, x);   /* SABOTAGE S413: the parse-time raise skipped */'
