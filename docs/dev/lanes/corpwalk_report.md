# Lane corpwalk: the captures check reads the corpus through the shared walk

## Summary
- `tests/captures/fixed_check.py` takes its rows from `emit_sweep.corpus_rows`; an unlistable file ends the run by name. Rows are re-sorted into `os.walk` order, because the order picks which subjects are asked.
- The K257 guard is `tests/rxtsource/corpus_readers_check.sh` (one grep, sole owner of the allowed list), read by `run_rxtsource_tests.sh` (`make test`) and `emit_sweep.py.test`. Row S5470 plants a private reader; `cloud_mech_shards.tsv` regenerated (`make cloud-reweight KIND=mech`).
- Stale `--variant all` pin: `94c4a66d3` (K237) builds the utf8 start gate node only where an empty match can lie before a non-ASCII byte. `[^c]{0,4}$` and `(?m)[^c]{0,4}$` then fit the lowered 3000 DFA elements and take the DFA (`rev-end`); its parent has the VM. The move is right, not a fault.
- Item 4, mech-only tree-wide rules: none besides item 2's. No script changed.

## Decisions
- Pin repair is the failing entries only: `no-nullable-collapsed` floor 4 -> 2 and witness -> `(?:ab){0,16000}`, in the lowdfa and lowboth utf8 cells.
- Scripts a mech arm runs that no `make test` section does (found by following `make -n` of the 93 sections): `emit_sweep.py.test` (after item 2 it still holds behaviour checks of single scripts: the unlistable-file case of each corpus reader, variant witness stamps), `trace_diff.py.test` (synthetic), `pre_commit_gates.test` (the hook, on a scratch repo), `run_n2_sample.sh` (a sample census, opt-in), `run_g2_gate.sh` (kit answers), and the identity and buffer checks `run_atomic_identity.sh`, `run_backref_identity.sh`, `run_frame_buffer.sh`, `run_window_twin.sh`, which have their own targets or run on demand.

## Checks run
- Population (options, pattern, subjects) before and after: 4541 patterns, 70483 subjects, byte-identical (sha256 c1f61058...).
- `run_fixed_captures.sh` before and after: 7 passed, 0 failed, every count line equal (497 corpus patterns, 74550 subjects, 44570 matches). The "before" run used the default job count, over the 2-process box limit.
- Guard: green on the tree and on a copy; red naming `tests/planted_reader.py` when one is added. `corpus()` on an unlistable file exits 1, `CANNOT LIST .../tests/bad.rxt`.
- `[^c]{0,4}$` utf8 against libpcre2 (`fixed_check.py --from`, 18 subjects): equal.
- Variant measurement (job corpwalk-pins, at the unrepaired pin): the only failures were that tag floor and witness, in the two utf8 cells; identity clean. The repaired cells hold against its measured values.
- `m6read_check_sab_anchors.py`, `check_sab_reach_arms.py --selftest`, `cloud_population.sh`, doc lint, spec history: green. `summary_lint --drift`: 3 drifted summaries, none from this lane's files.

## State at handoff
- OWED, queued (verdicts: `scripts/boxqueue state KEY`, logs under `worktrees/.boxqueue/`): `corpwalk-rows` (S5470 already DETECTED, 1 fail / 346 pass; S552 still running), `corpwalk-selftest` (`emit_sweep.py.test` in full), `corpwalk-variants` (`--variant all`, byte and utf8; only utf8 lowdfa/lowboth were measured by this lane).
- OWED by main: `make test`. Not merged.
- Last ruling applied: none (the rulings file holds no entry).
