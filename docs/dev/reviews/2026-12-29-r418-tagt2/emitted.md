# EMITTED: findings, round tagt2 (r418)

## Findings

(Read: COMMON, brief, emit_finish.c, mark_regs.c, the src/lib diff, the spec diff, design section 2.)

### EMITTED-1 gcc's work on the finish grows faster than its text; the design's "ten times" mark is passed 458-fold
CONFIRMED. Severity: size/compile time, design. Effort: small to medium. Blast: `--engine=dfa` with moving groups (from T4: the default).
tag_design.md section 2: "T2 records gcc's cost of its largest admitted finishes: if one costs over ten times its artifact without it, the next measure is a finish out of line or a register limit."
Command: `perf stat -e instructions:u taskset -c 7 gcc -O2 -c -o o.o o.c`, against BASE `--no-captures --engine=dfa` of the same pattern (10^6 instructions):
| pattern | merged states | finish C | gcc, subject | gcc, base | ratio | gcc, default (VM) artifact |
|---|---|---|---|---|---|---|
| `(a|b)*a(?:a|b){7}` | 256 | 53 KB | 6,336 | 411 | 15 | |
| same `{8}` | 512 | 107 KB | 20,225 | 436 | 46 | 847 |
| same `{9}` | 1,024 | 215 KB | 72,777 | 488 | 149 | |
| same `{10}` | 2,048 | 433 KB | 271,289 | 592 | 458 | 941 |
| `(a*)`+`bcdefghij`x128+`(k*)` | 1,153 | 96 KB | 15,465 | 1,284 | 12 | 2,124 |
| `(a*)(b*)..` 48 groups | 49 | 376 KB | 11,367 | 446 | 25 | 5,346 |
| `(x*)(?:(aa)|(bh)|..)` 128 | 29 | 38 KB | 4,768 | 369 | 13 | 5,352 |
`{7}` to `{10}`: 2x states, 3.2 / 3.6 / 3.7x gcc: the square. All pass the 500,000-byte limit whose own text says it stands for "gcc cannot compile in reasonable time". `{11}` is refused by that limit, `{12}` by the state limit.
Where: `-ftime-report` on `{8}`: tree FRE 47 %, tree PRE 26 %. The cause is one function of n states sharing `at` and the registers. Same text with `optimize("O1")` on `__groups` alone (emit_finish.c, the `pcrec_attr_text(PCREC_ATTR_NOINLINE)` line): 20,226 -> 2,756; `letters` 40: 7,856 -> 4,343. That is a measurement of where the work is, not a proposed text. A limit on finish states or bytes well under 500,000, or a table form above it, would bound it.


### EMITTED-2 A literal in the pattern costs a state, a test and a jump for each byte; one line would do
CONFIRMED. Severity: size and speed. Effort: small. Blast: `write_state`, emit_finish.c only.
A state with no loop, no end, one move, nothing to write is emitted as `sK: if (at == match_end) { goto lost; } at++; goto sK+1;`. A run of k of them is `if (match_end - at < k) goto lost; at += k; goto sX;`, with the same trap and the same bound.
`(a*)`+`bcdefghij`x n+`(k*)`: 1,150 of 1,153 states are such steps at n = 128. I rewrote the emitted text that way by script (emitted/v/chain.py), all else equal, `gcc -O2 -c`:
| n | states | finish C | gcc 10^6 instructions | .text of the artifact |
|---|---|---|---|---|
| 32 | 289 -> 4 | 24,228 -> 780 | 2,202 -> 816 | 51,521 -> 47,361 |
| 128 | 1,153 -> 4 | 96,248 -> 788 | 15,461 -> 1,345 | 190,625 -> 172,641 |
Find-all over 200 matches of the n = 32 pattern: same count and same sum of the last group's ends (all I compared), 1,176,408 -> 1,005,809 instructions, about 850 fewer a match. It does not help EMITTED-1's `window` or `letters` rows (0 forced steps in a row there), nor small patterns (`(foo|bar|bazqux)+(\d*)`: 10 -> 9 states, no byte of .text).

### EMITTED-3 `<p>_next` and `<p>_next_n` with `caps` NULL do pay the walk; the spec says they do not
CONFIRMED. Severity: doc (or speed). Effort: small.
match_api.md 5 paragraph 3a, new in this change: "A failed call, a call with `caps` `NULL` and `<prefix>_match` ... make no such pass." `rx__one_local` (emitted; reached from `rx__next` and `rx_next_n` when `!capture_spans`) hands the body a LOCAL array of RX_NCAPS pairs, so `rx__find` sees a non-NULL array and calls `rx__groups`.
Find-all, instructions a byte of text at 65,536 bytes (gcc -O2), caps given / NULL, subject; then SUBJECT `--no-captures` caps given / NULL:
`^(.*),(.*),(.*)$` 16.99 / 17.04; 10.95 / 11.05. `(?m)` form 26.52 / 27.99; 17.71 / 19.03. `(a*)(b*)(c*)` 106.2 / 112.3; 73.4 / 80.0.
Either the sentence names the search and match entries only, or the local array goes to `__span` (group 0 is all the iterator needs) and the retry skips its fill.

### EMITTED-4 Register writes are repeated in every step: text grows faster than the square of the groups
CONFIRMED. Severity: size. Effort: medium. Blast: emit_finish.c `write_jump` / `write_ops`.
`(a*)(b*)(c*)...`, n groups: finish C 8,271 / 36,763 / 184,088 bytes at n = 8 / 16 / 32 (4.4x, 5.0x); .text 6,565 / 13,279 / 45,745 against 4,096 / 5,536 / 9,728 for `--no-captures`. `(a)?(b)?..`: 11,648 / 54,812 / 181,862 at 8 / 16 / 26. From state i the step to state j writes r_i..r_(j-1), each `rK = at - 1;` on its own line, so n^3/6 lines. The same (target, list) is written once per source state: a shared label per distinct (list, target) would write each once.
(n = 8 also carries the retry's start states; all counts are of the default `--engine=dfa` artifact.)

### EMITTED-5 A refusal by the text limit now builds the finish again and again
CONFIRMED. Severity: compile time. Effort: small to medium.
`(a*)(b*)..` with 56 groups, `--engine=dfa`: BASE refuses in 8.5 x 10^6 instructions, SUBJECT refuses ("pattern too large: 522603 bytes") after 6,216 x 10^6; 48 groups COMPILE in 558 x 10^6. 64 groups: 8,401 x 10^6. No hang (0.3 s of CPU), memory 25 MB.
Cause: gdb counts 8 calls of `pcrec_mark_finish_attach` (mark_finish.c:149) in the 56-group refusal, one an attempt. No rung drops the walk (limits.md 8.4 paragraph 1g). At n = 64, 73 % of the instructions are in `pcrec_mark_regs` and `origin_of`. SUSPECTED, not checked: that all 8 finishes are the same, so that one could be kept.

### EMITTED-6 Small poor text (no byte of code or answer depends on it)
CONFIRMED by reading. Severity: maintenance.
- `case 3: ` leaves a trailing blank on every case line (write_moves: `"case %d: "`).
- A settled state is a label that only jumps: `s3: goto end0;`; `state_label` could name the reading.
- `if (capture_spans) {` in `<p>__retry` follows two unconditional writes through `capture_spans`: always true.
- `r0 = at - 1; r1 = at - 1; r2 = at - 1;`: equal values, a register each.

## PROBED-AND-HELD

- **Answers and memory, short subjects.** 1,850 random patterns (seeds 11, 12, 21, 31; 25 % utf8, some `--ucp`; anchors, one-byte lookarounds, lazy and counted repeats, inline flags); 1,333 compiled, 1,087 of them have a `__groups`. Each built with gcc -O1 `-Wall -Wextra -Werror -fsanitize=address,undefined`, subject in an exact heap block, through `fixed_drv.c` (search from every start, match and match_caps at every start, `_next`, `_next_n`, each `_in` and NULL form), 43 subjects each, longest 72 bytes; compared with libpcre2 10.46: 976,983 matches or misses, 0 differences (a subject on which libpcre2 hit its own match limit is left out), 0 sanitizer reports, 0 traps, 0 warnings. The utf8 ones also ran on up to 20 more subjects each, 12 of random (mostly invalid) bytes and the rest with multi-byte characters, from every start, inside characters too: no trap, no report (answers not compared).
- **Long subjects at a guard page.** Find-all on 60 texts up to 8,000 bytes, against a page with no access behind and then before the text, compared pair by pair with the `--engine=vm` artifact of the same pattern (gcc and clang, -O0 -O2 -O3, every fourth with `-fsanitize=undefined`; the artifact text under `-Wall -Wextra` as errors). Seed 31: 354 artifacts, 331 equal, 29,773,114 matches, longest match 8,000 bytes; the other 23 passed my 6 s limit. Seed 21: 230 artifacts, 177 equal, 15,439,754 matches; 53 passed the 6 s limit. No run differed or crashed; those 76 are not evidence of equality.
  In 22 cases that passed a limit (5 of seed 21, the first 17 of seed 31) I ran the DFA side alone: it finished every one (at most 7.4 x 10^9 instructions for 120 texts). Only one was profiled; there the time was in the VM.
- `s` = NULL with `n` = 0 through `_next`, `_match`, `_match_caps`, `_search` (caps and NULL), and a start past the end: ran at the end of each of those programs that finished, no crash.
- **`lost:`**: never reached in any run above.
- **Warnings.** 20 hand patterns x gcc -O0 -O1 -O2 -O3 -Os with `-Wall -Wextra -Werror -Wmaybe-uninitialized`, `-std=c11`, clang -O2, `-Wshadow -Wbidi-chars`: clean. `-Wconversion` (not promised) warns in 2 of 20; the lines I read are outside `__groups`. On 4 of them: `g++ -x c++` no error, `gcc -fanalyzer` no warning. Two moving artifacts in one unit compile at -O2 -Werror.
- **The walk is linear in the text.** 15 pattern/text pairs, find-all at 16, 32, 64 KB: instructions a byte constant (table in emitted/text.log). It adds to `--no-captures` between nothing and about 41 a byte (`(a*)(b*)` on all-empty matches 125 -> 166; `(\w+)=(\d+)` 36.3 -> 41.5; `^(.*),(.*),(.*)$` 11.0 -> 17.0). `_match` and `_match_caps` at EVERY position grow with the square on texts like `keykeyke`; `--no-captures` and the VM do the same there.
- Against the default artifact, find-all instructions at 64 KB: fewer in 12 of 15 pairs, more for `(a*)(?:x|)(b?)` on `aaaa` (15.1 against 6.0) and level where nothing matches (`keykeyke`, `(a|b)*c` on `abab`). Against `--engine=vm` it is more in 7 of the 13 pairs with a clear difference, for example `(\w+)=(\d+)` 41.5 against 31.7.
- **pcrec's own work.** Comma fields 8 / 16 / 32 / 64 / 128: 8 / 13 / 34 / 167 / 1,133 x 10^6, near the cube at the top (states x threads x marks: `lay_states`, mark_regs.c, step T1's); 180 and 256 are refused by the subset budget with a clear message after 2,299 and 101 x 10^6, the first with 170 MB. No hang met.
- `colour` (mark_regs.c): for each root, its member states and their nodes, all charged to the budget; `find_used` and `write_reading` (emit_finish.c) are linear in the lists and readings by reading. `add_move` is linear in the moves of a state, at most 256.

## Not reached
- clang's sanitizers; `-fanalyzer`, C++ and `-Wconversion` beyond the few named.
- The compound shapes were not aimed at; whatever the random pool made of them is all that ran.
- The same runs on T3's default path (does not exist yet).
- A cheaper text for the `window` family (EMITTED-1): I tried one byte variable per state (`b = subject[at++]`): 20,226 -> 18,529, no cure.

## End
CRITIC COMPLETE
