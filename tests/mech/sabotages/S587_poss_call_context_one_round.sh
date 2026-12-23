# S587 — K93: THE CONTEXTS A CALL SITE READS ARE NEVER SETTLED
# (src/opt/possessify.c, `pss_run`): the context walk records what each site
# sees by itself and which contexts that depends on, and the second half is
# thrown away. RE-AIMED 2026-12-22 (lane possquad, K210): the plant used to
# stop a fixpoint of whole walks after one round, and that loop is gone; what
# is lost is the same, a context that reaches a group only through another one.
#
# The walk runs right to left along each spine, so in `(?1)a((?2))c(a+)b`
# group 2's site inside group 1 is met before group 1's context `{a}` is
# known; without the solve `a+` is possessified — NOMATCH on "aaacab" where
# libpcre2 10.46 answers (0,6).
SAB_ID="S587-poss-call-context-one-round"
SAB_FILE="src/opt/possessify.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/recursion/k93.rxt"
SAB_DESC="the call-site contexts are not settled after the context walk, so a context that reaches a group only through another group's is lost (K93)"
SAB_DOC_FIGURE="PREDICTED: harness on tests/recursion/k93.rxt — the (?1)a((?2))c(a+)b block fails (nomatch where libpcre2 answers a match). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S587."
# [MECH-REACH] the site answers at HEAD: the second-round witness's `a+` is
# not possessified.
SAB_REACH='"$PCREC" --features recursion --engine=vm -p rx -o "$REACH_TMP/o.c" --pattern "(?1)a((?2))c(a+)b" && grep -q "^#define RX_VM_STRATS 0x2u" "$REACH_TMP/o.c" && echo REACH-CALL-ROUND2'
SAB_REACH_EXPECT="REACH-CALL-ROUND2"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        cc_solve(P);'
SAB_AFTER='        /* SABOTAGE S587: never settled */'
