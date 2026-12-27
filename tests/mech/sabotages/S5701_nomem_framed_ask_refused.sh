#!/usr/bin/env bash
# S5701 -- K222: the framed ask reads a refused block as a refusal.
# (Lane kitbugs, 2026-12-26; review r392, "Owed sabotage rows".)
SAB_ID="S5701-nomem-framed-ask-refused"
SAB_FILE="memfn/src/window_ask.c"
SAB_SUITES="memfnnomem"
SAB_DESC='the framed ask (mf_wdecide DEFINE and EMIT) answers -1 where the C heap refused one of its blocks'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5701."
SAB_REACH_POP='tests/memfn/nomem_check.c|case C_ASK_DEFINE:|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        return MF_NOMEM;
    }
    /* the fenced defect path'
SAB_AFTER='        return -1;   /* SABOTAGE S5701 */
    }
    /* the fenced defect path'
