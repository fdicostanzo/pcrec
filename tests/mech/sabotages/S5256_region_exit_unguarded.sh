# S5256 (lane stampabi, 2026-12-23) -- K36: THE REGION EXIT READS THROUGH call_top UNTESTED.
#
# The one test that a live activation exists is deleted, so the restores read
# the trail through a `call_top` nothing checked. No subject reaches it, so
# answers do not move; the text check [K36] of run_codegen_tests.sh sees it.
SAB_ID="S5256-region-exit-unguarded"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="codegen"
SAB_DESC="the region exit bounds test ahead of the capture restores is not emitted"
SAB_DOC_FIGURE="PREDICTED: codegen [K36] red (and [DD-14.FB] guard count, 3 of 4)."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_vm_b_branch(v->sb, vm_condf(v, "run->call_top >= run->resume_cap"),
                      pcrec_vm_tgt_return("INTERNAL"));'
SAB_AFTER='    /* SABOTAGE S5256: no test */'
