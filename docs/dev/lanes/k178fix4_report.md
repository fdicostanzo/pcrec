# k178fix4 report: the [facts-e3] widened-domain witness after K178

## Summary

K178 proves `\zabc` never-matching, so it ships the empty engine and the [facts-e3] check read
"4 of the 3 routes and 0 widened-domain pin(s)". A corpus-wide search found NO matchable pattern
on the widened domain (ruling case 2), so the clause is restated deliberately: `\zabc` stays as the
empty-route witness (4th route), and the check asserts 0 widened-domain pins on matchable
(unanchored) artifacts. Tests only; no src/ edit, no .rxt change (no pin regeneration).

## Search

Premise test: `\zabc` on this build: `RX_DFA_SCAN "empty"`, `RX_DFA_PREFILTER "none"`, facts still
`kset_walk 97,98,99`, `run_pin 0` (derived), so the empty route is the 4th route.
Sweep (scratch `k178fix4/sweep.py`, not committed): every pattern row of every tests/**/*.rxt via
`--list-source` (354 files, 6201 distinct pattern+flag rows), each as byte and utf8 (non-UTF-8
rows skipped), `--features all`, under four flag sets: default; `--memfn=no-window-search`;
`-fno-req-handoff -fno-landmark-walk`; both. 45456 compiles, each `--emit-facts` + emitted
`RX_DFA_SCAN`/`RX_DFA_PREFILTER`. Result: 2702 artifacts are unanchored + DFA_PF_NONE; every one has
`run_pin none`. COUNT of unanchored + PF_NONE + pin != none: 0 (the matchable case). The only
pin != none artifacts with PF none are `attempt`, `cover`, `empty` (384 compiles, e.g. `ab\Gcd`) and
`rev-end`. The check has no generator of its own (a hand table), so there was nothing further to drive.

## Change

tests/codegen/run_facts_checks.sh section 8: `\zabc` row is now route `empty` (flags `-`, walk
97,98,99, pin 0 by hand); `empty` is treated like `unanchored` for the derived E3 rows; the
widened-domain count is split into `nwide` (empty route, must be >= 1, still proves the kind gate
`used=no`) and `nlive` (unanchored, must be 0: a nonzero count FAILS with a message to read it);
the route count is 4. Header comment records the sweep and keeps `\zabc` named as the pre-K178 witness.
No other reader of the "3 routes" text (grep of tests/, Makefile, scripts/; mech rows S306/S307 only
cite the attempt witnesses).

NOTED: the widened-domain pin path has no live matchable witness after K178 (a candidate dead
path for a later D77 look; no plan row).

## Runs

`bash tests/codegen/run_facts_checks.sh` standalone: `PASS: [facts-e3] 8 witnesses` (REACH: 8 over 4
of 4 routes; 1 empty-route widened pin, 0 live). Suites alone via `scripts/boxlock run -- make -C
worktree TARGET`: see the rc lines appended below (logs in scratch `k178fix4/test-codegen.log`,
`test-resource.log`).

## STATE AT HANDOFF

Branch lane/k178fix4, commit of run_facts_checks.sh plus this report. Rulings file empty (no R-n).
No class (b) defect; no answer differed from libpcre2 (no matchable pattern was tested for a match;
none qualified).

Suite results: test-codegen rc=0, test-resource rc=0 (no make `*** [test-` error lines in either log).
