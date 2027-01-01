# The marks of unit C's timing run, committed before any cycle is read

The rule is `../onewriter2_evidence/VERDICT_RULE.md` with the exception D255 point 2 makes. New here: the text that is timed (this lane's compiler, not a trial), the seeds, the
new kinds of pattern. Nothing below changes after the run.

**What is timed.** `arms.py BASEDIR NEWDIR OUT`: every distinct pattern of `kinds.py` whose base artifact holds the walker. BASEDIR holds the compiler of main as merged into this lane,
NEWDIR the lane's own. Arms: `t` today's text, `u` the same again (the noise), `b` the new text as it is emitted. The search body stays out of line on a DFA artifact, and gcc may copy
the prefilter of a VM one; that is decided (design section 4) and not asked again.
**Texts** `M1 M L E T` and **a cell**: as in the older rule (`arms.py` draws the texts from the seeds `walkerc texts <run> <pattern>`, the placements from `walkerc <run> <pattern> <layout>`, run `A`);
the median over 10 placements of the lowest of 30 rounds of 200 microseconds. The band of a cell is the older rule's.

**GATE: asked of the corpus patterns. It passes if all of these hold.**
1. Cells better are at least 10 times cells worse, and the summed cycles (each cell capped at 200) are under today's.
2. By class: in no class of 20 cells or more, nor in any two classes together, is the median of b - t more than 0.5 cycles above the median of u - t, nor the median of (b - t) / t more than 2 %
   above that of (u - t) / t. The classes are the older rule's.
3. THE EXCEPTION (D255): the 13 cells named `VM13` in `../onewriter2_evidence/ana.py`, found by flags and pattern, may lose up to 1.5 cycles, median less the twin's, and have no percent mark.
   The other cells of their class (`kind=L short=1`) that lie on DFA artifacts are asked by the marks of 2, however few they are. That class as a whole is not asked. Fewer than 13 found is a
   failure, unless the cell is gone because its base artifact no longer holds the walker on the VM; each such cell is named.
4. A cell that is worse is timed again with 10 other placements (`time.py OUT CORE again B n:kind ..`). Worse again: its cause is read from the emitted C and shown by changing one
   thing (D233). A cause that is a class of patterns, and not a place in memory, is a failure.

**KINDS: the patterns of this lane beside the corpus** (`A&B`, `A&~B`, `\G` with both, groups at fixed places, moving groups, no groups, `\b`, counted repeats, utf8, `(*UCP)`, `\G` searched beyond the end (K290), the design's own,
tests/mixed). Asked by themselves, by the marks of 1, 2 and 4; each kind of pattern is a class too, of whatever size. Their short failing calls on VM artifacts (`L`, `t` at most 45 instructions)
are the shape D255 excepts on 13 corpus patterns: they are a class of their own with the limit of 3, and are left out of the others. A failure here does not fail the gate by itself: it is
reported with its cause, and the manager rules.

**Control.** `ana.py gate CELLS --selftest` plants 2 cycles on the 13, 1 cycle on the DFA cells of their class, and 10 % on the patterns where a state stays: each has to be refused.

---

## Added 2027-01-01 (lane walkerfix, review r453), before any cycle of unit C is read

Nothing above changes. The population gains two KINDS (`kinds.py`, from `../walkerfix_evidence/family.py`), asked by the marks of KINDS like the others:

- **word lists behind a free run** (F1): `^.*(?:w1|..|wN)`, `\G.*?(..)`, `^[a-z]*(..)$` at 8, 20 and 80 words, and the first at 20 words caseless. Ten patterns.
- **a loop with a kit matcher** (F2): `^(?:\w+ )+$` compiled at `--tune=-2` in both arms. One pattern.

**Their cells.** Beside `M1 M L E T` each has `W1` and `W2`: one call on one text of about 2,600 bytes. For a list: one made-up word again and again with no match, and prose with a word
of the list at its end. For the loop: `abcdefgh ` again and again, and prose in words.

**What a loss there means.** D255 accepted a lost range and the 13 short calls. It says nothing of word lists, and no exception covers them: a worse cell or a lost class
is a failure of KINDS, reported as cycles a byte and cycles a call, today and new, beside the range and gcc's time. It goes to the owner with those (F1 (b)); unit C does not land before
the answer. The lower instruction counts of the row `way` (`../walkerfix_report.md`) are not a verdict.
The loop's cell is noted (F2): a loss there is reported and, alone, holds nothing up, since that tune asks for size.

---

## 2027-01-01 (lane walkermerge), the base and the new compiler, before any cycle is read

Nothing above changes but the base's sha. BASEDIR is main `c51bc6c0a` (K290 and R-72 in it, abi 124); NEWDIR is lane/walkerc with its `src/` of `b7e608c35` (that main merged
into unit C, abi 125).
