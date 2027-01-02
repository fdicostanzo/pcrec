# Lane walkfix: review r457's findings on the DFA writer, gcc's long compile times (K294), and the rulings of the first night of timings

Charter: `walkfix_rulings.md`, all of it; the last ruling applied is R-12. Evidence: `walkfix_evidence/`. Base: 5f2d750ff (lane walkmend) with 15df3b2e1 (lane walkutf) merged. "main" is 786e8782c, "before" is acf72ecd3, the text this lane stood at before the night's rulings (R-9 to R-12).

## Summary

- **Every step of R-9 is done, and R-10 to R-12.** F2 stands for three first letters and is taken back for four; lists in capitals and digits keep `switch`, Russian ones their tables.
- **No family of word lists ends below main**, in either encoding. A list that is over the size limits as `switch` is written again with tables, by one row of `fit_rungs[]` (`walker-tables`).
- **A new limit:** the DFA that tries one start at a time may have 107,000 cells, states times (byte classes + 24). Nothing that main has as a DFA leaves it. Two patterns of the corpora go back to the VM, where main has them: `(*UCP)^\p{L}{2,5}$` and `(*UCP)^\w{1,8}$` under utf8.
- **gcc's time:** job 130's sweep on the new text names nothing, with gcc 15.2 and gcc 14. The longest lists just under the limit take gcc 10 to 12 s; they are named below.
- **Causes of what is left:** each loss is traced to one thing in the emitted text, and changing that one thing takes the extra wrong guesses away, except in two patterns where cycles have to show it. Job 142 reads the cycles in the coming night.
- No answer differs from main or from libpcre2.

## Findings one by one

**The review (r457), as of acf72ecd3.**

| finding | what is done | commit | planted bugs |
|---|---|---|---|
| F1 | lane walkutf's; what it left is K294 | | |
| F2 tables for three or four first letters | no list where the state the walk stands in most is easy to guess; now for three first letters only (R-9 a) | 112446e6a, 2326c34f1 | S6150, S6151, S6163 |
| F3 a list with `$` whose free run holds the newline | a loss in job 121; the class the owner has accepted or not is main's to say | | |
| F4 K293 in one direction only | a dropped listing's failed allocation goes to the listing that ships | a32667a44 | W10, a row for each direction |
| F5 two rows lost their site | S1112 and S1125 ask by a list of words | 063bfaf31 | |
| F6, F7 gaps in the checks | empty texts, lazy loops to the last newline, exact counts, the start by an address, a find body's wrapper | 9003a62af | S6152 to S6156 |
| F8 sentences that became false | design, limits, layout, tuning.md, match_api.md, headers | 1d75a706b | |
| F9 small costs | a line for the plan, below | | |
| F10 a third form outside the tables | one function, `by_table`, answers for the state and for the start | 262fd503e | |
| R-4, R-8 K294 | `last` starts past the text from 12 `switch` states on | 0c2681341 | S6157, S6158 |
| R-6 split model | the utf8 lists of walker_ends.rxt `stays` | 1b8225591 | |

**The night's rulings.**

| step | what came of it | commit | planted bugs |
|---|---|---|---|
| R-9 e, S1112 | its catch is a compile error again; the evaluator has a list of words in a compound (`split-list`) | 87e87cb7a | S1112 |
| R-9 a, four first letters | tables again: the state a walk stands in most needs four ways to other states (`PCREC_WORDLIST_MIN_FIRST`) | 2326c34f1 | S6163 |
| R-9 b, capitals and digits | no list of words again; letters of several bytes stay one (`begins_wide`) | a32d52cca | S6159 to S6162 |
| R-9 c, range | row `walker-tables` of `fit_rungs[]`, below | 80a747d6e | S6164, S6165 |
| R-9 d, R-11, R-12, the ceiling | `PCREC_MAX_ATTEMPT_DFA_CELLS`, below | e943d5121, 6db61ca52 | S6166 to S6168 |
| R-10, job 130 | its two worst patterns are in the compile test of `state_code_check.py`; the sweep again, below | cc30752b3 | S6157 |
| R-9 f, causes | the section "Causes of what is left" | cc30752b3 | |

**Range (R-9 c).** A `switch` is emitted code, a table's contents are none. So the row stands before every row that gives something up, and writes the same walk with tables wherever a state has five ways.
- It is not degrading: no note, no stamp, and `--size-cap=refuse` ships it. The internal key `walker-switch` denies the `switch` form.
- It answers the size of the whole artifact. That closes the hole that the patch inside the writer had, where a walk fits alone and the artifact does not. The patch is gone.
- It serves a VM hybrid's prefilter too. Without it `^.*(..)` lost its prefilter at 150 capitals; main keeps it to 300, and so does this text.

The longest list that is still a DFA (`most.py`; 600+ is the end of the search), main / now:

| words | byte `^.*(..)` | byte `^[^,]*(..)$` | utf8 `^.*(..)` | utf8 `^[^,]*(..)$` |
|---|---|---|---|---|
| any first letter | 422 / 456 | 377 / 413 | 347 / 377 | 307 / 342 |
| three first letters | 600+ / 600+ | 600+ / 600+ | 588 / 600+ | 555 / 579 |
| four first letters | 600+ / 600+ | 600+ / 600+ | 596 / 600+ | 551 / 584 |
| five first letters | 600+ / 600+ | 600+ / 600+ | 550 / 574 | 515 / 543 |
| capitals | 422 / 456 | 377 / 413 | 347 / 377 | 307 / 342 |
| a capital first | 457 / 464 | 457 / 464 | 384 / 394 | 384 / 394 |
| digits | 600+ / 600+ | 546 / 600+ | 579 / 600+ | 455 / 533 |
| Russian | 197 / 201 | 187 / 193 | 155 / 169 | 145 / 161 |
| Chinese | 206 / 208 | 186 / 193 | 174 / 192 | 156 / 174 |

**The ceiling (R-11, R-12).** States times (byte classes + 24) is asked before a byte is written. It stands in for the size the text had on main.
- *The number.* I had given main 103,044 as its largest DFA. That was read at steps of 50 words and was too low. At main's own last DFAs (nine families, four draws of words, both encodings; `edge.py`) the largest has 105,927; about 25 were over 104,000. None is over 107,000. 500 words have 117,350.
- *The form.* A limit like the others: limits.md 8.1 and 8.4, `--max-attempt-dfa-cells` and the library's `max_attempt_dfa_cells`, a clean refusal under `--engine=dfa` and `--size-cap=refuse`. Notes and stamps say "cells". The rows that leave the machine as it is are not asked.
- *Whose engine changes against "before"* (`engines.py`, 21,122 patterns in six settings): the two `(*UCP)` patterns above and no other. Against main (three settings, 52,206 texts that differ) no pattern's engine differs at all, nor whether a VM artifact has a prefilter.
  Lists long enough to meet the limit are in no corpus; some of 1 to 34 words beyond main's end are DFAs now that were on the VM (the table above).
- *gcc's worst time under the limit* (`worst.txt`; the compiler's CPU seconds, one run each on a busy box, so 1 to 2 s uncertain). Over 10 s with one of the two compilers:

| list, `^.*(..)` | now: gcc 15, gcc 14 | main |
|---|---|---|
| byte, any first letter, 456 words | DFA, 11.8, 9.8 s | VM, 0.7, 0.7 s |
| byte, capitals, 456 words | DFA, 9.8, 10.2 s | VM, 0.7, 0.8 s |
| byte, digits, 600 words | DFA, 9.3, 11.8 s | DFA, 11.3, 11.2 s |
| utf8, digits, 600 words | DFA, 10.5, 10.7 s | VM, 1.5, 1.4 s |

**gcc's time in general (R-10).** Job 130's program on the text of e943d5121: 45,010 patterns asked, 6,786 with `switch`.
- gcc 14: none over three times main's time, no hang, slowest 1.28 s.
- gcc 15.2 named 11, among them three hangs. All 11 were measured in wall time beside job 140, at a load up to 28. Asked again in CPU seconds they take 0.05 to 0.15 s with both compilers, main 0.05 to 0.13 (`sweep_gcc.txt`).
- The text of 6db61ca52 differs from it in the one number, which moves no pattern of that population from one side to the other.

**F9, for the plan's [JUMP-TABLE] note:** 38 or more fixed bytes in front of a list (a git hash) make it no list again, because the easy states in front are counted with the others.

## What moved

Against "before", 488 texts of 126,732 (21,122 patterns, six settings; `movers.py`): 374 made-up lists got tables, most of them of four words, and 74 in capitals or digits lost them. The rest are 10 texts of the two `(*UCP)` patterns and VM artifacts of two patterns whose stamp quotes a refused size. Every text compiles with gcc -O2 -Wall -Wextra -Werror; none takes 10 s.

Under utf8 no text moves but those: there are no byte rates, so the steps (a) and (b) ask nothing.

All texts of (a) and (b) are texts that job 121 or 122 timed, apart from the start value, which job 122 found free. What no job has timed are lists over the size limit as tables, in capitals, digits and with a capital first. Three of them are in job 142.

## The timing job

**142-walkfix-causes-gcc** is queued: not before 2027-01-03T01:05, behind jobs 140 and 141, one core, about 3 minutes (cap 25). Rule: `CAUSES_RULE.md`, committed before any cycle. The log is the result; `why.py` prints it as tables.
- It reads the cycles of each cause below, and three long lists against main and against the VM.
- **What to expect of the three lists:** their steps are main's, with the same wrong guesses. On texts made of the words' own letters both guess wrong about 2,060 times in 2,600 bytes and the VM 51 times, so the VM will be quicker there, as it was for 500 words in job 122 (8 to 9 times). That is a question about main's choice of engine for long lists, not about this row.
- Nothing in the writer hangs on the job.

## Causes of what is left

Read in gcc's text for each pattern, then one thing changed (`why.py`, `causes_counts.txt`). The numbers are wrong guesses a call on job 120's fresh texts, main / today / changed. They are counts, not times. In these cells job 120 has 15 to 25 cycles more for each guess more, so they are the size of the losses.

**1. Lists of words on short matching texts: `^.*(8 words)`, the same with `(?i)`, and `^(?:.*(8 words).*&..)$` (+24 to +28 % on M).** Placement, and main's luck.
- The line: each state is `static const void *const to[..] = { &&s1, .. }; goto *to[class[subject[at++]]];`. gcc puts `.p2align 6`, `.p2align 4,,10`, `.p2align 3` before every state, so the jumps of nearly all states stand at the same address modulo 16, and the processor cannot tell them apart.
- The change: those alignment lines taken out.

| pattern | M | PM |
|---|---|---|
| `^.*(8 words)` | 11.7 / 14.1 / 11.5 | 10.7 / 12.8 / 10.5 |
| `(?i)^.*(8 words)` | 12.8 / 16.5 / 12.6 | 10.8 / 13.8 / 10.4 |
| `^(?:.*(8 words).*&.*[0-9].*)$` | 12.7 / 17.9 / 11.8 | 4.4 / 7.7 / 4.1 |
| `^(?:.*(8 words).*&~.*(6 words).*)$` | 14.8 / 22.5 / 15.0 | 9.3 / 12.8 / 9.3 |

- Lane losscause has explained it (its cause 1, proposal A). The owner has accepted it for the 8 words on long texts only; M and PM are the same thing. Proposal: accept them with it, or build A: an attribute on the walk's function that takes the alignment out. It does not work for `(?m)`.

**2. `(?m)^.*(8 words)` (+14 % on T).** A shared jump.
- The lines: the search can start in many places, so gcc enters the first state and comes back to it by one piece of code in the function's head. Each byte that stays ends in `movq %rsi, %r8; movq %rax, %rsi; jmp .L10`.
- The guesses are not the cause on T (2,411 / 2,045). The instructions are: 67,962 on main, 77,636 today, 14 % more, as the cycles. With a copy of that code for the first state there are 73,705.
- losscause found in cycles that it takes both, the own jump and no alignment, to come back to main (76,831 / 85,162 / 76,916). Job 142 asks it again on today's text. I know no way to say it in C. Proposal: accept.

**3. `(*UCP)^\s+$` under utf8 (+32 % on M and L), and the newline lists `^(?:[ \n]|px|gy|bz)*$` (+5 to +19 %).** The loop over what stays.
- The lines: `while (at < end && set[subject[at]]) at++;` and behind it `switch (class[subject[at++]])`. At each end of a run the processor guesses twice, that the loop ends and which way goes on. On main each byte has one jump for both. Runs are short here, so there are many ends.
- The change: the `while` line taken out. What stays is then a `case` like the others.

| pattern | M | L |
|---|---|---|
| `(*UCP)^\s+$`, utf8 | 2.0 / 5.9 / 2.0 | 1.6 / 4.0 / 1.4 |
| `^(?:[0-9\n]\|px\|gy\|bz)*$` | 11.8 / 18.1 / 8.8 | 8.7 / 14.9 / 7.3 |
| `^(?:[ \n]\|hx\|uy\|mz\|gv)*$` | 11.4 / 15.1 / 8.4 | 7.6 / 11.0 / 5.5 |
| `^(?:[ \n]\|px\|gy\|bz)*$` | 7.3 / 12.1 / 6.2 | 5.1 / 9.1 / 4.6 |

- It is not the newline. With the newline held in the loop the guesses stay (14.8 of 14.9). losscause's cause 2, "the newline comes back", does not hold where several ways go on.
- Not accepted so far; the accepted `^(?:\w+ )+$` is the same cause. Proposal: a question for a later row of `stay_forms[]`, no loop where several ways go on and runs are short. The lists are made-up shapes; of the corpora's patterns only `(*UCP)^\s+$` is among them, and under utf8 there are no rates that say how long a run is. I would accept it until a pattern in use shows it.

**4. The password pattern `^(?:\S{8,64}&.*\d.*&.*[A-Z].*&.*[a-z].*)$` (+27 % on L).** gcc's reading of a small `switch`. losscause had left it unexplained.
- The lines: each state is `switch (class[subject[at++]]) { case 1: case 2: goto done; case 3: goto s6; case 4: goto s7; case 5: goto s8; default: goto s5; }`. gcc writes that as up to four compares and branches, one behind the other (`cmpb $4; je; ja; cmpb $3; je; testb; jne`), and each is guessed. Which of letter, capital and digit comes next nobody can guess.
- The change: each `switch` as one jump through a table. L 2.5 / 4.9 / 2.6, M 4.1 / 6.4 / 3.9, PF 1.7 / 2.5 / 1.8.
- Not explained before, not accepted. Proposal: this one is worth a row. A state with three or four ways of which none is likely by the rates would jump by a table outside lists too. It needs a timing of its own, for most states with three ways gain from the `switch` (job 120, `ways=3`: 27 % under main).

**5. `(?m)^`, all matches of a text (+11 % on T).** A conditional move.
- The lines: behind the walk `cmpq $-1, %rdx; cmove %rax, %rdx` gives the match's start, and the next search starts from it. So it waits for the result of the last one. Main has a branch there and guesses past it. Today's text has fewer instructions (16,075 against 20,690) and no more wrong guesses.
- This is losscause's cause 4, shown there both ways on `(?i:\G)*`, which the owner has accepted. The same one change is in job 142; counts cannot show it. Proposal: accept with the other.

**6. The GATE's one class, `states=4-9 short=1` (+0.7 cycles on 106 cells).** It is the accepted loss of short failing calls, counted under another name.
- 61 of the 106 cells are VM artifacts: 29 of kind L (median +0.93 cycles) and 32 of kind PF (+0.90). All are the same call, a text of the wrong length. The reader took only kind L out as accepted. The other 45 cells are DFA artifacts, and their medians are 0.1 to 0.8 cycles below main.
- The lines: main's refusal falls into its own `ret`, today's jumps to a shared one (`ja .L1`): one cycle. losscause's cause 5, shown both ways on `^(a)(b)(?-1)$`. Proposal: count kind PF with L, and the GATE holds.

## Checks and planted bugs

- **Answers, before against now** (`answers.py`: AddressSanitizer, every start and three beyond the end, all groups): 76 of the 304 moved texts of three settings, 3.6 million calls on short texts and 0.3 million on long ones. None differs from main, none of 3.57 million from libpcre2. The utf8 texts that differ from main were asked at acf72ecd3 and have not moved since.
- **Lists that are tables by the new row** (`answers_large.py`, byte and utf8, one with a group): 6 artifacts, 311,654 calls, equal to main and libpcre2. No text there held a match. `why.py` compares main, tables, `switch` and the VM on three of them, with 11,000 matches: equal.
- **Suites on this box:** on the final sources registry, core, the raise-only options (20), part layout, vm identity, prefilter collapse, size term, tune dial, `&`, the DFA hat, threads, compile stack, the capture fuzz gate: green. Fallback table (365 checks), prefilter, resource, subst and vm: green on the final sources, or on ones that differ in the limit's number alone. `make strict` is clean. The full set is the cloud's.
- **Planted bugs** run in a copy of the tree, each red for its reason: S6150, S6159 to S6168. S1112 is red in five of the part-layout suite's checks; through the matrix itself it runs in the cloud. Aimed again: S1112, S6131, S6137, S6160.
- **Reach:** the probes of all 427 rows that aim at `state_code`, `emit_dfa.c`, `compile.c`, `limits` or `axes` were run on the final sources; 188 rows have none. All reach but S475, which is declared so.
- **Tests that had to change:** three witnesses of a text too large (`(?:^|x)[ab]*a[ab]{12}c`) now pass `--max-attempt-dfa-cells=300000`, so that the size of their text is still what is asked. Found last, by running every suite that reads a size refusal's words: the prefilter-collapse suite (K41's second witness, 108,780 cells), the `&` limits (one program, 122,940 cells, now a row for each of the two limits) and fuzz.py's sorting of refusals. Main refuses both programs for their size too. The axes sweep knows the new refusal under `--engine=dfa`.

## STATE AT HANDOFF

- Everything is committed and pushed on lane/walkfix. Nothing of mine runs on the box. owed: 142-walkfix-causes-gcc, in the queue. It reads `why.py`, `CAUSES_RULE.md` and lab.py in this worktree and its programs in scratch/walkfix3/why4, and refuses if one has changed: **keep the worktree until it has run.** The jobs 121-walkfix-lists-gcc and 122-walkfix-long-gcc have run and are read (v121.txt, v122.txt). The last ruling applied is R-12. scratch/walkfix may go after 142, which needs scratch/walkmend/job120b as well.
- The cloud runs, owner main. `test` is started from 858382535; only this report changed after it. `mechrows` is started from eb891cf40; after that only tests, a design table and this report changed. `git ls-remote origin 'refs/heads/cloud/*/*/walkfix-r12*'`:
  - `858382535e884dfa041abd730e47f800bf091306 refs/heads/cloud/main/test/walkfix-r12b`
  - `eb891cf4028b59e323f9c19a53d801d29343c946 refs/heads/cloud/main/mechrows/walkfix-r12.rows.S1112_S6131_S6137_S6150_S6151_S6159_S6160_S6161_S6162_S6163_S6164_S6165_S6166_S6167_S6168`
  - `eb891cf4028b59e323f9c19a53d801d29343c946 refs/heads/cloud/main/test/walkfix-r12`: replaced by r12b. It will be red in the prefilter-collapse and `&` suites, for the two witnesses mended since.
- The two identity pins name 6db61ca52, the last commit that moves src; the landing sets them to its merge.
- **For main and the owner:** the proposals of the causes, 1 to 6. F3 (job 121: a loss). F9's line for the plan.
- **Doubts.**
  - Lists of up to 34 words beyond main's end are DFAs now and cost gcc 10 to 12 s instead of 1. On long texts such a DFA may be several times slower than the VM (job 122, 500 words). The limit could lie at main's end only by kind, not by one number.
  - The ceiling's 24 is fitted to main's texts, not derived.
  - The counts of wrong guesses were taken beside job 140. Twins agree within about 5 %, except `(?m)` on T (2,411 for main here, 2,127 in another run).
