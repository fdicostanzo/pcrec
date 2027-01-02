# r458: walkfix, the writer of anchored DFAs as jumps, second re-check (code), 2027-01-02

**Subject** 626e5ea31 (lane/walkfix) against 5f2d750ff (`reviewed`) and main 786e8782c (main HEAD 8fe9b1f47 has the same src). **Merge:** trial merge with main conflicts in docs/dev/history/claude_md/docs__dev__lanes.md alone.

**In short.** The answers hold: about 11.8 million questions against libpcre2, no difference. Two claims do not hold: some patterns that are DFAs on main leave the DFA (F1, F2; a few with `&` are refused), and gcc 14 and 15 are not in normal time on one everyday shape (F3). PROPOSED: not landed as it is.

## Lenses as run

| lens | model | question | why | found |
|---|---|---|---|---|
| answers (emitted vs replaced) | opus | what does the new text answer or compile worse than main's? | new start value, tables by the ladder, K294's claim | F3, F4, F5, F8 |
| checks (check adequacy) | opus | which defect would no check see? | 23 new planted bugs, new limit and compile-time tests | F11 to F17 |
| contract (contract, slot tracing, complexity; the two standing questions) | opus | do limit, option and row do what the spec says, in the general form? | new public option, limit and ladder row | F1, F2, F6 to F10, F18 |

Setup by the coordinator: three trees; the plants of S6137 to S6168 built and the check of each row run where it is the core or the fallback script (every such row red, `rows.txt`); 1,449 corpus patterns with `^`, `\A` or `\G`, two encodings: no engine, scan or match form differs from main.

## Findings

**F1 (contract-4) CONFIRMED, contract and speed. PROPOSED FIX-NOW.** A pattern that is a DFA on main leaves it, at default options. A `switch` of 3 or 4 cases is more code than main's state, and the row `walker-tables` writes tables only from five steps on, so nothing answers the code limit.
`^(?:(?:a|b)*a(?:a|b){10}c|d(?:a|b)*a(?:a|b){8}c|e(?:a|b)*a(?:a|b){7}c|f(?:a|b)*a(?:a|b){5}c)`: main DFA, 489,341 bytes of code; subject VM without prefilter; under `--engine=dfa` main builds, subject refuses (503,851 of 500,000). With P that pattern, `--features bool-ops '(?:P&~.*ab{7}ab.*)|^x'`: main builds, subject REFUSES at the default (500,920), for `&` has no other engine. The reviewed commit does both too. limits.md 8.4¶4a lists the forms that can do this, and this writer is not among them.
Verified by the coordinator, and a fix tried: `review/tables_from_two_steps.patch` (the row's tables from two steps on and three ways; lists unchanged). All three cases are DFAs again (294,500 and 276,599 bytes of code; the `&` pattern builds), also under `--size-cap=refuse`; 147,476 questions on texts up to 29 bytes with 1,015 hits agree with main and libpcre2. Not run: the suites; matching speed.
*Care:* one table among 1,760 switches, written by the test lever on F5's pattern, took gcc 15.2 30 s and gcc-16 27 s, against 5 s with no table. No default compile with such a mix was found (two families, about 90 patterns), so for shipped text this is SUSPECTED. The fix lane times mixed texts under gcc 14 to 16.

**F2 (contract-5) CONFIRMED, contract and speed. PROPOSED FIX-NOW (a number; the launcher's or owner's).** 107,000 is under main's largest DFA. `^(?s:.)*LITERAL`, a random literal, the longest main takes: 14 different characters, 2,747 long: 107,172 cells; 60, 1,277: 108,630 (both re-run: main builds, subject refuses under `--engine=dfa`). The coordinator's own draw over up to 250 byte values: 108,546 at most, and plain `^LITERAL` stays under. So the sentence in emit_dfa.c ("no pattern left the DFA") and the ruled number rest on a maximum over words alone. Room: 500 words have 117,350 cells by the source, `(*UCP)^\p{L}{2,5}$` 177,905. 110,000 would hold every case seen; it is no proof of a maximum. The rows with 449 and 450 words move with it.

**F3 (answers-1) CONFIRMED, compile-time. PROPOSED FIX-NOW.** `^(?:\d{1,N}[;,])*`, seconds at -O2:

| N | main, gcc 15.2 | subject, gcc-14 / 15.2 / 16 |
|---|---|---|
| 200 | 0.18 | 2.70 / 2.83 / 0.26 |
| 300 | 0.32 | 10.6 / 11.9 / 0.40 |
| 400 | 0.38 | 28 / 34 / 0.64 |
| 800 | 1.14 | over 60 / over 60 / 2.32 |

(N=200 re-run by the coordinator, the rest the critic's.) Also with `\G`, `-e utf8`, as a VM's prefilter and in the group walk. It is not K294's cause: with -1 put back the time is the same, and `reviewed` has it. tuning.md 2.67¶5 promises the opposite for walks over 12 switches. Cure seen: with every step by a table (the patch's tables and the test lever) 0.17 / 0.18 / 0.18 s. Moving `last = at` to the jumps does not help (3.1 s).

**F4 (answers-2) CONFIRMED, compile-time. PROPOSED PLAN, with F3.** 60 to 130 words in capitals: 2 to 9 s where main takes 0.4 to 1.4 (90 words re-run: 3.6 / 4.2 / 4.5 against 0.6). By tables 0.6 s. Under D45's 10 s; the ruling "capitals are no list" was about matching speed, so tables from some number of switches on need a speed measurement first.

**F5 (answers-3) CONFIRMED, compile-time and size. PROPOSED NOTED.** `^(?:x{2,15}\n|[^\n]{1,40}\b)*`: main's VM artifact, 31 KB, 0.16 s; subject a DFA with 1,761 switches, 447 KB, 4.8 s; the worst seen 10 s. The ruling allows a few such; its reason (they are no better off as a DFA) applies to these.

**F6 (contract-2) CONFIRMED, contract. PROPOSED DOC.** A caller who raised `--max-emit-code-bytes` and `--max-emit-bytes` and got a DFA is refused now: `--engine=dfa --max-emit-code-bytes=2000000 --max-emit-bytes=4000000 '^(?:a|b)*a(?:a|b){11}c'` (114,716 cells). CHANGELOG and limits.md 8.6 say so.

**F7 (contract-3) CONFIRMED, contract. PROPOSED FIX-NOW (text).** The refusal says "raise --max-attempt-dfa-cells"; for the same pattern that leads to the next refusal (714,242 bytes of code). Say that the limits on emitted bytes may have to go up too.

**F8 (answers-4, contract-1) CONFIRMED, doc. PROPOSED FIX-NOW.** cli/main.c:450-458: the new option's text stands before the last line of `--max-lookaround-dfa-cells`, which lost its "Raise-only".

**F9 (contract-7, checks-5) CONFIRMED, contract. PROPOSED FIX-NOW.** The unit of a size. `<PREFIX>_VM_PREFILTER_WHY` can count cells ("hybrid 113912 > 107000") where limits.md 8.5¶4 and match_api.md 6.3.5¶3 say bytes or nodes. The declined lookaround DFA's stamp does say "cells", and no check holds it: a plant that writes "bytes" stays unseen (`^(?:a(?!bb)|b)*a[ab]{10}`, re-run). One `fwhy` row; one function from kind to unit would serve all three places.

**F10 (contract-6, -8, -10) CONFIRMED, doc. PROPOSED DOC.** limits.md 8.4¶1h "148 ship without the row and over 600 with it": the cells limit ends the test's list at 449. state_code.c:658-661 "from 678 words to 153" likewise. 8.4¶1 and ¶1h "gives up nothing" against tuning.md 2.68 "on text that stays in one state it is slower". tests/codegen/NOTES.md:41 "seven" is eight.

**F11 (checks-3) CONFIRMED, a survivor. PROPOSED FIX-NOW.** No check sees which staying state is the home. A plant that takes the first one passes all 149 checks, and every list with a field in front (`^[a-z]*=.*(?:..)`, `^\w+ .*(?:..)`) goes from 39 tables to 39 switches (re-run). One form, one sabotage row.

**F12 (checks-4) CONFIRMED, a survivor. PROPOSED FIX-NOW.** The quarter without byte rates is held from one side: an eighth passes too, and `^.*(?:мир|да|нет|ещё)` under utf8 then has 13 tables (re-run). One form. The number is no row of limits.def, as its siblings are.

**F13 (checks-1) CONFIRMED, test strength. PROPOSED FIX-NOW.** The two "worst" forms take 8.9 and 4.6 s with K294 back under gcc 15.2, under the test's 10 s; the third is red by 5 to 16 %. The text check of `last` holds the row on every compiler, but nothing measures that the cure works. A bound of 1 to 2 s of CPU for these rows (good text: 0.13 s); F3's shape belongs there too.

**F14 (checks-2) CONFIRMED, doc. PROPOSED DOC.** S6140's header and the comment at HANGS say gcc does not end on these as switches; with the new start value it takes 0.06 to 0.13 s.

**F15 (checks-6) CONFIRMED that they have no witness, SUSPECTED dead. PROPOSED FIX-NOW.** `size_same_dfa_can_help` in `fit_anchored_applies` and `unroll_could_fit`. An abort behind each over the corpus settles it; then drop them or give each a witness. S6168's header promises more than it reddens.

**F16 (checks-7) CONFIRMED, maintenance. PROPOSED FIX-NOW.** `walker-tables`' `ends_one_pass` cell has no witness; one `second` row.

**F17 (checks-8) CONFIRMED, small. PROPOSED NOTED.** S6167 reddens what S6166 does; one class too few would make it a row of its own.

**F18 (contract-9; standing question "sibling of a family") CONFIRMED, form. PROPOSED PLAN.** Which refusals a ladder row can answer is a fact of the row, written as guards in eight predicates; cells are the third kind with such guards, after nodes and the replication product. General form: a column of `fit_rungs[]` with the kinds a row answers. Trigger: the next kind of size refusal. It unlocks generating limits.md 8.1¶1a's list of rows.

## PROBED AND HELD
- Answers: two random sweeps (170 patterns, 7.6 million questions), hand-made forms on both sides of 12 switches, tables by the ladder up to 400 words, \G, (?m)^, \K, groups, prefilters, a compound, both encodings, --tune, many under ASan. `&` cannot be judged by libpcre2; main and subject agree on two patterns.
- The value past the text is set at each attempt and read at `done` only.
- gcc time in normal range: 5 to 10 switches that keep -1, 16 to 39 tables, 100 Russian words.
- The option: raise-only at its edges on the command line. Word lists: the subject's last DFA is longer than main's in five draws. pcrec's own time grows as main's does to 1,600 words (0.43 s against 0.32).
- Plants: S6152, S6153, S6158 are seen by walker_ends.rxt's witnesses, S6156 by its fixture.
- Not done: library calls of the new member, case-insensitive lists near the limit, compounds near the limit, the suites.

## Completeness
answers-1 F3, -2 F4, -3 F5, -4 F8. checks-1 F13, -2 F14, -3 F11, -4 F12, -5 F9, -6 F15, -7 F16, -8 F17. contract-1 F8, -2 F6, -3 F7, -4 F1, -5 F2, -6 F10, -7 F9, -8 F10, -9 F18, -10 F10.
Verified by the coordinator by runs: F1, F2, F3 (N=200), F4, F5, F6, F7, F9's stamp, F11, F12; by quotes: F8, F9, F10 (NOTES.md). Critics' word only: F13 to F17, the rest of F10.

## Freeze drift
None: main, origin/main and the lane branch stand where they stood at the freeze.

## Lessons for the guide
- "No X is lost" over a fitted limit is asked of machine shapes, not of one customer's population: both losses (F1, F2) lay outside word lists.
- A cure for gcc's time is tested on each shape the writer emits, by the number of its states, and on mixed texts.
