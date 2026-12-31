# soundness (r434 onewriter-design)

## Findings

Ranked by consequence. E = `R/borrow.ed4d2450/src/gen/emit_dfa.c` (BASE), O = `subject/onewriter_evidence/ow.inc`. Plants: one patched trial tree (`soundness/plant.diff`), one rule changed by `OW_DROP=<letter>`; run by `soundness/m.py DROP PATTERN FLAGS ALPHABET MAXLEN` against libpcre2 (every start of every string). About 125 pcrec compiles.

**Verdict on unit C: the trial's CODE kept every answer I could ask; the TEXT does not carry it yet.** A builder working from the text alone can follow it literally and build wrong matchers at SOUNDNESS-1 and -2. Texts 1 to 6 below must be written in first (list at the end). No fifth loop condition was found.

### SOUNDNESS-1 CONFIRMED, answer, unit C (sections 2, 4): `CODE_FAIL` against `CODE_DONE` after an end was seen
Quoted: "`CODE_FAIL` = -1, /* no match from here on */", "`CODE_DONE` = -2, /* the walk is over: the last end seen decides */", and the table row "no way on | cannot happen | `<p>_dead` | a way to `CODE_FAIL`".
In today's walker `<p>_dead:` and `<p>_done:` are ONE place (E, end of emit_attempt): a dead step after a recorded end still reports that end. The trial does the same. Read as written, a state that has recorded an end and has no way on goes to "no match".
Plant `f` (a fail forgets the end): `^ab?` over `ab\n`, length up to 4: 38 of 40 matches wrong; first `aa` from 0, want (0,1), got none. Section 5 gets it right only by example (state 3: "else done", states 0 to 2 "else fail").
Fix: one sentence. "A walk that can have written `last` leaves by `CODE_DONE`; in the walker every dead cell is `CODE_DONE`, or the customer's text behind `CODE_FAIL` is the same as behind `CODE_DONE`."

### SOUNDNESS-2 CONFIRMED, answer, unit C (section 2): before or after the step? A way's write is off by one
Quoted: "`int writes; /* a list of writes, 0: none; run before the jump */`", "So 'a match may end here, the walk goes on' is the write `last = at`", "a match may end here .. by the next byte: a write on those ways".
The group step runs a way's list AFTER `at++` (emit_finish.c `write_moves`: `at++`, then `write_jump`), and section 5's examples count that way (`r0 = at - 1` is the start on reading its first byte). Today's walker and the trial record the end BEFORE the step (`att_wide`, then `scan_position++`). So on a way the end is `last = at - 1` (dist: `at - 1 - k`), not `last = at`.
Plant `s` (the write as `last = at` after the step): `^a+\b` over `ab `, up to 4: 18 of 22 matches wrong; `a ` from 0, want (0,1), got (0,2). The same holds for `at_last_nl`, which steps too; `at_end` does not step.
Fix: say that a way's writes run after the byte is taken, that `at_end` takes none, and give the end on a way as `at - 1 - k`.

### SOUNDNESS-3 CONFIRMED, answer (checks), section 8: two of the condition rows' named witnesses cannot go red
Quoted: "each of the four conditions of section 2 dropped in turn (`^[^,]*$` on `ab\n` for the third; `^\w+\b` for the second)".
| dropped | named witness | result | surer witness, run |
|---|---|---|---|
| 1 | none named | | `^a+(?:$\n)?`: 364 of 364 matches wrong (any pattern with two states) |
| 2 | `^\w+\b` | **EQUAL**, 2,005 calls, 242 matches | `^\w+\B` on `aa`: want (0,1), got none (160 of 160 matches); shorter `^a*\B` on `aa` |
| 3 | `^[^,]*$` on `ab\n` | **EQUAL**, 7,108 calls over `a,\n` up to 6 | `^[^,]*$\n` on `\n`: want (0,1), got none (31 of 31); `^\s*$\n` too |
| 4 | none named | EQUAL everywhere tried, SOUNDNESS-4 | none exists that I could find |
| last-newline way takes the ordinary state's | none named | EQUAL on `^[^,]*$` | `^[^,]*$\n` on `\n`: 31 of 31 |
| start case `search_from` lost | `\G` | red, but only from a start past 0 | `\Ga` on `aa` from 1; also `\Ga\|^b`, `\Ga\|(?m)^b` |
| loop kept where one start can match | gcc time | reaches: 0.6 s without the loop, killed at 60 s of processor time with it | `^(?:[a-f]\d){500}$` |
Why: with `\b` the write is due before a NON-word byte, and those never stay; and in `^[^,]*$` the end view records again at the end of the text. Both plants reach the loop and change nothing.

### SOUNDNESS-4 CONFIRMED (never exercised) / SUSPECTED (never needed), design, sections 2 and 8: condition 4
Quoted: "The trial answered 32,262,512 calls as today's text does, with these four conditions" and "4. .. the loop's `stay_writes` is `last = at - 1`: the end's view may not repeat the write that the loop passed over".
- In the 492 `R/pop/*/Zs.c` the text of a loop that writes (`do scan_position++`) occurs 0 times (3,986 states, 196 loops). So the 32 million calls say nothing about condition 4, nor about the `loop-writes` row on the walker.
- It can be reached: `^a+(?:$\n)?`, `^(?:a+$\n|a+(?=aa))` (dist). In every state that asked for it (15 of my patterns) both end views accept, at the same distance, so the view does repeat the write. Dropping the condition was EQUAL on 3 patterns that reach it and whose answer is the walker's own (21,324 calls, 732 matches), and on one VM prefilter.
- Reason, not proved in the code: an end view is the same state with MORE assertions passed, and a state whose accept depends on the next byte or its absence is `wsplit` and takes condition 2. `(?!\z)`, the shape that would break this, goes to the VM (`^a+(?!\z)`, `(?s)^.*(?!\z)`).
Fix: either turn it into an invariant checked in the record function ("an end view of an accepting state accepts") and drop condition 4 and the walker's `stay_writes`; or keep it as a guard and say that it has no known witness, so that no sabotage row is promised for it. My choice: the invariant. It is less text and removes SOUNDNESS-5.

### SOUNDNESS-5 CONFIRMED (text against code), doc today, section 2: `stay_writes` on `dist` machines
Quoted: "the loop's `stay_writes` is `last = at - 1`". On a machine whose end lies k bytes back it must be `at - 1 - k`; O `ow_state` writes `scan_position - cell` with cell = 1 + k. `^(?:a+$\n|a+(?=aa))` has such a loop (cell 3). Plant `d` (always `at - 1`) was EQUAL on two such patterns (7,108 calls each), for SOUNDNESS-4's reason. What makes a `dist` machine: a lookahead of two or more bytes after the end (`(?=bc)`); only 2 of the 492 have one (2141, 4320), neither with a loop that writes.

### SOUNDNESS-6 CONFIRMED (table against today's code), answer for the group step, section 3: `to-the-end` stands before `loop-writes`
Quoted: "`to-the-end` | every byte stays, or none that leaves can come | `at = end;`", above "`loop-writes` | `stay_writes` is not empty". First match drops `W` when every byte stays AND the loop writes. Today's emit_finish.c has that case and keeps the writes: `if (at < match_end) { at = match_end; <writes> }`. I found no pattern that reaches the branch (SUSPECTED as a real wrong answer; 11 tried, most of them not on the group step; `tests/captures/moving_check.py` lists no shape for it), so unit B's "0 movers" gate may not see the loss.
Fix: `to-the-end` asks "and `stay_writes` is empty"; `loop-writes` says what `T` is when every byte stays.

### SOUNDNESS-7 CONFIRMED by reading, design, section 2: which view gives which record is not said
Quoted: "the text ends here | .. | the `endvar` and `eolvar` views, three arms by hand | `at_end`, `at_last_nl`". A builder needs, from E (emit_attempt's arms) and O `ow_state`:
- `at_end`: the view `endvar`, else `eolvar`, else the state itself, its accept read with NO next byte (`UPC_PLAIN`), then `CODE_DONE`. The third case matters where the accept depends on the next byte: the ways carry the writes, so `at_end` needs its own.
- `at_last_nl`: the accept of `eolvar` read under the NEWLINE's atom (`upc_of_newline`), and the step of `eolvar` on the newline's class. E's comment names the pattern that tells the two atoms apart: `(?m)a(?:$|\Z)`.
- The order in a state: loop, `at_end`, `at_last_nl`, `writes`, ways. "`writes` .. whatever comes next" also holds with `writes` straight after the loop (plant `w`: EQUAL on `^a+(?:$\n)?` and `^(?:a+$\n|a+(?=aa))`, 14,216 calls). Before the loop it cannot be right: nothing records the position where the loop stops.
- `has_last_nl` and "`to` CODE_FAIL and no writes: as any other" say one thing twice. Keep the bool, drop the rule.

### SOUNDNESS-8 CONFIRMED by reading, maintenance, unit C: the reference-build knob
emit_attempt folds `gseed`/`gtbl` to false under `PCREC_NO_GSTART`; O `ow_start` asks `pcrec_dfa_needs_gseed(d)` afresh, so the start list ignores the knob. The design does not name it. `st_emit_endvar` carries `PCREC_NO_ENDVAR` the same way and the trial does use it. Fix: the record function reads both through the folded values; section 6 lists the knobs as readers.

### What the text needs before unit C is built
1. A dead cell of the walker is DONE (1). 2. A way's writes run after the step, the end on a way is `at - 1 - k` (2). 3. The view, atom and order rules (7). 4. `to-the-end` only without writes (6). 5. Condition 4 as an invariant, or with `at - 1 - k` (4, 5). 6. Section 8's witnesses replaced by the table in SOUNDNESS-3. 7. The knobs (8).

## PROBED-AND-HELD

All against libpcre2, every start of every string.
- The four conditions as the trial codes them, on 23 further patterns whose artifact has `RX_DFA_SCAN "attempt"`: 194,921 calls, 24,116 matches, longest text 7: all equal. Lookbehind (`(?<=a)\Gb+|^a`, `^(?<!a)a*\b`), `\b`, `\B`, `$`, `\Z`, `\z`, `(?m)`, `(?s)`, `\G` with starts past 0, `-i`, `-e utf8`, empty texts, texts ending in one, two and more newlines, dist (`^(?:a(?=bb)b*|ab*$)`, `\G(?:a+(?=aa)|a+$\n|b)`), nullable (`^a*`), one VM prefilter (`^(a|ab)(?!b)\Z`). Before them 18 patterns through the kit, BASE and TRIAL both equal to libpcre2; four of these are VM artifacts (three with this walker as their prefilter, one with no walker). Texts 5 to 7 long.
- No state found for which conditions 1 to 3 are too few, and no loop that skips a needed write.
- The start list's order: 0 before `search_from` is right (E's own comment); dropping `search_from` is red, SOUNDNESS-3.
- One start, no loop: `continue` (character start, offset 0) and leaving the `do .. while (0)` both end in `return 0`, as `start++` past `start_max` did. The skip to a line start never meets this form: slot NEXT refuses its row where BOUND is one start (`CAND_BOUND_ONE`, E:5338). Plant `L` (the loop kept) equal on `\Ga`. By reading, and by the `^` and `\G` patterns above.
- `"a class in no way cannot come here"`: holds for the walker if dead classes get a way and `'\n'` keeps its own way when `stay_not_nl` is set.
- Not reached: `-e utf8 --ucp` with `\b` and a start anchor (pcrec refuses it), so that cell rests on `^(?:\w+$\n|\w+)`, compiled and not run; `(?m)^a|\B` with `-e utf8` takes the `unanchored` scan; plants on compound parts were not tried.

## For another lens

- evidence: section 2 cites 32,262,512 calls for all four conditions; the loop-that-writes text is in none of the 492 artifacts (SOUNDNESS-4).
- tables: row `loop-writes` therefore has no population on the walker, and `to-the-end` shadows it (SOUNDNESS-6).

## End

CRITIC COMPLETE
