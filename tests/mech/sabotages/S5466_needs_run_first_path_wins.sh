# S5466 -- [K262] THE PROOF CLAIMS TOO MUCH (src/facts/kset.c,
# `pcrec_nfa_needs_run`): where two paths meet, the first one's progress is kept
# in place of what both share. A run only one branch holds then reads as held by
# all, and the test is dropped again. The witness must have the STRONGER path
# arrive first (review r377 F2: with the weaker one first, plant and clean tree
# emit the same text).
SAB_ID="S5466-needs-run-first-path-wins"
SAB_FILE="src/facts/kset.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/k262_needed_proof.rxt"
SAB_DESC="where two paths of the scan's machine meet, the needed-run proof keeps the first path's progress, so a run that one branch does not hold counts as proven, the test is dropped and the search gives up instead of answering no match"
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "^(?=([ab]+)+#)[ab]*(?:[ab](?<=(a))|[ab]*a)a@" && grep -q "^#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-K262-MEET'
SAB_REACH_EXPECT="REACH-K262-MEET"
SAB_COUNT=1
SAB_BEFORE='mark[t] ? must[t] & m : m;'
SAB_AFTER='mark[t] ? must[t] : m;   /* SABOTAGE S5466 */'
