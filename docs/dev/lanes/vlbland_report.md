# vlbland report

## STATE AT HANDOFF
Code commits are final at 103c9abe7 (three: S3711 bound, DD-13 ceiling, floor re-pin). Rulings file was empty throughout (no entries applied).
OWED: none
Queued, verdicts NOT read yet (watched by queuewatch/monread, owner vlbland): box batch `b202612030049493234833` (build, strict, test, floors, mech) and the three cloud runs under CLOUD RUNS.

## FLOOR REPIN
Commit 103c9abe7. `VARIANT_PINS` in scripts/emit_sweep.py is re-pinned from a measurement ON THIS TREE (62c938174, corpus 7,880 rows), not from vlbfix2's scratch numbers: those are for main f979cbfbd, whose corpus differs, and vlbfix2's `floors_base` run never wrote a pins file.
- Job `300-vlbland-b202612030028393382850.floorsmeas`: `emit_sweep.py --ref 62c938174 --tree-rev 62c938174 --variant all --no-self-check --emit-pins`, 819 s, a == b.
- It read the same reds as main: `TAG FLOOR side a/b: no-callout 44 < 45` in every cell and `no-dfa-overflow 1 < 3`. So the defect is pre-existing on main, as vlbfix2 found; the commit says so and closes the small-fix list's stale VARIANT_PINS item.
- Pasted through pprint (width 120); the re-read dict equals the pins file cell for cell. TRACE_VARIANT_RECORDS_FLOOR is untouched.

## S3711 BOUND
Commit ed3464c9a. Cause: vlbfix5 capped gate 10(a) only. Section 6 of run_lookaround_diff.sh runs tests/lookaround/vlb_accept.py, whose two doubling-chain cells (k = 2000, 2001) compile under a bare 60 s `subprocess` timeout. On the S3711 plant that compile reaches 4.2 GB in 8.3 s (measured under `scripts/watchdog -m 4g`), so a 60 s timeout lets it reach tens of GB: the lost runner of cloud shard 66 (run 47027275422).
- Fix: patterns over 4096 bytes in vlb_accept.py go through `scripts/watchdog` with `pcrec_run --hostile`'s bounds (wall 60, CPU 20, RSS `PCRECRUNMEM` = 512m). A watchdog kill (122/123/124) and a bare timeout are CRASH, never a refusal. Short patterns keep the bare call: watchdog costs ~170 ms a call (gen_timeout.sh's measurement) and the other 470 cells cannot blow up this way.
- Python cannot source gen_timeout.sh, so the same watchdog flags are written in vlb_accept.py; the script's own call sites already use `pcrec_run`, and the token is in no data string.
- Clean run (`PCREC=build/pcrec`, under `watchdog -m 4g`): rc=0, 11 passed / 0 failed, 91 s.
- S3711 plant (tools/review/plant.sh, built into scratch): rc=1, 9 passed / 2 failed: section 6 (`bad=2`, both chains CRASH) and gate 10(a). 94 s, against 194 s before the fix.
- Peak memory: build/watchdog.log shows every kill at 630-640 MB peak (inner watchdog, 512m cap, sampled). The outer `-m 4g` watchdog's own peak line (224 MB) does not see the setsid'd inner tree, so it is not the evidence; the per-compile kill lines are. All are far under 2 GB.

## LANDING CHECKS
- DD-13 ceiling: tests/codegen/run_dfa_stamps.sh pinned 655. The `make test` log of vlbfix4's box job (`304-vlbfix4-b202612021738152507740.test`) reads `618 refused`, so N + 24 = 642 and the pin did NOT already equal it. Re-pinned to 642 (commit 45c58599e), comment updated. The final `make test` below re-measures it.
- vlb_accept pins: the clean run above passes section 6 (`total=472 both=255 divergent=35 pcre2only=4 bad=0` and the second line).
- `make -s test-plan-lint`: PASS (45 plants, 18 rules). `make test-claudemd-size`: 466 files within limits, 13/13.

## GATES
Box batch `b202612030049493234833`, owner vlbland, at 103c9abe7: `300-...build` (make -j16), `301-...strict`, `302-...test` (perfrun), `303-...floors` (emit_sweep --variant all, floors ON, exits nonzero on a red), `304-...mech` (S3711 plus the 19 other shard-66 rows from tests/ci/cloud_mech_shards.tsv; the matrix exits nonzero on an undetected row). All OWED.

## CLOUD RUNS
Dispatched with `scripts/cloudrun --owner main --kind K --name vlbland-103c9ab --ref 103c9abe7cb78afc63c8116f69d6de117a81c13a` for test, mech, axes. `git ls-remote origin 'refs/heads/cloud/main/*/vlbland*'`:

```
103c9abe7cb78afc63c8116f69d6de117a81c13a	refs/heads/cloud/main/axes/vlbland-103c9ab
103c9abe7cb78afc63c8116f69d6de117a81c13a	refs/heads/cloud/main/mech/vlbland-103c9ab
103c9abe7cb78afc63c8116f69d6de117a81c13a	refs/heads/cloud/main/test/vlbland-103c9ab
```
Verdicts arrive as CLOUD-DONE to main.
