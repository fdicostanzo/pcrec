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
2. **The one-change checks (MEASURED; main's box, lane/r70why-linux c621472fe; cause.md section 4).**
   - Code, one change: `exp1` is N with its guard hinted `__builtin_expect(C, 1)`. gcc then places the same one-jump-a-byte
     loop inline, and its stop falls through (READ from the timed variant's -g -S).
     - On the 4 rows where the code has that shape, every loss goes: M84afe98c2a dense +0.50 becomes -0.50, M5424f22326 dense
       +0.76 becomes -0.01, F4084ab1910 dense +0.12 becomes -0.33, F4084ab1910 log +0.34 becomes +0.02, M5424f22326 shfox
       +0.14 becomes -0.01.
     - N's gain on `none` is kept, within 0.05.
     - M131b132db4's `exp1` still stops by a taken `jne`: not judged, and it keeps +0.37 of its +1.08.
     - The `plain` control times as B on 24 of 25 cells.
     - **The mechanism is CONFIRMED.**
   - Text, one change: the dense gap K = 0..8 on the night's own binaries. N - B falls with the walk length, and the sign
     turns at K = 2 on M84afe98c2a. An empty walk (K = 0) costs N nothing extra: N is 1.00 cycle a byte faster there.
   - Predictions, as written:
     - HOLD: P7 (4 rows judged), P8, the first clause of P3.
     - REFUTED: P1 (2 of 8 rows, both inside the night's placements 0-3 group), P2 (M131b132db4 still loses at K = 8,
       M4149835c09 is not monotone), P3's per-entry band (F4084ab1910), P4 (28 of 40; expected), P5 (-1.00, outside
       +-0.50), P6 (1 cell of 25, +0.063), P9 (the crossover at K = 2, not 3).
   - NOT EXPLAINED: M131b132db4's constant +3 cycles an entry at every K; why B's slow per-byte rate does not carry over to
     short walks.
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
   Which of these carries the cycles is NOT READ and not checked. These are VOID texts. What `exp1` does on clang 21 is
   NOT READ: the timing compiled gcc only, and the Mac's clangs (Apple 21, Homebrew 23) shrink-wrap both arms, unlike
   Linux clang 21, so they cannot stand in for it. `r70why_evidence/clang_exp1_cmd.sh` is the compile-only command for
   main's box.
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

## Can it be mended in the kit's text? (MEASURED on 5 rows; nothing built)
`exp1`'s text, the guard of the rotated walk hinted taken, removes every measured gcc loss on the 4 rows whose code it
reshapes, and keeps the gain. It does not reshape M131b132db4. Before any build it needs:
- its own population timing under a frozen rule (R-0 forbids it here);
- the clang 21 reading (`clang_exp1_cmd.sh`);
- a census of where gcc still stops by a taken jump (jumps.py does not count the stop path today).
The same loss on another route today: none found. B (the deny) is today's text and has no out-of-line loop.

## Patterns for the suite
None. Every variant's answers agreed with libpcre2: tcheck.py runs the driver's `check` on every variant program before
timing it, and no BAD line appeared. No answer was questionable.

## Provenance of the asm
lane/r70why-linux 86831002c, `r70why_asm.tar.xz` sha256 8ce5661ac77c3298bbed3b6762ce52dee3ec2b76a2d1fe898efe6c7c344af219
(checked here). SAME 1,112 of 1,112 on each leg.

## STATE AT HANDOFF
STATE: done (reading and hand timing). Nothing built.
OWED: none.
Optional follow-up (not owed): clang 21's reading of `exp1` (clang_exp1_cmd.sh, compile only; clang decides nothing).
Last ruling applied: R-0.
