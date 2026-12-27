# r66fix report — R-66's r401 fixes and three cloud reds

STATE: done

## Summary
Branch lane/r66fix, cut from lane/memfn-r66 at 61713c02e. Doc and comment fixes from review r401, three cloud reds of run 52151200318 fixed, and r401's pending full G2 BASE/TIP diff run. No emitted byte moved: pffind.c's diff against 61713c02e is comments only. No abi, no new ids. Main and R-62 were not merged.

## Disposition by finding
- REACH-1/REACH-2: own_byte_test's header (memfn/src/pffind.c) now says the test is written at every pf_memchr_use use (R-66 widened, main's ruling r66-once-sites (a)), "a site may run once a search; there the test is one byte compare", citing r401's sample (15 of 66 sampled sites reached once a search). The false "every use is reached again" sentences are gone from it and from the `pf-own-byte` row in docs/spec/registry.md.
- BOUNDS-1: pffind.c's file header no longer says the AT_N back row writes "no empty test"; it says the `lo < n` guard on the own-byte test is the empty test now and is load-bearing (S5800 faults without it). integration.md's Q-R7-2 record was not touched (the brief named only pffind.c and the registry row).
- GENFORM-4: pf_memchr_use's patched comment is reflowed; own_byte_test's header says the E-find rendering (the window search's memchr, window_find.c B-memchr) is left bare.
- COORD-1: the registry row says the new text counts toward the DFA's emitted-size cap (one pattern's engine_why figure moved by 57 bytes) so a pattern just under the cap can switch from DFA to VM where the deny keeps it, as span-vector's row does.
- PLAN items, no code, one line each with its trigger:
  - GENFORM-1: one kit own-byte primitive for the still-bare memchr writers (window_find.c B-memchr, ofsskip.c fn-memchr body, precheck.c PC1 landmark loop); trigger: a measured slow text on one of them (D77).
  - GENFORM-2: fold own_byte_test, ofsskip.c ofs_pair_text's inline test and window_find.c's guard ternary into that primitive; trigger: GENFORM-1's build.
  - CHECKS-1: a mech arm for G2's own-byte family or a guard-page subject in run_arm_pins check 9 (S5800 is caught in mech only by the pf-memchr-back digest pin; G2 catches it in make test); trigger: the next S58xx plant that only a pin catches.
  - CHECKS-2: G2 floors per class (one-member unbounded, bounded, AT_N at lo == n); trigger: a G2 floor re-derivation.
  - CHECKS-3: an arms fixture or G2 cell for the NOP bounded one-member row (the DFA hat seek, e.g. `\bx\w*`); trigger: any edit to that row.

## Cloud reds
Run 52151200318 was still in progress, so `--log-failed` returned no logs; each red was reproduced locally on the tip instead.
- (a) shard 10 test-memfn-arch: tests/axes/memfn_arm.py's pf-own-byte comment named the ISA levels; reworded arch-free. `bash tests/memfn/run_arch_blind.sh`: 32 passed, 0 failed.
- (b) shard 6 test-cpset-structure: the manifest drifted in two EMITTED_BYTES rows, `a(b|c)+d` 41934 -> 41991 (+57) and `[a-z]+@[a-z]+` 44286 -> 44351 (+65). Each artifact differs from its `--memfn=no-pf-own-byte` twin by the one own-byte line, and the deny sizes equal the recorded ones. Re-recorded in tests/codegen/manifests/m5_stage1_stamps.tsv, with a history note in run_cpset_structure.sh; the suite passes (29/0).
- (c) shard 4 test-core: the four twin pins. For each of the two flags and two patterns the tip's artifact differs from the deny's by the one own-byte line, and the deny hashes to the old pin. Re-pinned (aaea7b8009cfa451 -> eec5b14aea61727b for `(?<=ab)c`, 532569d0a2319e20 -> e94de771da29fb17 for `(?<=a|bc)c`) in tests/core/run_core_tests.sh, the only reader by grep; `make test-core` rc=0.
- (d) shard 13 test-remover: not R-66's (main's K273); not touched.

## Identity
docs/dev/lanes/r66build_evidence/ident.py, BASE 6a337a2e9 build vs tip, level none, no composition arm: byte c-default 979 movers, utf8 c-default 1099, c-vm 0 and 0, each with one engine-why line the classifier does not own (COORD-1's, as in r66build). With `--memfn=no-pf-own-byte`: 0 movers in all four cells. Equal to r66build's 979/1099 and 0 under the deny. pffind.c's diff against 61713c02e has no non-comment line.

## Base vs tip
Mac, CC=gcc-16, BASE a `git archive 6a337a2e9` export.
- make test-memfn-g2: 10 failure lines at BASE and 10 at tip, the same ten (SIMD family x5, find-any, one-member, rows (b) never chosen, window, window traced); host reds. No tip-only failure.
- test-codegen: 37 FAIL lines each, identical.
- test-rxtsource: BASE 4, tip 2 (the C1 leg lines are BASE only); no tip-only failure.
- test-registry: rc=0 both. test-spec-history: rc=0 both. run_arch_blind.sh: 0 failed.
- make strict: rc=0.
Not run here: g2simd and simdfloor (arm64 Mac).

## Cloud runs
Dispatch is the lane's last act, from the tip that carries this report (`scripts/cloudrun --owner kit --kind test --ref <tip>`, then `--kind mechrows --rows S5800,S5801,S5802,S617`). The run ids exist only after this commit, so they are in the handback message to the manager, not here.

## Charter vs committed
All of A and B(a)-(c), and C, are committed. B(d) deliberately untouched. Integration.md's Q-R7-2 record still carries the old "no empty test" phrasing (BOUNDS-1's r401 text proposed a pointer there; the brief listed only pffind.c).

## STATE AT HANDOFF
Rulings file docs/dev/lanes/r66fix_rulings.md was empty at every check (start, commits, report); no entry applied. Mac suite lock released.
OWED: none
