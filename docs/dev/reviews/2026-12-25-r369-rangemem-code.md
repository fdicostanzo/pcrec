# Review r369: lane/rangemem 952d9ea38, equal wide classes share one byte tree (K260)

RULINGS (main, 2026-12-25): fixes 1 to 3 FIX-NOW, by lane rangefix on the same branch; the two PLAN items go into K260's entry as what is left. Then make test on the merge with main, then it lands.

VERDICT: SOUND. No wrong answer, no moved byte, no blocker. Land after F1, F2 and F3 (tests and one comment; no engine change). The branch conflicts with main in docs/dev/known_issues.md.
One opus critic, code lens, all runs by hand in borrowed copies: base 8e2904663 (`src/` equal to main's) against 952d9ea38.

## Findings

**F1 (MEDIUM, CONFIRMED): nothing tests `pcrec_lower_shared_check`.** It is the guard that ruling R-1(a) asks for, called at src/core/compile.c:4733, and no test, script or sabotage row names it. Without the call every suite stays green.
Repro: `grep -rln "wrote to the byte\|lower_shared_check\|wide_made" tests scripts` prints nothing. The lane showed it red once by hand.
Proposed: FIX-NOW, one mech row. The plant is a write that changes nothing else, in `rb_wide_val` (src/facts/req.c:1642): `((Ast *)alt)->edge |= 1;`. The suite is `harness` on tests/utf8/wide_share.rxt, and only the check can turn it red. I ran a close relative (`write.diff`, the flip placed just before the check): `éé`, `(?=é)é` and `\p{L}\p{L}` under vm end rc 1 with the internal error, `é` alone compiles.

**F2 (LOW-MEDIUM, CONFIRMED): S5450 goes red for another reason than it states.** The row and the comment at tests/resource/run_resource_tests.sh:1861 say the bytes are counted. With a tree per copy, 1,000 copies need 1,030 MB, and the cell runs under `K7_MEM` = 512m. The watchdog kills it (`verdict=memkill`, exit 122), so the cell says "no count at 500 or 1000 copies", its text for any crash or time-out.
Repro: base library linked with heap_peak.c, `watchdog -s 120 -c 10 -m 512m`: 500 copies rc 0 (514 MB of heap), 1,000 copies rc 122. S5452 (123 to 244 MB) is counted as stated.
Proposed: FIX-NOW, give this cell its own cap (2g). Do not shrink N to 100 and 200: the sound build's peak FALLS there (47 to 36 MB).

**F3 (LOW, CONFIRMED): the safety sentence is wrong as written, and the report's table is short.** src/opt/lower_enc.c:80-85 says every table keyed by a node's address keeps a fact of the subtree alone. Three keep a fact of the PLACE: `EndMark.tail` (src/facts/endwin.c:85), `NfaLower.tails` (src/ir/nfa.c:1017), the group table's `root` (src/opt/mrl.c:636). The report lists none of them. They are safe for another reason: their keys are `A_EOL` and `A_CAP` nodes, which a byte tree never holds. The check catches writes only, so a future place-keyed table on class nodes would pass it.
Proposed: FIX-NOW, state the rule as it is ("a table that keeps a fact of the place is keyed only by kinds a byte tree never holds") and add the three rows to the report.

**F4 (LOW, CONFIRMED by reading): heap_peak.c is a second copy of the wrapped allocator counter** in tests/lib/heapcap.h (same four wraps, same `malloc_usable_size` ledger). Proposed: PLAN, a peak figure in heapcap.h that both read.

**F5 (LOW, SUSPECTED, no Mac here): the heap cell may not link on macOS.** heap_peak.c has an `__APPLE__` arm, but the cell links with `-Wl,--wrap`, an option of GNU ld that I believe Apple's linker lacks; the cell would then report a failure. The older F6(b) cell (run_resource_tests.sh:2746) has the same need. Proposed: PLAN, settle both at the next Mac run.

## Tried and held

1. **Shared nodes.** I listed every struct field in src/ that holds a node pointer, every address key and every write to a node. After the lowering the keyed tables are GoMemo, LcMemo, LbItem, `chk_find`, `RbWalk.wide`, the three of F3, and the whole-tree roots (DFA memo, landmark walk). possessify, atomic, altcls and callgraph build their tables before the lowering. Landmark candidates carry an explicit edge path, not a leaf's address. No write to a class, CAT or ALT node of a byte tree was found.
2. **Set equality.** Plant `collide.diff` (every set hashes to 42): 250 random patterns, 0 differ, so the interval comparison carries it alone. `Ctx` is zeroed at each attempt (compile.c:3219), so `wide_made` never outlives its arena.
   One process, 150 patterns compiled twice, library built with ASan and UBSan: no report, no leak, texts equal to base.
3. **The check.** A tree is summed at its second use, inside the lowering, before any later pass runs. It sums arena memory that nobody rewrites, so padding is stable. No sound compile was refused in any run below. Cost not visible: `\p{L}\p{L}` 0.078 s base, 0.073 s now.
4. **`rb_wide_val`.** The fold reads `alt`, `ahead` as a yes/no, and walk settings that do not change during a walk. The map cannot grow during the fold, since a byte tree holds no wide class. The low key bit is free.
5. **Answers and text.** 10,000 random patterns that repeat classes (3,334 byte, 6,666 utf8; 13 option sets, `--emit-ir` and `--emit-facts` included): 8,976 compiled, exit code, stderr and text all equal. One pair differed only because base hit my 30 s limit; re-run without it, the two texts have one sha256.
   libpcre2: 100 utf8 patterns, 2,255 subjects, 0 differ (whole-match span only; captures not compared).
6. **Limits.** Lowered limits (VM code 30,000, C text 60,000, threshold 10,000, DFA elements 3,000): 1,500 random patterns, 543 refused, 0 differ. Repeated-class family, 8 shapes x 4 counts x 3 engines x 2 limit sets: 192 compiles, 83 refused, 0 differ.

   | pattern, utf8 | base MB, CPU s | branch MB, CPU s |
   |---|---|---|
   | `\p{L}` once | 12, 0.027 | 12, 0.027 |
   | twice | 16, 0.078 | 15, 0.073 |
   | `[\p{L}]` x 500 | 490, 2.18 | 53, 0.10 |
   | x 2,000 (refused) | 1,927, 24.1 | 99, 0.98 |
   | 500 different sets (refused) | 538, 8.11 | 540, 7.98 |
   | 1,000 different sets (refused), one run, wall | 1,098, 15.8 | 1,101, 17.0 |

   The last row is one run on a loaded box; the 500-set row shows no loss.
   Stack: `rb_alt_fold` adds about 40 bytes a level of nested alternation (200 levels: 167 to 175 KB). Accepted.
7. **Tests.** wide_share.rxt 78/0 on the branch. S5451: red with wrong answers, as stated. S5452: 243 KB a copy, over the 120 KB ceiling, as stated. S465 (handoff.rxt) and S-U8 (encoding suite, 1 FAIL that names the clamp stride): both red for their stated reason; these are the two rows the lane left open. The plants were applied by hand, because the matrix needs a git tree.
   Heap cell: two runs give the same bytes, so load cannot move it. Another C library changes only block rounding, with a factor of 2 in hand; not run on one.

NOT DONE: `make test`, compound parts as a separate population, a big-endian or 32-bit box.
Process: I passed the 3-process cap for a few minutes around 14:15 (a build and plants beside the random run).
Files here: diff.py (seeds 11, 12, 31, 77), oracle.py, fam.py, mem.py, stack.py, the .diff plants.
