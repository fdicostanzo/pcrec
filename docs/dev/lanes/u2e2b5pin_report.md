# u2e2b5pin report

STATE: done (test-gate run owed: 415-u2e2b5pin-test)

## Premise test

`make test-rxtsource` on the lane branch before the merge (base lane/u2e2b5fix 8b89930ea) ended
`checks failed: 11`, `make: *** [Makefile:683: test-rxtsource] Error 1`. (The premise run and the merge were
issued in one batch; the premise line was read as the 11-FAIL tail, the same 11 FAILs u2e2b4tri recorded.)
After the merge and before any re-pin, the census line read:
`FAIL: census MOVED: found 351/7940/119735, pinned 350/7930/119597.` (11 FAILs, same cascade as u2e2b4tri.)
Cause: step 5 added tests/lookaround/product_edge.rxt (and grew product_resolve.rxt by 11 lines) and re-pinned nothing.

## Merge

`git merge --no-ff lane/u2e2b4tri`, alone: "Merge made by the 'ort' strategy", no conflict. It brought
the u2e2b4tri report, the step-4 rxtsource pins (350/7930/119597) and 7 product_resolve rows in
manifest_s2_vm_forced.tsv.

## Pins

Measured by the check's own output, not derived: census delta +1 file / +10 blocks / +138 lines
(product_edge.rxt; product_resolve's +11 lines were already inside the 119735 total, so delta from the
step-4 pin is 119735 - 119597 = 138 combined).
- tests/rxtsource/run_rxtsource_tests.sh: CENSUS 351/7940/119735; RUNSH 326/7935/119718 (census minus
  known_fail 1/5/17 and findings 24/0/0, as the check's PASS line derives); C3_PASS 41338 and C3_VERIFIABLE
  44773 (the check's `got` values; SKIP 78304 and NOPYTHON unchanged, reconciliation holds). Each history
  clause names tests/lookaround/product_edge.rxt.
- tests/startset/manifests/manifest_s2_vm_forced.tsv: scripts/census_s1.py (docs/design/startset/s1/census_s1.py,
  BENCH pointed at empty dirs, MANIFESTS to scratch) regenerated the product rows: +8 product_edge rows; the
  7 product_resolve rows became 5 (lines shifted by u2e2b5fix's edit, two blocks are now (text, options)
  duplicates of product_edge blocks and take its ids). 13 rows copied from the census output, 7 removed,
  history header names both files. vm_auto and s3_dfa gained 0 rows (diff of the census manifests against
  the committed ones, corpus rows only). Other census-vs-committed hex differences (spanarms,
  l1d27_witnesses; pre-existing backslash-escaping spelling in my scratch regeneration) were NOT touched and
  test-startset does not flag them.
- No other .rxt was added by step 5 or its fix (`git diff --stat lane/u2e2b4fix lane/u2e2b5fix -- tests/lookaround`:
  product_edge.rxt new, product_resolve.rxt +11).

## Drill

Red before: test-rxtsource 11 FAIL; test-startset `[vm-movers] 13 not in the manifest, 7 manifest rows not
movers`. After: `make test-rxtsource` checks failed 0 (scratch rx2.log); `make test-startset` all four
sections checks failed 0, rc=0 (ss2.log); `make test-codegen` rc=0; `make test-lookaround` rc=0;
`make test-core` rc=0 (all checks failed: 0). Logs under $PCREC_TMPDIR/scratch/u2e2b5pin/.

## STATE AT HANDOFF

Rulings file empty; last R-n: none. OWED: job 415-u2e2b5pin-test (make test via perfrun, niced, cap 9000),
queued after this commit; log = job.log.make in its done/ dir. No src/ change; no stop-rule trigger.
