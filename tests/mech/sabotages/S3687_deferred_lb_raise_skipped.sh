# S3687 ([GRAPH-FORM] U1) -- THE DEFERRED LOOKBEHIND'S RAISE IS SKIPPED.
#
# THE CLAIM (graph_form.md §2.1, "the reach writer's two timings"): a lookbehind
# whose body holds a call settles its width table after the call graph
# (`pcrec_lookaround_fix_widths`), and THAT timing raises LB through the same
# row column the port's timing reads. No row anchored the deferred raise before
# U1.
#
# THE SABOTAGE drops it. Witness: `(?<=x(?&n))b(?<n>ab)` under `-e utf8 -futf-check`
# is `rx_VALID_LB 3` today (libpcre2 PCRE2_INFO_MAXLOOKBEHIND 3); under the
# plant LB stays 0. The detector is tests/utfcheck's LB table, which holds the
# cell since U1 (gen_cases.py).
SAB_ID='S3687-deferred-lb-raise-skipped'
SAB_FILE='src/parse/mod_lookaround.c'
SAB_SUITES='utfcheck'
SAB_DESC='pcrec_lookaround_fix_widths settles a call-bearing lookbehind'"'"'s width table but does not raise LB, so rx_VALID_LB under-states PCRE2'"'"'s max_lookbehind'
SAB_DOC_FIGURE='graph_form.md §2.1/§2.4 (the deferred-raise plant, r129 READYU3-7). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3687'
SAB_REACH='"$PCREC" -p rx -e utf8 -futf-check --features all -o "$REACH_TMP/o.c" --pattern "(?<=x(?&n))b(?<n>ab)" && grep -qF "#define rx_VALID_LB 3" "$REACH_TMP/o.c" && echo REACH-DEFERRED-LB3'
SAB_REACH_EXPECT='REACH-DEFERRED-LB3'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    pcrec_lb_raise(cx, pcrec_look_reach_chars(cx, a));'
SAB_AFTER='    /* SABOTAGE S3687: the deferred raise skipped */'
