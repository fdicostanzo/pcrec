# One writer for a DFA written as code

**Status: PROPOSED, revision 2 (lane onewriter2, 2026-12-30), after review r434. No build go. THE SPEED MARKS FAILED ON ONE CLASS, by 0.6 cycles, cause known (section 7): the owner decides what that means before anything is built.** [WALKER-RUNS], D254. Site numbers (S1, S2 ..) are those of `docs/design/state_code_arch.md`. Tree: 569c3ecb8.

**Where the figures come from.** One run and one text: `docs/dev/lanes/onewriter2_evidence/`, called E below. `trial.diff` is the compiler that wrote the text, `cells.tsv` the rows, `ana.py` the arithmetic. Revision 1's figures are withdrawn.

**In short.** Two places write a DFA as code: the group step (`emit_finish.c`) and the walker that tries one start at a time (`emit_attempt`, the patterns with `^` and `\G`). One writer, reading records, takes both. Its text was written by a trial compiler for all 492 corpus patterns of the walker and gave no wrong answer. In 1,683 timed cells it was better in 1,369 and worse in 1; a call that matches takes a median 13.8 cycles where no state stays (today 22.8) and 51.3 where one does (today 87.6). One class of 27 cells loses 0.7 cycles a call, and by the rule frozen before the run that is a "no".

## 1. Goals, in order

| | goal | who gains | measured by |
|---|---|---|---|
| G1 | answers stay | users | calls that differ from today's text and from libpcre2, all groups: 0 |
| G2 | one writer | the owner, the next lane | functions that print a DFA state as code: 1 (today 2); held by the list of section 8 |
| G3 | large patterns keep their engine | users with large patterns | corpus patterns that move to the VM: 0; the largest count of each family of `limits.py`, before and after, printed |
| G4 | faster patterns with `^` and `\G` | users | the rule of E's `VERDICT_RULE.md` |
| G5 | a combined pass needs records, not a remodel | [ENG-TDFA], D254 | section 5's machines written in section 2's records with no new field |

In a conflict the lower number wins. **Not goals:** table or code ([JUMP-TABLE]); vector code (D210); building a combined pass (D77); another search for the next start.

## 2. The records

`src/gen/state_code.h`. The customer states numbers and sets, never C text of a state and never a `Dfa`. The writer asks for one state at a time and holds two.

```c
enum { CODE_FAIL = -1,       /* no match, and none was passed */
       CODE_DONE = -2,       /* the walk is over; the last end passed decides */
       CODE_READ = -16 };    /* CODE_READ - v: over, by reading v */
typedef struct { int to, writes; } CodeGo;               /* a state or one of the above; a write list, 0: none */
typedef struct { uint8_t in[32]; CodeGo go; } CodeWay;   /* the BYTES that take it */
typedef struct {                       /* in the order the state is run */
    uint8_t  stay[32];                 /* 1 the bytes that lead back here */
    int      stay_writes;              /*   run once behind the last of them, if there was one */
    CodeGo   end;                      /* 2 at the range's end, where that is the text's end */
    CodeGo   end_nl; bool has_end_nl;  /*   .. where the byte that follows is the text's last, a '\n' */
    CodeWay *end_way; int nend_way;    /*   .. by the byte that follows */
    CodeGo   last_nl; bool has_last_nl;/* 3 the byte is the text's last, a '\n' */
    int      writes;                   /* 4 a byte follows */
    CodeWay *way; int nway;            /* 5 by that byte */
} CodeState;
typedef enum { CODE_AT_ZERO, CODE_AT_FROM, CODE_AT_OTHER } CodeWhere;
typedef struct { CodeWhere where; int nway; CodeWay *way; } CodeStart;
```

- With `nend_way == 0` and no `has_end_nl`, `end` holds whatever follows the range.
- "No way on" is a way: to `CODE_DONE` where an end may have been passed, to `CODE_FAIL` where none can have been. A byte in no way and not in `stay` cannot come. The end and the last newline are not ways.
- Two ways never share a class, except that `'\n'` may be taken out of its class into a way of its own.
- **A step comes before its writes.** A way, and `last_nl`, first does `at++`, then writes, then jumps; so "the match ended before this byte" is `last = at - 1`. `end`, `end_nl` and `end_way` step over nothing.

**The machine** (`CodeMachine`): the number of states and of readings; the class of each byte and the number of classes; the write lists; the names of the registers; the names of the range's end and the text's end (**two names; the position is always `at`**); what a "start" write takes, and `search_from`'s name; the labels behind `CODE_FAIL` and `CODE_DONE`, written by the customer; the stem of the table names; the function that fills a cleared `CodeState` for state `s`. The writer gives back the readings that were jumped to, in order, and whether `CODE_FAIL` and `CODE_DONE` were.

**A write** is mark_regs.h's cell: a register gets a register, the position, the start or a constant, plus a constant. List 0 is empty. The customer drops cells whose register nobody reads, and gives list 0 where nothing is left. The match's end is a register too: `last`.

**The start** is a list of cases, first match: at 0 (one way), at `search_from`, elsewhere; the last case has no test. A case with more than one way asks `subject[at - 1]`. A case is dropped where it and the next one have one way each and the same go. The customer leaves out a case that cannot come. A second family of starts (the group step's retry) is a second call with its own list.

**The calls:** `pcrec_code_open(machine, scope, out)`, `pcrec_code_start(cases, n, indent)`, then `pcrec_code_next()` until it says no: it writes the next state that was jumped to, in the order of the first jump. Only such states get a label.

### The group step's record

| field | from |
|---|---|
| settled state (`regs.settled[s] >= 0`) | `end` = that reading; nothing else |
| `stay`, `stay_writes` | `regs.incell`, `regs.loop[s]` |
| `way` | each class with a step, by (state, list); `'\n'`'s class takes the last-newline step where it has no other |
| `last_nl` | the last-newline cell, where `'\n'` has both steps and they differ in state or list |
| `end` | the one reading, where all of `read[]` agree; else `read[ncls + 1]` with `end_nl` = `read[ncls]` where it differs from `'\n'`'s, and `end_way` = `read[class]` |
| range end, text end | `match_end`, `subject_length` |

`(?:(a+)\b|(a+))` needs `end_way`: its end has two readings, by the byte behind the match.

### The walker's record

Let End(view, atom, k) be 0 where `acc_kind_of(d)->cell(d, view, atom)` is 0, else the list `last = at - dist - k`, with `dist` that cell less 1 on a `dist` machine and 0 otherwise. `split` is `state_acc_varies(d, s)`.

| field | value |
|---|---|
| `end` | `CODE_DONE`, End(v, plain, 0); v is `st_emit_endvar(s)`, else the `eolvar` view, else s |
| `last_nl` | where s has an `eolvar` view v: v's step on `'\n'`, End(v, newline's atom, 1) |
| `writes` | End(s, plain, 0), or 0 where `split` |
| `way`, class c | the step of s on c (dead: `CODE_DONE`), with End(s, atom of c, 1) where `split`, else 0 |
| `stay` | the classes that lead back to s, by the four conditions |
| starts | at 0: `s0`; at `search_from`: `s1g`, if `pcrec_dfa_needs_gseed`; elsewhere: `s1u`; the last two by the byte before where they vary. BOUND's `one` leaves out what cannot come. The folded `gseed` and `gtbl` are read, so `PCREC_NO_GSTART` holds |
| range end, text end | both `end`, a `const size_t` equal to `subject_length` |

**When a byte may stay in the loop:**
1. its class leads back to s;
2. no end is due before it (`split` and End not 0): else each byte is an end of its own;
3. it is not `'\n'` where s has a last-newline view: `'\n'` then gets a way back to s;
4. where s has `writes`, and `end` writes nothing or `last_nl` writes nothing, `stay_writes` is the same end one byte back (`last = at - dist - 1`): the loop passes over s's own write, and nothing behind the loop repeats it.

**One start, no loop.** Where BOUND's row is `bot` or `gstart`: `start = X; if (start <= start_max) do { .. } while (0);`. The loop's form lets gcc unroll a loop of one round: `^(?:[a-f]\d){500}$` compiles in 0.4 s without it, over the 60 s bound with it.

## 3. The form of a state: three first-match tables

No row names a compiler (D252). `T` is a test of `subject[at]`; `W` a write list; `X` a label. Uses: the walker's 492 patterns / the group step in E's `rows.txt`.

`stay_forms[]`

| row | when | text | uses |
|---|---|---|---|
| `none` | `stay` is empty | | 3,253 / 10,726 |
| `all` | no way on, no `stay_writes` | `at = end;` | 0 / 6 |
| `all-writes` | no way on | `if (at < end) { at = end; W }` | 0 / 14 |
| `loop-writes` | `stay_writes` | `if (at < end && T) { do at++; while (at < end && T); W }` | 0 / 51 |
| `loop` | otherwise | `while (at < end && T) at++;` | 192 / 531 |

`end_forms[]`: what stands between the loop and the ways. *Alone* means: `nend_way`, `has_end_nl` and `has_last_nl` are all 0 and `end.writes == writes`.

| row | when | text | uses |
|---|---|---|---|
| `only` | no way on | the end's text; the state is finished | 0 / 626 |
| `with-the-way` | alone; one way, without writes, to the same place as `end`, not a state | `W goto X;`; the state is finished | 219 / 158 |
| `after-writes` | alone | `W if (at == end) goto X;` | 2,724 / 10,380 |
| `tested` | otherwise | `if (at == end) {the end's text}`, then `last_nl`: `if (at + 1 == textend && subject[at] == '\n') { at++; W goto X; }`, then `writes` | 502 / 164 |

The end's text: `if (at == textend)` its go; `end_nl`: `if (at + 1 == textend && subject[at] == '\n')` its go; then `end_way` by `way_forms[]` without a step. With neither, `end`'s go alone.

`way_forms[]`

| row | when | text | uses |
|---|---|---|---|
| `run` | asked first, before the loop: two or more *plain* states in line | `if (end - at < n) goto X; at += n; W goto Y;` | 0 / 395 |
| `one` | one way | its go | 283 / 2,714 |
| `test` | two ways | `if (T) {go}` on the way of fewer bytes (a tie: the second), then the other's go | 2,523 / 6,161 |
| `switch` | three or more | `switch (class[subject[at++]])`; the way of most bytes (a tie: the first) is `default` | 420 / 1,669 |

*Plain:* one way, to another state; no `stay`, no `writes`, no `end.writes`, no `end_way`, no `end_nl`; `last_nl` absent or the same go. A line stops behind a step that writes, and before a state whose `end` goes elsewhere. A walker's state has a way that ends the walk, so it takes this row only where it accepts every byte; none in the corpus does.

**Spelling.** Part of the design, because code bytes are limited (section 6): labels `s17`, the position `at`, four spaces, and a go on the line of its `if` or `case`, in braces if it is more than a `goto`. `at++` is not written where the way writes nothing and goes to no state. `(void)subject; (void)end;` stand in front, for a machine that reads no byte. The class table is written only if a `switch` reads it.

**The matcher of a set** is `pcrec_clskit_select`'s choice, told the bytes that must pass and those that must not. If it wants a table or a kit matcher and the opposite set is one range or a folded letter, that one is written, negated. **A kit matcher is shared where the interval list given to the kit is the same**, not where the bytes that must pass are: the list also holds the bytes that cannot come, and they differ from place to place. Tables are shared by content (`pcrec_tbl_ref`).

**The loops are open text in each state.** D240 asks for a function for each planned search step in the generated code; this is the noted deviation of the architecture register's row 61, now with two customers. A macro form was not timed.

**Is it a machine or a state that is asked "table or code"? Left open, for [JUMP-TABLE].** A row for one state would need: the state's number as a value (a table's row can only be left by number), a way to enter the table loop from a label and to leave it into one, and a fact in the record that the row can read (how well the next state can be guessed). None is in the records; none contradicts them.

**"Does this state stay on this byte?"** (register row 52): `pcrec_dfa_stays(d, s, cell)` in internal.h, and `pcrec_dfa_stays_same(d, s, cell, list)`, which also compares the raw list. A **cell** (0 to `pcrec_dfa_ncell`), not a class: the last-newline cell is asked too.

| reader | becomes |
|---|---|
| `dfa_edge_stays` (emit_dfa.c, three callers) | goes |
| scanedge.c `collect`: `t == p`, `t == s` in the head's test, `nx == s` | read it |
| scanedge.c `collect`: `t == s` while `cur` walks down the chain | **stays**: it asks "back to the chain's head" |
| `STAYS` (mark_regs.c), on a class and on the last-newline cell | reads the form with the list |
| `one_way` (emit_finish.c), the walker's record | read it |

`dfa_reseed_exact`, `dfa_s0_reentered` and known.c ask for an edge into a start or along a walk: another question. That closes row 52.

## 4. What goes, and what stays

| deleted | in place of it |
|---|---|
| `emit_attempt`'s state printer; `<p>_targets_N[]`, `<p>_seed_state[]`, `<p>_gstart_seed_state[]`, `emit_target`; `<p>_byte_class` and `<p>_is_accepting_by_class` in this scan | the walker's record and the writer |
| `att_record`, `avk_att_*`, their two columns of `acc_value_kinds[]` | End(view, atom, k) |
| `write_state`, `write_moves`, `write_jump`, `write_start`, `write_run`, `write_end`, `test_of`, `choose`, `intervals`, `add_move`, `write_ops`, `Move`, `OneWay` (emit_finish.c) | moved into state_code.c, reading records |
| `PcrecPl.uncopyable`, `copyable`, layout row P2 | nothing: the body has no label addresses |

emit_finish.c keeps its records, its readings, its function head and the bound on its text. emit_dfa.c keeps what chooses and moves `start`.

**Copying.** The address tables kept gcc from copying the search into its callers; without them it may. By the rule frozen before the run:
- *The find body* (`find_body_shared`: `<p>__find`, `<p>__span`) **stays out of line**. Copying gains a median 0.43 cycles, under the mark of 0.5, and costs 132 KB of object text over 39 patterns. Its comment gets this reason.
- *A VM artifact's prefilter* **may be copied**: a median 1.48 cycles faster over 235 patterns, and 18 KB less text.

**Order.** After the finisher's table, because D254 says so. No function is edited by both.

## 5. Combined passes (D254) and other customers to come

Nothing here is built. `rN` are registers.

**`^(\w+),(\w+)$`: groups written by the scan.** One start.

| state | stays | ways | `end` | `last_nl` |
|---|---|---|---|---|
| 0 | | word: 1; else `FAIL` | `FAIL` | |
| 1 | word | `,`: 2; else `FAIL` | `FAIL` | |
| 2 | | word: 3, `r0 = at - 2`; else `FAIL` | `FAIL` | |
| 3 | word | else `FAIL` | `DONE`, `last = at` | `DONE`, `last = at - 1` |

Group 1 is start to `r0`; group 2 is `r0 + 1` to `last`.

**`(\w+)=(\w+)`: the scan marks its own start.** The start list has one case; there is no loop over starts and no walk back.

| state | stays | ways | `writes` | `end` |
|---|---|---|---|---|
| 0 | all but word | word: 1, `r0 = at - 1` | | `FAIL` |
| 1 | word | `=`: 2; else 0 | | `FAIL` |
| 2 | | word: 3, `r1 = at - 2`; else 0 | | `FAIL` |
| 3 | word | else `DONE` | `last = at` | `DONE`, `last = at` |

**Several starts alive.** `(\w+)=(\w+);` on `a=b=c;`: the step into the second word writes two registers in order, `r1 = r0; r0 = at - 1`.

**A position saved when the walk goes on past an end.** `^(?:(\w+),)+`: the state that may end writes `s0 = r0; last = at`, and the reading takes `s0`. With more than one reading the same list writes which: `seen = 2`.

So no field is missing. Open, and not the writer's: machines grow (`comma-8-class` without its `^`: 8 states to 257); who decides between one pass and two; which registers are saved.

- **Match-here, and any walk with a known start:** one start case, no loop, `CODE_DONE` returns a length. It needs [JUMP-TABLE]'s condition first: on word lists code lost up to 1.6 times there (`jumptab_report.md`).
- **An island, a DFA as code inside a VM program** (S3): labels need a prefix; a write must be able to name a VM slot whose old value is saved first; its text is charged to the VM's budget.

## 6. Size, and the lost range

Over the 492 patterns, C without comments and object code against today:

| | median today | median change | range | grow |
|---|---|---|---|---|
| C, bytes | 24,796 | -2,290 | -277,690 to +505 | 4 |
| object, code and data, bytes | 3,638 | -712 | -177,420 to +560 | 6 |

**For the owner: the largest repeat count that still runs on the DFA by default.** Above it pcrec gives the pattern to the VM. No corpus pattern moves to the VM. The states with a loop cost more code than before, and the limit (`--max-emit-code-bytes`, 500,000) counts code and not tables.

| pattern | today | new | gcc at the smaller count, s |
|---|---|---|---|
| `^(?:\d*[a-z]){N}` | 2,946 | **2,659** | 23.7 to 20.2 |
| `^(?:[^,\n]*,){N}` | 2,946 | **2,764** | 27.9 to 20.1 |
| `(?m)^(?:[^,\n]*,){N}\Z` | 2,939 | **2,760** | 28.0 to 24.7 |
| `^(?:[aeiou]*[xyz5]){N}` | 2,946 | **2,930** | 37.5 to 19.3 |
| N different sets in a row | 1,854 | **979** | 2.1 to 0.4 |
| N different loops in a row | 1,793 | **1,503** | 4.3 to 7.9 |
| `^(?:[^,;\n]*[,;]){N}` | 2,946 | 3,097 | 30.7 to 23.6 |
| `^(?:a*[bcx]){N}\b` | 2,945 | 3,096 | 27.7 to 21.3 |
| `^(?:[a-f]+\d){N}$` | 1,472 | 1,625 | 27.3 to 25.5 |
| `^(?:\w+ ){N}\w+$` | 1,471 | 1,825 | 30.2 to 36.7 |
| `^(?:[a-f]\d){N}$` | 1,471 | 2,071 | 26.6 to 1.8 |
| `^(?:[^,]*,){N}$` | 2,944 | 4,291 | 28.8 to 17.1 |
| `^\w{1,N}$` | 765 | 2,358 | 3.7 to 1.0 |
| `^[ab]*a[ab]{N}$` | 9 | 10 | 5.5 to 9.3 |
| `^(?:N words)$` | 794 | 2,207 | 7.1 to 1.3 |
| N times `\p{L}` (utf8, ucp) | 2 | 10 | 1.3 to 1.5 |

Of 21 families six lose range, 14 gain, and one never runs on this walker (`limits.txt`). gcc's times are single runs on a shared box. The sets lose most because each needs a table or a matcher of its own.

## 7. Speed: what the run says

E's `VERDICT_RULE.md` was committed (e4e00e5d9) before the run; `verdict.txt` is the verdict.

| part of the rule | result |
|---|---|
| 1. better at least 10 times worse; summed cycles under today's | holds: 1,369 to 1; -38,887 cycles |
| 2. no class of 20 cells or more loses over 0.5 cycles or 2 % | **fails: 1 class of 211** |
| 3. a worse cell is timed again, its cause shown | worse again; cause shown; one pattern |

**The class that loses:** late failures where today's call runs at most 45 instructions, 27 cells. +0.64 cycles (6.7 %), and +0.68 with ten other placements, so it is not luck. With copying decided as in section 4 it is +0.81.
- *What it is:* 1,589 of its 1,664 texts are turned away by the length test in front of the walker and never reach a state (`front.txt`). The 13 cells on VM artifacts (`^(a)(b)(?-1)$` and its like) carry it, +0.62; the 14 on the DFA read -0.37.
- *The cause, shown by changing one thing* (`front2.txt`, two runs, new placements each): one taken jump. A text the length test turns away returned at once by falling through; in the new text gcc places that return behind a jump. With only that jump turned round in the assembly the new text is 0.22 cycles FASTER than today in both runs; without the change 0.62 to 0.75 slower. That gcc also folds "the text is empty" into the length test is not the cause: keeping them apart moves 0.1 to 0.2 cycles. It is gcc's choice of layout; no C spelling tried (`unlikely`, an early return) changes it.

**The worse cell:** `(?i:\G)*`, find-all: 26,474 to 30,184 cycles for 2,609 empty matches. gcc turned the last test (`last` was set) into a conditional move, on which the next start then waits. With that change switched off, 25,843 against 29,691 in the same run (`worse.txt`).

Median cycles a call, today and new:

| texts | no state stays | a state stays |
|---|---|---|
| 64 that match | 22.8 to 13.8 | 87.6 to 51.3 |
| one that matches, repeated | 25.2 to 15.0 | 92.0 to 49.1 |
| fail late | 22.8 to 16.3 | 81.5 to 43.2 |
| fail early | 21.7 to 13.2 | 21.8 to 16.2 |
| find-all on a joined text (a text) | 11,617 to 7,649 | 22,364 to 11,111 |

Instructions a unit: a median 0.68 of today's; more in 9 cells of 1,683. The JIT study's five patterns on 200 records: access log 1,003 to 425 cycles, syslog 287 to 143, `words-16` 996 to 300 (`study.txt`).

## 8. Build units and gates

A and B move no byte. Each lands alone.

| unit | what | gate |
|---|---|---|
| **A** | `pcrec_dfa_stays` and its readers | `emit_sweep`, every stream and `--engine=dfa`: 0 movers. S4610 aimed at internal.h; a new row: the list is ignored |
| **B** | `state_code.c/.h`; the group step gives records. It keeps today's spelling and one kit matcher a place | the same, and `ident.py`'s populations at the default and `--tune=-2`: 0 movers (the trial: 0 of them) |
| **C** | the walker gives records; the old printer, tables, columns, `uncopyable` and P2 go; section 3's spelling and shared matchers for both customers; the test-only lever; spec; abi | below |

**Unit C's gate.** *Movers:* each has `RX_DFA_SCAN "attempt"` or a group step; every artifact with the first moves. *Object code* of a group step without this walker: unchanged at the default tuning (the trial: 2,421 of 2,421). *Answers:* the suite; `pop.py --check`, also at `--tune=-2`; `hard.py`; the lever swept. *Limits:* `limits.py`, G3. *Warnings:* the artifacts under `-Wall -Wextra -Werror`. *Speed:* `VERDICT_RULE.md` with new seeds in a night window. **As it stands that gate says no.** Main proposes to the owner (`walker-build`): the class of section 7 is let through up to 1 cycle a call, on VM artifacts only, its cause being gcc's layout; every other class keeps the frozen mark. His answer is written here before the build.

**No public switch**: a deny flag is for a form that can be slower in a way a user would act on; this one's losses are one pattern and under a cycle. The four conditions carry the risk of a wrong answer, so they get a test-only lever, `walker-loops`, with a count that it moved something.

**Checks.** *One writer:* a list of every line under src/gen that prints a label, by file and function, as `tests/core/start_readers.tsv` does for starts: vm_stmt.c (three), emit_iter.c, emit_dfa.c (the scan edge's two, the walker's `done`), emit_finish.c (`end%d`, `lost`), state_code.c. A new one is red until entered; the plant is a second state printer under another label. *Records:* the harness binary refuses a state whose ways overlap or, for a walker, leave a byte out; it prints the states walked for each customer, and 0 is red.

**Sabotage rows**, each run once on the trial with its plant, red (`plants.txt`):

| plant | witness |
|---|---|
| condition 1, any step stays | `^a+(?:$\n)?` |
| condition 2 | `^\w+\B` |
| condition 3 | `^[^,]*$\n` |
| condition 4 | `^(?:\n(?m:^))*` on two newlines and more |
| the last newline takes the plain state's step | `^[^,]*$\n` |
| the case `search_from` left out | `\Ga\|^b` |
| the loop over starts kept | `^(?:[a-f]\d){500}$`, a bound on gcc's time |
| a matcher shared by the bytes that must pass | `hard.py`'s set pattern, `--tune=-2` |
| an end on a way without its `- 1` | `^a+\b` |
| `writes` before the end's test | `(?m)^[^c]*` |
| a dead cell goes to `CODE_FAIL` | `^ab?` |
| the distance left out | `^(?:abcd\b\|ab(?=cd))` |
| `all-writes` loses its writes | `(?s)^x(?:(.))*$` |
| the byte behind the range not asked | `(?:(a+)\b\|(a+))` |
| one name for the two ends | `(?:(a)$\|(a))(\n\|b)` |
| a line of plain states runs over another end | `(x+)(?:a(?:(b)(?:c(d))?)?)?` |
| a way's writes left out | `(x+)(?:abc(y+)?\|(a)\|(ab))` |

**Tests:** `.rxt` rows for `hard.py`'s patterns, expectations by libpcre2.

## 9. Who reads the old form

| reader | change | unit |
|---|---|---|
| S5904, S5905, S5906, S5908, S5909, S5910, S5911, S5912, S5915, S5921, S5923, S5925, S5926, S5927, S5930, S5941, S5942, S5943 | anchors move to state_code.c | B |
| `tests/core/tune_return_check.py` `READERS` | state_code.c in, emit_finish.c out if it stops reading the tuning | B |
| S4090, S4120 | aimed at the walker's record | C |
| S1112, S1125; tests/partlayout: `writers.tsv` I1, `fixtures.tsv` (`constraint-copy`, `held-compound`), `run_partlayout.py` (section `p2`, `ROW_FLOORS`, `sec_gcc` H1), `evaluator.py` | go, or expect a copy: `^(a)b` with `prefilter:inline` is inline | C |
| `PcrecPartFacts.copyable`, `PcrecPlPart.copyable`; `registry.md` (the listing's names), `facts_listing.md` §4.4, `tuning.md` §2.51 (P1a, P2, P2a) | go; a listing's column is contract (D80) | C |
| `tests/core/start_readers.tsv`, `emit_attempt` | the start reads move to the walker's record | C |
| `harness_levers.def`, `harness_levers_check.py`, `docs/testing.md`, `tests/axes/run_axes.sh` | the lever | C |
| `match_api.md` §6.3.4 (`"attempt"`, `RX_DFA_TABLE "none"`, the scan edge's reason), `tuning.md` (`<PREFIX>_DFA_SCAN`), `limits.md` (the row of `PCREC_MAX_DFA_STATES_GOTO`; §8.1¶3) | "computed goto" reworded; no stamp's value moves | C |
| comments: emit_dfa.c (head, `find_body_shared`, `emit_attempt`), sb.c, part_layout.c, internal.h, limits.def, limits.h, src/gen/CLAUDE.md and NOTES.md, `tests/assertions/wordb_engattempt.rxt` | reworded | C |
| `PCREC_NO_GSTART`, `PCREC_NO_ENDVAR` | kept; read through the folded values and `st_emit_endvar` | C |
| the abi number and its readers | the next number at landing; readers by grep | C |
| the architecture register: 52, 64 close; 63 names state_code.c; 65 loses `pl.uncopyable` | | A, C |
| S82, S235, S5274, S5294; compounds | none | |

## 10. The standing questions of docs/design/CLAUDE.md

1. **Regime.** Relevant. Cycles a call, one after another, texts of 13 to 60 bytes and one joined text; Ryzen 7 7700X, gcc 15.2 -O2. The box was shared: load 7 to 13, part of it this lane's own checks on other cores; two cores timed at once. The twin's difference is a median 0.70 cycles. Another compiler could move the class that lost, which hangs on a few instructions, and the one worse cell, which is gcc's choice.
2. **Independent control.** Relevant. Answers: libpcre2, and today's text. Speed: the same text twice; and planted losses, which the rule refuses (`ana.py --selftest`).
3. **Regeneration.** Not relevant: no data file.

## 11. What waits, and the question

| waits | trigger |
|---|---|
| a combined pass | [ENG-TDFA] |
| match-here; the form of a machine or state | [JUMP-TABLE] |
| islands | [ENG-ISL-S2] |
| labels shared with the VM | the stream's step X-0 |
| the character-stepped, priming and backward walks: outside this writer | their own rows (S22, S23, S4) |
| a line of states that only counts (`^\w{1,500}$`, 500 labels) as one row with a counter | such a family near a limit |
| one table with a mask a set, for rows of different sets | an artifact with many sets read by table; the lost range of "different sets" |

**For the owner. `walker-build`:** may A, B and C be built, after the finisher's table?
- *Gain:* a matching call goes from about 23 cycles to 14, and from 88 to 51 where the pattern holds a run; the access log from 1,003 to 425.
- *Price:* some very large patterns move to the slower engine (section 6: for example `^(?:\d*[a-z]){N}` from N = 2,660 instead of 2,947). About two thirds of a cycle on some calls that end before the first byte is read.
- *Copies:* gcc may write the prefilter of a VM pattern into its callers; the files are smaller all the same.
