# u4tri report

## Summary
The cloud red (run 50656270802, test-vm, `[SEL-1]` population MOVED to 6) is a
STALE PIN, a corpus event, not a regression. Re-pinned 5 -> 6 in
tests/codegen/run_vm_identity.sh.

## Diagnosis
The check lives in tests/codegen/run_vm_identity.sh (not run_vm_tests.sh). The
premise reproduced locally: "MOVED to 6". The sixth member is the 49-deep
`(?n)([^Q]([^Q]...([a-p][^Q]*)...)QXZJKqxzjk` pattern, added by a336e7c7a
(unit4fix r258 F1+F12) in the NEW file tests/lookaround/landctx_answers.rxt
(absent on main 96f8bdae3). A/B: a git-archive build of main 96f8bdae3 and the
lane build both compile that pattern (--no-captures --engine=auto) to
`RX_ENGINE "vm"`, `RX_ENGINE_WHY "dfa overflowed: >32000 states at pattern
offset 0"`, identically. The compiler did not move; the corpus gained a
witness that reaches the existing 32000-state cap by construction.

## Fix
Pin 5 -> 6 with provenance in the check's own header. No allowlist row added.
`git log --since=14.days` on the file shows 3 commits (k177tri2, k177tri3,
k179fix3), each a distinct cause (size-decline, a different pin, K179 compiler
event); none repeats this cause, so no scope defect.

## Checks
`make test-vm` locally under boxlock: rc=0, "run_group: 4/4 scripts passed",
zero `*** [test-` error lines; `[SEL-1] ... pinned at 6` PASS.
Main dispatches the cloud re-run.

## STATE AT HANDOFF
Branch lane/u4tri has one re-pin commit. Last ruling applied: none.
Other cloud shards (17/18 also X in that run) were not examined; only shard 11
was in scope.
OWED: none
