# defchain: K213, resolving definitions in a .rxt source

## Summary

K213 is fixed. A chain of n definitions, `--features all`, default limits (the chain is refused as too large to emit, after composing):

| n | main 9975e90a7 | this lane |
|---|---|---|
| 400 | 0.56 s, 179 MB | 0.01 s, 6 MB |
| 800 | 3.5 s, 1,366 MB | 0.02 s, 7 MB |
| 1,600 | killed at 4 GB | 0.06 s, 11 MB |
| 3,200 | killed at 4 GB | 0.18 s, 18 MB |

Instructions for sources of 1, 2 and 5 definitions and one delivering source: within x1.0005 of main, identical .c.

## What was built

The rules before the change, read from the code and kept:

1. Binding order: the pattern's own references first, then each bound definition's in binding order; within a list the leftmost unbound name first (list order breaks a tie). Every name of a list is looked up before the first bind, so lookup refusals come first, in list order.
2. A call reaches the definition whose derived identifier equals its name. Definitions are searched in closure order (this file, then `lib`s depth first): an over-long first match refuses; a second match refuses naming the first two (an over-long second refuses as over-long).
3. Duplicate block, `config` and target names refuse at the second, naming the first; a duplicate name across the closure refuses; a second `include` of one file refuses.
4. Every definition of the closure is visible at every use.
5. Unknown names: the pattern's leftmost, else the first bound definition's.

Sites and bounds after the change (n = definitions, rows or files):

| site | before | now |
|---|---|---|
| derived identifier | per definition per lookup | once per definition per resolve |
| lookup by call name | O(n) | one hash probe |
| fixpoint | every list, every round | each list once, sorted by offset |
| `(?R)` test in a definition | calls x references | binary search |
| delivering sites | list walked by index, quadratic | array |
| `export` checks, delivered rows, name clash | scans | string index |
| duplicate block / `config` / target / `include`, target to block, `config` by name | rows scanned per ask | string index |
| `lib` closure: duplicate, visited, digest | scans, `realpath` per file per edge | string index (2,000 files 13 s to 0.08 s) |
| `include` fragments by real path | `realpath` over all per include | once per fragment (2,000: 14 s to 0.09 s) |
| `config ... from` walk | doubled per level with two equal names (28 levels not done in 15 s) | at most 64 walks per edge |
| many targets, many configs (`target tN ... with cM`) | linear | linear |

Seen and left (outside the resolution, or bounded by one line):

- A chain that compiles further still has quadratic work after composing: `vm_reach` (src/gen/emit_vm.c) went 10 M to 42 M instructions from n = 400 to 800, and the emitted size grows about x4 per doubling (the size limit refuses it).
- Linear scans remain over one pattern's group names (src/parse/mod_named_groups.c), `vocabulary` lines (`vocab_lookup`), and the `from` list already merged for one target (`seen_add`, quadratic in one target's configs).
- The index is unseeded FNV-1a: names chosen to collide would make lookups scan. The input is the user's own source.

## Checks run

- Gate, main binary against the lane binary, byte and utf8, with and without `--features all`, comparing status, output and every emitted file: all 494 .rxt/.rxtin files under tests/ and examples/ (1,976 runs) 0 moved; 1,500 generated sources (6,000 runs, 1,714 with artifacts) 0 moved. The gate ran on the first commit's binary; the later `lib`, `include` and `config from` changes were not re-gated. The cloud `test` and `recidentity` runs are on the final tree.
- tests/resource Section 1f: `compose` chain and wide (steps at n and 2n), `cfgfrom`, and five answer checks. `make test-resource` 110/0.
- S5056, S5057, S5058: each DETECTED (1, 2, 1 failures). `cfgfrom` has no sabotage row (no id was given for it); main's binary does not finish its witness.
- `make strict`, test-core, test-alloc, test-resource, test-rxtsource, test-registry, test-cpset-structure, test-gentimeout, test-doc-lint: rc=0. test-doc-lint ran before the ledger commit's last edit of parse/CLAUDE.md. Anchor check and reach-arm selftest rc=0. Mech shard table regenerated.
- The gate's generator is in scratch only: no wrong answer was found, so no `.rxt` rows are owed.

## STATE AT HANDOFF

Done. No ruling was in the rulings file. Owed: the cloud runs (test, recidentity, mechrows S5056-S5058) dispatched as the last act. Not merged.
