# S3826 -- [CHECKERS] U2c-1 review r158 IDTAB-CMP-UNPLANTED (lane u2c1fix, 2026-12-03): the interned-tuple table's PAIR fast path (`idtab_slot2`, r158 CTX-COST; every open-loop context is a (parent, loop) pair) ignores the second cell in its hash AND its compare, so two contexts opened on one parent by different loops intern as one.
#
# TWO EDITS, one defect (r155 ACCEPT-1: a compare-only plant is hash-masked). Detector: the
# corpus (`harness`). Drilled on lane u2c1fix's tree: tests/base/k18_deep_nesting.rxt:75-77
# refuse ("internal error: DFA closure found an open loop that is not the walk's
# open-loop-context stack top"), 3 cases failed; `(?:a*(?:b*)*)*c` refuses the same way.
SAB_ID="S3826-idtab-pair-ignores-second-cell"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_DESC='the interned-tuple table'\''s pair fast path hashes and compares only the first cell: sibling open-loop contexts (same parent, different loop) merge and the closure refuses on its loop-nesting invariant'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3826."
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "(?:a*(?:b*)*)*c" >/dev/null 2>&1 && grep -q "define RX_ENGINE \"dfa\"" "$REACH_TMP/o.c" && echo REACH-SIBLING-CONTEXTS'
SAB_REACH_EXPECT='REACH-SIBLING-CONTEXTS'
SAB_REACH_POP="tests/base/k18_deep_nesting.rxt|\(\?:\(\?:a\*\)\*\(\?:a\*\)\*|1"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    size_t i = hash_slot(((uint64_t)(uint32_t)a << 32) | (uint32_t)b, t->tabcap);'
SAB_AFTER='    size_t i = hash_slot(((uint64_t)(uint32_t)a << 32), t->tabcap);   /* SABOTAGE S3826 */'
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='        if (t->off[id + 1] - t->off[id] == 2 && e[0] == a && e[1] == b) return i;'
SAB_AFTER2='        if (t->off[id + 1] - t->off[id] == 2 && e[0] == a) return i;   /* SABOTAGE S3826 */'
# [K204] (2026-12-22): the diagnostic is now `clo_walk`'s "arrived at a loop outside the body of the loop on top"; the stack-top invariant quoted above is gone. Drilled by hand on lane loopctx2: still refused.
