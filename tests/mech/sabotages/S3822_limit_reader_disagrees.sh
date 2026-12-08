# S3822 -- [CHECKERS] U2c-1 BUILD-SITE-CAP (lane u2c1, 2026-12-03; r147 CAP-NARROWED): src/core/limits.c's reader table declares PCREC_MAX_AUTO_DFA_ELEMS with no raising field while limits.def's override column says FLAG_D.
#
# What it certifies: the accessor's agreement check between the reader table and limits.def's own
# `override` column is REACHED and refuses (the narrowed copy cannot drift silently). Drilled on
# lane u2c1's tree (re-anchored by lane u2c1fix to the READ_FIXED/READ_RAISE spelling, r158
# LIMIT-READER-DOMAIN; same plant: the row declared with no raising field; re-anchored by lane
# u3s3fix, RAISE-ONLY-FAMILY: the raise rows now expand src/core/raise_only.def, so the plant
# re-declares the row FIXED after them, a later designated initializer that wins): `a+b` under the default auto route refuses with "limits.def row
# PCREC_MAX_AUTO_DFA_ELEMS is read by ID without a reader declaration that agrees with its override
# column". Detector: the corpus (`harness`): every auto-route DFA build refuses.
SAB_ID="S3822-limit-reader-disagrees"
SAB_FILE="src/core/limits.c"
SAB_SUITES="harness"
SAB_DESC='the limit reader table declares the auto work budget unraisable while limits.def says FLAG_D: the accessor'\''s agreement check refuses every auto-route DFA build'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3822."
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "a+b" && echo REACH-AUTO-BUILD'
SAB_REACH_EXPECT='REACH-AUTO-BUILD'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='#undef PCREC_RAISE_ONLY
};
#undef READ_FIXED'
SAB_AFTER='#undef PCREC_RAISE_ONLY
    READ_FIXED(PCREC_MAX_AUTO_DFA_ELEMS),   /* SABOTAGE S3822 */
};
#undef READ_FIXED'
