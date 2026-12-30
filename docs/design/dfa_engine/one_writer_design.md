# One writer for a DFA written as code

**Status: PROPOSED (lane onewriter, 2026-12-30). Design only: no build go. It goes to a critic round, then to the owner (D254).** [WALKER-RUNS]; site numbers (S1, S2 ..) are those of `docs/design/state_code_arch.md` (ACCEPTED, r419). Tree: 569c3ecb8. Evidence: `docs/dev/lanes/onewriter_evidence/`; report `docs/dev/lanes/onewriter_report.md`.

**In short.** Two places write a DFA as code: the group step (`emit_finish.c`) and the walker that tries one start at a time (`emit_attempt`, the patterns with `^` and `\G`). The first survives and learns two things: a walk may fail, and it may pass an end and go on. The second loses its state printer and its address tables. In a trial over all 492 corpus artifacts of the walker the new text was faster in 1,607 of 2,074 measured cells and slower in 5; a median call that matches goes from 23 to 15 cycles where no state stays and from 78 to 39 where one does. No class of patterns loses, so nothing has to choose between the old form and the new one, and the old one goes.

## 1. Goals, in order

| | goal | who gains | measured by |
|---|---|---|---|
| G1 | answers stay | users | calls that differ from today's text over the population, and from libpcre2 in the suite: 0 |
| G2 | one writer | the owner, the next lane | functions outside the VM that print a DFA state as code: 1 (today 2); held by a check, section 8 |
| G3 | faster patterns with `^` and `\G` | users | the frozen rule of section 8: cells better at least 10 times the cells worse, and no worse cell without its cause |
| G4 | a pattern that compiles today compiles on the same engine | users with large patterns | patterns near a limit whose `RX_ENGINE` moves: 0 on the list of section 7 |
| G5 | a combined pass needs records, not a remodel | [ENG-TDFA], the owner's D254 | the machines of section 5 can be written down in the records of section 2 with no new field |

In a conflict the lower number wins. **Not goals:** a table against code ([JUMP-TABLE], a question asked for each machine, above this); vector code (D210); building any combined pass (D77); a different search for the next start.

## 2. The records

A machine is given to the writer as numbers and sets, never as C text and never as a `Dfa`. The writer asks for one state at a time and keeps none, so a machine of 10,000 states costs one record of memory.

```c
/* where a step goes: a state's number, or one of */
enum { CODE_FAIL = -1,        /* no match from here on */
       CODE_DONE = -2,        /* the walk is over: the last end seen decides */
       CODE_READ = -16 };     /* CODE_READ - v: over, by reading v */

typedef struct {              /* one way on */
    uint8_t cls[32];          /* the byte classes that take it */
    int     to;
    int     writes;           /* a list of writes, 0: none; run before the jump */
} CodeWay;

typedef struct {
    int     writes;           /* on standing here, whatever comes next */
    uint8_t stay[32];         /* the classes that lead back here and write `stay_writes` */
    int     stay_writes;      /* run once, when the loop is left after a byte or more */
    bool    stay_not_nl;      /* '\n' is stepped by a way, not by the loop */
    CodeWay at_end;           /* no byte is left (`cls` unread) */
    CodeWay at_last_nl;       /* the byte is a '\n' and the last; `to` CODE_FAIL and no writes: as any other */
    bool    has_last_nl;
    CodeWay *way; int nway;   /* by the byte; a class in no way cannot come here */
} CodeState;
```

**The ends, the group edges and the start mark are one thing: a write.** A write is what the group step has today (`PCREC_MO_*`, mark_regs.h): a register, and what it gets: another register, the position, the start, or a constant, plus a constant. So "a match may end here, the walk goes on" is the write `last = at`; with a distance (`dist` machines) `last = at - 3`. `CODE_DONE` then asks `last`.

| a state says | group step, today | walker, today | in the records |
|---|---|---|---|
| it stays | `regs.loop`, `regs.incell` | not asked | `stay`, `stay_writes` |
| the text ends here | `read[]`, by reading | the `endvar` and `eolvar` views, three arms by hand | `at_end`, `at_last_nl` |
| a match may end here | never | `att_record`, `att_wide` | a write; by the next byte: a write on those ways |
| no way on | cannot happen | `<p>_dead` | a way to `CODE_FAIL` |
| what a step writes | `DState.op` | nothing | `CodeWay.writes` |
| where the walk begins | `org->start`, by the byte before | `s0`, `s1g`, `s1u`, two tables of addresses | the start list, below |

**The start** is a list of at most three cases, first match: at offset 0, at `search_from`, anywhere else; each is a state, or ways by the byte before. The group step's is the same list without the middle case.

**The customer names the rest:** the C names of the position and of the end of the range (`subject_length`, `match_end`), the text behind `CODE_FAIL`, `CODE_DONE` and each reading, and the label prefix, empty in a function of its own. A register's C type is the customer's too.

**When a byte may stay in the loop.** The walker needs this and the group step did not. The trial answered 32,262,512 calls as today's text does, with these four conditions:
1. the class leads back to the state, by the same list;
2. the state's write that depends on the next byte is not due before this class (else each byte is its own end);
3. it is not `'\n'` where the state has a last-newline view (`stay_not_nl`);
4. where the state writes an end and has an end view of its own, the loop's `stay_writes` is `last = at - 1`: the end's view may not repeat the write that the loop passed over.

**Where only one start can match there is no loop over starts** (`BOUND` rows `bot` and `gstart`): `if (start <= start_max) do { .. } while (0);`, so the `continue` and `break` of the start tests stay as they are. This is needed. gcc unrolls a loop of one round, and `^(?:[a-f]\d){500}$` then costs 80 seconds of gcc's time; without the loop 0.4 (today 1.9).

## 3. The form of a state: two first-match tables

Asked for each state, by facts of its record. No row names a compiler (D252).

`stay_forms[]`, for the bytes that stay:

| row | when | text |
|---|---|---|
| `none` | no class stays | |
| `to-the-end` | every byte stays, or none that leaves can come | `at = end;` |
| `loop-writes` | `stay_writes` is not empty | `if (at < end && T) { do at++; while (at < end && T); W }` |
| `loop` | otherwise | `while (at < end && T) at++;` |

`way_forms[]`, for the bytes that go on:

| row | when | text |
|---|---|---|
| `run` | one way on, no fail, no end, two or more such states in line | one step over all of them (today's `write_run`) |
| `one` | one way | `goto` |
| `test` | two ways | the fewer bytes by one test, else the other |
| `switch` | three or more | a `switch` over the byte's class; the way of most bytes is `default` |

`T` is the class kit's choice (`pcrec_clskit_select`), as in the group step today. One matcher a set, by content: with one a place, `^\w{1,500}$` grew from 403 KB to 952 KB. The class table is written only if a `switch` reads it.

**There is no `jump` row.** An indirect jump through a table of addresses a state was the old form, and no class of patterns wants it: against the same loops with today's jumps kept, the new steps are better in 1,467 cells and worse in 6. **There is no row "compares up to five ways"**: the median difference to the `switch` is at most 0.3 cycles in every group of texts (`medians.txt`), so the smaller text wins. Each row is a function of its own (D240).

**"Does this state stay on this byte?" is one inline question** (register row 52): `pcrec_dfa_stays(d, s, class)` in internal.h, and with the write lists `pcrec_dfa_stays_same`. Its readers: `dfa_edge_stays` (which goes), three places in scanedge.c, `STAYS` in mark_regs.c, `one_way` in emit_finish.c, and the walker's record. The thresholds of the skips stay theirs.

**The form of a MACHINE** (code or table) is not asked here. It is the scan's row today and [JUMP-TABLE]'s table later; that table picks between this writer and `emit_scan_loop`.

## 4. What goes, and what stays

| deleted | in place of it |
|---|---|
| `emit_attempt`'s state printer, its four arms | the walker's record function (one, about 60 lines) and the writer |
| `<p>_targets_N[]`, `<p>_seed_state[]`, `<p>_gstart_seed_state[]`, `emit_target` | labels and tests |
| `att_record`, `avk_att_record_at`, `avk_att_record_dist`, `avk_att_wide_bit`, `avk_att_wide_dist`, two columns of `acc_value_kinds[]` | the write `last = at - k` |
| `<p>_is_accepting_by_class[]` in this scan | writes on the ways |
| `write_state`, `write_moves`, `write_jump`, `write_start`, `write_run`, `Move`, `OneWay` in emit_finish.c | moved, reading records; the same text |
| `PcrecPl.uncopyable`, `part_copyable`, layout row P2 | nothing (unit D) |

The writer is a new file, `src/gen/state_code.c` with `state_code.h`. `emit_finish.c` keeps the group step's own: its record function, its readings, its function head, the bound on its text. `emit_dfa.c` keeps what chooses and moves `start`: the front, the bound, the skip to a line start, the character-start test. The old printer is removed in the unit that moves the walker; it does not stay beside.

**Taken from the finisher's table** (`finisher_design.md`, unit C, lands first): the group step is written where a standing row says `fills: walk` (`pcrec_finisher_walks`), so this design asks nothing about engine or verdict. Both edit emit_finish.c's callers and mark_finish.c, hence the order.

## 5. Combined passes (D254), and other customers to come

None of this is built here. The machines are the tag study's model's (`model.txt`); `rN` are registers, `last` the last end seen.

**`^(\w+),(\w+)$`: groups written by the scan.** Four states, one register. The start is known.

| state | stays on | ways | at the end, or the last `\n` |
|---|---|---|---|
| 0 | | word: 1; else fail | fail |
| 1 | word | `,`: 2; else fail | fail |
| 2 | | word: 3, **writes `r0 = at - 2`**; else fail | fail |
| 3 | word | else fail | writes `last = at`, done |

The reading: group 1 is start to `r0`, group 2 is `r0 + 1` to `last`. A write on a step is `CodeWay.writes`; nothing new.

**`(\w+)=(\w+)`: the scan marks its own start.** Four states, two registers. No way fails: it leads back to state 0.

| state | stays on | ways |
|---|---|---|
| 0 | all but word | word: 1, **writes `r0 = at - 1`** (the start) |
| 1 | word | `=`: 2; else 0 |
| 2 | | word: 3, writes `r1 = at - 2`; else 0 |
| 3, may end | word | else done |

State 3 writes `last = at` on standing there; the reading takes the start from `r0`. The loop over starts and the walk back are gone; the start list has one case.

**Several starts alive.** With `(\w+)=(\w+);` the text `a=b=c;` begins a match at `a` that dies and one at `b` that lives. The machine has five states; the step into the second word writes two registers in order, `r1 = r0; r0 = at - 1`. A register copied to a register is in today's write lists.

**A position saved when the walk goes on past a possible end.** `^(?:(\w+),)+` may end after each comma, and the next word overwrites `r0`, which the reading of that end needs. The state that may end writes `s0 = r0; last = at`, and the reading takes `s0`. If a machine has more than one reading, the same list writes which: `seen = 2`, a constant. Of 403 corpus patterns 35 need a saved position (`jitsteps_report.md`).

**So the fields are enough.** What stays open, and is not the writer's: the machine can grow (without its `^`, `comma-8-class` goes from 8 states to 257 and userpass to 2,419); who decides between one pass and two, and the way back when it is too large (a row above `group-step` with `fills` "in the scan"; readers test for the value they mean); which registers must be saved, a question for mark_regs.c; whether a pass that keeps many registers is still faster.

**Two more customers (main's R-1).** Each in a few lines, neither built:
- **Match-here, and every walk with a known start.** It asks nothing new: a start list with one case, no loop over starts, `CODE_DONE` returns a length. In jumptab's match-here cells code beat today's text in 94 of 126, but lost up to 1.6 times on word lists. So it needs [JUMP-TABLE]'s condition first; the walker did not, because it already pays for a jump a byte.
- **An island: a DFA as code inside a VM program** (S3). Entry at the VM's position with the byte before it, exits to the VM's next label and its fail label: the customer's names. Labels need a prefix an island. Two things are new: a group written inside must save the old value first (`RX_SET`), so a write's target would also name a VM slot; and its text is in the VM body's one buffer, so the VM's size budget pays, as it does for the word tree.

## 6. Who reads the old form (by grep), and what a caller sees

| reader | change |
|---|---|
| `RX_DFA_SCAN "attempt"`, `rx_info.scan`, `RX_DFA_START "attempt-start"` | none: they name the scan. Its description in `match_api.md` §6.3.4 says "computed-goto": reworded |
| `RX_DFA_TABLE "none"` | none; "a step is a computed `goto`" reworded, §6.3.4 |
| `RX_DFA_SCAN_EDGE "none"` | none: a loop here is no scan edge (no table walk, no run that only counts). The reason given in §6.3.4¶10 is reworded; `-fno-scan-edge` still does nothing here |
| `uncopyable` (compile.c, part_layout.c, layout row P2, sabotage rows S1112 and S1125; the layout listing in `registry.md`; `tuning.md` §2.51) | kept through unit C by a plain statement, removed in unit D |
| the VM's prefilter (234 VM artifacts have this walker) | none: it is the same function |
| compounds | none: a part is a compile of its own |
| `pcrec_emit_size_measure` (sb.c:137) | its rule for one-line address tables stays while the VM writes them; its comment names the walker: reworded |
| `PCREC_MAX_DFA_STATES_GOTO` (limits.def, `limits.md`) | value kept; its text says "computed-goto": reworded |
| sabotage rows anchored in the old writer: S82, S235, S5274, S5294 (all in the part that stays), S4120 | S4120 is aimed again, at the record function's distance |
| tests that read the emitted text | `run_codegen_tests.sh` "OS-0b" was red on the trial: with `-Werror` a class table that no `switch` reads is an unused variable. Hence "written only if read" in section 3 |
| the abi number | steps by one at landing: the comment blocks above the state machine change, and comments are scaffolding (D76, D207). Readers of 121: emit_dfa.c:57, `match_api.md` (four places), `run_codegen_tests.sh` (`ABI_EXPECT`), S693, the pins of `run_recursion_identity.sh` |

**A caller sees** the same answers, stamps and entries; faster searches; a smaller file as a rule. Spec hunks, all in unit C but the last: `match_api.md` §6.3.4 (three sentences) and the number; `limits.md` (one); `tuning.md`: the new row for the lever below if it is public (it is not), and P2 (unit D).

**No public switch.** The new form is slower nowhere it was measured, so by the rule "a deny flag only where it can be slower" there is none. The loops carry the risk of a wrong answer (section 2's four conditions), so they get a test-only lever, `walker-loops`, swept by `test-axes`.

## 7. Size

| | today | new |
|---|---|---|
| C file, median of 492 | 24,796 B | 206 B less; from 143,354 less to 3,461 more |
| object, text and data, median | 3,638 B | 648 B less; 24 of 492 grow, by at most 2,328 B; the Unicode classes lose 178 KB each |
| gcc on `^(?:[a-f]\d){1000}$`, processor time | 8.1 s | 1.0 s |
| gcc on `^(?:[^,\n]*,){800}`, the worst kind seen | 1.2 s | 2.4 s (at 1,200 rounds 2.7 and 4.9) |

**The limits are the danger.** `--max-emit-code-bytes` (500,000) counts code and leaves tables out. The address tables were tables; tests are code. With the old names (`scan_position`, `rx_s17: __attribute__((unused));`, eight spaces) `^(?:[a-f]\d?){900}$` goes from 312,609 counted bytes to 545,036, and pcrec then quietly gives the pattern to the VM. The group step's spelling (`s17:`, `at`, four spaces) cures it:

| counted code bytes | today | trial | the group step's spelling |
|---|---|---|---|
| `^(?:[a-f]\d?){1300}$` | 445,410 | 781,437 | 414,275 |
| `^(?:[a-f]+\d){1300}$` | 444,811 | 791,835 | 446,971 |
| `^(?:\w+ ){1200}\w+$` | 411,782 | 687,993 | 369,417 |
| `^(?:[^,\n]*,){1200}` | 211,987 | 402,778 | 235,774 |
| median of 500 | | | 488 less; 11 grow, the 492 of the corpus by at most 6,896 |

So the spelling is part of the design, not taste. A pattern within about 11 % of the limit whose states all loop can still cross it; the owner's rule for that is G4, and unit C counts them (section 8). A state label is written only if something jumps to it, so no attribute is needed.

## 8. Build units and gates

Each lands alone. A and B move no byte.

| unit | what | gate |
|---|---|---|
| **A** | `pcrec_dfa_stays` and its readers (row 52) | `emit_sweep`, every stream and `--engine=dfa`: 0 movers |
| **B** | `state_code.c/.h`; the group step gives records; its text does not move | the same, and `tests/captures/`; the finish listing equal |
| **C** | the walker gives records; the old printer, its tables and its columns go; one start, no loop; the lever; the spec; the abi number | below |
| **D** | a body without label addresses may be copied into its callers: `uncopyable` and layout row P2 go | text moves by layout only; timed on its own. If copying loses, the row stays and says so |

**Unit C's gate.**
- *Who moved:* `emit_sweep` lists the movers; each has `RX_DFA_SCAN "attempt"`, and each artifact with that value moves. Any other mover is red.
- *Answers:* the suite; `pop.py`'s check (every start of 900 made texts a pattern, against the base's text); the lever swept against libpcre2.
- *Limits (G4):* `limits.py`'s patterns, each family also at the largest count that is on this walker today: `RX_ENGINE` and `RX_DFA_SCAN` equal to the base's, or the pattern is named in the report and goes to main. gcc's processor time at most twice the base's, or named.
- *Speed, frozen here (D233, D191):* population, texts, arms `t`, `u` and the new text, bands and placements as in `VERDICT_RULE.md`, but on a quiet box in a night window. Pass: cells better at least 10 times cells worse; summed cycles (each cell capped at 200) under today's; every worse cell read from its emitted C, with its cause shown by changing one thing. A cause that is a class of patterns, not a place in memory, stops the landing and goes to the owner. The JIT study's five patterns are printed beside it.

**Checks.** *One writer:* under `src/gen`, outside `emit_vm.c`, only state_code.c prints a state label; a count of its callers (2) guards against an empty search. *Records:* a debug walk in the harness binary refuses a state whose ways overlap, or, for a customer that may fail, do not cover all classes.

**A trap for whoever judges the timing.** One loop of a table test a byte runs at two speeds by where it lies in memory: the same object file of `(?:^|\Gz|(?<=y))[a-z]+[^#]*\d` took 70 or 98 cycles a call in two placements, with the same instructions and no wrong guesses. The loops beside today's tables are written the same way, so they should have it too (not timed). So: five placements, medians, and a worse cell is first asked whether instructions or wrong guesses moved.

**Sabotage rows** (ids at build): each of the four conditions of section 2 dropped in turn (`^[^,]*$` on `ab\n` for the third; `^\w+\b` for the second); the last-newline way takes the ordinary state's; a way's writes left out (the group step); the start case `search_from` lost (`\G`); the loop over starts kept where one start can match (seen by a time bound on gcc); the set matcher shared by name and not by content. Each is run once on its witness when written.

**Tests:** `.rxt` rows for the four conditions, each with and without `$`, `\Z`, `\z`, `(?m)` and `\b`, expectations by libpcre2.

## 9. The standing questions of docs/design/CLAUDE.md

1. **Regime.** Relevant. Cycles a call, one box (Ryzen 7 7700X), gcc 15.2 -O2, calls one after another, short subjects (13 to 60 bytes) and one joined text of about 3 to 6 KB; the box was shared (load 6 to 35). Two complete runs agree in every verdict. Another compiler or processor could change how much is won. It would hardly change the sign: the old form pays a jump by table for every byte, and the new one never pays more than that. Texts of 4,000 different records were timed on the JIT study's five patterns only: 987 to 417 cycles on the access log.
2. **Independent control.** Relevant. Answers: libpcre2 in the suite, today's text in the trial; neither shares a source with the new writer. Speed: the same text compiled twice (`u`). It earned its place: in the first run the driver's first arm was 3 cycles faster than its twin.
3. **Regeneration.** Not relevant: no data file. The class kit's choices move `T`, as they move the group step's today.

## 10. What waits, and the questions

Waits: any combined pass ([ENG-TDFA]); match-here as code and the form of a machine ([JUMP-TABLE]); islands ([ENG-ISL-S2]); labels shared with the VM (register row 63, roadmap step X-0: these records are what would move there); a run of single bytes tested as a word instead of byte by byte (needs its own measurement).

**For the owner, one question. `walker-build`:** may units A to D be built, in this order, after the finisher's table? Leaning: yes. What he should know: a very large pattern close to the size limit may cross it and move to the other engine (unit C counts them; none is known in the corpus), and gcc needs up to twice as long on patterns that are a long row of loops, while it is several times faster on others.
