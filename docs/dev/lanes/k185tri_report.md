# k185tri report

## Summary
Triage of the four red sections of job 200-main-k185-test (failed 2026-12-10 19:04). One red had a K185 contribution (fixed); three are inherited from 3d-B (lane/u3bb 537d1af22) and are reported, not fixed here.

## Per red
- test-gentimeout (temp-root census): MIXED. Three unrooted sites. `tests/codegen/opt_werror_sweep.py:106` (tempfile.mkdtemp) is K185's (a): FIXED. `tests/lookaround/lever_ierr_census.py:59` and `lever_mover_check.py:65` came in with u3bbfix 9e6d68233 (b): inherited, fix = `import pcrec_tmproot` line (as in tests/vm/vm_oracle.py:41).
- test-core (start readers): (b). `dfa_s0_reentered` and `seed_cell_not_edge_head` (src/gen/emit_dfa.c) and `pcrec_dfa_s0_fresh_over_budget` (src/ir/dfa.c) all exist at 537d1af22 (grep counts 2/3/3 there and at b8e566f6d~1); K185's emit_dfa.c hunk only edits a comment and one conjunct. Census tests/core/start_readers.tsv lacks rows (3d-B per the boilerplate rule); the "decline sites 10 declared (floor 9)... column reads 2" line follows from the same.
- test-cloud-population: (c)/(b). `S4489` is in no mech shard; its sabotage file comes from u3bbfix 9e6d68233; K185 touched no tests/ci or sabotage row of that id. Fix per the check: `make cloud-reweight KIND=mech`, commit (3d-B's lane).
- test-compound (G7 lever fence (c)): (b). tuning.md §2.18¶5, §2.41¶8a and match_api.md (the "handoff" prefilter row) mention the harness lever unmarked; K185 changed no docs/spec; tuning.md at 537d1af22 already has `harness=product` (u3bbfix ebb3bf45b / 106ad2d31 CONTRACT-1/2 text). Fix = mark those lines harness-only (3d-B's lane).
- (d) none: no load/timing red.

## Fixes
- tests/codegen/opt_werror_sweep.py: `import pcrec_tmproot` (the house rooting form; a `dir=os.environ.get("TMPDIR")` spelling is itself flagged by scan_bare_tmp). Check: `python3 -I tests/lib/scan_bare_tmp.py . tests/lib/bare_tmp_allowlist.tsv 1500 250` now lists only the two lookaround sites; `opt_werror_sweep.py --help` runs. No allowlist rows added.

## STATE AT HANDOFF
- Fix committed on lane/k185. Re-run queued as 200-main-k185tri-test (not before 01:00); it will stay red on the three inherited sections until 3d-B fixes them (or a lane/k185 rebase onto the fixed u3bb tip).
