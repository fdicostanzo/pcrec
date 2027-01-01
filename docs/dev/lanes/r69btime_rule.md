# r69btime: the reading rule for R-69 VERSION 2, both site classes in ONE population (main's r69bt_rulings.md item 4; FROZEN before any pattern of the list was timed)

**Carried from the first rule (it holds here unchanged): AMENDED by main, 2026-12-30 about 11:30, before any time was read on any arm (the kit's review r425, LOOP-7):** R-67 leaves the
table walks as they are (today's table loop already takes one jump a byte), so the `table` stratum is no longer judged. It stays in
the list as a second null beside `five`: N's text for its rows equals O's, and a row that moved is a finding to main before the run.
Only stratum `c` decides (here: `c.wd` and `c.z`). Where the page below says otherwise about `table`, this paragraph wins. The list file is unchanged.

Written 2027-01-01 by lane r69bt, which did not build the loop, from r69zero's rule (`r69ztime_rule.md`, FROZEN) with the
differences this version needs and no others (`rule69b_gen.py` is the list; `diff r69ztime_rule.md r69btime_rule.md`).
**SEEN before it (DISCLOSURE):** everything r69list and r69zero saw; job 111's VALID verdict (the first population, `FAILS`) and its
`times.out`; job 113's two VOID runs (`verdict.txt` and `times.out` of each); 113's `pieces.tsv` and `pieces_learnt.txt`; the
x86 listings of r69zwhy's command; r69zwhy's report and evidence. Those files hold CYCLES OF THE OLD POPULATIONS (fresh69.tsv's
and fresh69z.tsv's rows, arms O, N of lane/memfn-r69 and O2): they were read to design the null (the section "Placements,
rounds, figure"), and the null's figures below are of arms O and O2 only. ALSO SEEN, BY MAIN, before this rule's commit
(r69bt_rulings.md R-6): version 2's text (P2, 6def6554c) READ by listing on x86 over all three lists (fresh69 fail 0, ok 169,
unmatched 21; fresh69z fail 0, ok 111, unmatched 22; fresh69b fail 0, ok 232, unmatched 38), and P2 TIMED against O on
fresh69z's rows only (111 matched rows, the function padded at four offsets, cycles a byte on `none`, the mean of rows, alone
then after prose): END->BYTE 37 rows O 1.95, P2 1.28 (after prose 2.31 to 1.35; 33 faster, 0 slower by over 0.2); BOTH->BYTE
7 rows 2.36 to 1.22; BYTE->BYTE 39 rows 1.34 to 1.36 (2 slower by about 0.25); END->END 26 rows 2.05 to 2.04 (1 slower by 0.25,
z0033). Those rows are SEEN rows here, printed and never judged; the marks did not move for them. NOT seen by anyone: any
time of any row of `fresh69b.tsv` on any arm: the v2 draw was not timed before this rule's commit.
**Why a second version (the owner, R-0: "Go on trying a new thing with the loop. Time when available"):** R-69's first text
FAILED on its first population (111) and was VOID twice on its second (113). r69zwhy read the cause in the emitted loop: N's
gcc-only pointer loop placed the step after the test, so a "not a stop" exit took two jumps a byte where O takes one.
Version 2 is the kit branch's text at its frozen tip (P2: main's R-3 (a), its x86 listing passed the bar in R-6 1). Both site classes are timed in ONE job under this ONE rule, on a
FRESH draw that neither earlier population has shown (rulings item 4); the seen rows are timed beside it and PRINTED, never
judged. A failed mark is a verdict.

## Under test
The default text of the kit's R-69 VERSION 2 branch (`lane/memfn-r69b`, cut from `lane/memfn-r69` 9bfb41d76: R-67 re-based, `kit_compiler_block`, the mend, then version 2's commits), at its FROZEN tip (the jobs' N_SHA), compiled by gcc: the window search's byte walk as the kit's branch writes it there (main's R-3 (a): P2, the `#else` walk where the window test is `(1)`, is KEPT; no mend for w > d for now, so a `wd` row's loop may be today's R-69 loop). Its listing bar (rulings item 2: no row takes more taken jumps a byte in N than in O; the `wt test` rows keep the single back edge; gcc 15.2 x86 and gcc arm64, every row of both earlier populations) is main's, read BEFORE any time; it is not this page's and no time reads it.
**gcc 15.2 -O2 on the Linux dev box decides.** clang must have machine code equal to today's and is not timed.

## Population (frozen)
`r69bt_evidence/timed69b.tsv` (`mklist69b.py`): the FRESH rows of `r69bt_evidence/fresh69b.tsv` (`fresh69b.py`: fresh69.py's and fresh69z.py's code, BOTH draws' shapes for every class, a new seed, the class filter below; its exclusions are fresh69z.py's plus the second draw, by pattern, loop text and stop set), column 14 `fresh`, and the SEEN rows (every row of `r69list_evidence/fresh69.tsv` and `r69zero_evidence/fresh69z.tsv`), column 14 `seen`. Columns `id src cmps pattern_esc args stratum freq share d w bits wt cls set`. Column `cls` is the site class, read from O's old text at draw time: `z` when d = w = 0 (the second population's class) and `wd` when w > d (the first's). `wt` is `one` when the window test is the text `(1)` and `test` otherwise; each z stratum is drawn half of each where it has both. The table's counts below are the QUOTAS a class; a stratum with fewer rows is short: it is judged with the rows it has. `args` is `-` (default flags) or `--no-captures`; each row is built `pcrec -p rx --features all ARGS`.

| stratum | patterns | judged |
|---|---:|---|
| `c1` `c2` `c3` `c4` (1 to 4 written compares) | 30 each, 120 a class | a class together: `c.wd` and `c.z`, each judged on its own |
| `table` (6 or more written compares; the walk reads a table) | 10 a class | never (AMENDED): its text should not move |
| `five` | 10 a class | never; their text should not move (a second null) |
| the SEEN rows (fresh69.tsv 190, fresh69z.tsv 133) | 323 | never: PRINTED in their own block, in no null |

The draw (main's run on the Linux box, commit fc8b8be6c: `r69bt_evidence/draw.out`, `check.out`; `fresh69b.tsv` sha256 fc6e8b9b32474defd35ff9694ab66aefbe550262d2cbc9b5df0e93515aaf338e; `fresh69b.py` sha256 9c7da30eb0e410120b3a79f0cad6ffba39bbf8403d688e180f206b5029fb945d, with O's pcrec of job 104, `build-2e68a0b40/bO`, sha256 6ba9d024...) picked 270 FRESH patterns from 14,064 candidates with a new loop text and a new stop set: class `wd` 140 (c1, c2, c3 and c4 30 each, `five` 10, `table` 10; d, w: (0, 1) 43, (0, 2) 49, (0, 3) 26, (0, 5) 6, (0, 6) 3, (1, 2) 10, (2, 3) 3), class `z` 130 (c1 to c4 30 each, 15 `one` and 15 `test` in each; `five` 10, 5 and 5; `table` 0: SHORT, no z table walk had a new loop text, as the second draw found 3 of 60). Flags: default 135, `--no-captures` 135. Frequency: common 74, mid 85, rare 111. The former bit-test class: 48. All 270 are made, none from the corpus. `check`: CHECKB PASS (every overlap 0 over 16 lists, both earlier draws' lists `r69` and `r69z` included; the plants caught; the class, d, w and wt of all 270 re-read; fresh69.tsv's g0000 and fresh69z.tsv's z0000 planted and each caught by pattern, loop text and stop set). `timed69b.tsv` (`mklist69b.py`, sha256 b157d1a81e1b4bc0b72ecc33b235f6afe8dc974d0d41eecf7108c88b8ae67644) holds the 270 fresh rows and the 323 seen rows, 593 in all; 240 rows are judged (`c.wd` 120, `c.z` 120). Classes were read from the emitted text of the pcrec of commit `c51bc6c0a27c`. A row whose class differs in the build timed stays,
is judged in the stratum listed, and is named. **No pattern leaves the list and no cell is excluded after any time is read.**

## Arms
- **O**: today's loop: pcrec built from c51bc6c0a27c, main without the kit's branch (both earlier populations' O; the jobs check it is an ancestor of N).
- **N**: the kit's R-69 version 2 branch at its frozen tip, its default. ONE N arm: no T, no per-T arms.
- **O2**: O built again. The null.

O and N differ only by the kit's commits: R-67's re-based, `kit_compiler_block`, R-69's and version 2's (the build job's dry run prints the code diff).

## Before the timing (no time is read)
For every row: O's artifact holds one byte walk loop; N's holds `_WL(` (`c`) or compiles to O's machine code (`table`, `five`);
clang -O2 and -O3 give equal object code for O and N (the build job's census, r69ztime_prep.py). The object check (walk_bound.md rev 3 §4.2) and the two listings (§4.3, §4.4) are not run by these jobs: the listing bar of rulings item 2 is main's, read before any time. A row that fails is a finding to main before the run; the list does not change.

## Placements, rounds, figure (the null that can hold: rulings item 4)
Four code placements each (16-byte steps), 16 rounds (four a placement), one process on one core, the first arm rotating (`tests/memfn/timing/r67time_ptime.py`, R-67's timer, unchanged). **The placements are made RIGHT BEFORE the search functions** (main's R-3 (b)): each arm's text is compiled once to gcc's `.s`, and `r69bt_evidence/place69b.py pad Z` puts `.p2align 6` and `.skip Z` before the first of `rx__search` and `rx_search` (the earlier jobs padded the top of the file, where a later `.p2align 6` in N's assembly took the padding up and held N's loop at ONE offset in all four placements, main's R-3 2). The build job PROVES, before any cycle (`place69b.py prove`, the step `place`), for every row and arm, and for the ONE function that holds the walk only (rx__search when gcc keeps it apart, else rx_search; main's R-6 4: the other one's start and loops are PRINTED, never judged): no alignment above 16 bytes from the padding to the end of that function outside its body; each object's `.text` section aligned to 64 or more (main's R-4); that function starting at four offsets 16 apart; and every byte loop read in it taking four head offsets too. A row or arm that fails stops the build (no manifest, so no timing). An alignment above 16 INSIDE that function pins the loop whatever the padding, a real property of the text (R-4): such a row is TEXT-PINNED, counted apart per arm and printed, and is not a failure. The number of (row, placement) cells whose byte loop crosses a 64-byte line is PRINTED per arm beside the verdict (R-3 (c)); it is not equal between arms by construction and judges nothing. A cell is (pattern, text, arm). **Its figure: for each placement the MEDIAN of its four rounds (the mean of the middle two), then the mean of the four placements.** O, N and O2 get the same figure; every mark, the null and the undecided label read it. WHY (the brief's item 2, read from the void runs' arms O and O2 only, never N: `r69bt_evidence/null_choice.txt`, `nullalt.py`): the cells that split the null are split by the PROCESS, not by the placement. In 63 of the 65 cells (113, first run), 62 of 63 (second run) and 50 of 50 (111) whose O and O2 figures were more than 3 % apart, the four rounds of ONE placement of ONE build fall in two levels, often a whole cycle a byte apart (2.01 against 3.01 cycles a byte: 8,219 against 12,311 cycles for 4 KB), while the same cell's other placements agree between O and O2. The lowest of four rounds keeps whichever process was lucky, and one lucky round moves a quarter of the mean; the median keeps the level most of the processes reach. On the same data the median figure gives a null 95th percentile of 1.55 % and 1.65 % (113's two runs, short included; 35 and 37 of 1,084 cells undecided) and 1.09 % (111, short left out as its rule did; 18 of 1,067 undecided), against 3.97 %, 3.87 % and 2.68 % for the lowest (the verdicts' own 4.0 %, 3.9 % and 2.7 %). A control: the mean of all 16 rounds gives 5.1 %, 5.1 % and 2.5 %, so it is not any central figure that holds but the median of a placement's rounds. More placements were not taken: the split is inside one placement, and more placements in the same 16 rounds leave fewer rounds a placement for the median. This figure was chosen after reading those three runs, 111 and 113, O against O2 only (a DISCLOSURE, above); the v2 draw was not timed, on any arm, before this rule's commit. Main ACCEPTED it (r69bt_rulings.md R-5; main's own recomputation from the raw times, over all cells: 1.82 / 1.63 / 1.61 %, against 3.89 / 3.38 / 2.38 % for the lowest).
**Printed beside it, never judged (main's R-5 conditions):** (1) TODAY'S figure (per placement the lowest round, then the mean) for every stratum and class: its null, N/O per text, marks, and the result it would give; when the two figures give a class different results, that class's VERDICT line says so in its comment, and the NEW figure decides. (2) PER ARM, in each unit: the share of (cell, placement) whose four rounds fall in TWO LEVELS (the highest over the lowest above 1.10), and of those placements' rounds the share at the UPPER level. If N sits at the slow level clearly more often than O, that is a real cost a median of four can hide, and main reads it before any landing.

## Texts
- **Natural** (`prose log source records`, plus `short`): `r69zero_evidence/texts69z.py REPO DIR` at the pinned commit; its hashes are
  `texts69z.sha256`. Its four natural texts are texts69.py's byte for byte, the FIRST population's texts (`texts69z.py --check` shows their hashes equal `texts69.sha256`'s): main's R-11 item 3 keeps them ("natural texts of 128 KB or more, as now"); this population's patterns are fresh, and every mark is a ratio of two programs on the same text. R-69 version 2 reads texts69z.py's texts UNCHANGED (from r69zero's commit 4cf7165ee): the natural texts, `short` at 65,536 pieces (its default) and the made texts. New stretches, neither u2time's nor loopwhy's nor R-67's. The `log` text is bytes 862144 to 1000000 of `apache_logs.txt`, 137,856 bytes, not 262,144 (main's ruling R-4 (a)): the one part of that 1 MB file that neither R-67's, u2time's nor loopwhy's log uses, and every longer stretch shares 4 KB blocks with one of them. It stays natural text, its patterns are fresh in any case, and every mark is a ratio of two programs on the same text. Every figure is cycles a BYTE (a 4 KB figure is 4096 times that); no figure compares cycles a call across texts of different length (`short` alone is a call figure and is never compared across texts). The program repeats a text until MIN_NS of counted time, so the log takes about 1.9 times (262144/137856) the passes of the others for the same time; rounds, placements and MIN_NS are R-67's and do not change.
- **Short** (main's R-11 item 3; it REPLACES texts69.py's 7,680-byte `short`, whose 256 subjects were called again and again and can be learnt by the processor): 65,536 pieces of 8 to 40 bytes (main's R-14), 16,384 cut in turn from each natural text's SOURCE FILE, starting at the natural text's first byte and going on through the file, wrapping once (R-13: more of the same public texts, with no repeat), every piece different from every other, in ONE order shuffled by a fixed seed (random.Random(6911)), recorded in `short.order` (hashed in `texts69z.sha256`). The file is 1,652,830 bytes: OVER a 1 MB L2 cache, read in order, the same file in the same order for every arm (R-14). The driver (`r69z_drv.c` = u2time's with one change) calls the matcher once on each piece, the piece alone as the subject, in the file's order; a pass is the 65,536 calls, and the figure is cycles a call. For `short` the warm-up is ONE pass and each counted repetition is at least one whole pass (R-14). The driver change is checked by the arms' answers (different matches between arms fail it, below). `short` is JUDGED (below).
  **The pieces proof (main's R-12 R2, R-13, R-14), run before this rule was frozen:** `pieces_proof.sh` (main's runs on the Linux box) reads branch misses a call (a counter, never a time) in arms O and N on three rows of the list (z0000 the first c1 row, z0090 the first c4 row, z0031 the first c2 row whose `wt` is `test`). The first run (4,096 to 16,384 pieces) moved the number: misses were still rising at 16,384. The second (R-13; 4,096 to 65,536, K = the smallest within 5 % of 2K) ended `R69Z PIECES NONE`: z0031 and z0090 pass from 16,384 on (ratios 0.966 to 1.009), but z0000 (`(?s)[\x00-`]|\n`, a stop almost at once; the text with the fewest branches a call is learnt the longest) reads, arm O, 0.0001 / 0.0001 / 0.0002 / 0.607 / 0.829 misses a call at 4,096 / 8,192 / 16,384 / 32,768 / 65,536 (arm N alike). Main ruled (R-14): K = 65,536 for every row and arm, with no further search; no floor. Instead the build job PRINTS, for every row and arm, the misses a call at 32,768 and at 65,536 pieces (a listing, no cycles: `pieces.tsv`), and a row whose two figures are more than 5 % apart is NAMED "may be partly learnt" beside the verdict (`pieces_learnt.txt`). No row is dropped, and no mark changes.
- **Made** (`none late dense near freq`): the timing bundle's own maker, `u2time_bundle.py` `made()` (`lane/u2time-x86`, git blob
  `782e6176f1fd`), from O's walk (the `--memfn=no-walk-vector` spelling). A text a pattern cannot have is missing and is not replaced;
  the verdict prints the cell count of each text.
- `late` is one match behind 4 KB of non-matching text; `dense` is matches one after another.

## Null
Per judged unit (`c.wd`, `c.z`): the 95th percentile over its cells (`short` included) of how far O2 is from O, each cell's O and O2 read by the figure above. Over 3 %: that unit is VOID; if no unit FAILS, the whole run is
repeated unchanged. VOID is not FAILS. A FAILS is never re-run.

**An undecided cell** is one whose null pair is apart by more than 3 % (|log(O2/O)| > log 1.03). The label changes no mark: the cell
is counted like any other, and the listing and a total say how many there are.

## Marks (loopwhy's marks 1 and 3; each judged unit, `c.wd` and `c.z`, on its own)
1. mean over patterns, N against O: no text above 1.00 (`short` is a text here);
3. natural cells above 1.10 of O: at most 2 %; `short` cells above 1.10: at most 2 %, a line of its own, pooled with neither; made cells above 1.10: at most 5 %.

Mark 2 (natural texts together at most 0.92, `none` at most 0.90) is NOT a mark (main's R-12 R4, carried to both classes): it asks
for a gain, and main's R-11 item 4 asks whether N's loop is no slower than O's in the shape users get; marks 1 and 3 are that
test. Mark 2 is still COMPUTED AND PRINTED on its own line. If the class is level (marks 1 and 3 hold, mark 2 not met), the
landing says "no gain on find-first sites" in plain words. The numbers stay 1 and 3 so a reader of both verdicts compares like
with like.

Natural = `prose log source records`; made = `none late dense near freq`; `short` is judged by marks 1 and 3 as above, on its
own line in mark 3 (its median cycles a call is also printed).
All marks hold, or the unit FAILS. No exception is picked from the run.

## Reported, never judged
**Carried from R-67's rule (main's ruling of 2026-12-30, before any time was read, holds for R-69 unchanged): every loopwhy text stays judged, `dense` and `late` included; none is report-only.**
Reported beside the verdict: the `five` and `table` strata of each class, undecided cells, and the SEEN ROWS in their own block (per earlier list: N/O per text, cells over 1.10; never judged, in no null, no mark reads them). The `one` and `test` rows (column `wt`), the rare, mid and common rows (column `freq`), and R-67's former bit-test class (three or four compares within one 64-value span, by walk_bound.md rev 3 §3.2's definition) are each reported apart with their counts, never judged apart. Rows the build job's pieces listing names "may be partly learnt" (R-14) are printed beside the verdict; they stay in the list and are judged like every row.

**Every cell over 1.10** is listed with its cycles for 4 KB (a call, for `short`) before (O) and after (N), O2's figure, the range of the O and O2
placements, and `UNDECIDED` where it applies; each unit also prints its mean cycles for 4 KB per text, O, N, O2. A loss goes to
the owner only with its exact cause read from the emitted code (D233). Every cell over 1.10, under HOLDS or FAILS, goes to main with D233's four parts: the emitted loop or instructions that cost more, the row that chose them, a check that changes one thing and moves the figure, and whether the same loss exists today on another route.

## What the outcomes do
EACH CLASS DECIDES ITS OWN (the kit manager's R-2, from main's R-2 to lane r69b: "a mend that only works for one of the two classes may also land for that class alone, if the new timing's marks hold for it and the other class keeps today's text"): `c.wd` HOLDS lets version 2's text land for the w > d sites, `c.z` HOLDS for the w = d = 0 sites, each after main's code critic round on the new text (rulings item 6) and, only after a HOLDS, its Linux pins and cloud runs (rulings item 5; walk_bound.md rev 3 §5, §6 in the landing merge). A class that FAILS keeps today's text and goes back to main; a FAILS is never re-run. A class that is VOID is timed again, unchanged, from the same build. The combined `c` (FAILS if either fails, else VOID if either is void, else HOLDS) is printed last.

Different matches between arms fail it, whatever the times. The `cover` cells are the switch's own run and rule,
not R-69's.

## The program that reads it
`r69bt_evidence/verdict69b.py TIMES.out timed69b.tsv` (verdict69z.py with B1 to B4 of its header: the fresh rows judged by class with a VERDICT line each, the seen rows printed, the figure above, the D8 lines per unit; `--selftest`: its cases plus the D8 classes of both units; the report-apart lines read columns written at draw time, never a time, never a build). Its input is `ptime.py`'s line format with arms
`O N O2`. Its last three lines are `VERDICT c.wd=..`, `VERDICT c.z=..` (each decides its own class) and `VERDICT c=.. (wd=.. z=..)`. If it and this page disagree, this page wins and the difference goes to main.
