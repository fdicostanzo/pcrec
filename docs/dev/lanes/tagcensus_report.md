# tagcensus: what would a DFA that also records moving group positions save?
Study, 2026-12-25, lane tagcensus. No compiler code changed. The TIME is owed: it runs tonight (State at handoff). Instruction counts decide nothing.

## Summary
In plain words: today a search finds the match with the DFA, then runs the slower engine over it again just to write down the groups.
1. **That second run is more than half the work where matches are dense, and about a third on ordinary text**, counted in instructions.
2. **A DFA that notes the group positions as it walks gives most of it back.** The matching texts drop to 0.46 of today's instructions as code, 0.53 as tables; cutting the second run out altogether would give 0.42.
3. **Most patterns need no writes while walking.** Of 375 patterns with a moving group, 234 can read every group off the place where the walk ends.
4. The ones that do need writes gain as much on matching text as the others. No sign that the bookkeeping eats the gain.
5. By instructions one pattern of 281 is over the loss line: `(a|ab)(c|bcd)`, 5 % more on a text where nothing matches and the changed part never runs, so it is gcc's layout.
6. **No verdict yet.** The pass mark was committed first and reads cycles only. By the counts the first test would hold and the second would fail on that one pattern, which the rule sends to the owner as an exception.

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

## State at handoff
- OWED: the time. Queue key `main-tagcensus-timing` (`290-main-tagcensus-timing`), not before 01:02 on 2026-12-26, 846 cells, about 7 to 15 minutes, cap 45. Result: `/var/tmp/pcrec-pcrec/scratch/tagcensus/time.tsv`.
- A fresh agent then runs `python3 -B docs/dev/lanes/tagcensus_evidence/ana.py --list`, copies `time.tsv` into the evidence folder and writes the verdict here, word for word. Do not prune this worktree or the scratch folder before that.
- Rulings file: no entries. To rebuild: `recount.py` (capdesign_evidence), `count.py`, `build.py`, `wide.py b`, `time.py`.
