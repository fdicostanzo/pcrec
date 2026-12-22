# cpset: large utf8 alternations and classes compile in near-linear time ([CPSET-ADD-QUAD])

## Summary

- `pcrec_cpset_add` compared the whole set from its start on every add. An alternation of single letters also rebuilds its set at each fold, so its compile was cubic: 86.1 G instructions at 4,000 CJK letters. It is 0.12 G now.
- The fix is in `src/core/cpset.c`, so every caller gets it, plus the Unicode fold walk in `src/core/fold.c`. No other lane's file is touched.
- Same output: 27,282 compiles compared (corpus and bench), 0 movers, 0 diagnostic changes, none over x1.05.
- The second row ([CLASS-UTF8-FLOOR]) has a different cause, in `src/ir/dfa.c`, which is lane subsetwide's. Nothing was built for it; its plan row is rewritten.
- K160 (alternation owner, both doors) had this same cause. Its entry carries the measurements; main closes it at landing.

## Census on main

Branch cut at d9526deee. User instructions of the whole compile (`perf stat`), `--features all -e utf8`, in millions. Script and raw output: `docs/dev/lanes/cpset_evidence/`.

| witness | 500 | 1,000 | 2,000 | 4,000 | who pays (perf self time) |
|---|---|---|---|---|---|
| letters alternated, in order | 218 | 1,425 | 10,897 | 86,070 | `pcrec_cpset_add` 98% (at 2,000) |
| the same, reversed | 217 | 1,422 | 10,882 | 86,009 | not profiled |
| the same, shuffled | 218 | 1,424 | 10,890 | 86,040 | not profiled |
| the letters as one class, in order | 42 | 55 | 89 | 180 | `pcrec_cpset_add` 41% (at 4,000) |
| ranges in one class | 50 | 71 | 120 | 243 | `pcrec_cpset_add` 27% (at 4,000) |
| words of 1 to 3 letters | 6,198 | 18,325 | 78,808 | 258,162 | `make_state_plain` 52%, `cont_push` 25% (at 1,000): [SUBSET-WIDE] |

| floor witness | main | lane/subsetwide | who pays on main |
|---|---|---|---|
| `[^\p{L}]{2,3}` | 2,639 | 1,473 | `make_state_plain` 40%, `cont_push` 9%, `cc_anchored` 9% |
| `\p{L}{n}`, n = 1 / 2 / 4 / 8 | 786 / 2,046 / 4,448 / 11,511 | 613 / 1,196 / 2,017 / 4,979 | `make_state_plain` 24% (n = 1), 44% (n = 4) |
| `[^\p{Lu}]{2,3}` | 736 | 491 | `make_state_plain` 28% |
| `(\p{Alphabetic}+)y` | 2,601 | 1,234 | `make_state_plain` 41%, `pcrec_clskit_partition` 11% |
| `(\p{Lu}+)y` | 431 | 333 | `pcrec_clskit_partition` 25%, `make_state_plain` 19% |

The two rows share no cause: no code point set function is in the top nine of any floor witness. On lane/subsetwide the floor is flat for `[^\p{L}]{2,3}` (largest: `cc_anchored` 15%); `(\p{Lu}+)y` keeps the class kit's partition at 33%.

## What was built

`src/core/cpset.c`, one search and one splice under every operation:

- `cpset_first`: asks the last interval first (an append costs one comparison), else a binary search.
- `cpset_splice`: replaces a run of intervals with one `memmove` of the tail. `add` and `remove` are both search + splice; `has` is the search.
- `pcrec_cpset_add_set` into an empty set is a copy. Its input must be normalised; the callers pass published lists, other builders' lists and the generated Unicode lists.

`src/core/fold.c`: the Unicode fold visits only the links inside the set's intervals (`fold_link_in`), one search per interval. It used to probe all 2,938 links for every caseless letter. The first build kept that loop, and its search cost more than the old early exit: 6 corpus and bench rows went over the x1.05 stop number (worst x1.126, evidence in the red `idcost` job of 10:43). With the new walk no row does.

Not built as "collect, sort, merge once": readers look at the set between two adds, so a deferred sort would add a step a caller could forget.

Bounds, n intervals: a search is at most 1 + log2(n) comparisons; absorbed intervals are paid once; a splice moves at most 8n bytes. So N adds in arbitrary order are N log N comparisons and still up to 4N^2 bytes of `memmove`: in the noise at 16,000 letters (reversed 533 M whole compile, in order 482 M).

| witness, M instructions | 500 | 1,000 | 2,000 | 4,000 |
|---|---|---|---|---|
| alternated, in order | 40 | 51 | 73 | 120 |
| alternated, reversed / shuffled | 41 / 41 | 52 / 51 | 74 / 74 | 124 / 122 |
| one class, in order | 39 | 49 | 68 | 106 |
| ranges in one class | 48 | 66 | 103 | 175 |

- Caseless alternation of 4,000: 86,337 -> 121. K160's first door at 8,000 four-byte letters under the VM: 686,669 -> 1,559; second door at 2,000 branches: 53,425 -> 11,033.
- On top of lane/altboundfix (scratch build): 202 at 4,000 letters; that branch alone is 86,152.
- `[^\p{L}]{2,3}` 2,639 -> 2,632, `(\p{Lu}+)y` 431 -> 429: the floor did not move.

What remains, not built:

- Each fold in `src/opt/altnf.c` (altboundfix's file) still copies the growing set, so memory is quadratic: 104 MB at 4,000 letters (184 MB before). A builder kept open per head would remove it.
- A class of 32,000 separate letters costs 15 G instructions and is then refused for size; `pcrec_cube_of` and `pcrec_clskit_partition` are 65% of it (profiled before the fix). With the 33% above, a possible row for the class kit's partition.

## Movers

None. `idcost.py` compares output, exit code, messages and instructions over the `cls_identity` population with the bench patterns (default engine and VM, byte and utf8):

- Final build: 27,282 triples (24,401 compile, 2,881 refused), 0 movers, 0 diagnostic changes, 0 over x1.05 (worst x1.014). Total 3,070.5 G -> 3,064.2 G instructions.
- First build, before the fold change: 0 movers; `sweep-default` and `sweep-utf8` green. Both sweeps are queued again on the final build.
- The first run also printed 9 exit-code differences. They were `perf stat` losing the child's exit code: 720 direct runs of those patterns all exit 1 on both binaries. The script now asks again without perf.

No artifact byte, refusal or spec text is meant to change, so there is no abi event (D207) and no spec hunk.

## Checks run

- `make strict`: clean.
- `tests/resource`: 58 passed, 0 failed, with five new work-count cases in section 1f (N and 2N, floor and ceiling, no clock).
- `tests/codegen/run_cpset_structure.sh`: 29 passed, 0 failed. Its model check now also draws lists of 300 intervals and more, and set unions.
- Six sabotage rows, each planted by hand in a scratch copy and seen red for its own defect: S4881 (search is a scan), S4882 (append not asked first), S4883 (copy by adds) in section 1f; S4884 (`has` takes a touching interval) in caseless.rxt; S4885 (`remove` drops the right piece) in dot.rxt (both also caught by the model check); S4886 (the fold stops at the first interval) in fold.rxt.
- Found on the way: S4886 first survived all of `tests/utf8` and `tests/ucp` (14,199 cases). No block there told a caseless utf8 class of several ranges from one of a single range. Two blocks added to `tests/utf8/fold.rxt`, expectations from libpcre2 (`tests/lib/p2gen.py`). Pins regenerated: +2 blocks, nothing lost.
- `make test-cloud-population`'s script, the sabotage anchor check and the reach-arm self-test: green. The mech shard table is regenerated with the six rows.
- Harness on `caseless.rxt`, `dot.rxt` and `fold.rxt`: green; `fold.rxt` under `--engine=dfa`: no undocumented refusal. The backreference differential was run on the S4886 plant only, not on this tree.

## STATE AT HANDOFF

- STATE: stopped (the work is complete; only the queued runs below are left)
OWED: four queue jobs, each independent
  - `300-cpset-b202612221056222737150.sweep2-default`
  - `300-cpset-b202612221056232740985.sweep2-utf8`
  - `300-cpset-b202612221056242745029.mech`: S4881-S4886, S08, S10, S-U2, S-U3
  - `300-cpset-b20261222110936936005.test`: `make strict test`, PROCS=4, on the final commit
- The sweeps read the binaries in `/var/tmp/pcrec-pcrec/scratch/cpset/bin2/` (`pcrec-main`, `pcrec-new`); keep that directory until they end.
- Rulings file: no entry at the last read; last applied: none.
- ARCHITECTURE NOTE: none.
