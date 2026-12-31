# The marks of the one timing run, written before it (2026-12-30, r434 F13)

**What is timed.** The text of `trial.diff` at the commit of this file, over every distinct corpus pattern whose default artifact holds the walker (492).
Arms: `t` today's text; `u` the same again (the noise); `s` the new text; `n` the new text with the search body kept out of line, as today's is.
**Texts** (`pop.py`, seeds of run B): `M1` one matching record again and again; `M` up to 64 matching; `L` 64 that fail after three bytes or more; `E` 64 that fail within two;
`T` 200 joined as one text, find-all, only where the scan may start anywhere (`start_max` is the subject's length). A unit is one call (`T`: one text).
**A cell** is a pattern and a kind of text: the median over 10 placements in memory of the lowest of 30 rounds. The placements' seeds are new to this run.
Its band is the largest of 3 cycles, |u - t| in the cell, and t times the 95th percentile of |u - t| / t. Better or worse is outside the band.

**`s` passes if all of these hold.**
1. Cells better are at least 10 times cells worse, and the summed cycles (each cell capped at 200) are under today's.
2. By class: in no class of 20 cells or more is the median of s - t more than 0.5 cycles above the median of u - t, nor the median of (s - t) / t more than 2 % above
   that of (u - t) / t. The classes: kind of text; engine; one start (`zero`, `from`) or `any`; the widest stay 0, 1 to 9, 10 or more; most ways 0 to 2, 3, 4 to 5, 6 or more;
   states up to 3, 4 to 9, 10 or more; ends that depend on the next byte; short calls (`t` runs at most 45 instructions a call); and every two of these together.
3. A cell that is worse is timed again with 10 other placements. Worse again: its cause is read from the emitted C and shown by changing one thing. A cause that is a class
   of patterns, not a place in memory, stops the design.
Beside the verdict stand the cells where `s` runs more instructions than `t`, by class.
`ana.py --selftest` plants a loss of 10 % on a class; part 2 has to say no.

**Copying** (F11). On the patterns where `s` and `n` differ, for each engine by itself (`dfa`: the find body; `vm`: the prefilter): the body stays out of line if the
median of s - n is above +0.5 cycles; it is left free to be copied if that median is under -0.5; between the two, the smaller sum of object text decides.

**If `s` fails**, the lane reports that and changes nothing after the run.
