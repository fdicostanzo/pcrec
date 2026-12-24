# S1763 ([INLINE-C] stage 3, inline_c.md S-IC31) -- THE FIRST CHAIN'S
# VERDICT IS USED: a file reached by a pinned chain and an unpinned one is
# judged by whichever chain the walk meets first, so declaration order
# decides trust. Witness: tests/code/run_code_tests.sh arm 13's dual chain
# in "ab" order (the pinned lib line first).
SAB_ID="S1763-first-chain-verdict"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="code"
SAB_DESC="the reach graph judges a file by the first chain found rather than by any chain holding an unpinned line"
SAB_REACH='cd "$REACH_TMP" && printf '\''pattern c(?C`c: return RX_PASS;`)d\nname dc\n'\'' > c.rxt && hc=$(sha256sum c.rxt | cut -c1-64) && printf '\''lib "c.rxt" sha256 %s\n\npattern aa\nname da\n'\'' "$hc" > a.rxt && printf '\''lib "c.rxt" sha256 %s\n\npattern bb\nname db\n'\'' "$hc" > b.rxt && ha=$(sha256sum a.rxt | cut -c1-64) && printf '\''lib "a.rxt" sha256 %s\nlib "b.rxt"\ntarget t = u\n\npattern (?&dc)\nname u\nfeatures recursion,named-groups\n'\'' "$ha" > ab.rxt && "$PCREC" --allow-code=c -o "$REACH_TMP" ab.rxt'
SAB_REACH_EXPECT='ab.rxt:2 carries no sha256 pin'
SAB_COUNT=1
SAB_BEFORE='        if (judged && f)
            pcrec_names_add(a, judged, e->to_real, len, (size_t)(f - g->e));'
SAB_AFTER='        if (judged)   /* SABOTAGE S1763: the first arrival decides, a pinned one too */
            pcrec_names_add(a, judged, e->to_real, len, f ? (size_t)(f - g->e) : SIZE_MAX);'
