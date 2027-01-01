#!/usr/bin/env bash
# S4481 -- [CHECKERS] U3 3d-B C-B1 (lane u3bb, 2026-12-10; review r207 U3BD-2):
# a VM hybrid is lowered from the PRODUCT NFA (src/core/compile.c's `exact_lo`
# forced to `product`), so its prefilter machine is PRIMED: an exact product
# outside restart theory's erased scope, where after 3d-B only `primed ==
# false` keeps the hybrid's K < 0 soundness refusal in force.
# Detector: the scope assertion in dfa_form_derive (src/gen/emit_dfa.c) fails
# the compile of every lever hybrid with a lookaround; run_product_emit.sh's
# lever compiles go red. Red-on-defect control measured at the build (lane
# u3bb): under this plant `((?<=xyz)a+xyz)` (lever, VM hybrid, K -3) fails
# with "internal error: a VM hybrid's DFA machine is primed", and 5 of the
# first 60 corpus lever `vm` lookaround patterns fire it. The assertion
# deleted ALONE is an equivalent mutant on a tree where no hybrid is primed.
# REACH: the witness is a lever VM hybrid with a negative handoff K.
# CORRECTED 2026-12-10 (lane u3bbfix, review r208 CHECK-1). THE ONE-EDIT
# CHOICE: the design's C-B1 row is two edits (this plant + the assertion
# deleted); as built it is this plant alone, because the deletion alone is an
# equivalent mutant and the pair would read red through an unrelated guard
# ("a primed machine's seed calls `rx_prime_fwd` but no walk was emitted").
# THE DETECTOR, until r208: no run_product_emit.sh compile reached it (every
# emitting compile forces `--engine=dfa`, where the plant changes nothing); the
# row was red only on the STATE COUNT pins of six `((?<=abc)z)`-shape rows
# (minimized 5 vs 2). Since lane u3bbfix the HYBRID section compiles this
# witness UN-FORCED under the lever and requires exit 0 + `RX_VM_PREFILTER
# "hybrid"`, so the assertion's own refusal is the red (measured on the
# plant: "hybrid: '((?<=xyz)a+xyz)' does not compile un-forced ... internal
# error: a VM hybrid's DFA machine is primed").
# BLIND AND RE-AIMED 2027-01-01 (lane mechblind, K291): by default the DFA now
# finishes the witness's searches (`RX_VM_SEARCH "dfa"`), so the plant changed
# nothing. The HYBRID section runs the witness under `-fno-vm-free-search`
# too, and REACH proves that cell's path (the VM finishes the search). The red
# there is now compile.c's earlier guard ("the machines hold a checker and the
# attempt records no lookaround product"), which stands in front of the
# emitter's "primed" assertion described above.
# Under -fno-long-lookaround-dfa or -fprefilter the plant changes no byte: a
# default that moves to either reads UNDETECTED, naming the code, not this
# witness (r456 F11).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4481
SAB_ID='S4481-hybrid-lowered-from-product'
SAB_FILE='src/core/compile.c'
SAB_SUITES='prodemit'
SAB_DESC='a VM hybrid is lowered from the product NFA, so its prefilter is primed (outside the erased scope; 3d-B C-B1)'
SAB_DOC_FIGURE='prodemit: the HYBRID section (an internal error refuses the witness under -fno-vm-free-search). Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4481.'
SAB_REACH='"$TREE/build/pcrec-harness" --features all -fno-vm-free-search -p rx -o r.c --pattern "((?<=xyz)a+xyz)" && grep -o "RX_VM_PREFILTER \"hybrid\"" r.c && grep -o "RX_VM_SEARCH \"vm\"" r.c && grep -o "RX_REQ_HANDOFF \"-3\"" r.c'
SAB_REACH_EXPECT='RX_VM_PREFILTER "hybrid"
RX_VM_SEARCH "vm"
RX_REQ_HANDOFF "-3"'
SAB_REACH_POP='tests/lookaround/run_product_emit.sh|^\(\(\?<=xyz\)a\+xyz\)$|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const NfaLower *exact_lo = cx.job->fit.search == ENGM_DFA
                                       ? &pcrec_nfa_lower_product
                                       : &pcrec_nfa_lower_erase;'
SAB_AFTER='            const NfaLower *exact_lo = &pcrec_nfa_lower_product;   /* SABOTAGE S4481 */'
