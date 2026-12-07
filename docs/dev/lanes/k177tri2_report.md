# k177tri2: triage of the RED make test of lane/k177fix (job 480)

## Summary
Premise holds: the log has the five `*** [Makefile:N: test-X] Error` lines (test-island, test-anchored-match, test-vm, test-prefilter-collapse, test-memfn-simdfloor). No WRONG ANSWER vs libpcre2 anywhere; no code-side K177 defect found. Four suites are class (a), TEST-side (expectations that predate rung 4b); test-island is class (b), load. Test fixes are committed (6f46b8b71). Validation of the fixes is OWED (queued, below).

## Per suite
1. test-island, first failing cell: `BUDGET WITNESS: island=0 chain=TIMED OUT after 10s: .../bud_off/t abbaaaab... on '...'` then `FAIL: 1 budget-bound cell(s) diverge the WRONG WAY`. The island ANSWERED (0); the CHAIN did not finish in the 10 s watchdog instead of returning -2 (steps). The "wrong way" message is the script's catch-all for any non-(-2) chain result (tests/island run, line ~440). Not an island give-up.
2. test-anchored-match (run_anchored_match.sh) `FAIL: §6b 'foobarbazqux' refused quoting 23414 bytes ... the artifact WITH the optional machine (23,716 measured)`.
3. test-vm (run_vm_identity.sh) `FAIL: [M4.5b] --no-captures produced a non-DFA artifact for a reason other than the [SEL-1] fallback: [ab]*a[ab]{13}c?d?e?f? (RX_NCAPS=1 engine=2 why="dfa over the emitted-size cap: 1071147 bytes (limit 1000000) at pattern offset 0")`.
4. test-prefilter-collapse (run_prefilter_collapse.sh) `FAIL: [sel] 1 artifact(s) stamp a route contradicted by their own prefilter stamps (first: '[ab]*a[ab]{13}c?d?e?f? (SEL size-cap-retry but PREFILTER 'none' / LANG '')')`.
5. test-memfn-simdfloor (simd_floor_check.py), 6 FAILs all on `[ab]*a[ab]{13}c?d?e?f?`, first: `guard lint: '#define RX_ENGINE_WHY "dfa over the emitted-size cap: 1071336 bytes (limit 1000000) at pattern offse' inserted`.

## Cause
- (1) Load: box load ~48 on 16 cores; the chain build's run is expected to end in a step-budget -2 and instead exceeded the 10 s watchdog.
- (2) Rung 4b: limits.md 8.4 para 4 (as amended) says that after 4b declines the DFA and the VM artifact is over the cap too, the refusal quotes the VM artifact's figure, not the dropped DFA's (19,184) the old row expected. 23,414 is below the old 23,000-and-up detector's 23,716 only by being a different artifact: the VM's. (Inferred from the spec and the figure; the --engine=vm comparison that proves it is in the OWED run.)
- (3) The corpus witness now declines to the VM by rung 4b under --no-captures; the row admitted only `dfa overflowed:` reasons. match_api.md 6.3.3 para 4 and limits.md 8.5 para 3b already document the new WHY.
- (4) match_api.md 6.3.3 (the `size-cap-retry` row) already says a VM artifact whose WHY reads `dfa over the emitted-size cap: ...` is the declined DFA, with `RX_VM_PREFILTER "none"`; the sweep's cross-check demanded hybrid + count-collapsed for every size-cap-retry.
- (5) The declined artifact's size figure is stamped in the define and the struct initializer; it is the artifact's size, so it differs between the -fno-memfn-simd and -fmemfn-simd=x86-64-v3 builds (1071333 vs 1071336) like any size, and the OFF->ON diff read it as an inserted/deleted non-floor line.

## Class
(a) test-side stale expectation for suites 2-5, spec-conformant code; (b) load for suite 1; none is (c). Note for the manager (not a defect): suite 5 shows the first shipped stamp whose text varies with target flags (the figure); limits.md 8.5 para 3b says that figure is "the declined DFA artifact's bytes", so the code follows the spec. If a build-invariant stamp is wanted, that is a spec ruling and a code change.

## Fix
Test-side, all in 6f46b8b71 (no src/, no spec edit, no allowlist row; Rule 7 checked: `git log --since=14.days` on these files shows only the unrelated tmpfix commits):
- run_vm_identity.sh: a second case `"dfa over the emitted-size cap:"*` requiring RX_ENGINE_SEL `size-cap-retry`, counted and PINNED separately at 1 (re-derive on 0, re-pin on movement), the way the state-cap fallback is pinned at 3.
- run_prefilter_collapse.sh: size-cap-retry may be vm / prefilter none exactly when RX_ENGINE_WHY begins `dfa over the emitted-size cap:` (match_api.md 6.3.3).
- run_anchored_match.sh 6b: refusal must still occur; the quoted figure must not be 23,716 and must equal `--engine=vm`'s figure on the same capped build within 16 bytes (limits.md 8.4 para 4's "attribution text").
- simd_floor_check.py: the size figure is set aside on the text legs and the (b) preprocessed diff, and bounded instead: ON's figure must lie in [OFF's, OFF's + ON's SIMD_GUARDED_BYTES] (fig_issues).
test-island: no change (load).

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Branch lane/k177tri2 at 6f46b8b71 (plus this report). OWED, unvalidated: `scratch/k177tri2/chain.sh` (detached) waits for the queued build (boxlock label `make`, behind queue jobs 485/487/488), then runs the five suites alone under `scripts/boxlock run`, appending `<target> rc=N` to /var/tmp/pcrec-pcrec/scratch/k177tri2/results.txt (ends with ALLDONE), logs `<target>.log` beside it. Read them, then: test-island passing alone = load confirmed; the manager should re-run test-vm, test-prefilter-collapse, test-anchored-match, test-memfn-simdfloor (and test-island once) after merging this onto lane/k177fix2, plus whatever job 486 covers. Never compared against main's build for island (writing main's build/ tree is out of scope); main's green job 472 is the control.
