# Lane shown4 (2026-12-27): the patterns shown to the owner on 12-27 become tests

## Summary

- Added to `tests/shown/*.gen.py` (each as byte and utf8 blocks, with in-text start offsets where they can change the
  answer): the seven patterns of the brief, `(a{8,}?)`, `a{8,}?b` and `(a{8,}?)b` on 7/8/9/40 letters, and the list of
  ruling R-1 (`é{3,40}@`, `(?:^,)ab$`, `^abc|x+$`, `(?:^|,)a`, `\W`, `(?!)`, `^\w+(?<=ab)c`, `(\A|\s)@(\w+)\z`,
  `^#x|\n(?m:^)#\w+$`, `b+`, `(k*+)`, the U32 row and the U29 row). pcrec agrees with every expectation there.
- K266's three patterns are `tests/known_fail/k266_empty_ways.rxt` with libpcre2's answers, group 1 included
  (70 cases fail today, 16 pass). No other pattern answered wrongly.
- `scripts/mentioned_patterns.py` (from main's `.mgr/mentioned.py`): transcript and trees as arguments, `--selftest`,
  rows in `scripts/INDEX.md` and `scripts/CLAUDE.md`. Report only.

## Decisions

- U29 and U32 rows need expectations from libpcre2 asked another way, so `tests/lib/p2gen.py` gained `orc`
  (`why`, `pre`, `byte`): the block writes `oracle none <why>` and takes its answers with `(*NO_AUTO_POSSESS)` (U32)
  or without UTF on the same bytes (U29, utf8 block only). `oracle none` also skips python on those blocks; python was
  run on them by hand and agrees (U32: `1a` 0..2, `11a` and `\n1a` 0..3; U29: none from offset 4 on ` xaaéaca`).
  Both are noted "Seen again" in `docs/dev/upstream_issues.md`.
- `tests/codegen/run_dfa_stamps.sh`: the empty-engine manifest names `(?!)` (the new bare row joins that bucket).
- `regen_pins.py` moved the d3 census and four d3 floor cells (kit-owned file): their hand notes are kept and marked
  `[RE-READ]`, for the manager or kit to re-read. lost=0.

## Checks run

- Harness on the eight touched `tests/shown/*.rxt`: default 2320 passed, 0 failed. `--engine=vm`: 2313 passed, 7
  failed, all the existing `(*UCP)\bfoo` row's documented VM refusal. `--no-captures`: 1902 passed, 418 failed, all
  418 the harness's "slot claimed with 'g' but RX_NCAPS does not deliver it" message, no other kind.
- "The captures lever" of the brief: I found no lever of that name; nothing beyond the three runs above was run for it.
- `verify_rxt.py` on the touched files and the K266 file: 0 FAIL.
- `run_axes.sh` `--engine=dfa` (it also ran `--engine=vm`): mismatches=0, ccfail=0, 0 `UNDOCUMENTED refusal`; the AXIS
  FAIL lines are the refusal floors, expected on a file subset.
- `tests/known_fail/run_known_fail.sh`: 3 still failing, 0 now passing.
- `make -k test-codegen test-registry`: rc=0 (codegen 23/23) after the manifest line.
- `regen_pins.py --base lane/landu1`, then `--check`: no diff, lost=0, problems=0.
- `mentioned_patterns.py --selftest` PASS; `entry --lint-scripts` 0 failures; `check_claudemd_size.sh --all` within
  limits. `summary_lint.py --drift` shows five drifts on anchors this lane did not touch.
- The tool on main's transcript against this worktree alone lists 14 patterns: nine the brief gave to other lanes or
  excluded, `(?>…)` and `\1` (not patterns), and four no list names: `1*(?:a)?+1`, `1*`, `((?:a|\1*)b)`, `(a|\1?)x`.
  These four are NOT added.
- An early command of mine blocked on stdin and left one empty file, `scratch/shown4_add.py`, outside the lane folder;
  removed.

## State at handoff

- Branch `lane/shown4` on top of `lane/landu1`. Rulings applied: R-1 (last).
- OWED: cloud `test` and `recidentity` at the branch tip, dispatched after this commit; verdicts not read. No whole
  local `make test`.
