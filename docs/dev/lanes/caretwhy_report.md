# Lane caretwhy: why the one-pass `^` search is over its limit

Branch `lane/caretwhy`, off main 128bfc6cc. 2026-12-27. Read and measured only: no change under `src/`, `cli/`, `lib/`, `memfn/`. Core 6, load under 2, each timing about a minute or less.

## Summary

- **The losses are real, not noise.** Timed again over 24 layouts, 85 of the 97 OVER cells stay OVER, 2 are OPEN and 10 come within; of the 17 OPEN ones, 12 become OVER, 1 stays OPEN and 4 come within (`over_24layouts.txt`). The 12 that are no longer OVER: the SQL alternation in byte (4) and one of its UTF-8 cells, `(?:^|x|yy)ERR\p{L}+\.\.(?m:$)` (2, one of them OPEN), and 5 UTF-8 cells of the `c\A` family. No kind the owner's page names drops out.
- **Two causes cover all 97.** (A) 91 cells: the new loop reads its next state from a table, and that load must finish before the next one can start, 6 cycles a byte (10 where the state is also multiplied). Today's loop keeps its state in the jump, which the processor predicts. (B) 6 cells: a `memchr` call whose answer is the byte it already stands on, and the next step waits for that answer; in two of these (A) comes on top.
- **Checked by one change each** in a copy of the artifact, answers equal. With both changes together, over 12 layouts, 4 of the 114 cells are over; without them 100 are in the same run. Of those four, two are held by (B)'s change alone, and two by a third spelling of (A)'s.
- **The cause is general.** Patterns with no `^` have both losses today: `\n\s*(?:\n|$)` on blank lines runs at 12.1 cycles a byte, 4.0 with the change. This is the case D13 left open ("long, highly predictable state runs that skip loops cannot cover").
- **The noise is the instrument.** Today's C has two to four speeds depending on where the linker puts it, and the driver favours whichever copy it holds first by up to 30 %. A quiet box does not help. A changed method brings every judged kind under 10 % on a sample of 60 programs, "one match" only just (9.8 %) and with 96 layouts; the limits stay.
- The mark that was over on ordinary text (log, UTF-8, 0.521 against 0.50) reads 0.453 over 24 layouts.

## Causes

A **cell** is one pattern, encoding, text, length and kind of call. c/B = cycles a byte; `x` = times today's code. "Within" = under the frozen limit.

### Which cells have which cause

| cause | patterns (OVER cells, then OPEN) |
|---|---|
| A, the state read from a table | blank lines `(?:^\|\n)\s*(?:\n\|$)` (4); exactly here `(?:^\|x)[a-z]*;` (3); `\x00\|^\s*$` (8); the long SQL alternation `(?i)\b(?:(?:alter..` (11); `(?:^\|\s)\w+\s[0-9](?:$\|\s)` (1); `(?:^\|x\|yy)ERR\p{L}+\.\.(?m:$)` (2); `(?:^\|\s)foo(?:\s\|$)` (1); `(?>^\|/)([^,]*+)@(?!\w)` (1); `(?:a(?:c\A)?+)+` and its two sisters (1 + 14 OPEN) |
| A, and a backward pass over one byte | `((c\A)?+)a` and its three sisters, both encodings (59 + 2 OPEN) |
| B, a `memchr` that moves nowhere | end missing `(?:^\|x)q[^;]*;(?:$\|\s)` and `..(?=;)` (4) |
| B, then A | one match `(?:^\|\W).*=\d(?:$\|\s)` (2) |
| neither: placement only | `(?m)(\n^)` (1 OPEN); its two copies of today differed by 13 % |

### A. The state is read from a table

The emitted C (`(?:^|x)[a-z]*;`, "exactly here", `zw__match`):

    anchored_state = zw_anchored_step(zw_anchored_next_state, anchored_state, zw_anchored_byte_class[subject[scan_position++]]);

    8a: add edx,esi               esi = the state
    8e: movzx esi,WORD [r9+rdx*2] the next state; nothing below can start its own load before this one ends

One addition and one load are 6 cycles, and the loop measures 6.04 c/B at 13 instructions a byte: the other instructions are free. Blank lines and `\x00|^\s*$` do it twice, once forward and once back: 12.2 to 12.5 c/B. The large UTF-8 machines use the "indexed" table (`transitions[s * 101 + cl]`), so a multiplication joins the chain: 10 c/B a pass, 20 for both. Today's artifact has `goto *ta_targets_0[ta_byte_class[subject[scan_position++]]]`: no load depends on the one before it.

**The test.** `branch` puts a `switch` after the step that sets the state from a constant. It adds instructions and cuts the chain. `branchdep` is the same with the loaded state put back (`and $0`; add): the control.

| `(?:^\|x)[a-z]*;`, 4 KiB | c/B | instructions, x today |
|---|---|---|
| as emitted | 6.04 | 97 |
| `branch` | 2.3 | 127 |
| `branchdep` | 8.0 | 157 |
| `thread` (one copy of the loop a state, as today's form) | 2.0 | 75 |

More instructions and 2.6 times faster, and slow again when only the dependency returns: the hypothesis holds. `thread` on the others:

| pattern, text | new, c/B | changed, c/B | new, x (24 layouts) | changed, x (12 layouts) | limit |
|---|---|---|---|---|---|
| blank lines, byte | 12.5 | 4.5 | 8.8 to 9.2 | 2.9 | 6.0 |
| blank lines, UTF-8 | 12.5 | 4.1 | 7.5 | 2.4 | 6.0 |
| exactly here | 6.0 | 2.0 | 189 to 210 | 63 to 70 | 172 |
| `\x00\|^\s*$`, byte / UTF-8 | 12.2 / 12.3 | 4.1 / 4.1 | 4.1 / 6.2 | 1.4 / 2.0 | 3.75 |
| SQL alternation, UTF-8, two texts | 20.3 / 18.1 | 5.6 / 7.4 | 4.0 to 4.4 | 1.7 to 2.6 | 3.75 |
| `(?:^\|\s)\w+\s[0-9](?:$\|\s)`, UTF-8 | 12.8 | 6.0 | 7.5 | 3.2 | 7.0 |
| `(?:^\|\s)foo(?:\s\|$)` on ` foo ` | 27.4 | 18.0 | 3.3 | 2.1 | 3.0 |
| `(?>^\|/)([^,]*+)@(?!\w)` | 6,004 | 3,037 | 6.2 | 3.4 | 4.2 |
| `(?:a(?:c\A)?+)+`, source | 1.88 | 1.25 | 1.6 | 1.0 | 1.5 |

- **`((c\A)?+)a` and sisters** have no long loop: per match, two or three dependent steps forward and then a whole backward pass to find the start of a match that is always one byte. From 1.64: without the backward pass 1.37; without the forward chain 1.50; without both 1.12; `thread` 1.19.
- **`(?:^|x|yy)ERR\p{L}+\.\.(?m:$)`, UTF-8** (308 states; text `aéaéaé`): `thread` helps little (20.1 to 17.1) because its forward pass then mispredicts every other character. Two plain compares for the states the text visits cut the same chain without the computed jump: 20.1 to 10.4 c/B. Measured in single programs only, that is about 5 times today's usual speed against a limit of 7.

### B. A `memchr` that moves nowhere

    const void *q = memchr(subject + landmark_position, 113, subject_length - landmark_position);

The text after `xqa;` is all `q`: every call finds its byte at distance 0, the position comes out of the call, and the next call needs it. 20 c/B. The one change looks first: `subject[p] == 113 ? subject + p : memchr(..)`. The hop becomes a predicted branch: 20.1 to 8.0 c/B, 6.7x to 2.7x (limits 4.2 and 4.0).

One match, `=a=a=a`: `^` matches at 0, so the start state is also the state inside `.*`, and the prefilter's `memchr` for `=` runs every second byte. The look brings 17.5 to 11.6 c/B (11.4x to 8.1x, limit 11.1); with `thread` as well 8.0 to 8.5 c/B (about 6x).

### Is the repair general, and what does it cost where the search wins?

**Same shape elsewhere.** Every table-walk loop pcrec emits, with or without `^`, and every candidate loop around a one-byte `memchr`. Run on main's compiler (`other.txt`): `[a-z]*;` "exactly here" 6.0 to 1.2; `x|\s*$` 7.1 to 4.2; `\w+\s[0-9](?:$|\s)` 7.0 to 4.0 (8.0 in another run: placement); `.*=\d(?:$|\s)` 11.2 to 5.0 with the look. `q[^;]*;(?=;)` has no loss without the `^`.

**On ordinary text**, the page's 54 patterns in each encoding, three texts of 64 KiB, 6 layouts:

| change | median of today: new, changed (range over the six text/encoding groups) | one pattern, changed over new: 5th, 95th, largest | gcc time, size over the new one: median, largest |
|---|---|---|---|
| the look (B) | 0.36 to 0.47, 0.36 to 0.51 | 0.91, 1.08, 1.16 (no more than the unchanged patterns' own spread) | 1.1, 1.2; 1.00, 1.01 |
| `thread` (A) | 0.35 to 0.43, 0.36 to 0.48 | 0.74, 1.67, 2.26 | 1.0, **72**; 1.02, 3.6 |
| `hold` (A): the state is written only when it changes | 0.38 to 0.48, 0.37 to 0.48 | 0.81, 1.24, 1.39 | 1.1, 1.8; 1.01, 1.29 |

- **The look** is free as far as this can see. It repairs B only: 94 of 114 cells are over with it, 99 without it in the same run.
- **`thread`** repairs nearly all, but one pattern in twenty gets 1.3 to 1.7 times slower on ordinary text, where the next state cannot be guessed, and compiling a large machine takes up to 72 times as long (81 on the OVER set). D13 rejected it for all patterns for both reasons. It could only be a choice for small machines. It also spoils the look on the end-missing texts (4.1 to 4.3x against 2.7x).
- **`hold`** costs no code. It repairs long runs in one state (exactly here, the `\s*$` patterns, the SQL alternation's worst text), not alternating states, short matches or byte blank lines: 78 of 114 are over with it and the look, 105 without them in the same run.
- **No change repairs all without a price**, and new optimizations are held (D212 add. 1). Whether to build one is the owner's; nothing here is a design.

## Noise

**Alignment, tested.** The same C behind 0 to 112 bytes of padding, address randomisation off, three runs each:

| program, text | c/B by padding 0, 16, 32, 48, 64, 80, 96, 112 |
|---|---|
| SQL alternation, UTF-8 | 7.0, 7.0, 2.0, 2.0, 7.0, 7.0, 2.0, 2.0 (one run at 0 gave 3.0) |
| blank lines, UTF-8 | 1.35, 1.35, 2.0, 2.0, 1.35, 1.35, 2.0, 2.0 |
| end missing, byte | 4.0, 3.0, 3.0, 3.0, 4.0, 3.0, 3.0, 3.0 |

It repeats every 64 bytes, to the hundredth. `-falign-labels=64` removes it for some and fixes others at a slow speed (end missing 5.0), and it is not the code users get: rejected.

**Three more sources, found by changing one thing each:**
1. Address randomisation: the same program gives 3.0 in 10 of 16 runs and 7.0 in 6; without randomisation always 7.0.
2. The driver's first slot: `(?m)^a|b`, twin over today 1.22; with the two copies' slots exchanged the lean changes sides (`which.py`).
3. The neighbour before an arm, and the place of its tables: a lean of 1.15 to 1.2 in two programs stayed until all six orders and the link order varied too.

The two copies' machine code is identical in 524 of 525 programs, so none of this is gcc's.

**Null arm, 95th percentile, 60 programs drawn at random (1,145 cells):**

| kind | frozen method, same cells | 12 layouts | 24 layouts | 96 layouts |
|---|---|---|---|---|
| ordinary | 21.8 % | 7.8 % | 3.7 % | |
| listed worst | 27.8 % | 13.6 % | 6.4 % | |
| short matches | 19.1 % | 3.0 % | 2.4 % | |
| no match | 11.5 % | 6.0 % | 3.2 % | |
| exactly here | 23.4 % | 3.5 % | 3.0 % | |
| long matches (29 cells) | 25.9 % | 10.5 % | 11.9 % | 7.0 % (48: 8.0) |
| one match (38 cells) | 98.4 % | 28.4 % | 20.6 % | 9.8 % (48: 11.2) |

"Gave up" cells, which the rule does not judge, stay noisy: 22.6 % at 24 layouts (29 cells). The 96-layout column is from the 19 sampled programs that hold a long or one-match cell.

**Proposed change to the method (no limit, text, pattern or outcome changes):**
1. Link the same object files 24 times, with a pad of nops before each arm: the four places in a 64-byte line, random above that; the link order and the driver's order of the arms each go through their six orders. No artifact is recompiled.
2. One process a program and layout, 3 samples instead of 7. An arm's figure is the **mean over the layouts**; the ratio is the new mean over each copy's mean.
3. The 203 programs that hold a "one match" or "long matches" cell get 96 layouts.
4. These replace the three rounds and the "again" rounds.

`null2.py` does it. My estimate for the whole population, from the sample's rate of 0.07 to 0.08 s a run: 35 minutes of timing, and 12 of linking beforehand. "One match" at 9.8 % on 38 cells has little room: it may again have no say. The mean over layouts is also a decision about meaning: today's code is judged at its average speed, not its best.

## For the owner

You asked for the new search to go on only if the timing confirmed the page. It did not, and this is why.

**What got slower than the page's limit**

| pattern | text | times today's work, now timed | limit |
|---|---|---|---|
| `(?:^\|\n)\s*(?:\n\|$)` | nothing but blank lines | 9 | 6 |
| `(?:^\|x)q[^;]*;(?:$\|\s)` | `xqa;qqqq...`, the end never comes | 6.7 | 4.2 |
| "exactly here?" with `(?:^\|x)[a-z]*;` | `xxxx...`, no `;` in it | 190 to 210 | 172 |
| `(?:^\|\W).*=\d(?:$\|\s)` | one match over the whole text | 11.4 | 11.1 |
| `(?:^\|\s)foo(?:\s\|$)` | the five characters ` foo ` | 3.3 | 3 |
| `\x00\|^\s*$` | nothing but blank lines | 4.1 to 6.2 | 3.75 |
| `((c\A)?+)a` and a few like it | ordinary text | 1.5 to 1.65 | 1.5 |

A long list of SQL words, on UTF-8 text, and two made-up patterns are over as well, at up to one and a half times their limits. Some of the cells first reported as over were noise: 10 of 97.

**What did not change.** On ordinary text the typical pattern still takes 0.37 to 0.45 of today's time, as you were told.

**Why.** The page counted instructions, and the counts were right. The time per instruction was not the same. Today's code goes from one place in the program to another as it reads, and on a text that repeats itself the processor guesses the next place and runs ahead. The new code looks up "where am I now" in a table for every character and must wait for each answer before it can ask the next question. On texts that never vary, today's code gets the full benefit of guessing and the new code gets none. In two patterns there is a second reason: the new code calls a library search to find a letter it is already standing on, once for every character.

Patterns without a `^` have used the same table for a long time and pay the same price on such texts.

**What a repair would be**
- For the needless library call: look at the character first. One line, no cost we can measure. It puts two of the rows above within their limits (the missing end, the one long match).
- For the waiting: write the new search the way today's is written. With both repairs nearly everything comes within the limits (4 of 114 timings stay over). The price: about one pattern in twenty becomes 1.3 to 1.7 times slower on ordinary text than the new search is now, and large patterns take far too long to compile, so it could be used for small patterns only.

**What stays slower after both:** blank lines about 3 times today's work, "exactly here?" 60 to 70, the one long match about 6, the missing end about 3 to 4, ` foo ` about 2. The new search reads such texts twice, and that is its nature.

**The timing itself** had too much noise to count as a verdict. The cause was not a busy machine: the same program runs at different speeds depending on where it lands in memory. We know how to average that out. The losses above are still there when we do.

## Decisions

- **Mine:** the two copies of today are averaged over layouts, not taken at their best. At their best the ratios are higher, so this reading is the kinder one to the new search.
- **Mine:** `thread`, `branch` and `hold` are instruments, not proposals for the emitter.
- **For main:** whether the frozen rule may take the four method changes. They were chosen after seeing the frozen run's data, but only the null arm guided them, never the new search's ratios. I did read the new search's ratios under the new method for the 25 programs that were OVER or OPEN, for the sample, and for the 54 UTF-8 patterns.
- **For the owner, through main:** it goes back to him by the rule's third line. A new timing with the better method will not change that for blank lines, end missing, "exactly here" or `\x00|^\s*$`; it may for the cells within a few hundredths of 1.5.
- **Examples shown** (main: add those the corpus lacks; I did not check which): every pattern in the first table of "Causes", and `\n\s*(?:\n|$)`, `[a-z]*;`, `x|\s*$`, `.*=\d(?:$|\s)`, `q[^;]*;(?=;)`, `\w+\s[0-9](?:$|\s)`, `(?m)^a|b`.

## Checks run

| check | result |
|---|---|
| premise | `OUTCOME: NO VERDICT` with `OWNER M2, OWNER M3, OWNER M1, OPEN`; `82 OVER of 8622` |
| answers of every changed copy against today's, in the driver | none moved: 114 cells and the 324 ordinary cells |
| `same`: the unchanged artifact in the changed slot | equal to the new arm within 3 % on the six programs tried |
| `branchdep`, the control with the dependency restored | slower than as emitted in all five programs tried |
| `thread` on the 108 listed programs | 84 changed, 20 have no such loop, 4 did not build (my rewriting does not know their loop): these four are not in its row |

- **Not tested:** any processor but this one (Zen 4), any compiler but gcc 15.2, the whole population under the new method.
- **The single-program c/B figures** carry the placement noise described above; the `x` columns with layouts do not.
- **Instruments:** `caretwhy_evidence/`: `one.py` (one change to an artifact), `repair.py`, `other.py`, `place.py`, `which.py`, `null2.py`, `slots.py`, `hot.sh`, `group.py`; outputs in the `.txt` files. `null.py` is a first try, superseded by `null2.py`.
- `null_reads.txt` names its runs: `null2` pads only; `null3` slots turned; `final` and `two6` the proposal; `two` the same 19 programs with slots turned only.

## State at handoff

- Rulings file: empty, no entry applied.
- Owed: nothing. No job queued, no process running, no borrowed tree.
- Scratch `/var/tmp/pcrec-pcrec/scratch/caretwhy` (2.6 GB of builds) can go; nothing here needs it. `scratch/carettime/b` is still needed for any new timing.
- Incident: one of my commands hung on its own input for two minutes; I ended it with `scripts/safekill` on its process id.
