# bugset3land: main merged into lane/bugset3, abi 119 for K248

## Summary

- Merge `c1be256c8` (no conflicts, docs only from main), abi 118 -> 119 `1ccab40ff`, FILEPIN `1d36131a8`.
- Readers moved: src/gen/emit_dfa.c, docs/spec/match_api.md (example, field table, §6 paragraph),
  docs/dev/history/abi_changelog.md, tests/codegen/run_codegen_tests.sh, S693, run_recursion_identity.sh.

## Decisions

- FILEPIN is `1ccab40ff`, not the merge commit: the merge is still abi 118. The manager re-pins to the landing merge.
- run_core_tests.sh twin hashes and run_cpset_structure.sh did not move (their suites are green, unedited). ABASEPIN unchanged.
- Shard table and decisions_owners.tsv: no conflict and no source for a change, so the regenerated copies were not kept.

## Checks run

- emit_sweep `--ref main --twin-normalize`: 0 movers in every artifact, listing, facts and stderr stream
  (8,341 patterns, 504 composition files; the abi-only twins are 7,672 per `.c` engine and 94 composed).
  1 mover, in the dumps: `--list-limits` gains the `PCREC_MAX_CODE_PAD_COLUMN` row (K248), hence its rc=1.
- `make -k` strict, test-codegen, registry, rxtsource, core, code, callouts, cloud-population, doc-lint,
  plan-lint, claudemd-size, spec-history: no `***` line.
- m6read_check_sab_anchors.py: all plants apply. summary_lint --drift: 0.
- Log and sweep: /var/tmp/pcrec-pcrec/scratch/bugset3land/{tests.log,sweep.log,movers.txt}.

## State at handoff

Branch lane/bugset3, committed, not merged, not pushed. Rulings applied: none (no entries).
Not run: the full suite, asan, ubsan, mech (S693 included), macOS.
