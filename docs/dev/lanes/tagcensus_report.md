# tagcensus: what would a DFA that also records moving group positions save?
Study, 2026-12-25, lane tagcensus. No compiler code changed. The time ran on 2026-12-26: see "The night run". Instruction counts decide nothing.

## Summary
In plain words: today a search finds the match with the DFA, then runs the slower engine over it again just to write down the groups.
1. **That second run is more than half the work where matches are dense, and about a third on ordinary text**, counted in instructions.
2. **A DFA that notes the group positions as it walks gives most of it back.** The matching texts drop to 0.46 of today's instructions as code, 0.53 as tables; cutting the second run out altogether would give 0.42.
3. **Most patterns need no writes while walking.** Of 375 patterns with a moving group, 234 can read every group off the place where the walk ends.
4. The ones that do need writes gain as much on matching text as the others. No sign that the bookkeeping eats the gain.
5. By instructions one pattern of 281 is over the loss line: `(a|ab)(c|bcd)`, 5 % more on a text where nothing matches and the changed part never runs, so it is gcc's layout.
6. **Verdict of 2026-12-26: NO, for speed** (the night run, below). Written before it: The pass mark was committed first and reads cycles only. By the counts the first test would hold and the second would fail on that one pattern, which the rule sends to the owner as an exception.

### The count (`count.tsv`; tdfa_eval.md's own script, run again)

Captures-only patterns today: 880 (877 on 12-24, 820 on 12-12). Every group at a fixed place: 505. **Some group at no fixed place: 375** (374 on 12-24).

| the 375 | patterns | with the DFA in front today | on 12-12, same patterns |
|---|---|---|---|
| (a) no register write at all (A0) | 234 | 169 | 230, and 4 new patterns |
| (a) writes, none in a loop (A1) | 97 | 97 | A1 and B together: 110, and 8 new |
| (b) a write in a loop (B) | 21 | 18 | |
| (c) over 6,000 states, or not buildable without copies | 3 | 2 | 3 |
| outside the study's parser (`\G`, `\p`, possessive, very long repeats) | 20 | 14 | 17, and 3 new |

- No pattern changed class since 12-12; every difference is a pattern added to, or respelled in, the corpus or the bench. The old 739 also held the fixed-place patterns, so its 217 and 113 are not subsets of the 375.
- Registers: at most 6, 104 of 118 need one or two. No register cap would be reached. States: 278 of 283 built machines have 255 or fewer.
- 74 of the 234 are fixed after all once the whole machine is known (`(a+)(a+)`): the finish needs no walk.
- 75 patterns have no DFA in front (they can match the empty text): counted, not measured.

### Today's cost and the tagged walk, in instructions (281 patterns, `ana_instr.txt`)

| text | patterns | share of the second run (median; 10th to 90th percentile) | tagged as tables | tagged as code |
|---|---|---|---|---|
| dense matches | 245 | 55 % (29 to 71) | 0.54 of today | 0.47 |
| one short record a call | 277 | 59 % (35 to 76) | 0.51 | 0.45 |
| long matches | 113 | 51 % (23 to 93) | 0.61 | 0.53 |
| prose with a match every KB | 245 | 30 % (7 to 58) | 0.79 | 0.74 |
| no match at all | 279 | 1 % (0 to 21) | 0.99 | 0.99 |
| prose / log / CSV as they are, where something matches | 156 / 162 / 106 | 40 / 37 / 42 % | 0.73 / 0.74 / 0.66 | 0.64 / 0.65 / 0.62 |

- The 21 % on "no match" is call set-up: an anchored pattern on 16 KB costs about 150 instructions, a third of them the VM's.
- By name, matching texts, as code: `(\w+)=(\d+)` 0.76, `(\d+)-(\d+)` 0.82, `(a+)(b+)` 0.82; the VM is already good at plain runs. IPv4 0.44, ISO date 0.42, `(a|bb)+` 0.47.
- The corpus is mostly small test patterns with many near-copies. With each family counted once (234 patterns): share 57 % matching, 34 % natural; but A1 patterns then have only 12 % on natural text. 11 come from the bench.

## Decisions
- One thing changes between the arms: the text after the DFA has given the span. The DFA search is kept a separate function, or folded in, as gcc chose for today.
- The trial walk uses that the span is known: no dead state, stop early once nothing can change. A design would have to prove the same.
- All 281 buildable patterns are measured, not 24; `ana.py --list` prints 24, drawn by the rule. `(\w+)=(\d+)` is in no `.rxt` file; it is printed and has no vote.

## Checks run
- Answers, all groups, against libpcre2 10.46: 3.2 million searches on the texts and 2.5 million on strings of each pattern's own letters. 283 patterns, both tagged forms, today, stub: 0 wrong.
- Planted faults (`gen.py`, PLANT): every register write left out: red on 113 of the 115 patterns that have one; every write one byte late: 113 of 115. The other two (`(\d{1,2})+$`, `(ab|a)*b$`) write only on the newline past the match end, which a known span never reaches.
- `(a?)(?>(b){0,4})a` differs from libpcre2 today: the known libpcre2 fault U9 in its `.rxt` file, not ours. It is not in the timed set. No wrong group was found in today's code.
- The analysis on made-up figures with a known answer: 9 of 9 (`ana_selftest.txt`). Every program (the 281 and `(\w+)=(\d+)`) ran once over all its texts before the job was queued.

## The night run, 2026-12-26
Read by lane readtimes. Data `time.tsv.gz`, verdict `ana_time.txt`, the extra figures `read_*.py`, all in `tagcensus_evidence/`.

**Valid.** 846 of 846 programs, no answer moved, no counter shared, nothing thrown out, load 0.3 to 1.3. The nulls' 95th percentile is 0.8 to 4.4 %, so the band is 4.4 % everywhere and every kind has a say. Three rounds of one cell differ by 0.6 % typically, 8.9 % at the 95th percentile; the worst single cell moved by 136 %.

**Verdict: "NO, for speed (test 1)".**
| | asked | measured |
|---|---|---|
| test 1, matching texts: share of the second run | 20 % | 50.7 % (278 patterns), holds |
| test 1, natural texts | 10 % | **8.7 % (179 patterns), FAILS** |
| test 2, code | 0.85 / 0.95, no loss, half admitted | 0.512 / 0.921 with "states >= 7", 162 of 282 admitted, no loser in the judged half: holds |
| test 2, table | the same | fails: its line admits 59 of 282 |

- It fails narrowly: each round alone gives 8.6 to 8.8 %, but drawing the patterns again gives 5.5 to 13.2 %. The rule has no second try, so it stays NO. Tag edges rest on the predicate language alone.
- The counts said 36 % on natural text. The clock says 9 %: there the second run's instructions mostly overlap with the search's own waiting.
- It depends on how often a pattern matches: share 0.9 % below one match per 2 KB, 14 % at 5 to 30 a KB, 20 % above. Of the 179 patterns, 94 are under 10 % and 43 over 30 %.

**What a tagged walk would give, as code.** All patterns: 0.54 of today on matching texts, 0.91 on natural. Typical file 992 bytes smaller (0.86 of today), worst 53 KB larger (`(a{1,20}){1,50}`, 1,001 states).

**The losses** (over 4.4 % in all three rounds: 11 of 282 patterns as code, 15 as tables)
| patterns | loss | cause |
|---|---|---|
| `(a\|ab)(c\|bcd)`, no match | 5 % more instructions; cycles only 1.02, inside the band | **Shown.** The changed text never runs. gcc folds the search in differently: 3,702 jumps taken instead of 1,875. Search kept a function in every arm: 26,984 against 26,960 |
| tables only: `^\d{5}(-\d{4})?$` 1.51, the syslog pattern 1.63, `(a{1,20}){1,50}` 1.81, `(a{10,20}){10,50}` 1.40 | one record a call, or long | The same machine as code does not lose (0.73, 0.82, 0.52, 0.74), so it is the table form. My reading: `s = next[s + cls[b[p++]]]` waits for the load before it at every byte |
| `(a(b)?)`, `(a)(a)*`, `(a)(b)?(c)?` | 1.5 to 1.9, both forms | **Not the group writing:** the stub, which writes no group, loses the same with 30 % fewer instructions. Reason inside the span hand-over **not shown** |
| `(x)(y)?(z)` and its named twin 1.10, `(a)?a` 1.06 | both forms | the same: the stub loses 1.14 and 1.06. **Not shown** |
| `(?:^(a)\|b)(?1)` | 1.30 to 1.33 | the stub too, with equal instruction counts and the same search text; it sits at another address. Placement, by elimination |
| `(\d)(\d)?$` 1.21, `([a-z]+)([0-9]*)$` 1.08, `(?:()\|a){1,3}?b` 1.19, `((\d+)-(\d+))$` 1.07 (2 cycles a call) | small, one text or two | **Not shown** |

- One suspicion was tested and is not proven: gcc copies the span with one 16-byte load right after two 8-byte stores (16 of 282 stubs, the three worst among them). The stall counter does not single them out, and without those 16 test 1 still reads 8.7 %.
- By D233 the "not shown" rows are unfinished. They need cycles: the span handed over in two scalars, 10 patterns, about a minute in a window. They cannot change the verdict, which fails on the median.

**Not shown by this run:** a real design (the arms are study code); patterns with no DFA in front (75); other boxes or compilers; cold caches.

**For the owner.** Writing groups during the walk nearly halves the time where matches are dense, and saves about a tenth on ordinary text. That is under the bar set beforehand. No question: leave it, and let the predicate work decide.

**Named here and in no `.rxt` file:** `^\d{5}(-\d{4})?$` and the syslog pattern (both from the bench).

## State at handoff
- The time is READ (2026-12-26): see "The night run". OWED: the cause of the losses marked "not shown" there (needs cycles in a cleared window).
- `time.tsv` is committed as `tagcensus_evidence/time.tsv.gz`.
- Rulings file: no entries. To rebuild: `recount.py` (capdesign_evidence), `count.py`, `build.py`, `wide.py b`, `time.py`.
