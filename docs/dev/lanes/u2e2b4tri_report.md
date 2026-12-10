# u2e2b4tri report

STATE: done (R-1 applied the re-pins)

## Premise test

Job 390-u2e2b4fix-test (tree 9b85e4d4, = this lane's base), job.log.make:

    6251: make[1]: *** [Makefile:683: test-rxtsource] Error 1   (checks failed: 11)
    10694: make[1]: *** [Makefile:1725: test-startset] Error 1  (checks failed: 1)

Reproduced on this branch: `nice -n 19 make -j2 test-rxtsource` -> the same 11
FAILs, Error at Makefile:683 (scratch log $PCREC_TMPDIR/scratch/u2e2b4tri/rx.log).
test-startset was NOT re-run here (its single red is a manifest membership
check whose cause is readable from the job log; a rerun is ~minutes of
-j2 box time and the fix needs the census run anyway).

## Diagnosis

Both reds are one cause: step 4 added tests/lookaround/product_resolve.rxt
(1 file, 9 blocks, 104 case lines) and did not re-pin what a new .rxt file moves.

test-rxtsource, quoted:
- `FAIL: census MOVED: found 350/7930/119597, pinned 349/7921/119493.`
  (CENSUS_FILES/BLOCKS/LINES, run_rxtsource_tests.sh:419-421). Delta +1/+9/+104.
- Cascades from the same delta: `file list: found 350 ... pinned 349`; C1 legs
  A/B/C block-row counts (7930 vs 7921); `case-row derivation DOES NOT
  reconcile: 110090+635+8872 = 119597, census 119493`; C3 `discovered 346 entry
  files, expected 345`; W23-S7 corpus control `entry files 346 (wanted 345)`
  (the "[resolution] ... basic_freq_bigram" lines under it are just the
  check's listing of the 4 fragments, not a separate defect).
- C3 pins: `PASS got 41200, pinned 41096` (+104); `verifiable got 44635,
  pinned 44531` (+104); `C3 DOES NOT RECONCILE: 41200 + 0 + 78304 - 3 + 89 + 7
  = 119597` (SKIP stays 78304, NOPYTHON stays 3422: every product_resolve case
  is python-verifiable, same shape as product_prime.rxt).
- Needed values: CENSUS 350/7930/119597; RUNSH_FILES/BLOCKS/LINES (lines
  556-558) 325/7925/119580 (census minus known_fail 1/5/17 minus findings
  24/0/0, as the check's own PASS line derives); C3_PASS 41200; C3_VERIFIABLE
  44635. CENSUS_ENTRIES follows from CENSUS_FILES - CENSUS_FRAGMENTS.

test-startset, quoted: `FAIL: [vm-movers] vm: movers vs
manifest_s2_vm_forced.tsv: 7 not in the manifest, 0 manifest rows not movers`
-- MOVER-NOT-IN-MANIFEST tests/lookaround/product_resolve.rxt at :28 :41 :61
:116 :141 :170 (six lines printed, count says 7; the seventh ID shares a row
key with another and is only found by the census run). Everything else in
that section PASSes (checks failed: 1, all other [vm-*], [dfa-*], [cf-*] green).

Why (c) was green and step 4 is red: (c)'s lane (u2e2b3c) did re-pin both
files for product_value.rxt (d268b8db9: rxtsource +20/-.., manifest +6 rows);
step 4's lane did not for product_resolve.rxt.

## Defect class

Process/scope defect, not a product defect: "a new corpus .rxt file's
population deltas (rxtsource census, RUNSH, C3, vm_forced/vm_auto/s3_dfa mover
manifests) are hand-applied by whichever lane adds the file". Rule broken:
BOILERPLATE "Delivery bar: RE-PIN EVERY MANIFEST/COUNT/PIN YOUR CHANGE MOVES in
the same delivery". Sibling count: `git log --since=14.days` on
tests/rxtsource/run_rxtsource_tests.sh = 12 commits, on
tests/startset/manifests/manifest_s2_vm_forced.tsv = 12 commits (the lookaround
corpus files alone: product_prime, product_prime fix, product_value, now
product_resolve, and product_edge next). This is far past the "third patch in 14
days" STOP line.

## Fix

NOT APPLIED. The brief's STOP RULE (a third patch to the same pin in 14 days ->
STOP and report the scope defect) is long exceeded (12), so I stopped at the
diagnosis. The mechanical fix, ready for the manager to ratify or hand to a
fresh lane, is:
1. rxtsource: set CENSUS_FILES/BLOCKS/LINES 350/7930/119597, RUNSH
   325/7925/119580, C3_PASS 41200, C3_VERIFIABLE 44635, each with the
   existing dated-comment convention ("u2e2b4: +1 file product_resolve.rxt,
   9 blocks, 104 lines, libpcre2-generated, all python-verifiable"). Rerun
   test-rxtsource; the check's own measured numbers are the oracle (do not
   self-derive).
2. startset: regenerate the vm_forced rows for product_resolve.rxt with
   census_s1.py (the header names it) on the current build, add the 7
   rows (the check prints 6 IDs; the census gives the 7th), plus a dated
   header comment. Check whether manifest_s2_vm_auto.tsv/manifest_s3_dfa.tsv
   move too (the job log shows only vm_forced failing, so likely not).
3. Class-level shape (for the scope decision, not mine to build): every new
   lookaround-corpus file repeats this ritual; a lane-owned "population delta"
   step in the lane DELIVER/lanecheck for any lane that adds a tests/**.rxt
   (run test-rxtsource and test-startset targets as part of its own done
   gate) would end the cycle. The cheap form is a requirement in the brief
   template, not new machinery.

lane/u2e2b5 (step 5, adds tests/lookaround/product_edge.rxt, 202 lines): its
diff against this base touches NO file under tests/rxtsource or tests/startset,
so it will hit the SAME two reds from product_resolve (unfixed) AND its own
product_edge delta on top (+1 file and its blocks/lines/C3/mover rows).
Whatever re-pin lands for step 4 must be followed by a second one in step 5; the
manager should carry the step-4 pins there and require step 5 to measure its own
product_edge delta.

## Drill

None: no change made, so no red-before/green-after. Red-before is the
reproduced test-rxtsource run above. `make test-codegen` not run (no edit).

## STATE AT HANDOFF

OWED: none

Head: branch lane/u2e2b4tri (report-only commit on 9b85e4d4f). No rulings
file entries (empty; last R-n: none). Owed runs: none. Open: manager decides
whether to ratify the mechanical re-pin (steps 1-2 above) or rule on the scope
defect first.

## UPDATE (R-1, main 2026-12-05): re-pins applied
- run_rxtsource_tests.sh: CENSUS 350/7930/119597, RUNSH 325/7925/119580, C3_PASS 41200, C3_VERIFIABLE 44635, each history clause naming product_resolve.rxt.
- manifest_s2_vm_forced.tsv: 7 rows (:28 :41 :61 :93 :116 :141 :170) taken from census_s1.py output (BENCH pointed at empty dirs; only product_resolve rows extracted), plus a dated header line. vm_auto and s3_dfa gained 0 rows.
- Drill: red before (quoted above); after: `make test-rxtsource` checks failed 0, `make test-startset` all sections checks failed 0, `make test-codegen` rc=0.
- STATE AT HANDOFF: last ruling applied R-1; owed runs none. Step 5 still needs its own product_edge delta.
OWED: none
