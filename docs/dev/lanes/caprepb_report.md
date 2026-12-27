# caprepb: the first captures repair, a span's end stored as unsigned

2026-12-27, lane caprepb (opus), branch `lane/caprepb`. Build go: D241 ("captures-two-repairs: yes"), addendum 1. Design as ruled in r400.

## Summary

- The one writer of a DFA match stores each span's end through the unsigned type of the same width, the value cast whole; the find-all step
  reads it back the same way (`span_store`, `pcrec_span_slot` in `src/gen/emit_dfa.c`; `emit_step` in `src/gen/emit_iter.c`). gcc then no
  longer packs a match's start and end into one store.
- **Joined stores in the search, over all splits of the corpus: 258 of 546 before, 0 after, at gcc -O2 and at -O3** (the 542 of the design
  and four new patterns). Default DFA artifacts: 88 before, 0 after. No slot is reloaded.
- **No answer changed**: 6,362 patterns, 933,431 subjects, 850,794 matches, each equal to the base build's
  (25 of the patterns are too slow for the full run and were asked on short texts).
- `-Wconversion` is silent on the stores with gcc and clang (r400 F1).
- The design carries r400's F1 to F7; repair 2's text is corrected, nothing of it is built.
- Checks and pins that read the old text moved with it: three scan-shape or entry readers, the size-cap window of `run_anchored_match.sh` (an artifact with
  captures is about 60 to 264 bytes longer), two byte pins, and the lines quoted in `docs/spec/tuning.md`. The first box run found them.
- abi stays 121. Both identity pins moved to a4f5dba4b.

## Decisions

Taken here:

- **One store function beside the slot function.** The type and the value's cast are spelled once; the scan counts its calls. The scan also refuses a slot's text as a
  literal of its own in the two files with DFA success sites, a `"%s = "` in a DFA writer, and `pcrec_span_slot` asked for elsewhere (r400 F2).
- **The step of a VM artifact whose search is the DFA's** reads unsigned too; its retry is still the VM's and stores signed. The answer run asked find-all on all 546 splits, by one and by three.
- **The witnesses are 15, not 12**: three (landmark walk, attempt loop, `(?:a||b)`) never had a join, so their control cannot show one; they are held by the text rule.
  The controls must show their fault in every marked witness with gcc 15, and in one at least with another gcc (CI has 13): only 15 was measured.
- `-Wconversion` is compared with the text with signed ends: the VM's program has warnings of its own (a counted loop's work charge), 3 of the 15 witnesses.

For main:

1. **The stop rule's letter was met, harmlessly.** In 10 patterns the C text moves outside the span writes: a WHY string gives the size of an attempt that was over a size
   cap, and that attempt is 60 bytes longer (1071232, now 1071292). No route moved in the corpus. A pattern within a few hundred bytes of a cap could take the other side. Told to main at once.
2. **K265 was not needed**: no bug was found.
3. **The mech shard table** was regenerated because six rows were added; its tool predicts a longer wall (2806 to 3690 s). I did not look into why.
4. **The timing night's patterns** are in the design, section 3: the review's list, `(?<=id=)(\d+)`, `(?<=foo)(bar|baz)`, and of the longer bodies `(*UCP)\b\w*`, `a|`,
   `(?<=[éà])[éà](?=[éà])` (all three utf8) and `a?`.

**The 41 longer bodies** are listed by pattern in `caprepb_evidence/sweep.txt` (lines `longer D`), with the functions that grew: almost always `rx_next_n`. 15 are `a?` and its like, +11
lines; in `a?` gcc writes one exit of the loop twice. 18 are +1 or +2; the one I read (`x.y`) differs in registers and the order of moves. The other eight: +26 (three), +17, +14, +11, +8, +7.
Eight splits are longer too, `((?<=abc)z)` and `((?<*abc)z)` most (+9, registers and moved lines). None was timed.

## Checks run

| check | result |
|---|---|
| premise: `(dog\|cat\|bird\|fish)`, lever on | one join in the search today at -O2, none in the new form |
| corpus sweep, 7,337 patterns, 14,144 compiles (`sweep.py`) | new spellings undone, every text equals the base's but the WHY strings above |
| answers, every moved pattern, default and split: search from every start, match-here, find-all by one and by three (`answers.py`, artifacts at -O2 -Werror) | against the base build: 0 differ; 25 ran out of time and are equal on short subjects (`slow.py`) |
| the same, against libpcre2, from every start | splits 546: 0 differ. Default: 212 patterns differ, all as main's build does: 125 libpcre2 refuses (`Age`, `Block`, size and lookbehind limits), 72 the driver's `?` mark on match-here with `\K`, 8 its match limit, 1 the VM's give-up, 6 known PCRE2 differences (U1, U9, U29) |
| `run_span_store.sh`, gcc 15.2 and clang 21 | 5 passed, 0 failed |
| `run_stmt_writer.sh` | 2 passed; each of 17 planted hand writes seen |
| S5790 to S5795, S1300 (re-anchored), at 8aa97a41c (`rows.txt`) | 7 rows, all DETECTED; run on the box, though more than three rows belong in the cloud |
| reach of 8 rows that read the span text | 8 reached |
| `scripts/regen_pins.py` | lost=0; d3, rxtsource, startset grew by the new blocks |
| `tests/shown/lookaround.rxt`, harness; `--engine=dfa` axis | 144 passed, 0 failed; 0 undocumented refusals |
| `make strict` | clean |
| box sections | green: test-codegen, test-anchored-match, test-cpset-structure, test-resource (the first run was red in all four, on old pins and old-text readers; the second is at 0aafc5730), test-rxtsource, test-startset, test-compound, test-partlayout, test-claudemd-size |

New corpus rows: `(?<=foo)(bar|baz)`, `(?<=id=)(\d+)`, `(?<=(?<!x)aa)b`, `(?<=(?<=x)aa)b` in `tests/shown/lookaround`; the corpus already had the other three.

## State at handoff

- Ready for the code critic. Rulings file: no entry at the last read.
- OWED, cloud, dispatched on the tip: `cloud/main/{test,recidentity,asan,ubsan,axes}/caprepb`, and `mechrows` for S5790 to S5795, S1300, S5415, S5417.
  Full `make test` has run nowhere yet; asan, ubsan and the full axes neither.
- The manager re-pins FILEPIN and ABASEPIN to the landing merge.
- `summary_lint.py --drift` names `docs/summary/testing.md` (it cites `run_sabotage_matrix.sh`, which gained the suite word `spanstore`); it had drifted before this lane and was not re-verified.
