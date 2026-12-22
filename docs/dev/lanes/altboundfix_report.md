# Lane altboundfix: review r283's findings on the huge-alternation change (K197, K198)

STATE: done, runs owed

## Summary

Every ruled finding is carried out. Each row of F1's table, 8,000 rectangles included, gives base's output. In the cascade family nothing that base compiles is refused: base's last compiled size is 9,289, the merge first gives up at 10,365. No corpus tree is known to move; the corpus sweeps are queued. Base is main 204ef508c's `altnf.c`; main was merged twice (22a0f4408, and the docs-only 080fdb9b5).

Four decisions for main:

1. **The price is not the measured ratio.** The ratio is about 1 to 1, and at that price a cascade of 2,000 is refused. The 2-second rule decides instead (The price).
2. **The first two sweeps are no longer free.** At 64 reads a unit, charging them costs 0.05 % of the limit for a list of short words and up to 5 % for one of 50-letter words. The exemption went, and with it the policy F7 asked to guard. F7's arm stays and now guards the price.
3. **A false match is charged its comparison (1 + the width), not 1 unit.** One unit would let 1,000,000 comparisons of any length through.
4. **The class hash and the bucket changed too, beyond the ruled 64-bit key.** See F3.

## Finding by finding

| id | done |
|---|---|
| F1 | A width in which a sweep meets no two equal keys leaves the later sweeps. Reads are charged at 1/64 unit, a pass 3 reads for itself. |
| F2 | Three patterns, nine texts, in tests/altcls/altnf_rules.rxt (libpcre2 and python `re` agree) and patterns.txt. S4849, S4850, S4851, each red on its own block. |
| F3 | 64-bit key and charge, as ruled. Alone they were not enough. (a) The bucket was the key's LOW bits, so words agreeing in 18 bits shared one chain: 4,096 such words cost 2.9 G instructions with the prototype, and charging that walk made the merge give up (183 G). The bucket now mixes the whole key: 0.62 G, base's output. (b) Two code points can share the 32-bit class hash; 1,024 words over such a pair (349 KB) compile in base in 4 s and were REFUSED once false matches were charged. The class hash is 64 bits now: 0.08 s, base's output. S4853, S4854, S4855. |
| F4 | One pair of width tables per call. 200 rounds beside 200,000 letters: 724 MB with tables per merge, 97 MB now. S4856. |
| F5 | S4817 and K198 restated. Uncharged, 8,000 rectangles beside two branches of 50,000 letters take 4.6 s a call; charged, 0.2 s. |
| F6 | Section 1g has its own ceiling, 320 MB (`ALTNF_MEM`). The critic's 464 MB mutant was not rebuilt. |
| F7 | Stair of 200 must stamp FACTORED 65. S4852 (one unit per read) gives 23, and refuses the cascade of 8,000. |
| F8 | K198 says that one counter holds both kinds of work. The critic's witness (2,800 words and 40 rectangles) now finishes, with base's 2,405 branches. |
| F9 | That case's cap is 64 MB; compilestack added to S4813. |
| F11 | The NOT CHARGED list, `anf_spent`'s comment, design §3.3 and the long line. |
| F12 | Removed, both. By reading: a fold writes element arrays, never nodes; `pcrec_spine_flatten` gives each branch a fresh array; the windows P and S take of a branch are disjoint from what they read of it afterwards; every join copies; compaction writes slot `out` only after slot `i >= out` was read. The reasons stand at `AnfSeq`. The dual run below also digests every input and every tree of base before and after: 0 written. |
| F13 | Section 1g's header has re-measured figures; S1880's names the two functions that exist. |

The lane's section 1f is 1g now, in the script and in every row that cites it.

NOT GUARDED: the charge on a false match. With 64-bit hashes I have no two classes that collide, so no witness reaches it; it stands by reading only.

## The price

Measured per call on the dev box, other jobs running:

| what | cost |
|---|---|
| one unit of adjacency work (3,200 and 6,400 random words) | 4 to 5 ns |
| one late read, cascades of 8,000 to 16,000 | 3.5 to 5 ns |
| one late read, lists of 12,800 and 40,900 branches | 4 to 7 ns |
| a pass over two branches, beyond its reads | about 3 reads |

The size ladder runs the pass up to five times in one compile. 2 s over five calls of 1,000,000 units is 0.4 µs a unit, or 64 reads of 6 ns. The most measured in one compile is 1.3 s, over four calls; five calls at the dearest read seen, 7 ns, would be 2.2 s. At 128 the worst case is twice that. 8,000 rectangles need 38 reads a unit or more.

Whole compiles, `-e utf8`, default options, instructions:

| pattern | base | now | output |
|---|---|---|---|
| 1,500 rectangles | 0.32 G | 0.29 G | base's |
| 2,000 | 0.46 G | 0.41 G | base's |
| 4,000 | 1.30 G | 1.08 G | base's |
| 8,000 | 4.37 G | 3.49 G | base's |
| 9,000 | 5.31 G | 4.28 G | base's |
| 100 rectangles and two 12,000-letter branches | 274 G | 36 G | base's |
| 100 rectangles and 1,000 words of 25 letters | 93 G | 91 G | base's |
| 10,500 | refused, 35 G, 2.3 s | refused, 98 G, 6.3 s | none |

The last row was measured at the same price before the final edits. There giving up does cost more than finishing, but only at sizes base refuses.

**First refused size:** none in the cascade family alone. A cascade beside long branches that share a key and can never fold is refused where base might finish: 4,000 rectangles and two branches of 6,000 letters (76 KB) are refused after 1.2 s; base was stopped at 120 s, so its outcome is not known. With 2,000 rectangles and two of 12,000 letters the pattern compiles, with 106 branches left where the whole merge leaves 4 (output 294 KB for 280 KB); base passes 120 s there too.

**K198's bound:** 20,000 words with 400 widths 2.5 s, the merge 0.02 s of it. 48,000 with 680 widths 8.7 s and 247 MB, the merge 0.08 s.

## Movers

- Corpus: OWED (three sweeps).
- Generated patterns, both algorithms in one process: 50,800 patterns, 0 mismatches, 0 published nodes written. They are the identity critic's generator (35,800 made, 444 of them refused before the owner) and the kit's fuzzer (15,000).
- Already over the work limit in base, so where it stops moves: 8,192 words of 52 letters (same size, other text), and 2,800 words with 80 rectangles (2,632 branches left for 2,630; refused by both).
- Can newly give up: a list within about 5 % of the limit in base. No example was looked for in the corpus beyond the sweeps; the peak on record is 831,549 units (bench altwide).

## Checks run

- On the final source: `make strict` clean; limits_check.sh 45 passed, 0 failed; run_compile_stack.sh 90 passed, 0 failed (the 64 MB cap included); cloud_population.sh and m6read_check_sab_anchors.py green. The queue runs them again inside `suites`.
- Section 1g alone, final source: 9 of 9 pass. altnf_rules.rxt and altnf_lowering.rxt through the harness: 126 cases pass, 0 fail.
- Plants, built by hand and run on the section or file they name: S4817 and S4852 to S4856 on the final source, S4849 to S4851, S4813 to S4816, S4793 and S1880 before the pass price was added: all red where their headers say. The matrix run is OWED.

## STATE AT HANDOFF

OWED: altboundfix-b202612220938151298736.suites altboundfix-b202612220938151298736.axesfile altboundfix-b202612220938151298736.sweep-default altboundfix-b202612220938151298736.sweep-utf8 altboundfix-b202612220938151298736.mech-cost altboundfix-b202612220938151298736.mech-price altboundfix-b202612220938151298736.mech-answer altboundfix-b202612220938151298736.sweep-dfa

- They run in that order, each only if the one before is green, so one red leaves the rest not run. sweep-dfa is last because it can go red on a reach floor with 0 movers.
- suites = strict, codegen, registry, altcls, resource, stackdepth (the compile-stack script), rxtsource, startset, cloud-population and the doc, plan, spec-history and claudemd-size lints. axesfile = the changed .rxt file under `--engine=dfa`.
- The three mech stages hold S4793, S4813 to S4817; S4852 to S4856; and S1880, S1881, S1888, S1889, S1890, S1892, S1893, S66, S4849 to S4851.
- The sweeps compare main 080fdb9b5 with this branch; one `--list-limits` row, PCREC_MAX_ALTNF_WORK, is declared changed.
- The corpus pins were regenerated for the three new blocks (0 lost).

Rulings file: empty when last read. Scratch: /var/tmp/pcrec-pcrec/scratch/altboundfix/ (`k/` the measuring build and patterns, `dual/` the identity driver, `lowbits.py`).

## Landing note (main, 2026-12-22)

The queued `mech-answer` run read 11 of 12 rows as expected; S1881 was UNDETECTED. Its plant set the recorded width alone, which the whole-branch key now makes harmless (missed folds, no wrong answer). Re-aimed at the description itself (`int w = s->n;`), its original defect.
