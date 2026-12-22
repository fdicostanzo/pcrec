# Lane eqclassfix: the fixes of review r297 on the equal-classes change (K203)

STATE: done, cloud runs owed

## Summary

F1 to F8 are fixed on top of lane/eqclass aab8552df. Against 034e2d718 no byte, exit status or message of the corpus moves, in byte and utf8, default and VM. The 206 KB witness (F1) compiles again, to the base's bytes. The 62 KB witness (F2) takes 2.0 s of CPU where the base takes 118 s. F2's rule moves the emitted C of lists in which a fold makes two branches equal: 385 of 609 generated ones, all equal to libpcre2.

## What was fixed

- **F1.** `anf_cls_of` finds a class's record in a tree on the spread hash's bits, four children a level: at most 32 records, then only those with the same 64-bit hash. The bucket table, its growth and `ANF_LOOKUP_FREE` are gone. This differs from the candidate, which charged any walk over 40 steps: here only a false match (same hash, another list) is charged, one read and what its comparison read, inside the loop, so one lookup cannot run past the limit. limits.def's text names that read. No ordinary lookup can now spend the limit.
- **F2.** One line in `anf_merge_pass`: a branch equal to the head it meets is dropped there. The header (DUPLICATES) says why that holds across `\K`, captures and calls: the later copy runs only after the earlier one failed at the same start, a set sequence writes nothing, and backtracking puts back what the branches between wrote.
- **F3.** The header and K203 give the bound with its premises: a branch that stays makes at most one comparison a pass, with a head that differs from it, so a sweep that folds nothing makes at most `m log2 m` comparisons for `m w` reads charged. A fold adds at most `3 min(m, w)`. An instrumented build checked this on 4,000 random lists, 2,082 sweeps: 0 over the bound, the closest at half of it.
- **F4, F5.** The compiler's trace has four more lines a call (lookups, false matches, branches compared, units spent). Section 1g compares each with a number computed from the pattern and gives each a floor. `cube` uses a class written out in the pattern, because `\p{Greek}`'s interval count moves with the Unicode version. New witnesses: `dup` (F2), `bucket` (F1, from `tests/resource/altnf_bucket.c`), `clash` (the charge).
- **F6.** The second K203 block ends in `xq` and `yr`, so only rule P compares the two classes.
- **F7.** The section counts the false match of both K203 blocks in the compiler, so a changed hash is red there; `altnf_hash_copy` names every witness to rebuild, and the first block's comment names it.
- **F8.** S4900 is `S4900-altnf-join-copies-records`; the joinhash text says class records.
- Added: four `.rxt` lists of F2's shape (a repeat, a capture, `\K`, a call between), expectations from libpcre2.

## Checks run

| gate | result |
|---|---|
| corpus against 034e2d718, 6,267 patterns, four modes | 0 C or header moved, 0 status or messages moved, 0 newly refused |
| instructions, same runs | x1.00002, x1.00006 (byte: default, VM), x1.00018, x1.00041 (utf8: default, VM); worst pattern x1.0099, at 1 M instructions |
| ten everyday patterns (byte) and four (utf8, VM) | worst x1.0013, but for one of 0.5 M instructions that is refused: x1.0063 (x1.0155 before the trace asked its switch once) |
| peak heap over x1.05 | 7, 9, 7, 7 patterns by mode, every one refused by both compilers (the figure main accepted for lane eqclass); none that compiles |
| F1's witness | 0.03 s, same digest as the base |
| F2's witness | 2.0 s of CPU, 190 KB of C (base 118 s, 222 KB) |
| 1,500 generated lists, half with large classes, utf8 | 0 newly refused; 8 moved, all by F2: with its line removed (S4983) the C, status and messages are the base's on all 1,500 |
| F2's shape against libpcre2 10.46 | 640 lists, 31 refused, 609 compared on 1,365 subjects each, span and captures, merge on and off: 385 moved by the rule, 0 wrong |
| section 1g; altnf_rules.rxt; run_altcls_tests.sh | 27 of 27; 127 of 127; 0 failed |
| `make strict`, `make test-core`, `make test-altcls` | rc 0 each |
| ASan, LSan and UBSan compiler, arena poison on | 78 altcls patterns in two modes, both witnesses in two modes, `cube`, `dup`, `clash`: clean |
| allocation injector | rc 0; W6 stays at 1139 of 1226 (the table too lived in the scope's block), reason noted at the pin |
| limits_check, cpset structure, plan, doc, guide-size and spec-history lints, anchors, reach arms, cloud population | green |

Plants, each run on the witness its row names:

| plant | seen by |
|---|---|
| S4981, the tree is a chain | `bucket`: 354,526,792 records walked, ceiling 1,123,040 |
| S4982, a false match is not charged | `clash`: 0 more units, at least 6 expected |
| S4983, F2's line removed | `dup`: 204,206,250 positions, ceiling 8,000 |
| S4984, the record asked at each comparison (F4's first plant) | `cube`: 55,354,013 steps, ceiling 111,816 |
| S4934 with the merge off (F4's second plant) | `cube`: 0 positions compared, floor 420,000 |
| one line added to the class hash (F7's plant) | both K203 lines and `clash` |

Re-anchored because their line moved: S4855, S4898, S4935, S4936. Red by hand: these, S4817, S4852, S4853, S4854, S4899, S4900, S4934. The other rows anchored in altnf.c apply; the cloud run judges them.

Found on the way: the first run of the differential had one difference that is libpcre2's own (docs/dev/upstream_issues.md U30, auto-possessification before an atomic group that can be empty; python `re` and libpcre2 without that optimization agree with pcrec). The script judges such lists by libpcre2 without auto-possessification and counts them; the 640 lists above hold none.

## STATE AT HANDOFF

OWED: none in the box queue. Three cloud runs, dispatched under owner main as the last act: `test`, `recidentity`, and `mechrows` for the 34 rows anchored in altnf.c (two runs, since one takes 30 ids).

- No emitted scaffolding moves and nothing a caller sees is promised differently, so no abi event and no spec change (review ruling on F2, D207).
- S1881's file is untouched, as told; main has the newer form.
- The corpus pins and the cloud mech table are regenerated here; both move again when main is merged. regen_pins.py stopped on one loss, accepted: the byte census's failed compiles go 578 to 580, the two K203 blocks, whose code points over U+00FF both compilers refuse in byte mode.
- `summary_lint --drift` names checkers_lookaround and search_kit, neither through a file this lane changed.
- The generator of the differential is docs/dev/lanes/altbuild_evidence/fold_dup_diff.py. Rulings file: no entry at the last read. Scratch: /var/tmp/pcrec-pcrec/scratch/eqclassfix/.
