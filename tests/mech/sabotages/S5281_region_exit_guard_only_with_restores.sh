# S5281 (lane stampfix, 2026-12-23; review r322 F4) -- K36: THE TEST IS EMITTED ONLY WHERE THERE ARE RESTORES.
#
# A region with no capture to restore still reads through `call_top`: its return
# copies it and indexes the resume stack. No subject reaches the case, so
# answers do not move; the text check [K36] of run_codegen_tests.sh sees it on
# its witness with no restores, 'a(?R)?b'.
SAB_ID="S5281-region-exit-guard-only-with-restores"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="codegen"
SAB_DESC="the region exit bounds test is emitted only for a region that restores captures"
SAB_DOC_FIGURE="MEASURED 2026-12-23: codegen 1fail/363pass, the 'a(?R)?b' [K36] witness."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_vm_b_branch(v->sb, vm_condf(v, "run->call_top >= run->resume_cap"),
                      pcrec_vm_tgt_return("INTERNAL"));'
SAB_AFTER='    if (v->rgn_nw[i] > 0)   /* SABOTAGE S5281 */
        pcrec_vm_b_branch(v->sb, vm_condf(v, "run->call_top >= run->resume_cap"),
                          pcrec_vm_tgt_return("INTERNAL"));'
