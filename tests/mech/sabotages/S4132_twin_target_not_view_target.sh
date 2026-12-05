#!/usr/bin/env bash
# S4132 -- [CHECKERS] U2e-2 (b) RESOLVE (lane u2e2b4, 2026-12-05): src/opt/scanedge.c marks a RESOLVE twin a SEED target (precondition (8), refused only under a reseeding prefilter) instead of a VIEW target (precondition (6)): a twin that heads a counted chain is installed by the switch and stepped from at once, reading its killed cell
# Detector: tests/lookaround/product_resolve.rxt under run_product_emit.sh's levers: `(?<=b{3})b+` on "bbbb" from 2 answers nomatch where PCRE2 answers (3,4).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4132
SAB_ID='S4132-twin-target-not-view-target'
SAB_FILE='src/opt/scanedge.c'
SAB_SUITES='prodemit'
SAB_DESC='a RESOLVE twin is marked a seed target, not a view target: a twin head keeps its chain'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4132.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<=b{3})b+" && { grep -q "scan_run_length < 3ULL" r.c || echo REACH-TWINTRIMMED; }'
SAB_REACH_EXPECT='REACH-TWINTRIMMED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (w >= 0 && w < d->n) { indeg[w]++; viewtgt[w] = true; }'
SAB_AFTER='        if (w >= 0 && w < d->n) { indeg[w]++; seedtgt[w] = true; }   /* SABOTAGE S4132 */'
