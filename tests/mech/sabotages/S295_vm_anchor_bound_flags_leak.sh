#!/usr/bin/env bash
# S295 — rx_info.flags REFLECTION GUARD, RE-AIMED 2026-12-16 ([FLAG-DEMOTE]
# r245 F8/F16, lane flagfix2) to THE INTAKE MASK (src/core/compile.c).
#
# History: [K68] added the three [OPTLOOP.1] batch-1 whole-window denials
# (bits 28-30) to the `rx_info.flags` mask so two identically-behaving
# artifacts do not differ in their reflection surface; the row planted one
# bit leaking back out. Under [FLAG-DEMOTE] (D195) the three denials are
# internal keys with no bit, and the class this row guards is now one
# mechanism: `compile_driver` masks the caller's word with PCREC_FLAGS_KNOWN
# at intake, so a bit with no lib/pcrec.h key (a FREED position such as 28
# an old caller still sets, or an undefined one) is ignored and never echoed
# in `rx_info.flags`. Remove that line and a freed bit set by a caller leaks
# straight into the emitted `.flags` literal and moves the artifact.
#
# The detector is tests/core/features_opt_check.c's intake-mask check (run
# by tests/core/run_core_tests.sh): nine freed/undefined positions x three
# patterns, each artifact required byte-identical to the default's. No
# answer moves on the plant (the bits are read by nothing), which is why
# this is a structural row.
SAB_ID="S295-vm-anchor-bound-flags-leak"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC="the intake mask line is removed, so a freed or undefined bit a caller sets (bit 28, once PCREC_NO_VM_ANCHOR_BOUND, and the rest of the freed positions) is echoed in the emitted rx_info.flags literal: two artifacts that answer identically differ in their reflection surface over a bit nothing reads"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S295. The detector is tests/core/features_opt_check.c's intake-mask check (27 compiles; every freed-bit artifact must equal the default's)."
SAB_COUNT=1
SAB_BEFORE='    defo.flags = pcrec_flags_masked(defo.flags, PCREC_FLAGS_KNOWN);'
SAB_AFTER='    /* SABOTAGE S295: the intake mask is gone */'
