#!/usr/bin/env bash
# S4853 (lane altboundfix, 2026-12-22, review r283) -- a class hash has 32 bits.
#
# WHAT IT BREAKS. F3: two code points can share it, every word over them then has one key, and the bound is spent on false matches.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (clskey, which no longer compiles).
#
# IT IS RED BECAUSE ANOTHER CHARGE WORKS: the false matches spend the bound (`anf_key_confirm`). UNDETECTED here means that charge is
# lost (or the witness is too small for the price of a read); mend that, do not re-aim the row.
SAB_ID="S4853-altnf-class-hash-32-bits"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='a class hash has 32 bits'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4853."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return h ^ (AnfKey)a->u.cls.n;'
SAB_AFTER='    return (h ^ (AnfKey)a->u.cls.n) & 0xffffffffu;   /* SABOTAGE S4853 */'
