# One writer for a DFA written as code

**Status: ACCEPTED, revision 3 (r434, r436). BUILD GO for units A, B, C (D255, 2026-12-30), after the finisher table. A and B are on main; C is built (lane walkerc, 2026-12-31, `docs/dev/lanes/walkerc_report.md`) and waits for its timing. Its lever is an internal arm of the axes, `--harness=no-walker-loops` (`tuning.md` §2.66), not a line of `harness_levers.def` as sections 8 and 9 say. The owner accepts the lost range (section 6) and the loss of the 13 cells of section 7, up to 1.5 cycles.** [WALKER-RUNS], D254. Site numbers (S1, S2 ..) are those of `docs/design/state_code_arch.md`. Tree: 569c3ecb8.

**Where the figures come from.** One run and one text: `docs/dev/lanes/onewriter2_evidence/`, called E below. `trial.diff` is the compiler that wrote the text, `cells.tsv` the rows, `ana.py` the arithmetic. The C was respelled after the timed run; its object code is the same in all 984 artifacts (`samecode.txt`). E3 is `onewriter3_evidence/`: revision 3's checks, no timing.

**In short.** Two places write a DFA as code: the group step (`emit_finish.c`) and the walker that tries one start at a time (`emit_attempt`, the patterns with `^` and `\G`). One writer, reading records, takes both. Its text was written by a trial compiler for all 492 corpus patterns of the walker and gave no wrong answer. In 1,683 timed cells it was better in 1,369 and worse in 1; a call that matches takes a median 13.8 cycles where no state stays (today 22.8) and 51.3 where one does (today 87.6). One class of 27 cells loses, and by the rule frozen before the run that is a "no".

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
- The ways stand in the order of the first class of each; `'\n'`'s own way is last. Section 3's ties are broken by this order.
- Two ways never share a class. `'\n'` may leave a class whose other bytes STAY, into a way (r445 F5: the wider exception, out of a class with a way, had no customer and a `switch` cannot say it).
- **A step comes before its writes.** A way, and `last_nl`, first does `at++`, then writes, then jumps; so "the match ended before this byte" is `last = at - 1`. `end`, `end_nl` and `end_way` step over nothing.

**The machine** (`CodeMachine`): the number of states and of readings; the class of each byte and the number of classes; the write lists; the names of the registers; the names of the range's end and the text's end (**two names; the position is always `at`**); what a "start" write takes, and `search_from`'s name; the labels behind `CODE_FAIL` and `CODE_DONE`, written by the customer; the stem of the table names; whether every byte can come (`every_byte`, read by the record check alone); the function that fills a cleared `CodeState` for state `s`. The writer gives back the readings that were jumped to, in order, and whether `CODE_FAIL` and `CODE_DONE` were.

**A write** is mark_regs.h's cell: a register gets a register, the position, the start or a constant, plus a constant. List 0 is empty. The customer drops cells whose register nobody reads, and gives list 0 where nothing is left. The match's end is a register too: `last`.

**The start** is a list of cases, first match: at 0 (one way), at `search_from`, elsewhere; the last case has no test. A case with more than one way asks `subject[at - 1]`. From the last case backwards, while a case and the next have one way each and the same go, the former is dropped; the first pair that differs ends this (the text that was timed; every pair: section 11). The customer leaves out a case that cannot come. A list without a case is `goto` `CODE_FAIL`. A second family of starts (the group step's retry) is a second call with its own list.

**The calls:** `pcrec_code_open(machine, out)`, `pcrec_code_start(cases, n, indent)`, then `pcrec_code_next()` until it says no: it writes the next state that was jumped to, in the order of the first jump. Only such states get a label.

### The group step's record

| field | from |
|---|---|
| settled state (`regs.settled[s] >= 0`) | `end` = that reading; nothing else |
| `stay`, `stay_writes` | `regs.incell`, `regs.loop[s]` |
| `way` | each class with a step, by (state, list); `'\n'`'s class takes the last-newline step where it has no other |
| `last_nl` | the last-newline cell, where `'\n'` has both steps and they differ in state or list |
| `end`, where all values of `read[]` that are set agree | that reading, and nothing else; none set: `CODE_FAIL` |
| `end`, `end_nl` otherwise | `read[ncls + 1]`; `read[ncls]`, only if it and `'\n'`'s own `read[]` are both set and differ |
| `end_way` otherwise | each class whose reading is set, by reading; `'\n'`'s class takes `read[ncls]` where it has none of its own. No such class: one way, to `CODE_FAIL` |
| range end, text end | `match_end`, `subject_length` |

`read[]` holds -1, *not set*, where no match ends; a -1 that is still chosen is `CODE_FAIL`. The cell `ncls` is the last newline's, and `'\n'` has a class of its own, **only where `org->has_nl`**; elsewhere neither `last_nl` nor `end_nl` is asked. `(?:(a+)\b|(a+))` needs `end_way`: its end has two readings, by the byte behind the match. A printer written from these words alone gives today's text in all of `ident.py`'s populations (E3 `words.txt`: 0 moved; without `has_nl` 285 move).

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

No row names a compiler (D252). `T` is a test of `subject[at]`; `W` a write list; `X` a label. Uses: states in shipped text, the walker's 492 artifacts by default / the 519 with a group step under `--engine=dfa`, of 8,085 patterns (E3 `shipped_rows.txt`).

`stay_forms[]`

| row | when | text | uses |
|---|---|---|---|
| `none` | `stay` is empty | | 3,122 / 8,119 |
| `all` | no way on, no `stay_writes` | `at = end;` | 0 / 6 |
| `all-writes` | no way on | `if (at < end) { at = end; W }` | 0 / 17 |
| `loop-writes` | `stay_writes` | `if (at < end && T) { do at++; while (at < end && T); W }` | 0 / 60 |
| `way` | 1 or 2 bytes stay, beside 5 ways or more, or the state is the row `table`'s; and no way holds a byte of a class that stays (lane walkerfix, review r453 F1) | no loop: the bytes are one more of the ways, `{s, 0}` | added later: 15 patterns of 761 (`walkerfix_evidence/reach.txt`) |
| `loop-back` | a `'\n'` comes back to the state (it leaves `stay` only for the text's last one), without a write; and no way on, or one, to which the newline weighs a fifth or more (D255 addendum 1, lane walkmend) | `while (at + 1 < end && T') at++;` with the newline in `T'`, then `if (at < end && T) at++;`; no other byte: `if (at + 1 < end) at = end - 1;` | added later: `walkmend_evidence/movers.txt` |
| `loop` | otherwise | `while (at < end && T) at++;` | 186 / 311 |

`end_forms[]`: what stands between the loop and the ways. *Alone* means: `nend_way`, `has_end_nl` and `has_last_nl` are all 0 and `end.writes == writes`.

| row | when | text | uses |
|---|---|---|---|
| `only` | no way on | the end's text; the state is finished | 0 / 635 |
| `with-the-way` | alone; one way, without writes, to the same place as `end`, not a state | `W goto X;`; the state is finished | 174 / 0 |
| `after-writes` | alone | `W if (at == end) goto X;` | 2,635 / 7,871 |
| `tested` | otherwise | `if (at == end) {the end's text}`, then `last_nl`: `if (at + 1 == textend && subject[at] == '\n') { at++; W goto X; }`, then `writes` | 499 / 7 |

The end's text: `if (at == textend)` its go; `end_nl`: `if (at + 1 == textend && subject[at] == '\n')` its go; then `end_way` by `way_forms[]` without a step. With neither, `end`'s go alone.

`way_forms[]`

| row | when | text | uses |
|---|---|---|---|
| `run` | asked first, before the loop: two or more *plain* states in line | `if (end - at < n) goto X; at += n; W goto Y;` | 0 / 446 |
| `one` | one way | its go | 282 / 2,694 |
| `test` | two ways | `if (T) {go}` on the way of fewer bytes (a tie: the second), then the other's go | 2,444 / 3,752 |
| `table` | a step of a list of words: five ways on or more, none over 0.9 of the bytes, in a walk where more than half of the states are so (D255 addendum 1, lane walkmend), the one it stands in most among them (review r457 F2); or, of words of rare bytes (the rates find at most half of the states with five ways on hard to guess), five ways on or more, in a walk where a quarter of the states have that many to states with a choice (ruling R-5). The state a walk of a list stands in most has four ways or more to other states, and a list in capitals or digits is none: those are quicker as `switch` (ruling R-9 a, b; jobs 121 and 122). Or any step of five ways on or more, where the artifact was over the size limits with them as `switch` (row `walker-tables` of `fit_rungs[]`, limits.md 8.4; R-9 c). Such a state has no loop: what stays is a way | `static const void *const to[..] = { &&s1, .. }; goto *to[class[subject[at++]]];` | added later: the lists alone |
| `table`, large walk | two or more, where the walk has over 48 states that would end in a `switch` or over 256 with a test, or the text was over a size limit (review r458 F1, F3): for gcc's time and the code's size | the same; a way that writes goes to a label of its own, `sN_wM:`, one for all states | |
| `switch` | three or more | `switch (class[subject[at++]])`; the way of most bytes (a tie: the first) is `default` | 408 / 1,432 |

*Plain:* one way, to another state; no `stay`, no `writes`, no `end.writes`, no `end_way`, no `end_nl`; `last_nl` absent or the same go. A line stops behind a step that writes, and before a state whose `end` goes elsewhere. A walker's state has a way that ends the walk, so it takes this row only where it accepts every byte; none in the corpus does.

**Spelling.** Part of the design, because code bytes are limited (section 6): labels `s17`, the position `at`, four spaces, and a go on the line of its `if` or `case`, in braces if it is more than a `goto`. `at++` is not written where the way writes nothing and goes to no state. `(void)subject; (void)end;` stand in front, for a machine that reads no byte.

**`at == end` needs a start inside the text** (corrected at the build, K290). Today's walker asks `>=` in every state; the writer's states ask `==`, which is right only where the walk starts at the text's end or before it. The attempt at 0 and the loop over all starts are bounded by the text's length. The one attempt at `search_from` (`\G` on every branch) is not: a caller may search from beyond the end, which has no match (`match_api.md` §3.1¶6). So the DFA entries' range test (`if (search_from > subject_length) return 0;`) stands once at the front of every caller-facing body of this search (`attempt_entry`, K290, on main), before the clamp and the pre-check; the walker writes no test of its own. A body that is not caller-facing (a VM prefilter, a compound part) relies on its caller's test of the start. The checks of revision 3 asked the starts 0 to n and missed it; they ask n + 1 to n + 3 now.
 The class table is written only if a `switch` or a jump by a table reads it.

**A start that enters a state by its address.** One form stands outside the three tables. Where the last case of a start is one jump into a state that has the row `table`, no loop, and one end without a write, the start is `goto *(at == end ? &&done : &&s0);` (`enters_by_address`, state_code.c). With a plain `goto` gcc joins the start's jump and the state's, and every byte that stays costs a `jmp` more. Whether the state has the row is asked by one function for both, `by_table`.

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
| the walker's record | reads it, in C. `one_way` (emit_finish.c) is left alone in A: B deletes it |

`dfa_reseed_exact`, `dfa_s0_reentered` and known.c ask for an edge into a start or along a walk: another question. That closes row 52.

## 4. What goes, and what stays

| deleted | in place of it |
|---|---|
| `emit_attempt`'s state printer; `<p>_targets_N[]`, `<p>_seed_state[]`, `<p>_gstart_seed_state[]`, `emit_target`; `<p>_byte_class` and `<p>_is_accepting_by_class` in this scan | the walker's record and the writer |
| `att_record`, `avk_att_*`, their two columns of `acc_value_kinds[]` | End(view, atom, k) |
| `write_state`, `write_moves`, `write_jump`, `write_start`, `write_run`, `write_end`, `test_of`, `choose`, `intervals`, `add_move`, `write_ops`, `Move`, `OneWay` (emit_finish.c) | moved into state_code.c, reading records |
| `PcrecPl.uncopyable`, `copyable`, layout row P2 | stay, for lists of words alone (D255 addendum 1, lane walkmend): a body that jumps by a table of label addresses cannot be copied. Every other body has no label addresses and is copied as its rows say |

emit_finish.c keeps its records, its readings, its function head and the bound on its text. emit_dfa.c keeps what chooses and moves `start`.

**Copying.** The address tables kept gcc from copying the search into its callers; without them it may. (A list of words has such a table again, and is not copied.) By the rule frozen before the run:
- *The find body* (`find_body_shared`: `<p>__find`, `<p>__span`) **stays out of line**. Copying gains a median 0.43 cycles, under the mark of 0.5, and costs 132 KB of object text over 39 patterns. Its comment gets this reason.
- *A VM artifact's prefilter* **may be copied**: a median 1.48 cycles faster over 235 patterns, and 18 KB less text.

**Order.** After the finisher's table, because D254 says so. One function is edited by both: `compile_driver` (compile.c), where C takes out one line, the reader of `uncopyable`.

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
| `^.*(?:N words)` | 1,080 | **361** | at 80 words 0.37 to 2.00 |
| `\G.*?(?:N words)` | 1,372 | **433** | at 80 words 0.32 to 1.06 |
| `^[a-z]*(?:N words)$` | 774 | **331** | at 80 words 0.37 to 1.06 |

Of the first 21 families six lose range, 14 gain, and one never runs on this walker (`limits.txt`). The last three, a list of words behind a free run, were added after review r453 (F1; `docs/dev/lanes/walkerfix_evidence/wide.txt`): each state has 15 to 50 ways, main's address tables were data, and a `switch` is code. D255's answer on the lost range was given without them. They are the owner's question, with the timing; other forms: `docs/dev/lanes/walkerfix_wide.md`. gcc's times are single runs on a shared box. The sets lose most because each needs a table or a matcher of its own.

**Since rulings R-9 and R-11 (lane walkfix, 2027-01-02)** no family of lists ends below main: a walk of many `switch`es has tables, whose contents are data (since lane walkfin at once, for gcc's time; before, when it was over a limit). At the other end a DFA of this route has a ceiling of its own, `PCREC_MAX_ATTEMPT_DFA_CELLS` (limits.md 8.1), for a shorter text let patterns in that had gone to the VM for their size and are no better off as a DFA.

## 7. Speed: what the run says

E's `VERDICT_RULE.md` was committed (e4e00e5d9) before the run; `verdict.txt` is the verdict.

| part of the rule | result |
|---|---|
| 1. better at least 10 times worse; summed cycles under today's | holds: 1,369 to 1; -38,887 cycles |
| 2. no class of 20 cells or more loses over 0.5 cycles or 2 % | **fails: 1 class of 211** |
| 3. a worse cell is timed again, its cause shown | worse again; cause shown; one pattern |

**The class that loses:** late failures where today's call runs at most 45 instructions, 27 cells. Median of new less today, less the twin's (`by_engine.txt`):

| run | all 27 | 14 on DFA artifacts | 13 on VM artifacts |
|---|---|---|---|
| the verdict run | +0.64 (6.7 %) | -0.17 | **+0.87 (9.5 %)** |
| ten other placements | +0.70 (6.9 %) | -0.05 | **+1.17 (12.0 %)** |
| `front.txt` | | -0.37 | +0.62 |
| `front2.txt`, two runs | | | +0.75, +0.62 |

As decided in section 4 the class stands at +0.81; the 13 do not move.
- *What it is:* 1,589 of its 1,664 texts are turned away by the length test in front of the walker and never reach a state (`front.txt`). The 13 cells on VM artifacts (`^(a)(b)(?-1)$` and its like) carry the loss.
- *The cause, shown by changing one thing* (`front2.txt`, new placements in each run): one taken jump. A text the length test turns away returned at once by falling through; in the new text gcc places that return behind a jump. With only that jump turned round in the assembly the 13 are 0.22 cycles FASTER than today in both runs. That gcc also folds "the text is empty" into the length test is not the cause: keeping them apart moves 0.1 to 0.2 cycles. It is gcc's choice of layout; the one C spelling tried (`unlikely`) does not change it.

**The worse cell:** `(?i:\G)*`, find-all: 26,474 to 30,184 cycles for 2,609 empty matches. gcc turned the last test (`last` was set) into a conditional move, on which the next start then waits. With that change switched off, 25,843 against 29,691 in the same run (`worse.txt`).

Median cycles a call, today and new, every body free to be copied (as decided in section 4: 13.8 and 50.1 for the first row, 16.8 for late failures where no state stays):

| texts | no state stays | a state stays |
|---|---|---|
| 64 that match | 22.8 to 13.8 | 87.6 to 51.3 |
| one that matches, repeated | 25.2 to 15.0 | 92.0 to 49.1 |
| fail late | 22.8 to 16.3 | 81.5 to 43.2 |
| fail early | 21.7 to 13.2 | 21.8 to 16.2 |
| find-all on a joined text (a text) | 11,617 to 7,649 | 22,364 to 11,111 |

Instructions a unit: a median 0.68 of today's; more in 9 cells of 1,683. The JIT study's five patterns on 200 records: access log 1,003 to 425 cycles, syslog 287 to 143, `words-16` 996 to 300 (`study.txt`).

## 8. Build units and gates

A and B move no byte. Each lands alone. A is not in the trial; B and C are.

| unit | what | gate |
|---|---|---|
| **A** | `pcrec_dfa_stays` and its readers | `emit_sweep`, every stream and `--engine=dfa`: 0 movers. S4610 aimed at internal.h; a new row: the list is ignored |
| **B** | `state_code.c/.h`; the group step gives records. It keeps today's spelling and one kit matcher a place | the same, and `ident.py`'s populations at the default and `--tune=-2`: 0 movers (the trial: 0 of them) |
| **C** | the walker gives records; the old printer, tables, columns, `uncopyable` and P2 go (they stayed, for lists of words: section 4); section 3's spelling and shared matchers for both customers; the test-only lever; spec; abi | below |

**Unit C's gate.** *Movers:* each has `RX_DFA_SCAN "attempt"` or a group step; every artifact with the first moves. *Object code* of a group step without this walker: unchanged at the default tuning (the trial: 2,421 of 2,421). *Answers:* the suite; `pop.py --check`, also at `--tune=-2`; `hard.py`; the lever swept. *Limits:* `limits.py`, G3. *Warnings:* the artifacts under `-Wall -Wextra -Werror`. *Speed:* `VERDICT_RULE.md` with new seeds in a night window. **As it stands that gate says no.** PROPOSED to the owner (`walker-build`), and not in force until he answers: the 13 cells on VM artifacts, by name (`VM13` in `ana.py`), get one limit of their own, 1.5 cycles on their median less the twin's, and no percent mark; the 14 on DFA artifacts are a class under the old marks, although under 20 cells; the class of 27 is not asked; all else as frozen. `ana.py gate` asks it: the committed rows pass (13: +0.87; 14: -0.12), and a planted 2 cycles on the 13 and 1 cycle on the 14 are each refused (`gate.txt`).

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
| S5904, S5905, S5906, S5908, S5909, S5911, S5912, S5915, S5923, S5925, S5941, S5942, S5943 | anchors move to state_code.c | B |
| S5921, S5926; S5910, S5927, S5930 | stay in emit_finish.c: the first two unchanged, the others respelled in the group step's record | B |
| `tests/core/tune_return_check.py` `READERS` | state_code.c in, emit_finish.c out if it stops reading the tuning | B |
| S4090, S4120 | aimed at the walker's record | C |
| S1112, S1125; tests/partlayout: `writers.tsv` I1, `fixtures.tsv` (`constraint-copy`, `held-compound`), `run_partlayout.py` (section `p2`, `ROW_FLOORS`, `sec_gcc` H1), `evaluator.py` | go, or expect a copy: `^(a)b` with `prefilter:inline` is inline | C |
| `PcrecPartFacts.copyable`, `PcrecPlPart.copyable`; `registry.md` (the listing's names), `facts_listing.md` §4.4, `tuning.md` §2.51 (P1a, P2, P2a) | go (they stayed, for lists of words: section 4); a listing's column is contract (D80) | C |
| `tests/codegen/run_dfa_uniform_fold.sh` (knows a DFA by `_byte_class[256]`; its head says so) | also `size_t at = start, last = (size_t)-1;` (or `last = subject_length + 1;`, K294): the same artifacts as today, 5,939 and 5,250 | C |
| `tests/assertions/run_gstart_diff.sh` (`(start == search_from)`), `run_prechecks.sh` [5.12g], [5.12i] | `if (at == search_from)`; in the first beside `start_max = search_from` as now, 17 of its patterns | C |
| `tests/anchored/match_here.py` `split_forms` (`__f_seed_state[`, `is_accepting_by_class`; floors 160 each) | in the start's part: *seeded*, `subject[at - 1]`: 112, floor 100 (56 of today's 168 have one start state and lose the test); *next-byte*, the line at `at + 1 == end` that sets `last`: 816, floor 700 (today's 170 count the search's part in 132) | C |
| `tests/captures/moving_check.py`, `copy` and `copy-k` | also a write on the line of its `if` or `case` | C |
| witnesses of a text too big, which now fits: `^(\p{Xwd}{1,3})?$` in `run_fallback_table.sh` (`seq-pfc`, `adm-fonsc`, `note-pfc`) and `run_prefilter_tests.sh` (T2 forced-on); `(?:^\|\s)(\p{L}{2,5})\d\p{L}+` in `one_pass_caret_check.py`; `^(.+)\W(.+)..$` with 20 groups in `run_core_tests.sh` (r418 F2); `^abc\|(?:a\|b)*a(?:a\|b){10}$` in `run_compound_unit.sh` (`walk-faults`) | `{1,12}` (693,757 bytes against 500,000); `{2,12}` (662,723); 21 groups, no other count; `{11}`, not `{12}`. Each run on both texts: E3 `witness.txt` | C |
| `tests/core/start_readers.tsv`, `emit_attempt` | the start reads move to the walker's record | C |
| `harness_levers.def`, `harness_levers_check.py`, `docs/testing.md`, `tests/axes/run_axes.sh` | the lever | C |
| `match_api.md` §6.3.4 (`"attempt"`, `RX_DFA_TABLE "none"`, the scan edge's reason), `tuning.md` (`<PREFIX>_DFA_SCAN`), `limits.md` (the row of `PCREC_MAX_DFA_STATES_GOTO`; §8.1¶3), `--help` (cli/main.c), APPROACH.md, README.md | "computed goto" reworded; no stamp's value moves | C |
| comments: compile.c (`goto *targets_K`), emit_dfa.c (head, `find_body_shared`, `emit_attempt`), sb.c, part_layout.c, internal.h, limits.def, limits.h, src/gen/CLAUDE.md and NOTES.md, `tests/assertions/wordb_engattempt.rxt` | reworded | C |
| `PCREC_NO_GSTART`, `PCREC_NO_ENDVAR` | kept; read through the folded values and `st_emit_endvar` | C |
| the abi number and its readers | the next number at landing; readers by grep | C |
| the architecture register: 52, 64 close; 63 names state_code.c; 65 keeps `pl.uncopyable`, for lists of words | | A, C |
| S82, S235, S5274, S5294; compounds | none | |

Found by asking both texts of the walker patterns in tests/ and scripts/ every search string of the 3,858 files there (E3 `readers.txt`). The size witnesses are asked again at the build, on its tree.

## 10. The standing questions of docs/design/CLAUDE.md

1. **Regime.** Relevant. Cycles a call, one after another, texts of 13 to 60 bytes and one joined text; Ryzen 7 7700X, gcc 15.2 -O2. The box was shared: load 7 to 13 (`load.txt`), part of it this lane's own checks on other cores; two cores timed at once. The twin's difference is a median 0.70 cycles. Another compiler could move the class that lost, which hangs on a few instructions, and the one worse cell, which is gcc's choice.
2. **Independent control.** Relevant. Answers: libpcre2, and today's text. Speed: the same text twice; and planted losses, which the rule refuses (`ana.py --selftest`).
3. **Regeneration.** Not relevant: no data file.

## 11. What waits, and the question

| waits | trigger |
|---|---|
| a combined pass | [ENG-TDFA] |
| match-here; the form of a machine or state | [JUMP-TABLE] |
| islands | [ENG-ISL-S2] |
| dropping a start's case at every pair of neighbours, not only from the last (19 patterns, all with `\G`: one needless test each) | unit C has landed |
| labels shared with the VM | the stream's step X-0 |
| the character-stepped, priming and backward walks: outside this writer | their own rows (S22, S23, S4) |
| a line of states that only counts (`^\w{1,500}$`, 500 labels) as one row with a counter | such a family near a limit |
| one table with a mask a set, for rows of different sets | an artifact with many sets read by table; the lost range of "different sets" |

**For the owner. `walker-build`:** may A, B and C be built, after the finisher's table?
- *Gain:* a matching call goes from about 23 cycles to 14, and from 88 to 51 where the pattern holds a run; the access log from 1,003 to 425.
- *Price, range:* some very large patterns move to the slower engine. Worst: a row of N different sets stays on the DFA up to N = 979 instead of 1,854; a row of N different loops up to 1,503 instead of 1,793; `^(?:\d*[a-z]){N}` up to 2,659 instead of 2,946 (section 6). No pattern of the corpus moves.
- *Price, time:* 13 patterns whose artifact is stamped `vm` (their search is this DFA alone, their groups being at fixed places) turn a too short text away 0.6 to 1.2 cycles later, on 9 to 13. The frozen rule says no to that; your yes puts a limit of 1.5 cycles on those 13 (section 8).
- *Copies:* gcc may write the prefilter of a VM pattern into its callers; the files are smaller all the same.
