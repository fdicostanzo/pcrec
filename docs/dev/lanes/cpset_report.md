# cpset: large utf8 alternations and classes compile in near-linear time ([CPSET-ADD-QUAD])

## Summary

- `pcrec_cpset_add` compared the whole set from its start on every add. An alternation of single letters also rebuilds its set at each fold, so its compile was cubic: 86.1 G instructions at 4,000 CJK letters. It is 0.12 G now.
- The fix is in `src/core/cpset.c` only, so every caller gets it. No other lane's file is touched.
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

Not built as "collect, sort, merge once": readers look at the set between two adds, so a deferred sort would add a step a caller could forget.

Bounds, n intervals: a search is at most 1 + log2(n) comparisons; absorbed intervals are paid once; a splice moves at most 8n bytes. So N adds in arbitrary order are N log N comparisons and still up to 4N^2 bytes of `memmove`: in the noise at 16,000 letters (reversed 533 M whole compile, in order 482 M).

| witness, M instructions | 500 | 1,000 | 2,000 | 4,000 |
|---|---|---|---|---|
| alternated, in order | 40 | 51 | 73 | 120 |
| alternated, reversed / shuffled | 41 / 41 | 52 / 51 | 74 / 74 | 124 / 122 |
| one class, in order | 39 | 49 | 68 | 106 |
| ranges in one class | 48 | 66 | 103 | 175 |

- Caseless alternation of 4,000: 86,337 -> 734. K160's first door at 8,000 four-byte letters under the VM: 686,669 -> 1,559; second door at 2,000 branches: 53,425 -> 11,033.
- On top of lane/altboundfix (scratch build): 202 at 4,000 letters; that branch alone is 86,152.
- `[^\p{L}]{2,3}` 2,639 -> 2,632, `(\p{Lu}+)y` 431 -> 429: the floor did not move.

What remains, not built:

- Each fold in `src/opt/altnf.c` (altboundfix's file) still copies the growing set, so memory is quadratic: 104 MB at 4,000 letters (184 MB before). A builder kept open per head would remove it.
- A class of 32,000 separate letters costs 15 G instructions and is then refused for size; `pcrec_cube_of` and `pcrec_clskit_partition` are 65% of it (profiled before the fix). With the 33% above, a possible row for the class kit's partition.

## Movers

OWED, by the queued runs: `idcost` compares output, exit code, messages and instructions over the `cls_identity` population with the bench patterns; `sweep-default` and `sweep-utf8` are the standard sweeps (default and VM engines). Until they are read, "identical output" is a claim, not a result. No artifact byte, refusal or spec text is meant to change, so there is no abi event (D207) and no spec hunk.

## Checks run

- `make strict`: clean.
- `tests/resource`: 58 passed, 0 failed, with five new work-count cases in section 1f (N and 2N, floor and ceiling, no clock).
- `tests/codegen/run_cpset_structure.sh`: 29 passed, 0 failed. Its model check now also draws lists of 300 intervals and more, and set unions.
- Five sabotage rows, each planted by hand in a scratch copy and seen red for its own defect: S4881 (search is a scan), S4882 (append not asked first), S4883 (copy by adds) in section 1f; S4884 (`has` takes a touching interval) in caseless.rxt; S4885 (`remove` drops the right piece) in dot.rxt. The last two are also caught by the model check.
- `make test-cloud-population`'s script, the sabotage anchor check and the reach-arm self-test: green. The mech shard table is regenerated with the five rows.
- Harness on `caseless.rxt` and `dot.rxt`: green.

## STATE AT HANDOFF

- STATE: done, with queued runs owed.
OWED: the five queue jobs below, each independent, none started when this was written
  - `300-cpset-b202612221033353305102.idcost`: read its `== idcost COMPLETE` line; it exits 1 on any mover, diagnostic change or row over x1.05
  - `300-cpset-b202612221033483350863.sweep-default`
  - `300-cpset-b202612221033503354441.sweep-utf8`
  - `300-cpset-b202612221033513358099.mech`: S4881-S4885, S08, S10
  - `300-cpset-b202612221033523362050.test`: `make strict test`, PROCS=4
- The sweeps read the binaries in `/var/tmp/pcrec-pcrec/scratch/cpset/bin/` (`pcrec-main`, `pcrec-new`); keep that directory until they end.
- Rulings file: no entry at the last read; last applied: none.
- ARCHITECTURE NOTE: none.
