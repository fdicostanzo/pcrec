# r69ztime: the reading rule for R-69's SECOND population, the w = d = 0 class (main's R-11; FROZEN before any pattern of the list was timed)

**Carried from the first rule (it holds here unchanged): AMENDED by main, 2026-12-30 about 11:30, before any time was read on any arm (the kit's review r425, LOOP-7):** R-67 leaves the
table walks as they are (today's table loop already takes one jump a byte), so the `table` stratum is no longer judged. It stays in
the list as a second null beside `five`: N's text for its rows equals O's, and a row that moved is a finding to main before the run.
Only stratum `c` decides. Where the page below says otherwise about `table`, this paragraph wins. The list file is unchanged.

Written 2027-01-01 by lane r69zero, which did not build the loop, from r69list's rule (`r69time_rule.md`, FROZEN) with the
differences this population needs and no others (`rule69z_gen.py` is the list; `diff r69time_rule.md r69ztime_rule.md`). SEEN
before it: everything r69list saw, r69shape's report and evidence (compile-only listings of job 105) and r69job's Mac validation
records. NOT seen: any time or any instruction or jump count of R-69's text on any pattern of either list (job 111 had not run).
One Mac smoke of the new driver printed a figure of O's text on one smoke pattern that is in neither list; no N text was run.
The pieces proof's BRANCH-MISS figures (three rows, arms O and N, quoted in main's R-13 and R-14) were read; they are counts of
wrong guesses on the short text, not times, and nothing of this rule moved after them except as R-13 and R-14 rule.
**Why a second population (R-11):** 280 of the 365 covered census sites are w = d = 0, and no pattern of the first draw is (its
shapes all have two positions or more). R-69 changes the hot loop there too. So the class gets its own draw, rule and verdict;
R-69 lands only when BOTH verdicts hold, and if only one holds it goes back to main (no automatic narrowing to one class). The model is `loopwhy_rule.md` part 2,
second rule. A failed mark is a verdict.

## Under test
The default text of the kit's R-69 branch (`lane/memfn-r69`: R-67 re-based, `kit_compiler_block`, the mend), compiled by gcc: the window search's byte walk as one loop with its stop-path bound.
**gcc 15.2 -O2 on the Linux dev box decides.** clang must have machine code equal to today's and is not timed.

## Population (frozen)
`r69zero_evidence/fresh69z.tsv` (`fresh69z.py`: fresh69.py's code with the one-position shapes, a new seed and the class filter d = w = 0; its exclusions are fresh69.py's plus the first draw), N patterns (N = the row count of `fresh69z.tsv`, printed by its draw; the table's counts below are the QUOTAS, and a stratum with fewer rows in `fresh69z.tsv` is short: it is judged with the rows it has, `c` together), columns `id src cmps pattern_esc args stratum freq share d w bits wt`. Every row is w = d = 0 (d and w are both 0). `wt` is `one` when the window test is the text `(1)` (the stop byte IS the match) and `test` otherwise; each stratum is drawn half of each where it has both. `args` is `-` (default
flags) or `--no-captures`; each row is built `pcrec -p rx --features all ARGS`.

| stratum | patterns | judged |
|---|---:|---|
| `c1` `c2` `c3` `c4` (1 to 4 written compares) | 30 each, 120 | together, as `c` |
| `table` (6 or more written compares; the walk reads a table) | 60 | never (AMENDED): its text should not move |
| `five` | 10 | never; their text should not move (a second null) |

The draw (main's run on the Linux box, `r69zero_evidence/draw.out`, `fresh69z.tsv` sha256 cff0430e3d416857349dbfc558aa10432d5c75fb375e1cb47c0087ad52b3e3a3; `fresh69z.py` sha256 4df0a29e7879e7ddd71e9a17b53ca8ce8ac73066380b2214608b13b9432f1f32, with O's pcrec of job 104, `build-2e68a0b40/bO`) picked N = 133 patterns: c1, c2, c3 and c4 30 each, 15 `one` and 15 `test` in each; `five` 10 (5 and 5); `table` 3, all `test`. The `table` stratum is SHORT, 3 of its quota of 60: a table walk's loop text does not hold its table, so few of its loop texts are new; it is a null and is never judged. Flags: default 67, `--no-captures` 66. Frequency: common 37, mid 49, rare 47. The former bit-test class: 24. Every row reads d = 0 and w = 0 (the check re-read each one). All 133 are made, none from the corpus. `check`: CHECKZ PASS (`check.out`; every overlap 0, the plants caught, the first draw's g0000 planted and caught by pattern, loop text and stop set). Classes were read from the emitted text of the pcrec of commit `c51bc6c0a27c`. A row whose class differs in the build timed stays,
is judged in the stratum listed, and is named. **No pattern leaves the list and no cell is excluded after any time is read.**

## Arms
- **O**: today's loop: pcrec built from the merge base of the kit's branch with main (main without the branch).
- **N**: the kit's branch, its default. ONE N arm: no T, no per-T arms.
- **O2**: O built again. The null.

O and N differ only by the lane's commits: R-67's re-based, `kit_compiler_block` and R-69's. They are the first population's commits (O c51bc6c0a27c, N 2e68a0b40), built again by this population's build job.

## Before the timing (no time is read)
For every row: O's artifact holds one byte walk loop; N's holds `_WL(` (`c`) or compiles to O's machine code (`table`, `five`);
clang -O2 and -O3 give equal object code for O and N (the build job's census, r69ztime_prep.py). The object check (walk_bound.md rev 3 §4.2) and the two listings (§4.3, §4.4) are NOT run again for this population: job 105 ran them on the 606, whose 280 w = d = 0 rows are this class, and they block nothing. A row that fails is a finding to main before the run; the list does not change.

## Placements, rounds, figure (loopwhy's)
Four code placements each (16-byte steps), 16 rounds (four a placement), one process on one core, the first arm rotating
(`loopwhy_evidence/ptime.py`). A cell is (pattern, text, arm). Its figure: for each placement the lowest of its rounds, then the
mean of the four.

## Texts
- **Natural** (`prose log source records`, plus `short`): `r69zero_evidence/texts69z.py REPO DIR` at the pinned commit; its hashes are
  `texts69z.sha256`. Its four natural texts are texts69.py's byte for byte, the FIRST population's texts (`texts69z.py --check` shows their hashes equal `texts69.sha256`'s): main's R-11 item 3 keeps them ("natural texts of 128 KB or more, as now"); this population's patterns are fresh, and every mark is a ratio of two programs on the same text. New stretches, neither u2time's nor loopwhy's nor R-67's. The `log` text is bytes 862144 to 1000000 of `apache_logs.txt`, 137,856 bytes, not 262,144 (main's ruling R-4 (a)): the one part of that 1 MB file that neither R-67's, u2time's nor loopwhy's log uses, and every longer stretch shares 4 KB blocks with one of them. It stays natural text, its patterns are fresh in any case, and every mark is a ratio of two programs on the same text. Every figure is cycles a BYTE (a 4 KB figure is 4096 times that); no figure compares cycles a call across texts of different length (`short` alone is a call figure and is never compared across texts). The program repeats a text until MIN_NS of counted time, so the log takes about 1.9 times (262144/137856) the passes of the others for the same time; rounds, placements and MIN_NS are R-67's and do not change.
- **Short** (main's R-11 item 3; it REPLACES texts69.py's 7,680-byte `short`, whose 256 subjects were called again and again and can be learnt by the processor): 65,536 pieces of 8 to 40 bytes (main's R-14), 16,384 cut in turn from each natural text's SOURCE FILE, starting at the natural text's first byte and going on through the file, wrapping once (R-13: more of the same public texts, with no repeat), every piece different from every other, in ONE order shuffled by a fixed seed (random.Random(6911)), recorded in `short.order` (hashed in `texts69z.sha256`). The file is 1,652,830 bytes: OVER a 1 MB L2 cache, read in order, the same file in the same order for every arm (R-14). The driver (`r69z_drv.c` = u2time's with one change) calls the matcher once on each piece, the piece alone as the subject, in the file's order; a pass is the 65,536 calls, and the figure is cycles a call. For `short` the warm-up is ONE pass and each counted repetition is at least one whole pass (R-14). The driver change is checked by the arms' answers (different matches between arms fail it, below). `short` is JUDGED (below).
  **The pieces proof (main's R-12 R2, R-13, R-14), run before this rule was frozen:** `pieces_proof.sh` (main's runs on the Linux box) reads branch misses a call (a counter, never a time) in arms O and N on three rows of the list (z0000 the first c1 row, z0090 the first c4 row, z0031 the first c2 row whose `wt` is `test`). The first run (4,096 to 16,384 pieces) moved the number: misses were still rising at 16,384. The second (R-13; 4,096 to 65,536, K = the smallest within 5 % of 2K) ended `R69Z PIECES NONE`: z0031 and z0090 pass from 16,384 on (ratios 0.966 to 1.009), but z0000 (`(?s)[\x00-`]|\n`, a stop almost at once; the text with the fewest branches a call is learnt the longest) reads, arm O, 0.0001 / 0.0001 / 0.0002 / 0.607 / 0.829 misses a call at 4,096 / 8,192 / 16,384 / 32,768 / 65,536 (arm N alike). Main ruled (R-14): K = 65,536 for every row and arm, with no further search; no floor. Instead the build job PRINTS, for every row and arm, the misses a call at 32,768 and at 65,536 pieces (a listing, no cycles: `pieces.tsv`), and a row whose two figures are more than 5 % apart is NAMED "may be partly learnt" beside the verdict (`pieces_learnt.txt`). No row is dropped, and no mark changes.
- **Made** (`none late dense near freq`): the timing bundle's own maker, `u2time_bundle.py` `made()` (`lane/u2time-x86`, git blob
  `782e6176f1fd`), from O's walk (the `--memfn=no-walk-vector` spelling). A text a pattern cannot have is missing and is not replaced;
  the verdict prints the cell count of each text.
- `late` is one match behind 4 KB of non-matching text; `dense` is matches one after another.

## Null
Per judged stratum: the 95th percentile over its cells (`short` included) of how far O2 is from O. Over 3 %: that stratum is VOID and the whole run is
repeated unchanged. VOID is not FAILS. A FAILS is never re-run.

**An undecided cell** is one whose null pair is apart by more than 3 % (|log(O2/O)| > log 1.03). The label changes no mark: the cell
is counted like any other, and the listing and a total say how many there are.

## Marks (loopwhy's marks 1 and 3; stratum `c`)
1. mean over patterns, N against O: no text above 1.00 (`short` is a text here);
3. natural cells above 1.10 of O: at most 2 %; `short` cells above 1.10: at most 2 %, a line of its own, pooled with neither; made cells above 1.10: at most 5 %.

Mark 2 (natural texts together at most 0.92, `none` at most 0.90) is NOT a mark for this population (main's R-12 R4): it asks
for a gain, and main's R-11 item 4 asks whether N's loop is no slower than O's in the shape users get; marks 1 and 3 are that
test. Mark 2 is still COMPUTED AND PRINTED on its own line. If the class is level (marks 1 and 3 hold, mark 2 not met), the
landing says "no gain on find-first sites" in plain words. The numbers stay 1 and 3 so a reader of both verdicts compares like
with like.

Natural = `prose log source records`; made = `none late dense near freq`; `short` is judged by marks 1 and 3 as above, on its
own line in mark 3 (its median cycles a call is also printed).
All marks hold, or the stratum FAILS. No exception is picked from the run.

## Reported, never judged
**Carried from R-67's rule (main's ruling of 2026-12-30, before any time was read, holds for R-69 unchanged): every loopwhy text stays judged, `dense` and `late` included; none is report-only.**
Reported beside the verdict: the `five` stratum, undecided cells. The `one` and `test` rows (column `wt`), the rare, mid and common rows (column `freq`), and R-67's former bit-test class (three or four compares within one 64-value span, by walk_bound.md rev 3 §3.2's definition) are each reported apart with their counts, never judged apart. Rows the build job's pieces listing names "may be partly learnt" (R-14) are printed beside the verdict; they stay in the list and are judged like every row.

**Every cell over 1.10** is listed with its cycles for 4 KB (a call, for `short`) before (O) and after (N), O2's figure, the range of the O and O2
placements, and `UNDECIDED` where it applies; each stratum also prints its mean cycles for 4 KB per text, O, N, O2. A loss goes to
the owner only with its exact cause read from the emitted code (D233). Every cell over 1.10, under HOLDS or FAILS, goes to main with D233's four parts: the emitted loop or instructions that cost more, the row that chose them, a check that changes one thing and moves the figure, and whether the same loss exists today on another route.

## What the outcomes do
`c` HOLDS: this population's verdict holds. R-69 lands only when this verdict AND the first population's (`r69time_rule.md`, job 111) hold (R-11 item 2; walk_bound.md rev 3 §5, §6 in the landing merge; code critic round r448). `c` FAILS: R-69 goes back to main, whatever 111 says; there is no automatic narrowing to one class.

Different matches between arms fail it, whatever the times. The `cover` cells are the switch's own run and rule,
not R-69's.

## The program that reads it
`r69zero_evidence/verdict69z.py TIMES.out fresh69z.tsv` (verdict69.py with Z1 to Z3 of its header: `short` judged with its own mark-3 line, mark 2 printed and not judged, the report-apart lines read `freq bits wt`; `--selftest`: 13 of 13 plus 7 of 7 for the classes; the report-apart lines read columns written at draw time, never a time, never a build). Its input is `ptime.py`'s line format with arms
`O N O2`. Its last line is `VERDICT c=..`. If it and this page disagree, this page wins and the difference goes to main.
