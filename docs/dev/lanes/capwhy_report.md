# Lane capwhy: why some patterns get slower when captures leave the VM

Branch `lane/capwhy`, off main 45a48601a. 2026-12-27. Measured and read only: no change under `src/`, `cli/`, `lib/`, `memfn/`.

Terms. **on**: the search ends in the DFA scan, `--harness=vm-free-search`. **today**: `build/pcrec`. **Find-all**: every match of a 4 KB text full of matches. All figures are ns, the mean over 48 code layouts of the same object files (8 in the wide run), core 6.

## Summary

- **Of the six losses against today, five are real and one is noise.** `\b(cat|dog)\b` on 4 KB (1610 against 1334) was code placement: over 48 layouts it is 1.01. Its find-all does lose, 1.04.
- **The four gaps to "no captures" are real too**, but only as gaps: all four patterns are level with today or faster.
- **Three causes matter:**
  1. **The byte loop** of the window search (`\b(\d{4})\b`, `([^a-z ])`, `([.!?])\s`). The kit's table row from six compares does NOT reach these: they have 2, 4 and 3. The loop as its own function (D240) repairs the first and nearly the third. **`([^a-z ])` stays at 1.85 on text without a match.**
  2. **How gcc stores the result** (new). It joins the match's start and end into one 16-byte store, and the next search has to wait for the end. 232 of the 522 splitting patterns have it; 1 to 2.3 ns a match.
  3. **The start after a lookbehind** (new). The skip has already compared the bytes behind; the scan then reads them again through a table. 1.5 to 1.9 on find-all; 12 patterns.
- **Over all splitting patterns** (8 layouts): typical find-all 0.71 of today, no match 0.81. Slower by over 10 %: 13 of 297 on find-all, 8 of 300 on no match.
- **Before switch-on I would repair causes 2 and 3 and wait for D240's function.** The rest can be accepted.

## Causes

### Which are real

| pattern | text | on / today, 27 Dec table | on / today, 48 layouts | verdict |
|---|---|---|---|---|
| `\b(\d{4})\b` | one match in 4 KB | 2.81 | 2.93 (2445 / 835) | real, A |
| `([^a-z ])` | one match in 4 KB | 1.97 | 1.84 (1490 / 811) | real, A |
| `([.!?])\s` | first match at byte 180 | 1.41 | 1.47 (59.6 / 40.6) | real, A |
| `((?<=foo)bar)` | find-all | 1.50 | 1.53 (10363 / 6789) | real, C, then B |
| `(\d+)-x` | no match | 1.11 | 1.10 (68 / 62) | real, 6 ns in 4 KB, E |
| `\b(cat\|dog)\b` | one match in 4 KB | 1.21 | 1.01 | **placement** |

| pattern | text | on / no captures, 27 Dec | 48 layouts | cause |
|---|---|---|---|---|
| `(\bfoo\b)` | find-all | 1.49 | 1.45 | B |
| `(a(b(c)d)e)` | find-all | 1.43 | 1.40 | B |
| `([^a-z ])` | find-all | 1.77 | 1.60 | B |
| `(\p{Lowercase}+)(\p{Uppercase})` | one match in 4 KB | 2.18 | 2.2 (3680 / 1653) | D |

The null arm (today's text twice) differs by 0.2 % at the median and 5 to 7 % at worst, over 78 cells.

### A. The byte loop of the window search: the SEARCH chosen, and gcc

`while (c < n && !(test)) c++;` followed by the near-miss step `c++`. The choice is LOCATE's row `cover` (`cover_conj[]`, src/gen/known.c), which asks no price; the kit writes the loop.

| one change | `\b(\d{4})\b`, no match | `([^a-z ])`, no match | `([.!?])\s`, one match | `([.!?])\s`, no match |
|---|---|---|---|---|
| today | 797 | 750 | 40.6 | 773 to 819 |
| on | 2442 | 1394 | 59.6 | 1294 |
| on, an empty asm after the loop | 966 | | | |
| on, the loop in its own always-inline function | **792** | 1394 | **39.4** | 930 |
| on, the test read from a table | | **748** | 53.5 | 1122 |

- `\b(\d{4})\b` is only [WALK-APART]: gcc joins the loop's step with the near-miss step. Confirmed.
- `([^a-z ])` is the four compares, nothing else. The table row lands from SIX written compares, so this pattern is not repaired by anything planned.
- **Count:** 10 of the 522 have such a loop: 2 with two compares, 4 with four, 2 with seven, 2 with 32. The last four get the table; the two with 32 lose most today (2.5 on no match).
- **Elsewhere today:** yes, the same patterns under `--no-captures`.

### B. Start and end stored as one 16-byte value: gcc, on the step AFTER the search

    capture_spans[0][0] = start; capture_spans[0][1] = end;         group 0
    capture_spans[1][0] = start; capture_spans[1][1] = end;         group 1, the same place

    movq %rdx,%xmm0; movq %rax,%xmm1; punpcklqdq %xmm1,%xmm0; movups %xmm0,(%r8); movups %xmm0,16(%r8)

With only group 0 gcc writes two plain stores. With a second equal pair it joins them. The next search starts at the end just stored, so every match waits for the join, the store and the reload.

| find-all | today | on | on, single stores | no captures | no captures, joined by hand |
|---|---|---|---|---|---|
| `(\bfoo\b)` | 16313 | 7515 | 5266 | 5186 | 6848 |
| `(a(b(c)d)e)` | 10584 | 5054 | 3680 | 3614 | 4627 |
| `([^a-z ])` | 11678 | 7660 | 5238 | 4785 | 7637 |
| `\b(cat\|dog)\b` | 9757 | 10186 | 8884 | 8713 | 10039 |
| `(dog\|cat\|bird\|fish)` | 13451 | 14571 | 13267 | 13177 | 14179 |
| `(ab\|cd)(ef\|gh)` | 12461 | 13331 | 11732 | 11697 | 13346 |

- "Single stores" is `-fno-tree-slp-vectorize`; in the search function only the stores (and register names) differ (`samecode.py`). Joining by hand in the no-captures artifact brings the loss back: tested both ways. A single search shows nothing, because nothing waits.
- **The generated iterator pays it too**, and more: `(dog|cat|bird|fish)` 14472 to 7549. `<p>__step` reads the end back from `c[0][1]` instead of keeping it.
- **gcc -O2 and -O3 do it; -O1, -Os and clang -O2 do not** (tried on one to three patterns).
- **Who decides:** `pcrec_emit_dfa_success` (src/gen/emit_dfa.c), through `emit_group0` and `emit_fixed_group_fill`. One class, one writer. An empty asm between the two is NOT the repair: it works on the window searches and not where the start is `end - width` (`sep` arm).
- **Count:** 232 of 522.
- **Elsewhere today:** yes, weaker. Today's artifact built with single stores is 8 to 11 % faster on `(\d+)-x` and `\b(\d{4})\b` find-all, equal on most.

### C. The start state after a lookbehind: the STEP after the search

`((?<=foo)bar)`: the skip finds `b`, compares `bar` and the three bytes before it. Then

    unsigned forward_prime_row = on_prime_fwd(subject, subject_length, handoff_position);      three bytes read again, one table step each
    forward_state = ..on_forward_primed_seed_state[forward_prime_row * 6 + class of the byte before]

Each load waits for the one before. Today's search starts in a constant state and leaves the lookbehind to the VM.

| find-all | today | on | on, start state constant | and single stores |
|---|---|---|---|---|
| `((?<=foo)bar)` | 6789 | 10363 | 7617 | **6834** |
| `((?<=abc)z)` | 7709 | 12523 | 8978 | **7764** |

The two causes explain the whole loss. On other texts the same patterns win (no match 0.79 and 0.42).

- **Who decides:** NEXT's row `handoff` (`pf_handoff_applies`) chooses the skip; the primed start is written at every entry whatever the skip has proved (`seed_cell_expr`, src/gen/emit_dfa.c).
- **Count:** 12 patterns have the primed start after such a skip; in 8 the skip compares bytes behind.
- **Elsewhere today:** yes, `(?<=foo)bar` without captures costs the same (9307).

### D. A landmark inside a group is not seen: the SEARCH chosen

`(\p{Lowercase}+)(\p{Uppercase})` without captures walks back from the uppercase letter. With groups the letter is a group node, and `pcrec_lmwalk`'s candidate loop takes only a bare class (`if (st.el[at]->k != A_CLASS) continue;`, src/gen/lmwalk.c). Checked twice: the no-captures search with the groups filled in runs at 1650; and `(\p{Lowercase}+)\p{Uppercase}` gets the landmark walk. No loss against today. **Count:** 3.

### E. Small ones

| pattern | text | on / today | cause, checked | count |
|---|---|---|---|---|
| `(b\|c)`, `([+-])\d` | find-all, matches or near misses every few bytes | 1.50, 1.21 | two `memchr` streams, called per stop; a plain loop gives 8065 for 17831 and 2597 for 8374. On prose they win: `([+-])\d` 0.21 in the 27 Dec table | 13 |
| `(cat\|dog)(s\|es)` | find-all | 1.12 | gcc turns "go back 4 from the `s`, else stay" into a conditional move, so the scan waits for `memchr`; with a branch 14380 (today 15334) | 41 have the text, this one loses over 10 % |
| `(\d+)-x` | no match | 1.10 | a reverse table step at each `x`, where one compare with `-` would do: 61.6 | 10 have the landmark walk |
| `(a\|bc\|de)[a-z]{8}.q` | no match | 1.09, 15 ns | the "enough bytes left" test in the loop; without it 159 (today 159) | not counted |
| `((?:a\|aq)(?:xy){0,4}q)` | no match | 1.11, 17 ns | **not found**: neither the length test nor the branch moves it | not counted |

## What switch-on needs

| loss | proposal | why |
|---|---|---|
| B, joined stores | **repair first** | nearly half the splitting patterns, one writer. By itself it takes the find-all losses over 10 % from 13 to 7 |
| C, lookbehind start | **repair first**, else leave out | 1.5 to 1.9, over the owner's "no kind of use gets slower". Where the skip has compared every byte the lookbehind asks, the start is a constant |
| A, `\b(\d{4})\b`, `([.!?])\s` | **wait for D240's function** | it brings them level or near it. gcc -O2 only; check again on the kit's text |
| A, seven compares and more | wait for the table row (R-62) | 4 patterns |
| A, three to five compares | **the owner accepts, or it blocks** | 1.85 on no match for `([^a-z ])`, 0.66 on find-all. The frozen rule put the table at six, so nothing planned repairs it |
| D, landmark in a group | later | no loss against today |
| E | accept | dense texts of one or two bytes, or 6 to 17 ns in 4 KB |

- **What is left on find-all over 10 % after B:** three lookbehind patterns (C), `(b|c)` and `([+-])\d`, `(cat|dog)(s|es)`, and `(?m)^(a|b)$`, whose null arm is itself off by 14 %.
- **If C is not repaired,** the leave-out condition reads the scan's machine: "its start state depends on bytes before the start" (`pcrec_dfa_primed`). It names no method. It costs those 12 patterns their gains on other texts.
- **No condition is proposed for A:** what separates a slow loop from a fast one is how it is written, which D234 says not to ask.
- **The 72-pattern timing night** (design section 6) should come after B and C: its rule sends every pattern over 1.2 to the owner, and both would.

## For the owner

You asked why some patterns get slower when the captures no longer need the slower engine. We read the generated code and changed one thing at a time until each loss went away.

**In general it is a gain.** Over all the test patterns that change, finding every match takes about 0.7 of today's time and searching a text without a match about 0.8. More than a tenth slower are 13 of 297 patterns when finding every match, and 8 of 300 when there is none.

**One of the reported losses was not real.** `\b(cat|dog)\b` was slower only because of where the program happened to sit in memory.

**The real ones have three reasons.**

1. **Writing down the answer.** When a group covers the same text as the whole match, as in `(dog|cat|bird|fish)`, the C compiler packs "start" and "end" together and stores them in one go. The next search needs the end, and has to wait until it is unpacked. It costs one to two nanoseconds a match, in nearly half of these patterns. We can write the answer so that this does not happen.
2. **Looking behind twice.** For `((?<=foo)bar)` the search checks for `foobar` in one go, and then reads `foo` again to work out where it stands. It already knows. Leaving out the second look, with the first repair, makes the pattern as fast as today; now it takes one and a half times as long.
3. **Stepping over bytes that cannot match.** `\b(\d{4})\b` takes three times as long as today on text without a match, because the C compiler merges two steps that should stay apart. The change you approved, giving that loop its own function, repairs it.

**What stays slower after all that:** `([^a-z ])`, "anything but a small letter or a space", at almost twice today's time on a text that has none. The table you approved for such loops starts at six comparisons, by the timing rule we froze beforehand, and this one has four. When matches are plentiful the same pattern takes two thirds of today's time.

A few patterns such as `(b|c)` stay up to one and a half times slower on texts made of almost nothing but matches. The same method makes `([+-])\d` about five times faster on ordinary text.

**What I would do:** make the first two repairs, wait for the loop's own function, then run the timing night. The one thing to decide is whether the `([^a-z ])` case is acceptable.

## Decisions

- **Mine:** I added an iterator text and nine patterns the brief does not name (three alternations, six from the wide run); each stands with its figure.
- **Mine:** "real" means the mean over 48 layouts, against a null arm of the same text.
- **For main:** B and C are repairs of losses the switch-on would cause. Whether the hold on new optimizations lets them through is not mine to say.
- **For main:** the plan's note that the byte-loop losses are covered holds for `\b(\d{4})\b` only through D240, and not at all for `([^a-z ])`.
- **Patterns shown that no `.rxt` holds as a whole line:** `([.!?])\s`, `(\p{Lowercase}+)\p{Uppercase}`, `[^a-z ]` (quoted as a set only).

## Checks run

| check | result |
|---|---|
| premise | the lever stamps `RX_VM_SEARCH "dfa"` on `([^a-z ])` and on the other 17 patterns timed; the nine artifacts of the brief are byte-equal to those of the 27 Dec test |
| answers | every arm, every text, each match and group equal to libpcre2 (`drv.c`); iterator: equal sums of the spans |
| wide run | 452 byte patterns, 8 layouts, 0 failed runs, equal sums; 300 have a no-match cell, 297 a find-all cell |
| counts | `scripts/boxlock run -- python3 -B docs/dev/lanes/capwhy_evidence/census.py`: 7,265 corpus patterns, 522 split |

- **Not tested:** any processor but this Zen 4, clang's speed, utf8 in the timings.
- **Method:** pads and drawn link and call order as in caretwhy's `null2.py`; one shared call loop for all arms; address randomisation off.
- **Instruments:** `capwhy_evidence/`: `lay.py` (every arm, `lay_48.txt`), `wide.py` (`wide.txt`), `census.py` (`census.txt`, `census.tsv`), `samecode.py`, `drv.c`. `lay.py` and `wide.py` read their 4 KB texts from `/var/tmp/pcrec-pcrec/scratch/mgr/capspeed/w`.

## State at handoff

- Rulings file: empty at every reading, no entry applied.
- Owed: nothing. No job queued, no process running, no borrowed tree.
- Scratch `/var/tmp/pcrec-pcrec/scratch/capwhy` can go; keep `scratch/mgr/capspeed/w`, the texts.
