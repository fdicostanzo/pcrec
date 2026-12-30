# r67time: the reading rule for the kit's one-loop text (R-67; FROZEN before any pattern of the list was timed)

**AMENDED by main, 2026-12-30 about 11:30, before any time was read on any arm (the kit's review r425, LOOP-7):** R-67 leaves the
table walks as they are (today's table loop already takes one jump a byte), so the `table` stratum is no longer judged. It stays in
the list as a second null beside `five`: N's text for its rows equals O's, and a row that moved is a finding to main before the run.
Only stratum `c` decides. Where the page below says otherwise about `table`, this paragraph wins. The list file is unchanged.

Written 2026-12-30 by lane r67list, which did not build the loop. SEEN before it: loopwhy's results (a hand-made form on other
patterns) and the kit design's static counts (`docs/design/memfn/walk_loop.md` rev 1 on `lane/memfn-r67`). NOT seen: any time or
any instruction or jump count of the kit's text, or of any arm on any pattern below. The model is `loopwhy_rule.md` part 2,
second rule. A failed mark is a verdict.

## Under test
The default text of the kit's R-67 branch, compiled by gcc: the window search's byte walk as one loop.
**gcc 15.2 -O2 on the Linux dev box decides.** clang must have machine code equal to today's and is not timed.

## Population (frozen)
`r67list_evidence/fresh3.tsv`, 190 patterns, columns `id src cmps pattern_esc args stratum freq share`. `args` is `-` (default
flags) or `--no-captures`; each row is built `pcrec -p rx --features all ARGS`.

| stratum | patterns | judged |
|---|---:|---|
| `c1` `c2` `c3` `c4` (1 to 4 written compares) | 30 each, 120 | together, as `c` |
| `table` (6 or more written compares; the walk reads a table) | 60 | never (AMENDED): its text should not move |
| `five` | 10 | never; their text should not move (a second null) |

Classes were read from the emitted text of the pcrec of commit `dec1063a3`. A row whose class differs in the build timed stays,
is judged in the stratum listed, and is named. **No pattern leaves the list and no cell is excluded after any time is read.**

## Arms
- **O**: today's loop: pcrec built from the merge base of the kit's branch with main (main without the branch).
- **N**: the kit's branch, its default.
- **O2**: O built again. The null.

O and N differ only by R-67's commits (R-68's limits are not in N).

## Before the timing (no time is read)
For every row: O's artifact holds one byte walk loop; N's holds `_WL(` (`c`) or compiles to O's machine code (`table`, `five`);
clang -O2 and -O3 give equal object code for O and N. A row that fails is a finding to main before the run; the list does not change.

## Placements, rounds, figure (loopwhy's)
Four code placements each (16-byte steps), 16 rounds (four a placement), one process on one core, the first arm rotating
(`loopwhy_evidence/ptime.py`). A cell is (pattern, text, arm). Its figure: for each placement the lowest of its rounds, then the
mean of the four.

## Texts
- **Natural** (`prose log source records`, plus `short`): `r67list_evidence/texts3.py REPO DIR` at the pinned commit; its hashes are
  `texts3.sha256`. New stretches, neither u2time's nor loopwhy's.
- **Made** (`none late dense near freq`): the timing bundle's own maker, `u2time_bundle.py` `made()` (`lane/u2time-x86`, git blob
  `782e6176f1fd`), from O's walk (the `--memfn=no-walk-vector` spelling). A text a pattern cannot have is missing and is not replaced;
  the verdict prints the cell count of each text.
- `late` is one match behind 4 KB of non-matching text; `dense` is matches one after another.

## Null
Per judged stratum: the 95th percentile over its cells of how far O2 is from O. Over 3 %: that stratum is VOID and the whole run is
repeated unchanged. VOID is not FAILS. A FAILS is never re-run.

**An undecided cell** is one whose null pair is apart by more than 3 % (|log(O2/O)| > log 1.03). The label changes no mark: the cell
is counted like any other, and the listing and a total say how many there are.

## Marks (word for word loopwhy's; stratum `c`)
1. mean over patterns, N against O: no text above 1.00;
2. natural texts together at most 0.92, `none` at most 0.90;
3. natural cells above 1.10 of O: at most 2 %; made cells above 1.10: at most 5 %.

Natural = `prose log source records`; made = `none late dense near freq`; `short` is reported (median cycles a call), never judged.
All marks hold, or the stratum FAILS. No exception is picked from the run.

## Reported, never judged
**Main ruled (2026-12-30, before any time was read): every loopwhy text stays judged, `dense` and `late` included; none is report-only.**
Reported beside the verdict: the `five` stratum, short calls, undecided cells.

**Every cell over 1.10** is listed with its cycles for 4 KB before (O) and after (N), O2's figure, the range of the O and O2
placements, and `UNDECIDED` where it applies; each stratum also prints its mean cycles for 4 KB per text, O, N, O2. A loss goes to
the owner only with its exact cause read from the emitted code (D233).

## What the outcomes do
`c` HOLDS: the kit's row as designed, 1 to 4 compares. `c` FAILS: no row; today's loop stays.

Different matches between arms fail it, whatever the times. The `cover` cells are the switch's own run and rule,
not R-67's.

## The program that reads it
`r67list_evidence/verdict3.py TIMES.out fresh3.tsv` (`--selftest`: 9 of 9). Its input is `ptime.py`'s line format with arms
`O N O2`. Its last line is `VERDICT c=..`. If it and this page disagree, this page wins and the difference goes to main.
