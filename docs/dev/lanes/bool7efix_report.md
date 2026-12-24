# bool7efix: the fixes of review r316 (public pages of `A&B`, `A&~B`)

## Summary

R1 to R9 of docs/dev/reviews/2026-12-23-r316-bool7e-pages.md are in, on lane/bool7e (main merged first). No compiler change.
NOT DONE: the corpus pins of the grown `pages.rxt` (queued, see STATE AT HANDOFF) and the cloud runs.

## What was built

- R1: spec 7.13p2 says a FILTER group joins the chain, and that `(?:~b)&a` is refused (probed: offset 3).
- R2: spec 7.13p1a and two new table rows, and the guide: `.*x.*` does not cross a newline; `(?s:.*x.*)` does. Run example
  `(?s:.*)&~.*x.*` on "a\nx".
- R3: guide section "How far an operand reaches", `^\w+&~if$` against `^(?:\w+&~if)$`.
- R4: the VM-construct row points at 7.4p1; the guide says `(?=.*x)` in front is refused and gives the filter form (probed).
- R5: cli.md names the registry spellings. R6: the callout message is on the VM-construct row.
- R7: `tests/bool_ops/pages_check.py`, run by `run_bool_ops_tests.sh` (no new script section). Pins: 12 table rows, 9 guide
  fences. Examples added through `pages_gen.py` (libpcre2 answers). Sabotage row S5244; the mech shard table is reweighted
  (`make cloud-reweight KIND=mech`, a large re-binning diff).
- R8/R9: cause comments in rxtsource, startset (forced manifest) and d3_floor.
- The spec states no "provisional" and no source for finality, so D214 addendum 1 is not cited there.

## Checks run

- green: strict, test-bool-ops (85/0, 23 of them pages lines), test-bool-ops-d27, test-doc-lint, test-spec-history,
  test-claudemd-size, test-registry, test-codegen, tests/lookaround/run_expansion_diff.sh, sabotage-anchor check.
- test-cloud-population was red for S5244 in no shard; green after the reweight.
- the check fails on each side (run on copies): spec answer `[0, 2)` to `[0, 3)`; guide `while` to `for`; a deleted table row.
- S5244: DETECTED (boolops 1 fail / 84 pass).
- NOT run: test-rxtsource, tests/startset checks (they need the new pins).

## STATE AT HANDOFF

Rulings file: empty at last read.

OWED, for a fresh agent:
1. Box queue job `bool7efix-b202612231554421077807.regen` (`scripts/regen_pins.py` in the worktree). Log: the job's run dir
   under worktrees/.boxqueue/. It was pending behind `pairfix-chainA` when this lane ended.
2. Read its per-pin report and commit its diff. It should move rxtsource, startset and d3 by the four new blocks of
   `pages.rxt` (18 to 22). Its own lead-ins name no cause: add "bool7efix, tests/bool_ops/pages.rxt" to them (R8), and if it
   rewrote the d3_floor provenance, restore R9's clause (compiled without its `features` line).
3. Then `make test-rxtsource`, the tests/startset checks, and the cloud runs `test`, `axes`, `mechrows` (S5244),
   `--name bool7efix`, proved by git ls-remote. None was dispatched.
