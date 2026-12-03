# S3825 -- [GRAPH-FORM] U2c-1 review r158 IDTAB-CMP-UNPLANTED (lane u2c1fix, 2026-12-03): the one interned-tuple table's GENERIC identity (`idtab_slot`: the FNV hash over the cells AND the cell compare) ignores a tuple's last cell, so two payloads differing only in their last obligation's checker state intern as one.
#
# TWO EDITS, one defect (r155 ACCEPT-1: a compare-only plant is hash-masked, the two tuples
# rarely share a probe sequence): the hash and the compare both drop the last cell.
# Detector: tests/core/product_check.c (core). Drilled on lane u2c1fix's tree: product_check
# 142 passed / 167 FAILED (pinned 309), first `a(?=bc)b? search` ("abc": got 3, libpcre2 2).
SAB_ID="S3825-idtab-tuple-ignores-last-cell"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the interned-tuple table'\''s generic hash and compare both ignore a tuple'\''s last cell: payloads that differ only in their last obligation merge, so a pending lookahead resolves against the wrong checker state'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3825."
SAB_REACH_POP="tests/core/product_check.c|a\(\?=bc\)b\?|1"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int i = 0; i < len; i++) h = fnv1a_32_mix(h, (uint32_t)v[i]);'
SAB_AFTER='    for (int i = 0; i < len - 1; i++) h = fnv1a_32_mix(h, (uint32_t)v[i]);   /* SABOTAGE S3825 */'
SAB_FILE2="src/ir/dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='        while (j < len && e[j] == v[j]) j++;'
SAB_AFTER2='        while (j < len && (j == len - 1 || e[j] == v[j])) j++;   /* SABOTAGE S3825 */'
