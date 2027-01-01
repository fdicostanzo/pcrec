# Lane walkerfix: review r453's findings on unit C

Base: branch lane/walkerc at 10862f3e1, without the merge of main (it still waits for R-72). Evidence: `walkerfix_evidence/`, `walkerc_evidence/`. Instructions were counted; the only cycles read are R-13's, of the lists and four other patterns.

## Summary
- F4 to F9 and F11 to F18 are fixed; F19 and F20 are plan rows. Three new sabotage rows for the writers the tests let pass, one for part 2.
- One or two bytes that stay beside **five** ways or more are one more way, no loop. The brief said three; the counts say five (below).
- The word lists of F1 and the kit loop of F2 are timing cells; the rule's addition was committed (92737060e) before any cycle. Section 6 of the design has the lists' range.
- Study of a state of many ways: `walkerfix_wide.md`. Timed by R-13: the label table wins over a table of state numbers by 11 to 12 % of the cycles, and equals unit C on the lists; it gives back the range and gcc's time. Not built.
- Answers: 0 differences in all runs. No pattern goes to the VM.
- **F1 is not cured by part 2.** The lists keep 1.16 to 1.35 times main's instructions and a third to four tenths of its range.

## Review dispositions
| finding | done |
|---|---|
| F4 | the five patterns in `tests/assertions/walker_ends`; the start's text check (hand machine `zerofirst`); rows S6106 (newline's atom), S6107 (matcher's compare), S6108 (start's dropping) |
| F5 | the two subjects; S6105's witness is now `(x+)(?:(a)\|(b)\|(c))`, a `switch` with writes; reach probes in S6097, S6098, S6103 to S6105 |
| F6, F7 | `^[^,]*$`, `(?s)^a.*`, `(?m)^[^c]*` have to move under the lever; `every=` stands in STATERECORDS and has to be 1 for the walker |
| F8, F9 | `last-newline` (floor 700, found 820) and `next-byte` (floor 4, found 4, two patterns by hand) apart; span_store_check skips two names, not a prefix |
| F11 | the sentence at the condition |
| F12, F13, F14, F15, F16 | tuning.md 2.66, `--list-axes`, match_api.md, APPROACH.md, the emitted comment, the abi entry, register rows 52 and 61, facts_listing.md 4.4 |
| F17 | the promises in `state_code.h`; declarations from `reg[]` are a LATER line in [WALKER-RUNS] |
| F18 | one pass over the stale words |
| F19, F20 | plan rows [WALKER-GUIDE], [START-DROP-PAIRS] with triggers |
| F1, F2 | the next two sections; F1 (b) is the owner's |
| F3, F10, F21 | at the landing |

## The few-byte row
Row `way` of `stay_forms[]` (`src/gen/state_code.c`): no loop, the bytes are one more of the state's ways, back to it. Reason: the `switch` reads the byte anyway; a loop in front of it is one test more at every visit, and pays only where the byte comes again and again. It is not taken where a way holds a byte of a class that stays. It serves the group step as well: 4 of 2,130 change there.

**The two numbers**, counted on the searches whose text can move (`ins.txt`; against no such row: patterns with fewer / equal / more instructions, worst quotient):

| bytes, ways | F1's lists (18, half caseless) | lists of 2 to 6 words (15) | corpus and tests/mixed walkers (43) | other kinds (54) |
|---|---|---|---|---|
| 1, 3 | 9 / 9 / 0 | 14 / 0 / 1, 1.04 | 7 / 32 / 4, 1.02 | 7 / 39 / 8, 1.08 |
| 2, 2 | 18 / 0 / 0 | 14 / 0 / 1, 1.04 | 10 / 6 / 27, 1.80 | 13 / 5 / 36, 1.79 |
| 2, 3 | 18 / 0 / 0 | 14 / 0 / 1, 1.04 | 8 / 31 / 4, 1.02 | 8 / 38 / 8, 1.08 |
| 2, 4 | 18 / 0 / 0 | 14 / 0 / 1, 1.04 | 7 / 36 / 0 | 7 / 41 / 6, 1.03 |
| **2, 5** | 18 / 0 / 0 | 12 / 3 / 0 | 5 / 38 / 0 | 6 / 47 / 1, 1.003 |
| 2, 6 | 18 / 0 / 0 | 9 / 6 / 0 | 4 / 39 / 0 | 4 / 50 / 0 |
| 4, 2 / 3 / 5 | as 2 bytes | as 2 bytes | as 2 bytes | as 2 bytes |

- *Two bytes:* one leaves the caseless lists out (0 instead of 12 to 20 % fewer); four bring nothing in this population.
- *Five ways:* F1's lists gain the same from two ways to six. At three, four corpus walkers and eight others lose, among them six of the eight `A&B` and `A&~B` shapes that move. At five one pattern loses, 0.3 %.
- On F1's family the row saves 8 to 20 % of unit C's instructions. Against main the lists go from 1.34-1.66 times to 1.16-1.35, both texts together (the worst single text 1.71 to 1.40).
- Thin ground: the choice between four and five rests on about ten patterns.

## Timing cells added
`family.py`, read by `kinds.py` and `arms.py`: the three forms at 8, 20, 80 words, one caseless, and `^(?:\w+ )+$` at `--tune=-2`. Each has two long cells, `W1` and `W2`, beside the usual ones. A loss there fails KINDS and goes to the owner; no exception covers it. `ana.py` needs no change.

Which patterns reach each form of the text, and the widest (`reach.py`, `reach.txt`; 761 walkers, of which 61 are parts of compounds that `arms.py` does not time):

| table | row | patterns | widest |
|---|---|---|---|
| stay | none / loop | 723 / 267 | loop: 255 bytes, `^(?:.+&~[^\t]*)$` |
| stay | way | 15 | 19 ways, `^.*(?:80 words)` |
| stay | loop-writes / all / **all-writes** | 3 / 1 / **0** | `^(?:\n(?m:^)\|a)*`; `(?s)^a.*`; only the group step writes the last |
| end | after-writes / tested / with-the-way / only | 695 / 465 / 333 / 1 | 52 ways, `(*UCP)^\w+$` |
| ways | one / test / switch | 686 / 691 / 214 | 52 ways, `(*UCP)^\w+$` |
| | line of steps | 4 | 4 steps, `(?s)^.{4}` |

## Movers and answers
Base as in walkerc's report (b7e963b89 with K290's first form). New: this branch at 95bde9f33; what came later in `src/` moves only an emitted comment and the axes listing.

| run | result |
|---|---|
| `movers.py`, default / `--engine=dfa` / `--tune=-2` | 18,813 patterns; 3,459 / 3,695 / 3,459 move; 0 bad; none goes to the VM |
| group steps with no walker beside them, object code | 2,126 of 2,130 and 2,457 of 2,461 equal; the 4 are the new row |
| `arms.py --check`, default and `--tune=-2` | 700 walkers, 14.9 M short and 2.4 M long calls an arm, each tune; 0 differences from main, 0 from libpcre2 (13.2 M asked) |
| `hard_new.py` | 116 runs, 0 differences |
| `limits.py` | the 21 families as before; the three lists lose 62 to 67 % |

Population per kind: `kinds.txt` (tests/mixed 20 walkers; `&` and `&~` 48; `\b` 10; utf8 10; `(*UCP)` 8; groups 30; lists 10; corpus 489 timed).

## Checks and planted bugs
**Sections on this tree:** strict, codegen, core, partlayout, assertions, anchored-match, registry, spec, spec-history, doc-lint, plan-lint, claudemd-size, definitions: green. startset: one red, the mover manifest `manifest_s2_vm_forced.tsv`, which names lines of walker_ends.rxt (a pin of the landing).
walker_ends.rxt: 3,584 cases at default, `--tune=-2`, `--engine=dfa`. `run_axes.sh` on that file alone: 3,262 of 3,262 agree on both engines; it exits red on its floors, which are for the whole corpus.

| row | detected by |
|---|---|
| S6106 newline's atom / S6107 matcher's compare / S6108 start's dropping | 1 case / 3 cases (`--tune=-2`) / 2 core checks |
| S6109 the few bytes that stay have no way | 25 cases |
| S6097, S6098, S6103, S6104, S6105 (changed here) | 26, 6, 32, 14, 50 cases |
| S6101, S6102, S1118, S5936 | 5, 2 core; 5 partlayout; 1 core |
| S1119 | undetected, as it declares |
| S490 | **not measured:** its section is red on the clean tree by the manifest above |

- *Reach of all 2,752 rows:* four probes looked for the walker's old tables and found nothing: S1118, S1119, S490, S5936. Unit C's own debt, found by this run, mended here. The other rows reach.
- *The assertions section was red* since the rows for starts beyond the end came in (walkerc, a84e29c16; more in part 1): its oracle took libpcre2's refusal of such a call as a disagreement. `verify_pcre2.py` now takes that one answer where the file says no match.
- That no way holds a byte of a class that stays is asked by the hand machine `fewshared` only. A walker's record never needs it, and its plant would not compile, so it has no row.

## For the landing
- **The owner's answer on F1 (b)** comes before the landing: cycles (`walkerfix_wide.md`, last section; on different prose 10 % more than main in the median, on short texts 15 % fewer), the range (1,080 to 361; 1,372 to 433; 774 to 331) and gcc's time (at 160 words 0.9 to 7.2 s). D255 does not cover it.
- The brief's 3 ways became 5: main's to confirm.
- F3: drop the `CAND_ONE_FROM` range_guard, write the comment "callers' tests are relied on", add the `_match` case from SIZE_MAX - k.
- The pins walkerc's report lists still move, and two more blocks of tests/assertions/walker_ends.rxt are pcre2-only (lookaround section 1).
- F10: `make cloud-reweight KIND=mech` and `KIND=axes`; the rows are now S6090 to S6109.
- `tests/startset/` manifests (walker_ends.rxt's lines); then S490 can be measured.
- F21: one line in the bench's inbox (main writes it).

## STATE AT HANDOFF
OWED: none

Last entry applied: R-13. The merge, abi 125, pins, shards, cloud and timing were not to be done yet. What is left, in order: walkerc_report.md's STATE AT HANDOFF, points 1 to 7, with three changes:
1. Point 1: with F3, above.
2. Point 5: `movers.py` now also compares 4 group steps that move; `limits.py` has three more families.
3. Point 7: build the timing programs again; the leg grows by about 11 patterns of 700.
