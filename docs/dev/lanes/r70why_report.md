# r70why: why R-70's rotated walk loses 32 gcc cells, and why it loses on clang's short subjects (reading lane, R-0)

Lane r70why (opus), branch `lane/memfn-r70why`. Rulings: `r70why_rulings.md`. Evidence: `r70why_evidence/`.
- `cause.md` is the full reading and the predictions.
- The tools:
  - cells.py: the night's figures in cycles a byte.
  - cnt.py + cntdrv.c: the walk's own counts.
  - fit.py, model.py and jumpmodel.py: the models of the night's cells.
  - facts.py: the compile-time facts.
  - mktexts.py, tcheck.py and tread.py: the one-change timing.
- data/ holds their outputs.
- The commands main ran: linux_cmd.sh (compile only; lane/r70why-linux 86831002c) and timing_cmd.sh.

## Findings (MEASURED = the night's times; COUNTED = the walk's own counts, cnt.py; READ = x86 machine code)

1. **The cause of the gcc losses (READ).** gcc 15.2 compiles N's `if (C) do lo++; while (C);` with the do-while OUT OF LINE,
   after the function's `ret`. A walk of k >= 1 bytes costs N k + 3 taken jumps: the guard's jump in, one a byte, the exit
   jump and its trampoline back to the hit path. An empty walk costs 0.
   - gcc compiles B's `while` in one of two ways, and in both the stop FALLS THROUGH into the hit path:
     - fused with the outer loop's resume (531 rows): 2 taken jumps a byte, 2k;
     - a tight loop (25 rows): k.
   - So N - B = 3 - k jumps a walk where B is at 2 a byte, and +3 where B is at 1.
   - N loses on short walks: the dense texts, 1-3 bytes a walk, and every entry-heavy text of the 25 rows. It wins on long
     walks: the natural texts, with walks of tens to thousands of bytes.
   - jumpmodel.py over all 4,752 cells: 30 of the 32 LOSS cells have N - B > 0 jumps. The jumps are necessary for a loss but
     not sufficient (794 cells have N - B > 0 jumps without losing). M341144fab5 and M83343ce7be dense (3-byte walks, equal
     jumps, +0.22 cycles a byte) are NOT EXPLAINED by the jumps.
2. **The one-change checks:** OWED on main's run of timing_cmd.sh.
   - Text check: the dense gap K = 0..8 on the night's own binaries (P1-P5, P9).
   - Code check: `plain` as the control, and `exp1`, the guard hinted `__builtin_expect(C, 1)` (P6-P8).
3. **The loop's own figures (MEASURED + COUNTED).** gcc `none` (the pure walk): N is 1.01 cycles a byte on every row. B is
   1.0 on 25 rows, 2.0 on 210, 2.5 on 45, 3.0 on 187 and 4.0 on 73; jumps.py gives B 2 jumps a byte on 531 rows and 1 on 25.
   clang: both arms 1.0.
   - The walk's share of the bytes: 0.98-0.99 on the natural texts and short subjects, 0.67 on dense/shdense.
   - Entries a byte: 0.010-0.018 on the natural texts, 0.054 on shfox/shmix, 0.25-0.29 on dense.
4. **clang's short-subject losses (READ + MEASURED).** clang already rotates B's loop. The walk an entry is the same in both
   arms (k + 1 jumps; N is one fewer on an empty walk), and dense shows -0.11 cycles an entry. The cost is +2.6 to +2.9
   cycles a CALL on shfox/shmix. On the call path N's code differs:
   - its six pushes sit above the trivial tests (shrink-wrapping is lost);
   - it spills and reloads the subject length;
   - it precomputes the out-of-line loop's end;
   - it enters the walk by a taken `jmp`.
   Which of these carries the cycles is NOT READ and not checked. These are VOID texts.
5. **Compile-time facts (question 4).** Confusion over 556 rows (21 rows with a gcc LOSS cell, 15 distinct patterns), from
   `data/facts.txt`:
   - lookbehind: TP 10, FN 11, FP 46, TN 489;
   - -i: TP 15, FP 473;
   - landmark set >= 4 bytes: TP 5, FP 51;
   - max width <= 2: TP 4, FP 18.
   No pattern fact separates the losers. gcc's B at 1 jump a byte (a fact of gcc's output, not of the pattern): TP 6, FN 15,
   FP 19, TN 516. What separates them is the TEXT's walk length set against B's jumps a byte.

## The loser count reconciled (main's "17 patterns")
The night's reading (907d5f414 `reading.txt`) has 32 `LOSS gcc` cells, and they fall on **21 rows** (a row is a pattern x
its flag set). `summary.txt` lists the same 21 ids. Those rows hold **15 distinct pattern strings**: 15 again counted by
(pattern, -i) or by (pattern, -i, encoding), and 21 once the captures set is added. No grouping gives 17. Six pairs of rows
share a pattern and differ only in captures or encoding: M84afe98c2a/M9d928b2e52, M131b132db4/M4b37bd020a,
Md120851a77/Me47070469d, M11625008f3/Md979c74bec, M5424f22326/Md05ed32ade, M341144fab5/M83343ce7be. So the rows that gain
or hold are **535**, not 539. This report counts by row throughout.

## Provenance of the asm
lane/r70why-linux 86831002c, `r70why_asm.tar.xz` sha256 8ce5661ac77c3298bbed3b6762ce52dee3ec2b76a2d1fe898efe6c7c344af219
(checked here). SAME 1,112 of 1,112 on each leg.

## STATE AT HANDOFF
STATE: in progress (waiting on main's run of timing_cmd.sh at d1fd52895).
OWED: the timing verdicts P1-P9 (tread.py on r70why_timing.tar.xz).
Last ruling applied: R-0.
