# records (r434 onewriter-design)

## Findings

**In short.** G5 holds for the MACHINES of section 5: with one execution order fixed, all four run right on every text tried, and so does a harder one with two readings chosen by the next byte. It does not hold for TODAY's group step: one of its facts has no field (RECORDS-1), and the design names one length where two are needed (RECORDS-2). The records also give three different answers to "when does `writes` run" (RECORDS-3). "B moves no byte" is false as written in three places, each with a run witness. All repairs are text in sections 2, 3 and 5; one is a change to a field.
BASE = 569c3ecb8; `emit_finish.c` lines are BASE's. Programs: `R/records/{fin,mut,interp,interp2,pop}.py`. Group-step texts are from `--engine=dfa`. About 115 pcrec compiles.

### RECORDS-1. The group step's end is read by the byte AFTER the match, and `at_end` cannot say so. CONFIRMED; design; blocks B.
Section 2: "`CodeWay at_end; /* no byte is left (`cls` unread) */`"; the table: "the text ends here | `read[]`, by reading | .. | `at_end`, `at_last_nl`".
`write_end` (emit_finish.c:280-316) stands at `match_end`, where the text usually goes on, and chooses the reading by up to three things in order: the text's end, the last newline, the class of `subject[at]`. That is a list of ways by a byte that is not stepped over. `at_end` is one way with its set unread; `at_last_nl` and `way[]` are for `at < match_end`.
Witness `(?:(a+)$|(a+)\b|(a+))`, today's text of state 1:
```
    at = match_end;
    if (at == subject_length) goto end2;
    if (at + 1 == subject_length && subject[at] == '\n') goto end2;
    if (rx__groups_set0[subject[at]]) {  goto end1; }
    goto end0;
```
Three readings, one state, one `at_end`. Smaller: `(?:(a+)\b|(a+))`. In the committed tests: `(a+)(\s*$)?`, 1 of the 21 patterns of tests/captures/moving.rxt. Hiding the choice behind one CODE_READ number ("the customer names the text behind each reading") gives that number two meanings and moves the text (one jump more).
*Smallest fix:* the end is a small record of its own: at the text's end (a way), at the last newline (a way, optional), ways by the class of the byte that follows (none for a customer whose range ends with the text). This is a new field, so G5's sentence and "So the fields are enough" need the exception. The walker leaves the third part empty.

### RECORDS-2. The last newline is asked of the TEXT, the loop of the RANGE; the customer names only one length. CONFIRMED; answer; B.
Section 2: "The customer names .. the C names of the position and of the end of the range (`subject_length`, `match_end`)".
In one function the group step tests `at == match_end` and `at + 1 == subject_length` (emit_finish.c:295, 299, 426). With one name for the range's end, `at_last_nl` ("the byte is a '\n' and the last") becomes the range's last byte.
Run: `(?:(a)$|(a))(\n|b)` on `a\nc`, today's text with that one name changed: groups 1,2 = (0,1),(unset); today and python `re`: (unset),(0,1).
*Fix:* three names: position, range end, text end; `at_last_nl` is defined by the text's end.

### RECORDS-3. WHEN `writes` runs is said in three ways that exclude each other. CONFIRMED; answer; C (but the header is B's).
- Field comment: "on standing here, whatever comes next".
- Condition 4: "where the state writes an end and has an end view of its own, the loop's `stay_writes` is `last = at - 1`: the end's view may not repeat the write": so `writes` does NOT run when the end arm is taken.
- Section 5, table 2: "State 3 writes `last = at` on standing there", with no `stay_writes` and no end column: right only if `writes` runs after the loop and before the end test.

Executed (`interp.py`, against python `re`; every text over 4 letters up to length 6, 5,461 texts, 1,164 matches, table 2 as printed):

| order | wrong | first |
|---|---|---|
| writes, loop, end | 440 | `a=aa`: ends at 3, not 4 |
| loop, writes, end | 0 | |
| loop, end, writes (the trial's order for a state with an end view) | 548 | `a=a`: no match |

The order that saves table 2 is wrong for a real walker state. `(?m)^[^c]*`, state 2 (pop/432/Zt.c): accepts before any byte, NOT at the text's end. On `\n` from 1: today and libpcre2 no match; "loop, writes, end" and "writes, loop, end" both give an empty match at 1. 5 of the 492 walker artifacts have such a state (3,986 states, 585 with an end arm); the three I looked up are `(?m)^`, `(?m)^[^c]*` and `(?m)^(?:bab)*`.
*Fix:* state one order: **loop; `stay_writes`; at_end; at_last_nl; `writes`; ways**, and define `writes` as "before the next byte, where one follows that is not the last newline"; each end arm carries its own writes. Give section 5's tables 2 to 4 their end column (`last = at`, done; table 4 also `s0 = r0`). Under that rule tables 2, 3, 4 and the harder machine below are right on all texts (`interp2.py`: 5,461 / 21,845 / 5,461 / 5,461 texts, 0 wrong), and condition 4 follows from it.

### RECORDS-4. `CODE_FAIL` has two meanings, and the walker needs the one its comment denies. CONFIRMED; answer; C and section 5.
The enum: "`CODE_FAIL` no match from here on"; "`CODE_DONE` the walk is over: the last end seen decides". The table: "no way on | `<p>_dead` | a way to `CODE_FAIL`".
Today `<p>_dead:` and `<p>_done:` are one place (emit_dfa.c, the end of `emit_attempt`): dead asks the last end too. So "no way on" is `CODE_DONE` by the enum's words.
Walk: `^\w+\b`, state 1, a non-word byte: the way writes the end and has no way on. By the table it goes to FAIL, by the enum that match is lost.
Executed: `^(?:(\w+),)+`, state 1's other bytes sent to FAIL as in table 1: with the enum's meaning 472 of 5,461 texts wrong (`a,a` gives no match, right is (0,2)); with DONE, 0. State 1 is entered from state 0 (no end passed) and from state 2 (one passed): the record cannot know which, so no customer can choose FAIL there.
For the walker both texts coincide and nothing breaks. For the two further customers they do not: an island's fail label, or match-here's `return -1`, behind a FAIL loses an end already passed.
*Fix:* "no way on" is `CODE_DONE`; `last` starts as none. `CODE_FAIL` is allowed only in a machine or state where no end can have been passed (the group step's `lost`, a dead start), and the record check says so.

### RECORDS-5. `stay_forms[]` drops the loop's writes where every byte stays. CONFIRMED; answer; B.
Section 3, row 2, before `loop-writes`: "`to-the-end` | every byte stays, or none that leaves can come | `at = end;`".
Today that state has two texts (emit_finish.c:404-416): `at = match_end;` without writes, and with them `if (at < match_end) { at = match_end; W }`. First match takes `to-the-end` for both.
Run: `(x+)(?:abc(y+)?|(a)|(ab))` on `xabcyy`, today's text with that row's text put in: group 2 unset; today and python `re`: (4,6).
*Fix:* `to-the-end` needs "and `stay_writes` is empty"; a new row `to-the-end-writes` with today's text (`loop-writes` has no text for "no test" either).

### RECORDS-6. The `run` row forbids an end; today's run allows one. CONFIRMED; size/design; B moves bytes.
Section 3: "`run` | one way on, no fail, no end, two or more such states in line | .. (today's `write_run`)". `write_run` (emit_finish.c:351-365) takes states that may end if all read alike (`x.end == last.end`).
`(x+)y*(?:a(?:b(?:c(?:d(z+)?)?)?)?)?`: today `s2: if (match_end - at < 3) goto end1; at += 3;`. By the row these are three states. Runs were one step for gcc's sake (r418 F1).
*Fix:* "and every state of the line has the same end way". Say too that a run stops behind a step that writes, today's other condition.

### RECORDS-7. A way's write: before or after `at++`, and is the byte of a terminal way stepped? Not stated. CONFIRMED as a gap; answer; B and C.
"run before the jump" is all section 2 says. The group step runs a list AFTER the step (mark_regs.h: "The position is the one AFTER the step's byte"; emit_finish.c:255, 259, 274). The walker records BEFORE it. The table sends the walker's next-byte ends to "a write on those ways", with the example `last = at`: under the group step's order that is one byte too far; it must be `at - 1` (and `at - 1 - dist`, and `at - 1` in `at_last_nl`).
For a terminal way the offset would even depend on the form: `switch` steps in its own expression (`class[subject[at++]]`), `test` in the branch, and the trial's `ow_go` steps nothing on a dead way.
*Fix:* one sentence: a way by a byte always steps first, whatever `to` is; its writes count from behind the byte; `at_end` steps nothing.
Related, for the evidence lens: the trial did NOT build this. For class-dependent ends it kept `<p>_is_accepting_by_class[]` (`att_wide` in ow.inc; seen in the trial's text of `^\w+\b`), which section 4 deletes. So the 32,262,512 equal calls say nothing about writes on ways.

### RECORDS-8. Parts of the machine have no record at all. CONFIRMED by reading; design; B.
Section 2 says a machine is given "as numbers and sets" and declares two structs. Not declared, though the writer needs each: the class map and the number of classes (every set in a `CodeWay` is over classes, every test over bytes); the lists behind `writes` (register, source, constant) and the filter "a register nobody reads" (`find_used`, a pass over the whole machine, so the customer's); the start list (described in prose; a case needs its writes, `startop`, and "this case cannot come", which today writes no test, against "fails"); a second start list for the retry (`if (retry)`, emit_finish.c, `pcrec_emit_finish`), not mentioned.
*Fix:* a third struct, the machine, in section 2. None of it is hard; G5 cannot be judged against prose.

### RECORDS-9. The two further customers do ask for something new. CONFIRMED; doc.
- Match-here: "It asks nothing new: a start list with one case". `\bfoo|^b`: today's match-here seeds by the byte before (`search_from ? seed_state[class[subject[search_from - 1]]] : 0`): two cases, one with ways. The list carries it; the sentence is wrong.
- An island: the text itself says "Two things are new" (a write that names a VM slot; the old value saved first), four lines after "So the fields are enough". Limit G5 to the machines of the four tables.

### RECORDS-10. Small ones. doc.
- `at_last_nl`: "`to` CODE_FAIL and no writes: as any other" beside `has_last_nl`: two spellings of one fact, and the first cannot say "the last newline has no way on". Drop it. No machine found that needs the difference (the last-newline arm records an end in every walker artifact that has one).
- `stay_not_nl` IS needed: in `^[^,]*$` the newline shares its class with every byte but the comma. But then class 0 is in `stay` and also on a way, and section 8's check "refuses a state whose ways overlap or do not cover all classes" must be worded for it: the ways cover what is not in `stay`, plus the newline.

### Verdict on unit B: READY WITH LISTED TEXT FIXES
Required first: RECORDS-1 (a field), 2, 5, 6, 7, 8. RECORDS-3 and 4 bind C, but they are the meaning of B's header, so fix them in the same edit.
*Separable from C:* yes. The group step uses neither `writes`, nor `CODE_DONE`, nor the middle start case, and no fact of the walker is needed to land it. Cost: until C those fields have no customer, and B's gate cannot test them. B alone gains no speed; it is worth landing alone only as the step before C.
*Its witness:* text equal, old against new compiler, under `--engine=dfa`. The gate's corpus alone is thin: in moving.rxt 1 of 21 patterns has RECORDS-1's shape, 0 of 21 the shapes of 5 and 6 (whether other corpus files have them: not checked). "The finish listing equal" lists the machine, which B does not touch, so it can hardly go red. Add to the 0-mover comparison the patterns of tests/captures/finish_pops.py (NAMED) and these five: `(?:(a+)$|(a+)\b|(a+))`, `(?:(a)$|(a))(\n|b)`, `(x+)(?:abc(y+)?|(a)|(ab))`, `(x+)y*(?:a(?:b(?:c(?:d(z+)?)?)?)?)?`, `(\w*)(\W?)\b` (retry, start by the byte before).

## PROBED-AND-HELD
- Table 1 `^(\w+),(\w+)$`: right under all three orders and both meanings of FAIL; 5,461 texts over `ab,\n` to length 6, 264 matches, last newline and empty text included.
- Table 3 `(\w+)=(\w+);`, the copied register `r1 = r0; r0 = at - 1`: 21,845 texts to length 7, 1,884 matches, failed first starts included, 0 wrong (RECORDS-3's rule). The four machines agree with model.txt state by state and write by write; the design writes the reading's `s0` as a save, as the model's `('s',0)` asks.
- Table 4 with the save `s0 = r0`: 5,461 texts, 1,302 matches, 0 wrong with state 1 to DONE.
- A harder combined machine, `(?:(a+)\b|(a+))` from any start: a start marked and moved, class-dependent ends with registers, two readings by `seen`. No new field for a customer whose range ends with the text: writes on the ways do it. 5,461 texts, 4,368 matches, 0 wrong.
- Settled states: no way, `at_end` a reading; today's text (`goto endN;`) comes out.
- The own step over the last newline (`(a+)(?:$(\n)|\n(b?))`), a loop's list run once at its exit, unread registers left out, the start by the byte before: each has a place (list filter and starts: see RECORDS-8).
- Walker, BASE = TRIAL = libpcre2: `^\w+\b`, `^(?:a|ab)\b`, `(?m)^a+$`, `^[^,]*$`, `\G(?:a|\bb)|^c`, `^a*(?=b)`, `(?s)^.*(?=.)`, `^a+(?:$|\Z)\n?`: 7,737 calls each (texts to length 5), 9 to 2,560 matches; `(?m)^[^c]*`: 7,110 calls, 4,211 matches. This holds the trial's text, not the records.
- `dist`: distance is a constant of the state or of the class, so `at - k` carries it; read only, no `dist` machine was run by hand.

## For another lens
- evidence: the trial kept the class-dependent accept table that the design deletes (RECORDS-7).
- soundness: a state that accepts before any byte but not at the text's end exists (`(?m)^[^c]*`, state 2); condition 4's "may not repeat the write" is real there.

## End
CRITIC COMPLETE
