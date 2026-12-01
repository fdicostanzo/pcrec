# l3close report

OWED: none. STOPPED at step 2 by the premise rule: the re-pin and the green cloud verdicts already exist on main; nothing left to pin or dispatch.

## STATE AT HANDOFF
OWED: none
Branch lane/l3close cut from main bcfd4fc7d. Premise test passed (d92d672be resolves, ABI_EXPECT=112). Rulings file empty at every re-read (no R-n applied). Only this report and its history-index line are committed; no src/, cli/, lib/ or memfn/src/ edit, no pin edit. Scratch: /var/tmp/pcrec-pcrec/scratch/l3close/ (d3check.log).

## MECH RED TRIAGE
Run 45034890369 (cloud/main/mech/l3land): one failed shard job, 64/90; gather red as its consequence. Its job logs now return HTTP 502 from the API, so the failing row is taken from lane l3mechtri's report (docs/dev/lanes/l3mechtri_report.md), which read the same shard: S501-walk-look-consumes, BUILD-FAILED / ANOMALY.
- Defect CLASS: a sabotage plant's SAB_AFTER replacement text went stale against the source it edits. K147 (04ad1e0ca) made `ss_walk` return void with an in/out accumulator; S501's by-value text no longer compiled. Not an L3 effect: src/facts/startset.c is byte-identical between main and the L3 branch.
- House rule broken: a plant must compile and be DETECTED, never BUILD-FAILED (tests/mech/CLAUDE.md anomaly rule; the re-aim convention).
- Sibling count: `git grep -l ss_walk -- tests/mech/sabotages` = 7 rows (S122, S48, S498, S499, S500, S501, S588); only S501 failed, and later full mech runs on main are green, so the other six compile.
- Class-level fix shape: a plant-compiles check at the compiler's change site (a K that changes a function signature greps tests/mech/sabotages for the name). Not built; not needed now.
- Status today: FIXED by 0aa8d52be (l3mechtri, S501 re-aimed, test-only), on main. Later mech runs on main are success: cloud/main/mech/l3mechtri (45054249999), u4land (45075286825), suite-b204ffd (45089242923). Not a regression.

## D3-FLOOR RE-PIN
Already done on main: a243b8f30 "D3-FLOOR re-pin at the L3 landing (abi 112)" (kit's OK, R-3 of l3land_rulings.md), covering the same classes as ruling R. CHECK mode run at this tip (D3FLOOR_KEEP=1 scripts/boxlock run --label l3close-d3check, log d3check.log): all four cells ok, failed_cells=0, 60 plants ok of 60, "checks failed: 0". Cells: byte/c-default compiles 5327 failed 487 census 90; byte/c-vm 5328/486/251; utf8/c-default 5398/416/133; utf8/c-vm 5375/439/325. These equal the l3land diff numbers, so no member is lost and nothing needs re-pinning. No commit of the pin files.

## CLOUD RUNS
None dispatched: a re-run would repeat green runs on the same population. Axes on main after the re-pin: cloud/main/axes/l3fin (45040330855) success and suite-b204ffd (45089093187) success; mech as above. The two red runs (axes l3land 45034840032, mech l3land 45034890369) were the stale D3 pin and the stale S501 plant, both since fixed.
