# u3bbtri report

## Summary
Four test defects inherited from 3d-B's fix commits (found by lane k185tri's triage of job 200-main-k185-test) fixed on lane/u3bb; two lost u3bbfix runs re-queued; lane/k185 rebased onto the fixed tip.

## Fixes
1. test-gentimeout: `tests/lookaround/lever_ierr_census.py` and `lever_mover_check.py` now `import pcrec_tmproot` (tests/lib; the house rooting form as in opt_werror_sweep.py). Check: `tests/lib/scan_bare_tmp.py . tests/lib/bare_tmp_allowlist.tsv 1500 250` no longer lists them (no allowlist rows added).
2. test-core start readers: three census rows added to `tests/core/start_readers.tsv` (FACT role, reads `s0`): `dfa_s0_reentered`, `seed_cell_not_edge_head` (src/gen/emit_dfa.c), `pcrec_dfa_s0_fresh_over_budget` (src/ir/dfa.c). The "decline sites ... column reads 2 (want 1)" line was NOT a floor problem (10 sites >= floor 9): u3bbfix's K186 (efd0728d2) added a deliberate second `.decline.site` column read, `window_reseed_admitted`, beside `cand_select`. The check's hard `== 1` is now `COLREADS = 2` with the reason in a comment. JUDGMENT CALL for the reviewer: that is a loosening of an invariant, not a mechanical re-pin; the alternative is to route `window_reseed_admitted` through one shared reader. `python3 tests/core/start_readers_check.py`: all PASS.
3. test-cloud-population: `make cloud-reweight KIND=mech` (nice -j2, ~minutes, no measuring) rewrote tests/ci/cloud_mech_shards.tsv; `bash tests/ci/cloud_population.sh`: all four kinds PASS (S4489 now in a shard).
4. test-compound G7: the three unmarked mentions (docs/spec/tuning.md §2.18¶5, §2.41¶8a; docs/spec/match_api.md `"handoff"` row) now carry the `harness-only` marker the fence requires. `bash tests/compound/run_lever_fence.sh`: PASS (3 checks, 7 controls). `make test-doc-lint` PASS.
5. Re-queued (not before 01:00; hours guard 01:00-17:30): `192-main-u3bbtri-reach` (REACH_ONLY=1 mech on S186 S4253 S4481 S4487 S4488 S4489; read the `mech-reach-only: DONE rc=0` trailer) and `195-main-u3bbtri-sweep` (tip default-stream sweep: emit_sweep.py ref base-pcrec vs the HEAD build, default streams, movers must be 0; out scratch/u3bbtri/sw). Both run ahead of 200-main-u3bbfix-test. The sweep invocation was reconstructed from sweep_c2c's log header (u3bbfix recorded no command); flags may differ from the original in unrecorded ways.
6. lane/k185 rebased onto u3bb 2ef42bdbe without conflicts (4 commits replayed); new k185 tip cd816e152. 200-main-k185tri-test runs on it.

## STATE AT HANDOFF
- Not run (box hold): make test, mech, sweep. Checks run: only the individual ones named above.
