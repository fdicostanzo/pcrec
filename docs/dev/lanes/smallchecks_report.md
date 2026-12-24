# smallchecks — three faults in our own checks

## Summary

1. **K241, fixed.** `scripts/hooks/pre-commit` runs its three shell checks with `bash` and skips one only when the file does not exist.
   Of the hook's 7 skip sites 3 had this shape (plan lint, CLAUDE.md size, D205). `pre-push-light` has 2 `-f` skips that are silent on a
   missing file, but a present file that cannot run still fails: left alone.
2. **The 577 floor: the premise did not hold. Nothing was re-pinned.** No landing made refusals compile, and nothing that compiled is now
   refused. The 577 run listed the corpus with a binary older than the corpus (`--bin pcrec.premerge`). That binary refuses
   `tests/lookaround/d27/vlb2_refuse.rxt` (`perr 4`: "'perr' takes no value"), and `list_source_patterns` returned no rows for a
   failed listing, so its 95 pattern blocks left the population silently (672 - 95 = 577). At HEAD the same cell reads 672/672, floor 670.
   Fixed in the check: a listing that fails ends the run by name; the three analysis bundles under `tests/findings/golden/` are skipped by name.
3. **docs/summary/search_kit.md** refreshed: PAIR was called untimed; it was timed on 12-24, stopped, is not landed, and waits on **pair-stop**.
   R-61 added. Same size (4,093 bytes).

Floor minus population at HEAD (8,341 rows, one binary on both sides):

| floor | pinned | measured | margin |
|---|---|---|---|
| argv population | 8,060 | 8,341 | 281 |
| composition files | 365 | 504 | 139 |
| composition producing / artifacts | 40 / 94 | 40 / 94 | 0 / 0 |
| dumps | 7 | 7 | 0 |
| facts reach | 7,410 | 7,687 | 277 |
| reach c-default, c-vm / emit-ir-vm | 7,400 / 7,420 | 7,669 / 7,693 | 269 / 273 |
| `--engine=dfa` reach | 4,770 | 4,955 | 185 |
| plain/byte stderr refused-default, refused-vm | 670 | 672 | 2 |
| plain/byte stderr-default | 8 | 8 | 0 |
| plain/byte emit-ir-auto tags | per tag | | 0 to 179 |

Only the plain/byte tag cell was compared; the utf8 and lowered-cap variant cells were not measured.

Documents added while the D205 check was off, left where they are: `docs/design/checkers_d27_extract.md`,
`docs/design/search_reread.md`, `docs/dev/u3_fallback_compile_measurement.md`.

## Decisions

- **For main (decisions.md), D205 addendum:** "Admitted by form: `docs/design/<topic>_arch.md` (an architecture note), and
  `docs/design/<topic>_design.md` when that note is in the index."
- **For main:** merge, then run `make hooks HOOKS=pre-commit`; the installed hook is a copy and still has the fault.
- **For main:** the silent corpus drop has no K number; I did not take one. `wake.md` item 6 can be closed as above.
  `tests/*` censuses that call `enumerate_corpus` now also fail loudly on an unlistable file.
- Rows: S5330 (hook asks for the execute bit), S5331 (arch form dropped), S5332 (design admitted without its note),
  S5333 (failed listing returns no rows). The size-check gate has a test case but no row of its own. New mech arm `precommit`.
- One command of mine was blocked by auto mode ("Destructive or Unwanted Actions"). It held a new test with an `rm -rf` trap on a variable,
  probably the cause. The test now deletes nothing and leaves a `precommit_gates.*` directory under the temp root per run.

## Checks run

- `scripts/tests/pre_commit_gates.test` 11/0; `check_docs_subdir.sh.test` 34/0; `emit_sweep.py.test` 42/0.
- Mech: S5330, S5331, S5332 DETECTED (first run); S5330, S5333 DETECTED (after the sweep fix).
- `emit_sweep.py --ref HEAD`, all streams: rc 0; `--extra=--engine=dfa --streams c-default`: rc 0.
- `make strict`, test-doc-lint, test-spec-history, test-claudemd-size, test-plan-lint: rc 0. Sabotage anchors and reach arms: rc 0.
- test-cloud-population: red on the four new rows, green after `make cloud-reweight KIND=mech`.
- `summary_lint.py` 221/0, drift 0.
- Not run: full `make test`, cloud runs.

## State at handoff

Branch lane/smallchecks, committed, not merged; main has moved since the branch was cut. Rulings file: empty at last read. Nothing queued.
Scratch logs: `/var/tmp/pcrec-pcrec/scratch/smallchecks/` (`full.log`, `dfa.log`, `mech_k241.log`, `mech2.log`).
