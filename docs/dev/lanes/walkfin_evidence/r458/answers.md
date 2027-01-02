# Findings of critic answers

All gcc times: `gcc -O2 -w -c` by the kit, at most two at once, other lenses on the box (load 4 to 8); main and subject timed in the same runs. Raw: b1..b7.out/.txt, gsweep.py, sweep.py, iso/ of this directory.

## Findings

### answers-1 CONFIRMED, compile-time: a counted repeat that loops back to an accepting start takes gcc 14 and 15 time that grows about as the cube of the count
Pattern (18 to 19 bytes) `^(?:\d{1,N}[;,])*`; commands `kit.py answers emit TREE PATTERN`, `kit.py answers gcc FILE --cc CC`. Seconds, gcc-14 / gcc 15.2 / gcc-16:

| N | main | subject | subject's switches, last |
|---|---|---|---|
| 100 | 0.10 / 0.10 / 0.11 | 0.45 / 0.45 / 0.12 | 99, past |
| 200 | 0.17 / 0.18 / 0.18 | 2.68 / 2.95 / 0.26 | 199, past |
| 210 | 0.20 / 0.19 / 0.20 | 3.25 / 3.11 / 0.25 | 209, past |
| 300 | 0.29 / 0.32 / 0.33 | 10.63 / 11.92 / 0.40 | 299, past |
| 400 | 0.38 / 0.38 / 0.42 | 28.19 / 34.27 / 0.64 | 399, past |
| 800 | 1.26 / 1.14 / 1.38 | KILLED at 60 / KILLED at 60 / 2.32 | 799, past |

Smallest over 3 s: N = 210. Same with `-e utf8` (N=400: 34 / 41 / 0.71), with `\G` for `^` (N=250: 6.5 / 7.0 / 0.33), `^(?:\w{1,400}[;,])*$` (38 / 36 / 1.3), as a VM hybrid's prefilter `^((?:\d{1,250}[;,])*)(x?)$` (6.2 / 6.4 / 0.93, main 0.39 / 0.39 / 0.44), and with the group walk, `--engine=dfa '^(?:(\d{1,200})[;,])*(x?)$'` (gcc 15.2: 3.3, main 0.58).
Expected: claim 2, "gcc 14 to 16 compile it in normal time"; 2.67 paragraph 5 says so of the walks over 12 switches.
Isolated: the marker is not the cause and does not help. At N=200 under gcc 15.2 the same text takes 3.26 s as written, 2.87 s with `(size_t)-1` put back, 2.89 s with `last` hidden behind an empty asm; `reviewed` 3.04 s. So it is a cost of the walk against main's text that K294's cure does not reach, not new in this commit. -ftime-report: complete unrolling 32 %, aggressive DCE 21 %, canonical iv 15 %: loop passes. Every state is a latch of one loop whose head `s0` writes `last`. Patterns with a second state at the loop's head do not have it: `[;,]\s?` N=400 0.89 s, `(?m)^(?:[a-z]{1,400}[;,])+` 0.96 to 1.48 s.
The ladder's tables cannot help: these states have 2 ways on, under PCREC_WORDLIST_MIN_WAYS, and the text is under every limit.
Where: src/gen/emit_dfa.c:18232-18239, src/gen/state_code.c write_switch. Fix: medium (a form of the text, or a rule for the repeated home; to be tried against gcc 14 and 15).

### answers-2 CONFIRMED, compile-time: lists in capitals, 60 to 130 words, take all three gcc 2 to 9 s where main's text takes 0.4 to 1.4 s
`^.*(?:W1|..|Wn)$`, words of 4 to 9 random capitals (patterns: b2.txt, b4.txt, c90.pat), default encoding:

| words | main 14 / 15 / 16 | subject 14 / 15 / 16 | switches |
|---|---|---|---|
| 40 | 0.20 / 0.20 / 0.21 | 0.65 / 0.66 / 0.70 | 210 |
| 60 | 0.41 / 0.38 / 0.56 | 1.94 / 2.10 / 2.96 | 305 |
| 60, no `$` | 0.34 / 0.44 / 0.40 | 2.20 / 2.59 / 3.21 | 296 |
| 90 | 0.55 / 0.54 / 0.58 | 2.85 / 2.95 / 3.31 | 456 |
| 100 | 0.93 / 0.86 / 0.95 | 5.98 / 6.38 / 6.70 | 520 |
| 130 | 1.22 / 1.34 / 1.40 | 7.71 / 8.84 / 9.12 | 630 |

(The 90 row is b2's list; c90.pat, another list of 90, took main 0.67 / 0.64 / 0.70, subject 3.93 / 4.50 / 5.05 in the isolating run.) From 150 to 170 words on the row walker-tables answers and the time falls again (200 words: 1.78 / 1.74 / 2.02), so the worst time stands just under the size limit.
Isolated on c90.pat: with `(size_t)-1` put back 3.97 / 4.51 / 4.52, the marker makes no difference; the same pattern with tables (`pcrec-harness --harness=no-walker-switch`) 0.64 / 0.65 / 0.71, main's time. So it is the `switch`es. The ruling "capitals are no list" was on matching speed and is not argued; the time gcc takes for it is the new evidence.
Where: src/core/compile.c fit_walker_tables_applies (asked only for a size refusal), src/gen/emit_dfa.c:18239. Fix: small to medium (the tables from some number of switches on, which needs its own measurement of matching speed).

### answers-3 CONFIRMED, compile-time and size: patterns that main gives to the VM are now DFAs of 450 to 540 KB that gcc takes 5 to 11 s for
`^(?:x{2,15}\n|[^\n]{1,40}\b)*` (30 bytes): main engine=vm, 31,080 bytes, gcc 0.15 s, gcc-16 0.16 s, object text 9,763; subject engine=dfa scan=attempt, 1,761 switches, 447,217 bytes, 5.56 s and 5.01 s, object text 126,022.
`^(?:x{5,15}\n|\s{21}|[^\n;]{1,31}\b)*`: main vm, 32,640 bytes, 0.18 / 0.16 / 0.17; subject dfa, 1,552 switches, 495,786 bytes, 10.12 / 10.00 / 10.82. With `(?:\s|$)` and a fourth branch `[a-f]{9,14}\b` 536,114 bytes, 9.6 / 9.6 / 10.7.
Main says why it went to the VM: "the emitted-size cap forced a smaller artifact: dropped the DFA engine". `reviewed` takes the DFA too, so the limit on cells, whose stated purpose is that such patterns go to the VM (emit_dfa.c, comment above attempt_cells: "What went to the VM for its size is no better off as a DFA ... gcc takes 10 to 28 s"), lets these through. The comment does allow for "a few that were on the VM may now be one"; the cost of those few is what is new here. The constant was fitted on word lists; here it does not follow main's size. Claim 6 as worded (none LEAVES the DFA) holds. Answers are right (below).
Where: src/gen/emit_dfa.c:18175-18196, src/core/limits.def PCREC_MAX_ATTEMPT_DFA_CELLS. Fix: a ruling; or the same cure as answers-2 if that brings the time down.

### answers-4 CONFIRMED, doc: `--help` takes "Raise-only" from --max-lookaround-dfa-cells
cli/main.c:452-458: the new option's lines are inserted before the last line of the option above, so "Raise-only" now closes --max-attempt-dfa-cells and the lookaround option no longer says it (main: cli/main.c:452-453). Fix: one line moved and one added.

## PROBED-AND-HELD

(a) Answers: no difference from libpcre2 or main that the change brings, in about 11.8 million questions (search and match-here, groups, find-all in the sums; starts 0 to n+2).
- Two random sweeps (sweep.py, seeds 1 and 2), 170 patterns, main and subject: `^ (?m)^ \G \A`, free runs greedy and lazy, word lists, counted repeats, alternatives with ends (`$ \z \Z \b \B (?=\n) (?m:$)` and an optional group), a second `^`/`\G` branch; default, -e utf8, --tune=-2, --engine=vm. 46 with the value past the text, 12 with tables. 7,636,740 questions, 810,707 hits, 0 diffs; texts to 5 tokens.
- By hand on both sides of 12 switches, texts to 7 tokens: `^ \G (?m)^` with `(?:\d{1,13}[;,])*`, empty text, ends at 0 and at the text's end, before a last newline, `\b`, lookahead, groups, --tune=-2/2, --engine=dfa/vm; many under --asan (with undefined): clean.
- \K: `^(?:\d{1,13}[;,])*\Kx?` reports `match` diffs in all trees alike (same sum, VM artifact; the kit compares the two lengths differently). Not the subject's.
- Tables by the ladder: 150 to 400 capitals, seven shapes (`$`, `\z|^`, `(?m)^..$|\G`, groups as a VM prefilter, lookahead, --engine=dfa, -e utf8 --tune=-2): to 1,850 tables, longest pattern 400 words, about 24,000 questions each, 0 diffs; three of them under --asan (the kit's driver leaks its line buffer with --file, so ASAN_OPTIONS=detect_leaks=0; without it `tri` prints no answers and still says SAME).
- Russian words, both encodings, by lists and by switches, --asan; the group walk (`--engine=dfa`, 3 shapes, --asan); a compound (`^(?:ab|c)|x(?:..)*$`); the DFAs of answers-3: 0 diffs.
- `&` (--features all,bool-ops), two patterns, both encodings: subject and main alike with 60 and 238 hits; libpcre2 cannot judge these.
- Not reached: `&` under an inline flag and `\G` beside moving groups under --engine=dfa (both refused by every tree).
- By reading: in emit_attempt the value past the text is written at the start of each attempt and read at `done:` only; both places take the one `past`.
(b) gcc time in normal range (subject at most 0.12 s): walks of 5 to 10 switches that keep -1, 16 to 39 tables, `.*?` with two and three ends, case-insensitive words, both encodings, three compilers. Lists of 200 words by tables, Chinese not tried, 100 Russian words: at or under main's time. A random sweep (gsweep.py, seed 3, 130 patterns, gcc 15.2): one over 3 s (answers-3), five more at 1.5 to 8 times main's time and under 2 s.
- 927 of 1,500 compiles used.

## End
CRITIC COMPLETE
