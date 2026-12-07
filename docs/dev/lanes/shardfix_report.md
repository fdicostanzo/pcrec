# shardfix report: cloud shard tables dropped rows (make cloud-check red on main)

## Summary
`make cloud-check` was red on main 1087f49cc: four kinds had rows in NO shard, so a cloud run of those kinds (and
`scripts/cloudrun --suite`) silently did not run them. The tables were regenerated with the tree's own tool
(`make cloud-reweight KIND=axes|ubsan|mech`, no measure, committed measured files as they are); `make cloud-check` is now
17 passed, 0 failed. One generator defect surfaced on the way (the `--window-search-width` word) and was fixed in the
generator, not the table. Nothing under src/, cli/, lib/, memfn/ was touched.

## Cause
Class: a table that is GENERATED from a population (the axes plan, san_scripts.txt, tests/mech/sabotages/) is a
committed snapshot, and nothing forces its regeneration when the population grows. cloud-check is opt-in, is not a
TEST_SECTIONS member, and the only line that names who runs it is tests/ci/CLAUDE.md ("on change", i.e. whoever changes the
machinery), not whoever changes a population. Earlier lanes did regenerate by hand when they added plants (gfu1fix
768355583, vlbfix2 873b4f2ec on 2026-12-02); it is per-lane discipline, with no check on the lane that forgets.
Adding commits of the dropped rows:
- axes `--harness=product`, `--memfn=no-span-vector` (+ simd variant), the span-vector reach cells, and ubsan/asan
  `tests/lookaround/run_product_emit.sh`: 32c45fb57 (u2e WIP 3, 2026-12-04) and 8e5d817ce (u2e2b2abi2 WIP, 2026-12-04).
- mech: 183 sabotage ids S3781..S4411, added by about 50 commits on 2026-12-03/04 (3cccb7ce8 gfu2b: 11 ids, the largest
  batches d268b8db9: 9, 67bef7d2b: 10, 8a1b3cb3c and 724cbd3b6: 8 each). The last mech table regeneration was 873b4f2ec
  (2026-12-02), so every plant after it is missing; 131 commits touched tests/mech after that date and none touched the table.
- axes `--window-search-width=4095`: a different defect. Its row was set BY HAND (covs2g f0e88611b, "generator emits a
  word no AXES= selects", covs2g_report LEFT OPEN) and every regeneration overwrote it with the unselectable word
  `--window-search-width=4095`, so the first honest regeneration here re-dropped it. Fixed at the class: `word_of` in
  cloud_units_plan.py maps the width arm to the bare word run_axes.sh selects on (axes_has is an exact-word match).
Why nothing caught it: the opt-in gate, no section, no hook (scripts/hooks/pre-commit and pre-push do not name it), and
the lanes that added plants were not cloud lanes. A cloud run would have shown it only as fewer jobs, never as a red.

## Changes
- tests/ci/cloud_axes_shards.tsv: regenerated (20 shards, as before). Rows moved: 184-line diff, units reshuffled across
  shards by LPT; new units placed: `--harness=product`, `--memfn=no-span-vector`, `-fmemfn-simd=x86-64-v3 --memfn=no-span-vector`
  and the span-vector reach passes (all ESTIMATE-median-default; unmeasured units 33 -> 35); `--window-search-width` now the
  bare word (shard 14). Predicted wall 3326s -> 3361s.
- tests/ci/cloud_san_shards.tsv (shared by ubsan and asan): regenerated; `tests/lookaround/run_product_emit.sh` added to
  shard 3 (ESTIMATE 30s default), the other 25 units re-dealt across the 4 shards. Predicted wall 1816s -> 1827s.
- tests/ci/cloud_mech_shards.tsv: regenerated; 183 ids added (S3781..S4411, 435 unmeasured rows carry the mean, was fewer);
  the 90-shard layout is re-dealt (2019-line diff). Predicted wall 2621s -> 2586s.
- tests/ci/cloud_units_plan.py: `word_of` rule for `--window-search-width=` (4 lines + comment).
- docs/dev/history/claude_md/docs__dev__lanes.md: the history index line.
No measured_*.tsv file changed (no MEASURE=1; no GitHub fetch).

## Runs
- before: `make -s cloud-check` (rc 2): axes, ubsan, asan, mech FAIL, 13 passed 4 failed, 186 DROPPED lines (183 mech ids and
  3 plan lines, sorted by kind above); wall 53.7 s (includes a cold `make all`).
- after the three reweighs: 16 passed 1 failed (axes `--window-search-width=4095` dropped, the generator defect above).
- after the generator fix and an axes reweigh: `make -s cloud-check` rc 0, 17 passed, 0 failed, wall 20.7 s.
- Not run: `bash tests/ci/cloud_gather.test` / `cloud_kinds.test` (the reweigh process asks for them; run by the manager at
  the merge), and no `make test`. The box lock timed out for 15 min on the plain `make` (held by the u2fwire queue job); the
  cloud-check's own `all` prerequisite built what it needed.
- Cost of the population part inside `make test`: mech check 3.2 s and san check 0.04 s (text only, no build); axes check
  2.9 s (needs build/pcrec, which `make test` has; it runs run_axes.sh under AXES_PLAN=1, 21 plan calls). The other checks
  in cloud-check (workflow permissions, ci.yml shape, no-kind-in-code plants) are the rest of the ~17 s. Options, not wired:
  (a) a new TEST_SECTIONS member `test-cloud-population` running the four population checks, ~7 s, which needs a row in
  cloud_test_shards.tsv; (b) put the same ~7 s in pre-push (not pre-commit: the axes check needs a build); (c) leave
  opt-in and add a line to the lane DELIVER bar for any lane that adds a plant, an axes job or a sanitizer script. (a) is
  the only one that cannot be forgotten; the cost is a few seconds in the 17-shard CI wall.

## STATE AT HANDOFF
Branch lane/shardfix, validation COMPLETE for cloud-check (rc 0, 17/0). Rulings file empty at launch; no R-n applied.
OWED to the manager: the cloud_gather.test / cloud_kinds.test run at merge; the ruling on options (a)-(c); one
`scripts/cloudrun` run to confirm the regenerated mech table (90 shards) if a cloud run is wanted. The mech table's
435 unmeasured rows carry estimates until a `make cloud-reweight KIND=mech MEASURE=1` pass.
