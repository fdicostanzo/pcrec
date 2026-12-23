# S3687 ([CHECKERS] U1) -- THE DEFERRED LOOKBEHIND'S RAISE IS SKIPPED.
#
# THE CLAIM (checkers.md §2.1, "the reach writer's two timings"): a lookbehind
# whose body holds a call settles its width table after the call graph
# (the judging walk at `pcrec_postresolve`), and THAT timing raises LB through
# the same row column the parse timing reads. No row anchored the deferred raise
# before U1.
#
# vlbmerge (2026-12-03, [VLOOKBEHIND] stage 2 merged with U1): both timings now
# raise at ONE line, the end of the judging walk (lj_walk's JF_LOOK arm). This row skips
# the raise at the deferred timing ONLY (`j->tab` is set at postresolve, NULL at
# parse); S413 is its parse-time mirror (r156 F3), so the two rows are disjoint.
#
# THE SABOTAGE drops it. Witness: `(?<=x(?&n))b(?<n>ab)` under `-e utf8 -futf-check`
# is `rx_VALID_LB 3` today (libpcre2 PCRE2_INFO_MAXLOOKBEHIND 3); under the
# plant LB stays 0. The detector is tests/utfcheck's LB table, which holds the
# cell since U1 (gen_cases.py).
# lbcount (K168, 2026-12-23): re-anchored; the raise is `lj_count`, same place, same plant.
SAB_ID='S3687-deferred-lb-raise-skipped'
SAB_FILE='src/parse/mod_lookaround.c'
SAB_SUITES='utfcheck'
SAB_DESC='the judging walk at pcrec_postresolve settles a call-bearing lookbehind'"'"'s width table but does not raise LB, so rx_VALID_LB under-states PCRE2'"'"'s max_lookbehind'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbtidy 2026-12-03 (tools/review/plant.sh, then tests/utfcheck/run_utfcheck.sh on the planted compiler): 3 checks pass, 73 fail, every failure on the row'"'"'s own witness (?<=x(?&n))b(?<n>ab) (rx_VALID_LB 0, libpcre2 3); the S413 plant fails none of them. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3687'
SAB_REACH='"$PCREC" -p rx -e utf8 -futf-check --features all -o "$REACH_TMP/o.c" --pattern "(?<=x(?&n))b(?<n>ab)" && grep -qF "#define rx_VALID_LB 3" "$REACH_TMP/o.c" && echo REACH-DEFERRED-LB3'
SAB_REACH_EXPECT='REACH-DEFERRED-LB3'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='                lj_count(j, x);'
SAB_AFTER='                if (!j->tab) lj_count(j, x);   /* SABOTAGE S3687: the deferred raise skipped */'
