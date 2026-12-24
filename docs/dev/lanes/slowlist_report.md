# slowlist: K223, lists read whole once per item

## Summary

Every pcrec site of K223's table now grows with its input, and so do the lists its last paragraph named as unmeasured (those that squared). The kit's `pcrec_mf_art_begin` is untouched and is all that leaves K223 OPEN. The figures, before and after, are the table in K223 (docs/dev/known_issues.md). Figures come from `slowlist_evidence/census.py PCREC WORKDIR [shape ...]`.

Both premise rows reproduced on this base (width table 52 / 172 / 621 M, `wm_bref` 401 / 1,503 / 5,819 M).

Cause and fix, by file:

| site | cause | fix |
|---|---|---|
| src/core/ks_measures.c | `check_cells`, `card_of`, `is_cell_id` read a table per cell or row | sorted index, the reader's own allocator |
| src/parse/subst_template.c | `st_ref`, `st_intern` read their list per reference | `PcrecNames`, `PcrecKeyMap` |
| src/opt/callgraph.c, mrl.c | n rows took n edges each to a name's n members, and `wm_bref` read them per reference | the list is one node of the graph; a shared list's value kept per column |
| src/opt/atomic.c | `bref_mark` skipped only the list it read last | a `PcrecKeyMap` of lists read; `pcrec_bref_mark` takes an arena |
| src/dump/callouts_dump.c, parse/rxt_source.c | a chain search from the root per site | one search records every file's chain |
| src/gen/emit_vm.c, emit_code.c | class pools, table reads, the `${...}` name lookup, the live macro list | `PcrecNames` |

Not changed, bounded: `tblpool`'s tables (a fixed number per artifact's machines); an `analysis` block's claims (one per query and encoding).

## Decisions

1. The measurement reader has no arena, so it was not given a `PcrecNames`: it sorts an index with `KsAlloc`, the way it already sorts its rows. No third kind of table.
2. The width table and `wm_bref`: main's view was to refuse before the table or the member walk is built. Not done. Which refusal is reported is the first fault in written order, and finding it needs the table's widths, so an early refusal could change the text or position. The table is made cheap instead, and the walk reads each shared list once.
3. `lc_chain`: `pcrec_rxt_reach_chain` now reads a `RxtChains` built once; `reach_search` always reads the whole graph. S5114 and S1763 are re-aimed on the new text (S5114's plant already called `reach_search` with a signature the tree no longer had; by reading only, not run).
4. S5121 is re-aimed: the per-row skip it planted is gone, and it now expands the members at each reference.
5. Sabotage rows S5298 to S5303. No abi number.

## Checks run

Emit identity against 295f17fc4:

- `scripts/emit_sweep.py --ref 295f17fc4`: rc 0, every stream `movers=0 asymmetric=0` (argv population 8,337, 501 composition files, the seven registry dumps, emit-ir, stderr).
- `--list-callouts` over 509 .rxt files (435 succeed), 5,000 substitution templates (1,792 compile), 288 measurement listing and `--measures` runs over 48 sets: exit code, stdout, stderr and files, 0 moved. No facts or analysis surface was changed.

Suites on the dev box:

- `strict test-core test-alloc test-rxtsource test-subst test-registry test-codegen test-callouts test-code test-backrefs test-lookaround test-findings test-cloud-population test-definitions test-recursion test-doc-lint test-spec-history test-claudemd-size test-plan-lint` under the box lock: one red, `test-cloud-population` (the new ids were in no mech shard). Table reweighed; `tests/ci/cloud_population.sh` green.
- `test-resource`: 174 passed, 0 failed.
- `scripts/m6read_check_sab_anchors.py` green (2,170 rows); `check_sab_reach_arms.py --selftest` green; `summary_lint.py --drift` 0.

Not run here: the sabotage rows (nine, so one cloud `mechrows` run), and the full suite, asan and ubsan (cloud).

What holds the growth: tests/resource Section 1f. Counts of work (`brmark`, `lbreads`, `lbedges`, `vmcls`, `vmwcls`, `vmtabrd` (first one `vmpool` record; split after review r334), `varsel`, `macros`, `substrefs`, the listing's search count), limit x2.5 a doubling; a lookup that goes back to reading its list records no step and reads as a shrunk witness. The measurement reader has no trace, so it is counted by `perf stat` instructions (x2.6); where `perf` cannot count, one ceiling of 2 s CPU at 16,000 (that branch was not run). On main's compiler the new records do not exist, so those cases are red there; that was not run either.

What the checks do not see: the include-clique listing shape, and a slow hash (only `lbreads`, `lbedges` and the other per-item ceilings bound it).

LEFT: the two-names `bref_mark` family is still x2.4 at 8,000; 32% of it is `vm_slot_name` (K219 LEFT (2)).

## State at handoff

Branch lane/slowlist on 295f17fc4, committed. Cloud runs (test, asan, ubsan, mechrows) dispatched at the final sha, named in the message to main. The rulings file was empty. Owed to main: the kit request for `pcrec_mf_art_begin`, and reading the cloud verdicts.
