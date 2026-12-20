# S342 ([UCP] U2) -- THE GEN-4 SHAPE: A DENIED T3 ROW FALLS THROUGH TO AN
# UNSOUND LOWERING.
#
# THE CLAIM (ucp_design.md §0.1; the r1 panel's GEN-4 addendum): in a
# first-match table a DENIED row is TRANSPARENT and the walk continues to the
# next applicable row; the last row is always sound. For T3 that means
# `--harness=no-ctx-node` must reach the `lookaround` row — today's VM sub-match —
# and never anything that answers differently.
#
# THE SABOTAGE makes the denied row ADMIT every lookaround with an ERASED set
# (any byte: the lookaround's filter dropped, a superset for a positive one),
# instead of being transparent. Since [CHECKERS] U1 the deny is read in
# `look_row_admits` (src/parse/ctxnode.c), and a denied row that admits builds
# its own action, so the unsound form is "admits with erased evidence"
# (review r143 F8; U1's first re-aim planted a sound A_CTX, a deafness class). On the default path the denied row never fires, so the corpus
# is GREEN on it by construction; only the ctxnode arm's `--harness=no-ctx-node` run
# is red — `(?<=a|b)x` on "cx" matches where libpcre2 answers nomatch.
SAB_ID="S342-t3-denial-falls-to-unsound"
SAB_FILE="src/parse/ctxnode.c"
SAB_SUITES="ctxnode"
SAB_DESC='with --harness=no-ctx-node, the denied ctx-node row is not transparent: it admits every lookaround with an erased (any-byte) context set, an unsound lowering'
SAB_DOC_FIGURE="ctxnode arm §2 (--harness=no-ctx-node): tests/ucp/ctxnode.rxt's T3 cells disagree with libpcre2 (e.g. \`(?<=a|b)x\` on \"cx\" matches) and §3's route manifest (the denied column reads dfa where vm is required); the default path never reaches the denied row. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S342."
# re-aimed by u3s2 ([CHECKERS] U3 step 2, 2026-12-08): the probe means the VM path, so it carries the
# `product` row's deny (a default no-op until the flip; under a simulated flip the undenied probe misses)
SAB_REACH='"$TREE/build/pcrec-harness" -fno-long-lookaround-dfa --features all --harness=no-ctx-node -p rx -o "$REACH_TMP/o0.c" --pattern "(?<=a|b)x" >/dev/null 2>&1 && grep -c "define RX_ENGINE \"vm\"" "$REACH_TMP/o0.c"'
SAB_REACH_EXPECT="1"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_denied(pcrec_cx_denies(cx), r->deny, r->xdeny)) return false;'
SAB_AFTER='    if (pcrec_denied(pcrec_cx_denies(cx), r->deny, r->xdeny)) { pcrec_cpset_init(&ev->set, &cx->arena); pcrec_cpset_add(&ev->set, 0, 0xff); return true; }   /* SABOTAGE S342 */'
