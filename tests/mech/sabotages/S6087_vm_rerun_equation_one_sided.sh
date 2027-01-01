#!/usr/bin/env bash
# S6087 (K289, r450 F3) -- the population equation asks only that the three kinds are not MORE than the size log's
# blocks: a block that drops out of all three is not seen.
SAB_ID='S6087-vm_rerun_equation_one_sided'
SAB_FILE='tests/size/run_size_log.sh'
SAB_SUITES='vmrerun'
SAB_DESC='the population equation lets blocks go missing from the re-run'"'"'s four kinds'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6087.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if [ "$((vm_ran + vm_on + vm_plain + vm_no))" -ne "$rows_actual" ]; then'
SAB_AFTER='        if [ "$((vm_ran + vm_on + vm_plain + vm_no))" -gt "$rows_actual" ]; then   # SABOTAGE S6087'
