# r69time: the reading rule for the window search's one loop with its stop-path bound (R-69; FROZEN before any pattern of the list was timed)

**AMENDED by main, 2026-12-30 about 11:30, before any time was read on any arm (the kit's review r425, LOOP-7):** R-67 leaves the
table walks as they are (today's table loop already takes one jump a byte), so the `table` stratum is no longer judged. It stays in
the list as a second null beside `five`: N's text for its rows equals O's, and a row that moved is a finding to main before the run.
Only stratum `c` decides. Where the page below says otherwise about `table`, this paragraph wins. The list file is unchanged.

Written 2027-01-01 by lane r69list, which did not build the loop. SEEN before it: R-67's timing result (`r67time_result/`), r69why's
report and evidence, walk_bound.md revs 2 and 3, review r447 with its re-check (`fixind_rev2.md`). NOT seen: any time or
any instruction or jump count of R-69's text on any pattern of the list. The model is `loopwhy_rule.md` part 2,
second rule. A failed mark is a verdict.

## Under test
The default text of the kit's R-69 branch (`lane/memfn-r69`: R-67 re-based, `kit_compiler_block`, the mend), compiled by gcc: the window search's byte walk as one loop with its stop-path bound.
**gcc 15.2 -O2 on the Linux dev box decides.** clang must have machine code equal to today's and is not timed.

## Population (frozen)
`r69list_evidence/fresh69.tsv` (walk_bound.md rev 3 §3.2), N patterns (N = the row count of `fresh69.tsv`, printed by its draw; the table's counts below are the QUOTAS, and a stratum with fewer rows in `fresh69.tsv` is short: it is judged with the rows it has, `c` together), columns `id src cmps pattern_esc args stratum freq share d w bits`. `args` is `-` (default
flags) or `--no-captures`; each row is built `pcrec -p rx --features all ARGS`.

| stratum | patterns | judged |
|---|---:|---|
| `c1` `c2` `c3` `c4` (1 to 4 written compares) | 30 each, 120 | together, as `c` |
| `table` (6 or more written compares; the walk reads a table) | 60 | never (AMENDED): its text should not move |
| `five` | 10 | never; their text should not move (a second null) |

The draw (main's run, `r69list_evidence/draw.out`, `fresh69.tsv` sha256 93ad66e12b32d460eda4f015299bd605af34c22d070034bdfc73ff6771536445) picked N = 190 patterns: c1, c2, c3 and c4 30 each, `five` 10, `table` 60; no short stratum. Flags: default 95, `--no-captures` 95. Frequency: common 43, mid 67, rare 80. The former bit-test class: 32. Rows with d or w unread: 0. All 190 are made, none from the corpus. Classes were read from the emitted text of the pcrec of commit `c51bc6c0a27c`. A row whose class differs in the build timed stays,
is judged in the stratum listed, and is named. **No pattern leaves the list and no cell is excluded after any time is read.**

## Arms
- **O**: today's loop: pcrec built from the merge base of the kit's branch with main (main without the branch).
- **N**: the kit's branch, its default. ONE N arm: no T, no per-T arms.
- **O2**: O built again. The null.

O and N differ only by the lane's commits: R-67's re-based, `kit_compiler_block` and R-69's.

## Before the timing (no time is read)
For every row: O's artifact holds one byte walk loop; N's holds `_WL(` (`c`) or compiles to O's machine code (`table`, `five`);
clang -O2 and -O3 give equal object code for O and N. Compile only, also: the object check (walk_bound.md rev 3 §4.2) runs; the stop-path bound listing (§4.3) and the x86 jump listing (§4.4) are printed and committed. A row the object check fails is a finding to main before the run. Neither listing blocks the run: a row the stop-path listing reads MERGED or UNREAD is counted and named, and the run goes ahead. A row that fails is a finding to main before the run; the list does not change.

## Placements, rounds, figure (loopwhy's)
Four code placements each (16-byte steps), 16 rounds (four a placement), one process on one core, the first arm rotating
(`loopwhy_evidence/ptime.py`). A cell is (pattern, text, arm). Its figure: for each placement the lowest of its rounds, then the
mean of the four.

## Texts
- **Natural** (`prose log source records`, plus `short`): `r69list_evidence/texts69.py REPO DIR` at the pinned commit; its hashes are
  `texts69.sha256`. New stretches, neither u2time's nor loopwhy's nor R-67's. The `log` text is bytes 862144 to 1000000 of `apache_logs.txt`, 137,856 bytes, not 262,144 (main's ruling R-4 (a)): the one part of that 1 MB file that neither R-67's, u2time's nor loopwhy's log uses, and every longer stretch shares 4 KB blocks with one of them. It stays natural text, its patterns are fresh in any case, and every mark is a ratio of two programs on the same text. Every figure is cycles a BYTE (a 4 KB figure is 4096 times that); no figure compares cycles a call across texts of different length (`short` alone is a call figure, is never compared across texts, and holds 7,680 bytes because the log is shorter). The program repeats a text until MIN_NS of counted time, so the log takes about 1.9 times (262144/137856) the passes of the others for the same time; rounds, placements and MIN_NS are R-67's and do not change.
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
**Carried from R-67's rule (main's ruling of 2026-12-30, before any time was read, holds for R-69 unchanged): every loopwhy text stays judged, `dense` and `late` included; none is report-only.**
Reported beside the verdict: the `five` stratum, short calls, undecided cells. The w = d > 0 rows, the w > d rows (d = 0 and d > 0 apart), and R-67's former bit-test class (three or four compares within one 64-value span, by walk_bound.md rev 3 §3.2's definition) are each reported apart with their counts, never judged apart.

**Every cell over 1.10** is listed with its cycles for 4 KB before (O) and after (N), O2's figure, the range of the O and O2
placements, and `UNDECIDED` where it applies; each stratum also prints its mean cycles for 4 KB per text, O, N, O2. A loss goes to
the owner only with its exact cause read from the emitted code (D233). Every cell over 1.10, under HOLDS or FAILS, goes to main with D233's four parts: the emitted loop or instructions that cost more, the row that chose them, a check that changes one thing and moves the figure, and whether the same loss exists today on another route.

## What the outcomes do
`c` HOLDS: R-69 lands (walk_bound.md rev 3 §5, §6 in the landing merge; code critic round r448). `c` FAILS: no row; today's loop stays (walk_bound.md rev 3 §8).

Different matches between arms fail it, whatever the times. The `cover` cells are the switch's own run and rule,
not R-69's.

## The program that reads it
`r69list_evidence/verdict69.py TIMES.out fresh69.tsv` (`--selftest`: 9 of 9 plus one case per D8 class; the D8 report-apart lines read the `d`, `w` and `bits` columns written at draw time, never a time, never a build). Its input is `ptime.py`'s line format with arms
`O N O2`. Its last line is `VERDICT c=..`. If it and this page disagree, this page wins and the difference goes to main.
