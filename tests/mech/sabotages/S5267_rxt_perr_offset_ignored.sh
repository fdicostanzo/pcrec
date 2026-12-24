# S5267 ([VLB-PERR-PIN], lane lbcount) -- run.sh IGNORES THE OFFSET OF
# `perr N`: a pattern refused at another place passes. Every committed `perr N`
# holds, so the corpus cannot see it; the witness is
# tests/rxtsource/fixtures/perr_offset.rxtin, whose second block states a wrong
# offset and must fail.
SAB_ID="S5267-rxt-perr-offset-ignored"
SAB_FILE="tests/harness/run.sh"
SAB_SUITES="rxtsource"
SAB_DESC='run.sh scores a `perr N` block on the exit status alone, so a refusal at the wrong pattern offset passes'
SAB_DOC_FIGURE='HAND-MEASURED by lane lbcount 2026-12-23 (the planted run.sh on the fixture): 3 passed, 0 failed (clean 2 and 1).'
SAB_REACH_POP="tests/rxtsource/fixtures/perr_offset.rxtin|^perr 5|1"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if [ -n "$cur_perr_at" ] && [ -z "$RXTFLAGS" ] &&'
SAB_AFTER='            if false && [ -n "$cur_perr_at" ] && [ -z "$RXTFLAGS" ] &&   # SABOTAGE S5267'
