# u2e2b2abi3: revert abi 114 to 113 (no default move)

Lane u2e2b2abi3 (sonnet), branch lane/u2e2b2abi3, cut from lane/u2e2b2abi2. Manager ruling 2026-12-04: with no default
emitted change the abi number goes back to 113; a bump with nothing behind it is noise. Build go: owner 2026-12-04,
"u2e2-build: go". Rulings file: empty at every checkpoint (no R-n).

## Revert

Premise test (recorded): this tree's build vs a build of 5fba6db1c (`git archive` into scratch, plain, no abi digit change),
`-p rx --features all`, `-o` outputs compared (`.c` and `.h`): `a*(?=b)`, `\w+(?=\W)` and
`\b(?<![aeiou])\w+(?=[aeiou])` are IDENTICAL (the only textual difference is the `#include` file name that `-o`'s own
stem puts in the `.c`; the `.h` files are byte-identical, abi digit included). Default artifacts equal the pre-K176 base.

Every reader of the number returned to 113 (found by `git show 117c32147` for the five readers, plus tree-wide greps for
`abi 114`, `113 -> 114`, `` `114` `` and `\b114\b` near abi; the remaining `114` hits in the tree are PCRE2 error 114 and
UCD table data, unrelated):
- `src/gen/emit_dfa.c` `PCREC_ARTIFACT_ABI` 113.
- `docs/spec/match_api.md`: the `PCREC_RX_ABI_H` guard block (`#if`, `#error`, `#define`), the `rx_info` row `abi`, the
  sentence "It is `113` on every artifact pcrec emits today".
- `tests/codegen/run_codegen_tests.sh` `ABI_EXPECT=113`.
- `tests/mech/sabotages/S693_abi_not_bumped.sh` restored to its pre-117c32147 text (BEFORE 113, AFTER 112; the RE-AIMED
  comment gone).
- `docs/dev/history/abi_changelog.md`: the 114 entry REMOVED, not marked withdrawn. The file's rule ("entries are history,
  never rewritten") governs released bumps; 114 was an unreleased provisional number that never left the lane chain and has
  no artifact behind it, so deleting it keeps the log gap-free (a 114 entry with no number 114 anywhere would be false
  history). The K175 entry's "was" turned back to "is ... today".
No 114 reader remains (confirmed by grep).

## Texts

- `docs/dev/known_issues.md` K176: the "Default reachability" paragraph and the FIXED line now state the final fact: default
  artifacts byte-identical to the pre-K176 base (5fba6db1c); the dead test is emitted only where the precise fact
  `dfa_seeded_entry_can_be_dead` holds; abi unchanged at 113 (the provisional 114 bump withdrawn by this lane).
- `docs/dev/lanes/u2e2b2fix_report.md`: the "CORRECTED ... it IS an abi event, 113 -> 114" note now carries a FINAL note.
- `docs/dev/lanes/u2e2b2abi_report.md` and `u2e2b2abi2_report.md`: a SUPERSEDED/FINAL banner at the top (their bodies
  describe the withdrawn 114 bump; kept as the record).
- `docs/dev/history/claude_md/docs__dev__lanes.md`: the u2e2b2abi2 index line says abi 113 (the 114 bump withdrawn).
- `docs/design/checkers.md` "(a) PRIME": checked, it names no abi number and no default move (lane u2e2b2abi2 already
  corrected its sentence); no change needed.

## Gates

All in this worktree, niced, -j2:
- `make strict`: rc 0.
- `make test-codegen`: rc 0, "checks failed: 0", run_group 22/22 scripts passed, no `*** [test-` line.
- `make test-registry`: rc 0.
- `make -s test-plan-lint`: rc 0.
Logs: `/var/tmp/pcrec-pcrec/scratch/u2e2b2abi3/{strict,codegen,registry,lint}.log`.

## STATE AT HANDOFF

Committed on lane/u2e2b2abi3. Last ruling applied: none (rulings file empty). OWED runs (queued, bash -n and --dry-run
clean, niced; job files in `/var/tmp/pcrec-pcrec/scratch/u2e2b2abi3/jobs/`):
- `350-u2e2b2abi3-test`: `make test` via perfrun, cap 5400; verdict = make's `*** [Makefile:N: test-X] Error` lines.
- `351-u2e2b2abi3-sweep`: `scripts/emit_sweep.py` vs 5fba6db1c's plain build (`scratch/.../base/build/pcrec`), the 14
  movers' patterns file, streams c-default,c-vm,emit-ir,composition,facts,emit-ir-auto,stderr,dumps; EXPECTED MOVERS:
  NONE. If any appears the job runs lane u2e2b2abi2's `check_mover_class.py` (copied to scratch) and fails on its rc; a
  mover with no abi digit difference would mean this revert is wrong (stop and report).
