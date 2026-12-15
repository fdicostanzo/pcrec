#!/usr/bin/env bash
# S4538 ([ENG-TDFA] U2 = RF-3, review r233 F1, lane tdfau2fix) -- the one DFA
# success writer's GUARD_FILL arm (both find-all retry writers: `<p>__retry`
# and the island retry) writes group 0 and returns WITHOUT the dead-group
# PCREC_UNSET fill.
#
# WHAT IT BREAKS. match_api.md §3.3: on success every one of the NCAPS pairs
# is written. A DFA dead-group artifact (`(x){0}(?:|a)`: NCAPS 2, group 1 can
# never be set) whose find-all retry decides a match hands group 1 back as
# whatever the caller's slot held. It is the r233 coordinator's plant V1,
# adopted verbatim (one arm of the merged switch, the arm no row planted).
#
# THE DETECTOR is tests/findall's differential (run_iter_diff.sh over
# cells.tsv): the dead-group cells `(x){0}(?:|a)` over "aa", byte and utf8,
# added with this row. The `I` arm reuses one buffer, so the previous search's
# PCREC_UNSET masks the omission there; `_next_n` at k >= 2 writes FRESH slots
# and diverges from libpcre2 (verdict DIFF, FAIL= N2 N3 N64 GN), on the
# `auto` (default route) and `dfa` arms. Measured on the planted tree
# 2026-12-14: 4 DIFF cells (byte + utf8, auto + dfa), all other cells OK.
# run_nomatch_caps.sh never drives `_next`, so it stays green.
#
# REACH: the default build of the witness emits a retry machine and the
# retry's fill loop (absent from the planted build).
SAB_ID='S4538-retry-writer-fill-omitted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='findall'
SAB_DESC='the one DFA success writer'"'"'s GUARD_FILL arm (both find-all retry writers, [ENG-TDFA] RF-3) writes caps[0] and returns without the dead-group PCREC_UNSET fill, so on (x){0}(?:|a) over "aa" every retry success returns caps[1] unwritten (seen through _next_n k>=2 fresh slots)'
SAB_DOC_FIGURE='Plant measured at landing (docs/dev/lanes/tdfau2fix_report.md, Sabotage): findall DIFF on the 4 dead-group cells (byte/utf8 x auto/dfa). Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4538.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(x){0}(?:|a)" && grep -q "^#define RX_ITER_RETRY \"retry\"" "$REACH_TMP/o.c" && sed -n "/^static ptrdiff_t rx__retry(/,/^}/p" "$REACH_TMP/o.c" | grep -q "capture_spans\[rx_g\]\[0\] = PCREC_UNSET;" && echo REACH-RETRY-FILL'
SAB_REACH_EXPECT='REACH-RETRY-FILL'
SAB_REACH_POP='tests/findall/cells.tsv|\(x\)\{0\}\(\?:\|a\)|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case PCREC_SUCC_GUARD_FILL:
        emit_group0(cx, c, s, ind, false);
        emit_dead_group_fill(cx, c, s, ind);'
SAB_AFTER='    case PCREC_SUCC_GUARD_FILL:
        emit_group0(cx, c, s, ind, false);   /* SABOTAGE S4538: emit_dead_group_fill omitted */'
