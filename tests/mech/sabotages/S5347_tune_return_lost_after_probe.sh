# S5347 -- [K244] a run that ends in the late probe at K = 1 does not read as refused for its bytes (r341 F3).
SAB_ID="S5347-tune-return-lost-after-probe"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='a pattern whose refusal asks whether --unroll=1 helps is not run at another position'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5347."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all -fno-size-term --pattern "(\p{L}{1,2000}) \p{Lu}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='                if (err) *err = late_err;
                size_refusal_final(err, &late_ref, late_own, &raise_any, this_run->unroll_seen);'
SAB_AFTER='                if (err) *err = late_err;
                this_run->end = RUN_REFUSED;   /* SABOTAGE S5347 */
                size_refusal_final(err, &late_ref, late_own, &raise_any, this_run->unroll_seen);'
