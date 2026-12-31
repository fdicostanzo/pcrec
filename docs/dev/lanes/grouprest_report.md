# grouprest: the 17 group patterns timed, and the last four losses explained

Lane grouprest, 2026-12-31, compiler `worktrees/capu4d4` (af1d06e55, read only). Measured and read only; nothing under `src/`, `cli/`, `lib/`, `memfn/src/` or `tests/` changed.
Rule: `grouprest_rule.md`, committed before any figure. Scripts, tables, raw results: `grouprest_evidence/`.

**The data contradict way (d) for 3 of the 17** (gcc). For two of them it is not even the old scan: declining the window search hands them to a third search, the landmark walk.

## Summary
- **14 of the 17 lose nothing with the old scan (way d), gcc.** Most gain, up to 23 cycles a byte.
- **`\b(\w\w)\b` still loses** 0.8 to 1.1 cycles a byte on all four ordinary texts (7 to 20 %).
- **The two long class strings `([aeiou])[bcdfg]..` still lose** 1.2 and 2.7 cycles a byte on two of the four texts, 2.0 on blanks, 5.6 to 5.9 on dense
  matches. They gain 4.6 to 6.4 on the other two texts.
- **Today's window search loses on 9 of the 17**, by up to 3.7 cycles a byte, so way (d) is still the better default of the two for ordinary text.
- **Cause of `(\p{Lowercase}+)\p{Uppercase}` (4169 to 8241):** gcc jumps twice for each byte where the old loop jumps once. One empty statement mends it (4150).
- **Cause of `(b|c)` and `([+-])\d` (25 to 39, 32 to 44 a match):** two library calls for every match, one for each byte looked for. A plain loop takes 15 and 20.
- **Cause of `((?:a(?!b)|ab)(?:cd){0,3}b)` (3394 to 3574):** a test "are enough bytes left?" repeated at every byte. Without it: 3298.
- **None of the four comes from the groups:** each pattern without its group pays the same today.
- **Two of these causes also explain the 3 patterns above:** the repeated test is all of `\b(\w\w)\b`'s loss, the double jump most of the class strings'.

## Premise
| check | result |
|---|---|
| `\b(\d{4})\b` with way (d) reads "unanchored", its groups written by the DFA (`RX_VM_SEARCH "dfa"`) | holds |
| way (d) never reads "cover" | holds for all 17: 15 read "unanchored", 2 "landmark-walk" |
| every arm gives libpcre2's answers, groups included | holds: every match of every text in all 35 programs with each compiler; on the made texts of the 17 and of part 2 also from every start |
| the four night cells, OFF, within 10 % of "before" | holds: 4167, 4213 (night 4169, 4215); 26.0 (25.0); 31.7 (31.7); 3394 (3405) |
| the texts of the four are the night's programs | the emitted C differs from the night's only in the abi number |

Two timing jobs, 06:56 (235 s) and 07:03 (104 s), both green: 96 rounds, one a code layout; none void, the sibling thread at most 0.9 % busy.

## The 17
OFF = today (groups on the VM). SCAN = way (d). WINDOW = groups on the DFA, today's window search. Cycles a byte, median of 16 code layouts, gcc 15.2 -O2;
a loss is over the program's own noise, over 0.10 and over 5 %. All cells: `p1.gcc.txt`, `p1.clang.txt`.

**Every loss of way (d), gcc** (each in 4 of 4 placement groups)

| pattern | text | OFF -> SCAN | difference (noise) | WINDOW there |
|---|---|---|---|---|
| `\b(\w\w)\b` | prose | 11.56 -> 12.44 | +0.89 (0.10) | 13.54 |
| | log | 5.52 -> 6.60 | +1.08 (0.10) | 8.61 |
| | source | 10.77 -> 11.56 | +0.80 (0.10) | 13.59 |
| | records | 5.78 -> 6.88 | +1.10 (0.05) | 9.01 |
| `([aeiou])[bcdfg]..[TVWXZ]` | log | 2.24 -> 3.47 | +1.23 (0.28) | 2.40 |
| | records | 1.42 -> 4.14 | +2.72 (0.02) | 3.09 |
| | 4 KB of blanks | 1.02 -> 3.01 | +1.99 (0.00) | 2.01 |
| | dense | 9.72 -> 15.28 | +5.56 (0.03) | 2.56 |
| the same with `[02468]` | log | 2.23 -> 3.47 | +1.24 (0.03) | 2.08 |
| | records | 1.40 -> 4.15 | +2.75 (0.01) | 2.78 |
| | 4 KB of blanks | 1.02 -> 3.01 | +1.99 (0.00) | 1.62 |
| | dense | 8.69 -> 14.58 | +5.89 (0.04) | 2.50 |

For the class strings SCAN loses two cells that WINDOW does not: log (undecided for the first string, a gain for the second) and dense. Three cells are undecided, all three with SCAN the faster: `([.!?])\s` log -0.26 (0.35), `([[:upper:]]{2})\b` log -0.13 (0.29), `\b(\d{4})\b` records -0.19 (0.38).

**The 17 at a glance** (gcc; prose, log, source, records)

| pattern | OFF | SCAN - OFF | WINDOW - OFF |
|---|---|---|---|
| `\b(\d{4})\b` | 1.64 3.63 1.26 2.61 | +0.01 -0.38 -0.04 -0.19 | +1.85 +0.50 +1.89 +1.33 |
| `\b(\w\w)\b` | 11.56 5.52 10.77 5.78 | +0.89 +1.08 +0.80 +1.10 | +1.99 +3.08 +2.82 +3.23 |
| `([.!?])\s` | 1.69 2.02 1.43 1.02 | -0.09 -0.26 -0.04 -0.02 | +1.59 +0.31 +2.30 +1.18 |
| `([^a-z ])` | 10.61 15.21 11.31 24.08 | -0.50 -1.10 -0.53 -1.41 | -3.50 -7.68 -3.37 -12.79 |
| `([aeiou])[bcdfg][hjklm]...` | 9.77 2.58 8.06 1.42 | +0.15 -0.07 +0.22 +0.04 | -4.55 +0.13 -3.10 +0.64 |
| `([aeiou])..[TVWXZ]` | 9.52 2.24 7.83 1.42 | -6.39 +1.23 -4.64 +2.72 | -7.35 +0.16 -5.61 +1.67 |
| the same with `[02468]` | 9.50 2.23 7.87 1.40 | -6.37 +1.24 -4.68 +2.75 | -7.64 -0.14 -5.95 +1.38 |
| four with `\d{2}` twice (`(\d{2})\g<1>` shown) | 1.54 2.88 1.21 2.45 | +0.00 -0.40 -0.00 -0.15 | -0.13 -0.88 -0.05 -0.42 |
| `(\d)(\d)(\d)` | 1.57 3.41 1.21 2.67 | -0.04 -0.71 -0.01 -0.27 | -0.13 -1.24 -0.06 -0.55 |
| `([[:upper:]]{2})\b` | 1.63 2.31 2.74 8.16 | -0.03 -0.13 -0.05 -0.86 | -0.23 -0.55 -0.96 -4.23 |
| `(\w+?(?:\b\|))` | 43.88 39.24 40.62 35.62 | -23.3 -23.4 -21.1 -21.1 | -30.7 -31.0 -28.1 -27.8 |
| `(?<g>\b\w)(?&g)*` | 20.68 14.91 18.63 15.02 | -3.71 -3.73 -3.20 -3.60 | -9.62 -9.26 -7.96 -10.04 |
| string of byte sets, long | 4.82 3.60 5.08 7.66 | +0.05 -0.19 -0.52 +0.03 | -0.43 +0.25 +0.04 +0.72 |
| string of byte sets, shorter | 4.46 3.57 4.27 7.66 | -0.02 +0.01 -0.07 +0.02 | -0.23 +0.07 +0.54 +0.45 |

- **4 KB without a match:** SCAN equals OFF but for the two class strings (above). WINDOW is slower on 7 of the 17 on the night's fill: `\b(\w\w)\b` +3.66, `\b(\d{4})\b` +1.99, `([^a-z ])` +0.99
  (accepted, D242; with way (d) it is gone), `([aeiou])[bcdfg][hjklm]...` +0.99, the class strings +0.99 and +0.60, `([.!?])\s` +0.56.
- **Dense matches:** SCAN gains or is even for 15; WINDOW gains for all 17. `\b(\d{4})\b` a match: 72 today, 45 with way (d), 25 with the window search.
- **What way (d) gives up** against the window search: 3 to 11 cycles a byte for `([^a-z ])`, `(\w+?(?:\b|))`, `(?<g>\b\w)(?&g)*`; 3 to 5 on two texts for `([aeiou])[bcdfg][hjklm]...`; about 1 for the class strings.

**clang 21 -O2** (beside, decides nothing). Way (d) loses for four patterns: `\b(\d{4})\b` 1.74 -> 2.11 prose, 1.32 -> 1.69 source, 1.02 -> 1.50 without a match;
`([.!?])\s` 1.90 -> 2.29 log; the two class strings 1.43 -> 2.22 and 2.23 records, 9.33 -> 15.28 and 8.48 -> 15.61 dense. `\b(\w\w)\b` does not lose. WINDOW loses for 8 patterns, worst `([.!?])\s` 1.44 -> 6.86 on source.

**Why the three lose** (second job; `px.gcc.txt`, `px.clang.txt`; one change to SCAN's emitted C, cycles a byte, gcc)

| pattern | text | OFF | SCAN | one change | result |
|---|---|---|---|---|---|
| `\b(\w\w)\b` | prose, log, source, records | 11.57 5.58 10.78 5.79 | 12.44 6.82 11.59 6.91 | the test `subject_length - scan_position < 2` taken out of the scan | 11.46 5.30 10.71 5.65: faster than today on all four |
| class string (first) | blanks | 1.02 | 3.01 | an empty asm after the landmark loop | 1.01 |
| | log, records | 2.26 1.40 | 3.47 4.13 | the same | 1.57 2.30 |
| | dense | 9.73 | 15.29 | the same | 15.65 |
| | log, records, blanks, dense | 2.26 1.40 1.02 9.73 | 3.47 4.13 3.01 15.29 | `-fno-landmark-walk`: truly the old scan | 2.24 1.41 1.01 7.26 |

- So the double jump is about 2 cycles a byte. What is left belongs to the walk: on records a landmark byte (`TVWXZ`) is twice as common as a first byte (`aeiou`),
  4.4 % against 2.3 % (`facts.txt`), and each one is walked back from; on dense text every match is read twice, back to its start and forward again.
- **With the landmark walk also declined the class strings read as today everywhere** (largest difference +0.17 on 9.46, under the 5 % bar), and give up the walk's gain of 4.6 to 6.4 on prose and source.
- clang's losses have the first cause too: without the test `\b(\d{4})\b` goes from 2.12 to 1.69 on prose (OFF 1.73), `([.!?])\s` from 2.56 to 1.89 on log (OFF 1.89).

## The other four
Night's programs and texts, 16 layouts, cycles a match (dense) or a call; noise beside. `p2.gcc.txt`, `p2.clang.txt`.

| pattern, cell | OFF | today's DFA form | one change | result | noise |
|---|---|---|---|---|---|
| `(\p{Lowercase}+)\p{Uppercase}`, 4 KB, no match | 4167 | 8241 | empty asm after the landmark loop | 4150 | 9 |
| the same, one match | 4213 | 8236 | the same | 4180 | 6 |
| `(b\|c)`, dense | 26.0 | 39.4 | one table loop for the two `memchr` searches | 15.0 | 1.0 |
| `([+-])\d`, dense | 31.7 | 44.2 | the same | 20.0 | 0.9 |
| `((?:a(?!b)\|ab)(?:cd){0,3}b)`, one match | 3394 | 3574 | the "enough bytes left" test out of the scan loop | 3298 | 5 |

**The same pattern without its group, today:** the same loss each time, so it is the search's, not the groups'.

| pattern | default today | the old scan | default with the same one change |
|---|---|---|---|
| `\p{Lowercase}+\p{Uppercase}` | 8237 | 4133 (`-fno-landmark-walk`) | 4152 |
| `b\|c` | 34.6 (its twin 37.3) | 25.1 (`--memfn=no-window-search`) | 11.0 |
| `[+-]\d` | 39.2 (its twin 42.6) | 30.9 (the same flag) | 18.0 |
| `(?:a(?!b)\|ab)(?:cd){0,3}b` | 3422 | no flag tried | 3275 |

clang: the first has no loss (4164 to 4164, though every arm reads 8200 in some placements); the other three do: 26.4 to 41.3, 33.0 to 46.3, 3671 to 4093, mended by the same change to 14.0, 15.0, 3612.

## Causes
Read from the emitted C and gcc's machine code; the counts are exact.

**1. `(\p{Lowercase}+)\p{Uppercase}`: two jumps a byte.** The landmark walk's loop steps on by one when a byte is no landmark, and by one when a landmark fails. gcc joins the two steps
and places the joined one behind the loop, so each ordinary byte jumps out and back: 8199 taken jumps for 4096 bytes, against 4107 in the old loop and 4103 with the empty asm. It is covchoice's cause 1, in a loop that is not the kit's window search.
- Site: `emit_landmark_walk` (src/gen/emit_dfa.c), its two `landmark_position++` after a failed hit. Kind of change: keep the loop's step apart from the failed hit's.
- Reach: 10 of the 532 patterns use this search (13 with way (d) for all), and group-free patterns do today.

**2. `(b|c)` and `([+-])\d`: two library calls a match.** The window search looks for two bytes with two `memchr` streams. Every match ends the call, and the next call starts both again: exactly 2.000 calls a match, 150 instructions against
49 with one loop. With a match every 2 or 3 bytes the calls find nothing far away, so they cannot pay.
- Site: the kit's row `PAIR` (memfn/src/finder.c), which names its own unlock: "a measured cell where the walk beats two memchr streams on a two-byte stop". Kind of change: look at the first few bytes in line before
  either call, or a loop where the two bytes are common. The calls must stay for rare bytes: that is the 4166 to 338 of `([+-])\d`.

**3. `((?:a(?!b)|ab)(?:cd){0,3}b)`: a test at every byte.** After each `b` the scan goes back 8 bytes and walks on. The block that asks "are at least 2 bytes left?" runs whenever the scan is in its start state, here at every byte of that walk and not
once a `b`: about 1,940 more instructions a call for some 53 `b`s, 37 each. No wrong guesses are added (2.0 in both).
- Site: `pf_close` (src/gen/emit_dfa.c), the `minw` test of [FIND-MINW]. The VM route never emits it, so a pattern gets it by moving to the DFA. Kind of change: ask once per place the scan jumps to, or not in the loop at all; the same test at the search's head stands
  apart, and with gcc taking it out as well changed little for the three patterns where I tried it.
- Reach: 116 of the 532 patterns carry this test in their scan with today's searches, 247 with the window search declined for all. It is all of `\b(\w\w)\b`'s loss. I did not time the other patterns that have it.

**Reading for main.** Mending 1 and 3 is two small places outside the kit. After both, way (d) leaves the class strings on records (+0.9) and dense text (+5.9), unless their landmark walk is declined as well. Declining only the window search is not "the old scan" for these two: a row for way (d) has to say which search it wants.

## STATE AT HANDOFF
- Last ruling applied: none (the rulings file was empty at every reading). The rule was not amended; part `px` was added after its first reading, to find causes, and judges nothing.
- OWED: none
- Not judged: the mends were timed as one-change edits of emitted C, not built; none was timed over the corpus.
- One thing unexplained: with clang, `([.!?])\s` on log reads 1.89 without the scan's test and 2.07 when the head's test is gone too.
- Patterns for the suite: none; no wrong answer seen, and all patterns but the group-free spellings are in the corpus.
- Not run: `make test` (no product file moved). Scratch `/var/tmp/pcrec-pcrec/scratch/grouprest/` can go; `run.py build` and `buildx` make it again.
