# Lane toolrows — small defects of the test tools and scripts (2026-12-22)

## Summary

Items 1-4 are fixed and shown red before, green after. Item 5 is closed. Of item 6, K169 and K170 are fixed; K171 and K168 are reported. Of item 7, the listing half of the skip verdict and the batched prune are built; the CPU-feature declaration, the runner budget and the watcher call are not. No branch on origin was deleted and no cloud run was dispatched.

## Item by item

1. `--extra-base=--engine=dfa` reach floors: DONE. A cell `VARIANT_PINS[("plain","dfa")]` (c-default and c-vm, floor 4770; measured 4818). Red: `4818 < floor 4920` on both streams, rc 1, 0 movers. Green: `--streams c-default,c-vm`, rc 0. Still red under this base if those streams run: `emit-ir-vm` reaches 0 (the arm passes two `--engine` values) and the composition DELIVER witness fails (its fixtures do not build under a forced DFA). Both need an exemption, not a floor.
2. [SWEEP-HASH-PATTERNS]: PARTLY. `encode_escape` writes a leading `#` or space as `\xNN`; `read_patterns_file` says how many `#` and blank lines it skipped. Red: of 5 such patterns 2 came back; green: 5. NOT built: the row's "refuses a file whose skipped count differs": no patterns file declares a count to differ from. The row stays open for that ruling.
3. boxqueue dry run: DONE, limit unchanged. The cause was one `basename` fork per definition file per requested id in `tests/mech/run_sabotage_matrix.sh`. 15 ids: 46.0 s (35.0 system) before, 0.7 s after; output identical apart from the scratch path and the dirty-tree note.
4. tmpdir prune: DONE. A surviving expired tree gets its directories' user bits back (find, no symlink following) and is removed once more; both removals are silent. Red: tree survives with `Permission denied` lines; green: `tmpdir.sh.test` 18/0. Tested only on `mktemp -d` roots.
5. [CENSUS-BENCH-ROOT]: DONE, row moved to plan_completed.md. The root is the sibling of the main checkout (through git's common dir). Bench triples here: 0 before, 1,500 after. `tests/findings/b1_mover_answers.py` had the same Mac path and reads the same function.
6. K entries:
   - K169: FIXED in `tests/rxtsource/esc_decode.py`, with a direct C1 check (red `c383c2a961`, green `c3a961`). `verify_rxt.py` is unchanged: its latin-1 string is its char-per-byte form for subjects as well, so pattern and subject agree. No corpus cell added (it would move three population pins for a defect that is in the test decoder).
   - K170: FIXED by fix shape (a): a note in three CLAUDE.md files. 14 `.c` files fail to compile today, one more than the entry counted: `docs/design/checkers/checkers_model/span/r266/proto_span.c`, which sits beside patch files (`proto_dfa.diff`, `proto_nfa.diff`) and got no note.
   - K171: NOT done. The harness arm needs a once-per-run clean-tree run that records failing case KEYS, a key extractor over run.sh's output and a cache shared with the encoding arm's: a change to how 410 rows score, which wants its own lane.
   - K168: NOT done. The fix is in the compiler's LB fold (`src/`), not a tool, and this brief carries no build go for it.
7. Cloud rows:
   - [CLOUD-SKIP-VERDICT]: HALF. `record` writes `skips.txt` (first 40 lines) and `gather` prints them as `shard K/N: SKIP-LINE:`, with a count of the rest. `cloud_gather.test` 32/0. The per-row CPU-feature declaration is not designed.
   - [CLOUD-SUITE-BUDGET]: NOT built. It needs a ruling: how 20 (or 40) runners split over five kinds that start as separate workflow runs, and how an override reaches a run that takes its inputs only from the branch name.
   - [CLOUD-PRUNE]: HALF. `--prune` deletes in one push per 100 branches (the pre-push gate runs once per batch, no bypass) and records a branch already gone without failing. `cloudrun.test` 55/0; its two new cases were red on the old script. Not wired into the watcher: that would delete on origin unattended. It reads only its ledger, so `cloud/` branches the ledger does not list stay.

## Checks run

- Direct: `tmpdir.sh.test` 18/0; `cloudrun.test` 55/0; `cloud_gather.test` 32/0; `m6read_check_sab_anchors.py` clean; test-plan-lint, test-doc-lint, test-spec-history, test-claudemd-size green.
- `summary_lint --drift` names `docs/summary/pred_mapping.md` ([DFA-WIDE-STATES], from_main.md): not caused by this lane, not touched.
- Box queue (batch b202612220840101813954), GREEN: build, strict, rxtsource (114 s), cloudpop.

## STATE AT HANDOFF

Rulings file: empty at the last read. OWED, queued behind one another: `toolrows-b202612220840101813954.codegen` (running at handback), `toolrows-b202612220840101813954.sweeptest` (`scripts/tests/emit_sweep.py.test`), `toolrows-b202612220840101813954.mechval` (`VALIDATE_ONLY=1` over every sabotage row). Read each with `scripts/boxqueue state KEY`; a red one leaves the later two waiting.
