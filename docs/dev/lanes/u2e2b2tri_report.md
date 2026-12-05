# u2e2b2tri report

## Premise test
Job 320-u2e2b2fix-test job.log.make, the three red lines:
- `make[1]: *** [Makefile:740: test-codegen] Error 1` (known K37/TT-9, fixed by u2e2b2abi2 on this branch)
- `make[1]: *** [Makefile:1509: test-memfn-arch] Error 1`
- `make[1]: *** [Makefile:1679: test-compound] Error 1`

## Diagnosis
Both unknowns are test-side, new with step 2's added text/data, not product defects.
- test-memfn-arch (C4 arch-blindness detector): `FAIL: NEW architecture vocabulary: tests tests/lookaround/product_prime.gen.py class 1 (isa-name): 1 hit(s), 0 allowed; first new at line 36: "s=['abx', 'acx', 'adx', ..."`. The new step-2 fixture uses the subject string "adx", which is the ADX ISA name.
- test-compound (G7 lever fence (c)): `FAIL (c) the lever is mentioned on the public surface: docs/spec/registry.md §6¶3b ... --harness=product`. Step 2's new `primed` seed row text (registry.md §6¶3b) names the lever without the `harness-only` marker the fence requires on docs/spec lines.

## Defect class
Step 2 added a subject string and a spec sentence that trip two standing fences (C4 vocabulary scan; G7 lever-name fence). Rule: tests/memfn CLAUDE.md C4 (no ISA vocabulary outside the allowlist) and tests/compound run_lever_fence.sh (spec lines naming a lever carry `harness-only`). Siblings: existing "adx" subjects are 3 allowlist rows (c4_allowlist.tsv); `--harness=product` in docs/spec is 2 lines, tuning.md and registry.md §6 (cli_flag row) already marked, §6¶3b was the only unmarked.
Class-level fix shape: the author's own gate (make test-memfn-arch / test-compound) was not run before delivery; both fences are per-line and the fix is local. No allowlist row added (allowlist touched 5 times in 14 days; avoided by renaming the subject instead).

## Fix
- docs/spec/registry.md §6¶3b now reads "test-only (harness-only) `--harness=product` lever".
- tests/lookaround/product_prime.gen.py and product_prime.rxt: subject "adx" renamed "aex" (the pattern `(?<=a[bc])x` rejects both identically; expectations unchanged).

## Drill
Red before: job 320 log lines above (same text exists at base). Green after, on this branch, each run alone with nice -n 19 make -j2: test-memfn-arch rc=0, test-compound rc=0, test-lookaround rc=0, test-codegen rc=0 (final run). Logs: /var/tmp/pcrec-pcrec/scratch/u2e2b2tri/{arch,comp,la,cg}.log.

## STATE AT HANDOFF
Complete. Rulings file: no R-n present (empty/absent). Owed: none; manager queues the full make test.
OWED: none
