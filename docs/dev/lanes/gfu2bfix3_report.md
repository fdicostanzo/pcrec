# gfu2bfix3 report -- r155's six ruled fixes to [GRAPH-FORM] U2b (lane/gfu2bfix3, off lane/gfu2bfix2 1e3dc4454), still DARK

## STATE AT HANDOFF

STATE: delivered; local validation done, gate verdicts pending (queued, see GATES). Code commit ab32efa11 (+ this report). Rulings file empty at every re-read (no R-n applied).
OWED: none (the box batch and cloud runs below are dispatched, their verdicts go to their owners: the batch's to this lane's owner gfu2bfix3 key, the cloud runs' to main).
Scope note: one slip, disclosed: a mistyped `make build/libpcrec.a` ran once in the MAIN tree (a failed `cd` in a subshell), rebuilding main's gitignored build/ at main's own HEAD; no tracked file changed. The mech matrix (run without `. scripts/tmpdir.sh`) also made its own scratch under /tmp for three plant rows.

## FIXES BY ID

- **ACCEPT-1** DONE. S3784 now plants BOTH members of the one home: `pcrec_dview_accept_cmp` and `pcrec_dview_accept_hash` drop `adist` (SAB_FILE + SAB_FILE2, both src/core/internal.h); the minimizer reads the compare, so it follows. Drilled on a scratch copy: product_check 56 FAIL, 10 of them `search-unminimized` (the critic's V4 figure exactly). Header texts corrected: S3784 says what it plants; S3799 = edge, minimizer-only by construction (`view_edge` derives `edge` from list/pay/accept/adist); S3800 = minimizer-only adist. Matrix: S3784 S3799 S3800 detected, 0 undetected, 0 unreached.
- **FIXES-1** DONE. The shared bound is now `tests/lib/heapcap.h` (`set_cap`: RLIMIT_DATA, or the live-heap budget under `-DGROWTH_HEAPCAP` + `--wrap`), MOVED out of tests/growth/growth_driver.c (which includes it; both builds compile). product_check's decline row calls it in its forked child; the RLIMIT_AS code, the `__SANITIZE_ADDRESS__` NOTE branch and the ASan pin adjustment in run_core_tests.sh are deleted (pins 309/49 on every build). run_core_tests.sh adds the cap flags to the product_check build under ASan. Verified: plain run 309/49 PASS, k = 26; under ASan (`SANFLAGS=-fsanitize=address,leak LIBPCREC=build-asan/libpcrec.a bash tests/core/run_core_tests.sh`, build-asan from `make BUILD_DIR=build-asan CFLAGS='-O1 -g -fsanitize=address,leak'`) the row RUNS and PASSES, 309/49. Mac UNTESTED (RLIMIT_DATA is not enforced there); said in the row's comment, heapcap.h and tests/core/CLAUDE.md. The S3797 k-threshold (22) was measured under an address-space bound in r154; the row's S3797 plant re-check is in the mech1 job.
- **FIXES-2** DONE. run_core_tests.sh pins the summed inconclusive count (`PRODUCT_CHECK_INC=0`, read by awk over every PASS/NOTE line; portable to BSD). Today 0.
- **ACCEPT-2** DONE. `pcrec_dview_accepts(v)` beside the compare in internal.h (`cmp(v, all-zero) != 0`); minimize.c's filter and `pcrec_dfa_accepts_nowhere` read it; minimize.c's `no_accept` is gone. Byte spot check vs adec08455 (18 CLI compiles incl. `--no-captures`, `--features all` lookarounds): 0 DIFF. The full sweep is OWED.
- **COST-1** DONE. clo_walk's header names `make_state_plain`/`_prod`, `make_state_of[]`, `Mach.make`; "frames become 12 bytes" -> 16.
- **COST-2** DONE. dfa.c's make_state_t header and graph_form.md 3.2's as-built paragraph say "no product test inside the closure walk" and name the per-transition `if (sc.pr)` and the NULL `pay`/`edge` reads, measured within 1%.
- **PLAN** DONE. graph_form.md's carried-rows table: BUILD-KIND-ROW (COST-4, trigger U2c's first new product hook in `pcrec_build_dfa`) and ACCEPT-UNIFORM (ACCEPT-3, trigger the first stage that reads a product machine in an emitter/optimizer).
- **EXTRA, not in the ruled list** (found by running the mech gate's rows): lane gfu2bfix2's mech1 job ended RED with four rows UNREACHED (S3790, S3791, S3792, S3796): their SAB_REACH_POP regexes match call text in product_check.c that gfu2bfix2's 401138680 respelled from `&mn` to `mn` (pointer arguments). The four regexes follow the new spelling; `REACH_ONLY=1` over S3781-S3802: 22 rows reached, 0 unreached.
- Process note taken from the ruling: when a row plants one member of a compare+hash pair, also prebuild a plant of both (done here; skill-edit lane's).
- Sabotage ids S3803-S3810: none used.

## GATES

Local, done: `make strict` clean; `bash tests/core/run_core_tests.sh` rc 0 (plain, 13 checks; and under ASan as above); growth_driver.c builds plain and ASan+wrap; byte spot check; matrix S3784 S3799 S3800 green; REACH_ONLY S3781-S3802 22/22.

OWED, box batch b202612030457201051323 (owner gfu2bfix3, prio 200, snapshot of ab32efa11, each job waits for the previous to go green): `200-...strict`, `201-...sweep1` (emit_sweep vs adec08455, corpus + gfu2bfix's w.txt, expect 0 movers), `202-...sweep2` (same with `--no-captures`), `203-...mech1` (S3781-S3802), `204-...mech2` (the dfa.c/minimize.c rows + S746 S890 S3644 S3648 S1340, as gfu2bfix2 ran), `205-...test` (make test via perfrun). Read with `scripts/boxqueue status` / `scripts/monread gfu2bfix3 --wait`; logs under worktrees/.boxqueue/{done,failed}/. Sweep outputs in /var/tmp/pcrec-pcrec/scratch/gfu2bfix3/sweep{1,2}.movers.tsv.

## CLOUD RUNS

```
$ git ls-remote origin 'refs/heads/cloud/main/*/gfu2bfix3*'
ab32efa11b686cefb85d0f1301b0021f2e225c96	refs/heads/cloud/main/mech/gfu2bfix3-ab32efa
ab32efa11b686cefb85d0f1301b0021f2e225c96	refs/heads/cloud/main/test/gfu2bfix3-ab32efa
```

`scripts/cloudrun --owner main --kind test|mech --name gfu2bfix3-ab32efa --ref ab32efa11...`, both DONE rc=0; verdicts reach main as CLOUD-DONE. Axes kind not dispatched (no emitted-code change; the ruling's byte check is the local sweep).
