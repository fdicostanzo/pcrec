# rd27rch report — r219 FIX-NOW items on restartd27

STATE: complete except the queued make test (OWED).

## Fixes
- F9: rebased onto main 7c46e2e10 (3d-B). The only conflicts were the four generated pin files (d3_census, d3_floor, rxtsource, startset s2): took main's side, then `regen_pins.py` regenerated them on the result (lost=0, problems=0); `make cloud-reweight KIND=ubsan` and `KIND=asan` left the shard tables unchanged (cloud_population PASS).
- F4: `tools/checkrxt.py` deleted. It was a SyntaxError wired to nothing, and `tests/harness/run.sh` already checks every case; CLAUDE.md and AUTHOR_REPORT updated.
- F3: `tools/sweep.py run` exits 1 on any FAIL, BUILDFAIL or DRIVERFAIL, or on zero checks. Drill: scratch copy with `(?<=a)b`'s python text changed to `(?<=a)a` -> FAIL lines, `SWEEP RED: fails=3480`, rc=1; clean run 547177 checks, rc=0.
- F2: `run_lever.sh` pins `CASES=332` (305 + 27) and `REACH_FLOOR=15` (distinct blocks whose lever artifact carries `rx_prime_fwd(subject, subject_length, scan_position)`, the primed NEXT reseed). Drills: scratch copy without `empty.rxt` -> passed 303 (pinned 332), red; every pattern rewritten -> reach 0, red; `REACH_FLOOR=16` alone -> red on reach only; `CASES=333` -> red.
- F1: `reach_r219.rxt` (+ `reach_r219.gen.py`, tests/lib/p2gen.py spec), 27 cases, header says derived from r219 REACH, code-aware, not blind. Expectations from libpcre2 10.46 via p2gen; all 27 re-checked with python `re` (alternation lookbehinds via the critic's rewrites), 0 disagreements.
- F5/F7/F8 docs: coverage statement in the dir's CLAUDE.md (12 python-unverifiable cells libpcre2-verified at r219; zero-reach site list); "76 blocks (68 distinct patterns)".

## Reach
- Stale-s0 mutant (the critic's plant: line `forward_state = scan_position ? rx_forward_primed_seed_state[...] : 0;` replaced by `forward_state = 0;` in the `(?<!ab)c` product artifact): old corpus subject `abcbcac` -> match 4 5 in original and mutant (blind); new case `n "abcabc"` -> original nomatch, mutant match 5 6 = RED.
- K=-1 `(?<=b)a+(?<=ba)c` `baabac` reaches the primed reseed. NOT coverable: K=-2 `(?<=ab)(?=c)` and primed run-pinned reach on no subject over {a,b,c} to length 7 (REACH-1), so no case; recorded in the file header.

## Checks run
run_lever.sh PASS 332 cases / reach 15 (12 s); `tests/harness/run.sh tests/lookaround/d27_restart` 332/0/0; `make strict` clean; run_axes `--engine=dfa` on reach_r219.rxt: 0 UNDOCUMENTED refusal; regen_pins lost=0; cloud_population PASS. src/ untouched (no start_readers/anchor checks needed).

## Plan rows proposed
- [UTF8-RESTART-CELLS] UTF-8 restart cell set (RS-5: block points and landings inside a character; START0 SEEK). Trigger: U3 step 4 default flip, or any change to the utf8 landing/seek emitters; ask first whether another corpus already covers it.
- [RESTART-REACH-MATRIX] site x (corpus block x arm) reach matrix from gcov of restart_theory's site anchors (rssites.py), floor >= 1 SENSITIVE case per admitted ADMIT row, plus a landing-aware CTRL in sweep.py (stale and 1-byte reseed). Triggers: a new or changed ADMIT row (3d-D un-deferred), U3 step 4's flip (retires run_lever.sh; the useful arm becomes the VM twin), the next change to `pf_emit_ofs_reseed` or `pf_moved_reseed_of`. BOONIES weight.

## Owed runs
Job `200-main-rd27rch-test` (make test via perfrun, hours guard 01:00-18:40), queued; a fresh agent reads its verdict (`scripts/monread`). Last rulings entry applied: none (rulings file empty).
