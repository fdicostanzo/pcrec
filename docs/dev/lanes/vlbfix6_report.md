# vlbfix6 report

## STATE AT HANDOFF
OWED: none
Fix committed on lane/vlbfix6. Rulings file empty (no entries applied).

## CAUSE
K37's first sub-check greps every tests/**/*.sh for non-comment lines containing `pcrec_run` and requires the file to source gen_timeout.sh. vlbfix5 wrote "pcrec_run --hostile" into the SAB_DOC_FIGURE data string of tests/mech/sabotages/S3711_lb_clean_test_removed.sh (a sabotage descriptor, not a script that calls the function), so the check flagged it as a call without the source. Gate 10(a)'s call site in run_lookaround_diff.sh was already conformant (it sources gen_timeout.sh); no allowlist involved.

## FIX
Reworded that string to "the hostile compile path of that gate" (no allowlist or check change). The `#` comment mention is already excluded by the check.

## GATES
- make test-codegen: rc=0, both K37 checks PASS.
- run_lookaround_diff.sh clean: rc=0, gate 10(a) PASS.
- S3711 plant (tools/review/plant.sh, PCREC=planted): gate 10(a) FAIL by watchdog RSS kill (512m cap, peak 525020 kB). A second FAIL (section 6) appears on the plant only, a slow-compiler timeout side effect.

## CLOUD RUNS
See below / commit message.

Cloud test run pushed: 0d5feac5c -> cloud/vlbfix6/test/vlbfix6 (ls-remote confirmed, not the cloud/main/ path the brief named). Verdict owed via CLOUD-DONE.
