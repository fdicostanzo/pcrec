# k178fix3 report: triage of K178's six red suites

## Summary

Job 490-k178fix2-test (log `worktrees/k178fix2/build/k178fix2-test.log.make`) went red in
test-codegen, test-resource, test-prechecks, test-lookaround, test-endmark, test-alloc. All six
read as class (a), expected consequences of K178 (never-match proof reads reachable states only;
K178's new corpus rows), with NO class (b) defect found. Five are re-pinned in commit a3cb4fce4.
One sub-check is OPEN: [facts-e3] has lost its widened-domain witness (see Per suite). The
validated re-runs are OWED (queued, see Runs); nothing below is claimed green yet.

## Per suite

- test-alloc (read first, rc 2). First FAIL, log line 11913: `W6 (compound split): 1100 of 1166 forced allocations were SUCCEEDED THROUGH anyway -- first at N=43`. Class (a): W6's single-shot absorption count is an exact D110 pin (1080) whose own comment says allocation-shape churn on the compound path re-pins it. Sustained failure is still 0 of 1166 (every outer failure diagnosed, rc -1), so the fallback path neither leaks nor misbehaves. The reachable-state walk allocates inside each part compile, adding absorbed points. Fix: pin 1080 -> 1100, cause named (tests/core/alloc_check.c). rc 2 is the script's failure count, not a crash.
- test-codegen. First FAIL (log 3773): `[agreement] the empty-engine bucket differs from its named manifest -- only: $a ... ab\zcd` (19 patterns, none missing). Class (a). All 19 were run against libpcre2 10.46 (all subjects over `abcxyz-<nl> _` to length 5, every start offset 0..len, 654321 trials per pattern): 0 matches for every one, so each is genuinely never-matching. Fix: 19 names added to EMPTY_MANIFEST in tests/codegen/run_dfa_stamps.sh with the evidence in a comment. `git log --since=14.days` on that file shows no prior row for this cause (rule 7 clean).
  Second FAIL (log 4235): `[facts-e3] the witnesses reach 4 of the 3 routes and 0 widened-domain pin(s)`. OPEN. The witness `\zabc` (tests/codegen/run_facts_checks.sh, E3W) is now the empty engine (route `empty`, so 4 routes, and it no longer supplies the widened-domain case: unanchored route, DFA_PF_NONE prefilter, pin != none). I searched about 150 candidates and flag combinations on the k178fix2 binary for a replacement (unanchored + `RX_DFA_PREFILTER "none"` + pin != none) and found none; on the default route such patterns (`\Sabc`, `(?:\z)abc|abd`) are `cover`, and any deny that returns them to `unanchored` also restores a prefilter. Not edited. Needs a decision: either a hand-built witness found with the K178 binary and the E3 route table, or restate the widened-domain clause (the pin's kind gate, src/gen/emit_dfa.c us_run_pin) against `cover`. `\zabc` could simply be dropped from E3W with the 4-route count fixed, but nwide would then be 0.
- test-resource. Its first FAIL are the same [agreement]/[facts-e3] lines (it chains the codegen stamps) plus `[F6(b)] [D110] the allocation-failure injector's own verdict is non-clean`, which is exactly the W6 line above. Class (a), covered by the codegen and alloc fixes; no separate edit.
- test-prechecks. First FAIL (log 5155): `[2.1] abc(?=x)$: RX_END_WINDOW is "none", expected "4"`. Class (a): `x` then end-of-subject is now proven never-matching, so the pattern is the empty engine. Fix: the row becomes `abc(?=\n)$%%4` (the same zero-width-lookahead witness that CAN match, "abc\n"); the stamp was checked on the k178fix2 binary (window 4, unanchored), with the cause in a comment in tests/codegen/run_prechecks.sh.
- test-lookaround. First FAIL (log 5583): `§1 population: tot_blocks is 561 on HEAD, not the 548`. Class (a): the growth is K178's own corpus file tests/assertions/never_reach.rxt (+13 blocks, 105 cells; `git diff --stat 53abeefdc..HEAD -- tests/assertions` shows only that file and its generator). The run's own B == C arm and cell-fidelity arm both pass on all 11378 cells of 353 blocks against libpcre2. Fix: DELTA 6 in tests/lookaround/run_expansion_diff.sh with every moved literal named (561/13249, 353/11378, 353/465, identity 79/111, lookaround 266/323, and the policy counts).
- test-endmark. First FAIL (log 11542): `BAD form tests/possessify/composition_d27.rxt:488: built -, probe one-seed` -> `[census] 1 artifact(s) disagree`. (The population numbers in the brief belong to test-lookaround; endmark's one disagreement is this row.) Class (a): `-+?(?:(?=\w)|(?<=\w))$` is one of the 19 confirmed never-matching patterns, so its artifact is the empty engine with no end_mark fact, while the committed probe census (b3rev at e8ca1252) priced it as a one-seed `$` machine. Fix: tests/endmark/run_b3_checks.sh reads the `never_matches` fact and accepts an empty-engine artifact only for ids named in an explicit EMPTY_NOW set (this one row); any other empty artifact still fails as a form disagreement. The 266-row census and its floors are unchanged.

## Fixes

Commit a3cb4fce4 (lane/k178fix3): tests/codegen/run_dfa_stamps.sh, tests/codegen/run_prechecks.sh, tests/lookaround/run_expansion_diff.sh, tests/core/alloc_check.c, tests/endmark/run_b3_checks.sh. No src/ edit. No corpus (.rxt) change, so no pin regeneration owed; no abi change. Not fixed: [facts-e3] witness (above).

## Runs

Nothing re-run yet: the box was held by queue job 491-k178fix2-mech for the whole session. OWED: queued job `700-k178fix3-suites` (build with `make -j8`, then each of the six suites alone; per-suite rc lines `SUITE test-X rc=N` and logs `build/k178fix3-test-X.log` in worktrees/k178fix3). Expected: all green except test-codegen/test-resource's [facts-e3] until the witness decision. The libpcre2 confirmation program is in scratch `k178fix3/chk.c` (not committed). Validated only so far: the replacement prechecks pattern and the census fact format, by hand on the k178fix2 binary.

## STATE AT HANDOFF

Branch lane/k178fix3 at a3cb4fce4 plus this report. Rulings file docs/dev/lanes/k178fix3_rulings.md was empty at start and at end (no R-n applied). OWED: job 700-k178fix3-suites verdicts; the [facts-e3] widened-domain witness replacement. No class (b) defect seen, so no src change proposed.
