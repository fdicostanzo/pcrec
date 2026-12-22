# Lane classfold: K211 (memory of folded classes) and K212 (hundreds of large classes)

Branch lane/classfold, cut from lane/eqclassfix 56836f8f3 ("base" below).

## Summary

Both are fixed with no emitted byte moved. "With main" is a scratch merge of
this branch, main (its linear class builder, K160) and lane/landposmass (the
other half of K212), measured on the busy dev box.

| witness | base | this branch alone | with main |
|---|---|---|---|
| K211, n letters two apart, 4,000 / 8,000 | 189 / 733 MB (main: 108 / 384, and 1,443 at 16,000) | 13.0 / 18.6 MB | 13.0 / 18.7 MB |
| K211, 16,000 / 32,000 | not run | not run | 29.7 / 53.2 MB: x1.4 to x1.8 per doubling |
| K212, 500 alternatives with a tail each | 17.3 s | 8.4 s | 3.6 s; 1,000: 7.4 s, x2.0 |
| K212, 500 classes in a row | 17.6 s | 10.0 s | 3.6 s; 1,000: 7.3 s, x2.0 |

32,000 letters are refused by the code-size limit, at that peak. Letters in the
reverse order, with main: 8,000 / 16,000 / 24,000 take 19 / 30 / 41 MB and
0.03 / 0.06 / 0.09 s.

## What was fixed

- **K211** (src/opt/altnf.c, GROWING CLASSES in the header). The entry's reading
  of the code was right: a node and a whole copy per fold. A folded position now
  keeps one growing set; the node gets its list once, at the end of the merge.
  The K203 records stay true: during a pass the class has an open record of its
  own, at the end of the pass it is hashed once and gets the set's record; when
  it grows again that record is retired, unless another position took it over, in
  which case this one starts again with a copy. A growing class that is the
  head's candidate is compared by its list, and those reads are charged.
- **K212** (src/gen/clskit.c). Profile first: 53% the kit's sectioning, 44% the
  ranking of the necessary run. Both are linear in the number of classes; the
  constant was the defect. The kit read each of up to 64 sections an interval
  whole, and compared its page masks pair by pair. One step now extends the
  section before it: 10.39 G to 0.90 G instructions on 40 classes. The ranking
  is lane posmass's and is not touched here.
- **Entry corrected**: the entry's own witness folds to one class (0.3 s). The
  classes stay apart when each alternative has its own tail.

Siblings (D203), searched as "copies a growing list per step" and "goes through
every class for every class":

| place | figure | state |
|---|---|---|
| `anf_alt_head`, an alternation's head united branch by branch | 4,000 branches 547 to 373 MB | fixed, n log n |
| `vm_cls_tables`, one search of the body per class | 8,000 / 16,000 classes 1.39 / 5.28 s to 0.52 / 1.81 s | fixed, one search |
| `pcrec_vm_stmt_respell`, every recorded read for every class | the x3.5 left in that row | listed in K212's entry |
| `vm_cls`, `vm_wcls`, linear search for an equal class | 4,000 / 8,000 / 16,000 wide classes 0.52 / 1.18 / 2.86 s in all | listed |

## Checks run

On the final source (71b35b4dd; what follows it changes this report only):

- Identity against 56836f8f3, both encodings, engines auto, VM and DFA, bytes,
  status and messages: corpus 6,339 patterns (38,034 compiles), 3,000 generated
  alternations of classes and letters (18,000 compiles). 0 moved. The exception
  for patterns refused before was not needed.
- Compile cost in instructions, whole corpus per mode: x0.9998 to x1.0000 on
  bytes, x0.83 to x0.9997 on UTF-8; the generated lists x0.62 to x1.0000. Of the
  30,357 compiles above 2 M instructions the worst is x1.0011. 739 refusals of
  under 1 M instructions pass x1.002 (at most x1.013, about 5,000 instructions).
- `make strict`, test-core, test-alloc, test-altcls, test-resource,
  test-doc-lint: rc 0, direct exit codes. The injector's W6 pin did not move (1,139 of 1,226).
- tests/axes on altnf_rules.rxt with the DFA and VM engines: 0 mismatches. That
  script exits 1 on one file, because its floors count the whole corpus.
- Sabotage: S5022 to S5028, S66, S4853, S4935, S4937 and S4983 planted by hand,
  each red for its stated reason, and each run once through the matrix (R-1): DETECTED.
  S5024 needed a built witness: 5,000 random lists did not reach it.
- Anchor, AFTER-text, reach-arm and cloud population checks: rc 0. Corpus pins:
  regen_pins, +2 patterns, lost 0. It ran without the box lock, one worker a
  generator, because the queue had seven jobs ready.

## STATE AT HANDOFF

What a merge must look at:

- src/core/cpset.c is not changed here; take main's. On this branch alone the
  old builder still costs time on long lists (K160).
- docs/dev/known_issues.md: main has K211 and K212 as OPEN; this branch adds
  them as FIXED. Keep this text once, drop main's two entries. K212's figure
  needs lane posmass landed too; without it 500 classes take 8 to 10 s.
- Re-anchored rows: S66, S4853, S4935, S4937, S4983. S4937 has a new aim (the
  record is made of the first interval only), the same reason.
- tests/ci/cloud_mech_shards.tsv, the corpus count pins and the index line in
  docs/dev/history are regenerated or appended here and will conflict: regenerate.
- No emitted byte moves, so no abi step and no spec change. Row id S5029 is free.
