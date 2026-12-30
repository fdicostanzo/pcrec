# r68floor: the rule for R-68's limit (b), the byte walk's compare floor (unit (b), after limit (a))

STATUS: DRAFT (lane r68rev3, 2026-12-30). Split out of `docs/dev/lanes/r68time_rule.md` rev 2 by R-7 ("(b), the one-row
floor, follows as a second unit with its own rule"). It does not freeze with (a)'s rule and cannot hold it; its open
items are listed at the end. Rebased on R-67 AS AMENDED and BUILT (COORD-R2): lane/memfn-r67 at fefe435e8 (R-67 U1's
WT/WL writers committed), where R-67's loop slot writes its one loop at a B-walk of 1 to 4 compares only, and a walk of
five compares or a table walk keeps today's text (r425 LOOP-7; `loop_walk_holds`, `WF_WALK_LOOP_CMPS` 4). Design:
`docs/design/memfn/hop_limits.md` rev 3 section 3. The unit's base is R-67 landed with limit (a) landed (or dropped);
(b)'s arms hold (a)'s state as it is at that base, the same in both arms.

## The question

From how many written compares (kit_set_cmps) does the window search's byte walk run faster by a 256-byte table than by
its compares, on the loop each compiler runs (gcc: R-67's one loop; every other compiler: today's two-step loop)? Chosen
from {3, 4, 5} per compiler, or 6 (today's, no move); PROVISIONAL gcc 4, the others 6.

## The row it judges (rebased, hop_limits.md section 3.3)

ONE row, picked from site facts alone: a B-walk under walk-fn whose stop test writes n compares, 3 <= n <= 5, with R-67's
other facts (the plain resume, a core offset >= 0, the stop at d >= 0). Its text holds BOTH stop tests and n as a number;
the macro's own preprocessor lines hold each compiler's limit and pick. At n = 5 the row's text is the only place a WL is
written (R-67 writes none there). At 6 and more nothing moves: the table alone, today's text and R-67's, on every
compiler. Its deny `--memfn=no-byte-table-low` gives R-67 landed's text at every site, byte for byte.

## Population (to be made at the unit's base: open item 1)

As rev 2's shape, re-made by `earlier3.py`'s widened census and `gen_pop3.py`'s method at the unit's base: generated
one-stop windows whose walk is B-walk at the base (B-walk-table at 6): 36 each at 3, 4 and 5 written compares (judged:
the first 30 left after the drops), 16 at 6 (the null band, judged 12), 24 controls at 2 (judged 20). Classes from
printable ASCII (seed 68); shapes `C`, `C[0-9]{2}`, `C[A-Z][a-z]`, `C(?=[0-9])`, `C\b`, `\bC`, `(?<![a-z])C`, `Cx[0-9]`.
Rev 2's (b) rows (`r68rev2_evidence/r68_pop.tsv`, C2 to C6) are NOT reused: the re-check's coordinator compiled from
them, and `earlier3.py` counts that population as an earlier list. Excluded as for (a): every earlier list (the census,
the substring match, the search texts), R-67's frozen list, and (a)'s population. Read from the census before timing:
at 3 to 5 C's walk has the band's compares and T's walk reads `<H>st`; at 2 the same with the maker's T; at 6 C's and T's
TEXTS are EQUAL (today's table walk both; under R-67 as built this holds by construction, COORD-R2's first fix); at 2 to 5
the two arms' machine code differs in the leg. Floors: 30 judged rows a band at 3 to 5, 12 at C6, 20 at C2, per leg.

## Programs (each one shared object, `CC -O<l> -w -shared -fPIC`, loopmend's driver)

- **C** compares: the U1b build with `--memfn=no-byte-table-low` (R-67's text: R-67's loop over compares at 1 to 4 on
  gcc, today's loop at 5, the table from 6, today's loop on every other compiler).
- **T** the table: the U1b build's own text with the DECIDING compiler's limit number set to the band's count (one
  number in the macro's lines, edited by the job; for gcc at 4 the text unedited). At 2 (outside the row) T is made from
  C by the job's maker, first checked equal to the kit's own table text on EVERY row where the kit writes the table, and
  at 3 (RULE-8); a maker that differs on one row: the run is INCOMPLETE.
- **C2** C built again (the null).
- **At 6** C and T are one text: the band is timed as a null of nulls and judged by no mark (FLOOR-1).
- **At 5 on gcc** C is today's two-step loop (R-67 writes no WL at five) and T is the row's one loop with the table:
  band 5 judges the pair as the row ships it, not the table alone (RULE-4).
- Four code placements a program (16-byte steps, loopwhy's).

## Texts, units, figure, VOID and INCOMPLETE, the marks

As `r68time_rule.md` rev 3 for (a), with: the ratio T / C; the null over C2 / C; the made text `cold` ((b) only: the
table thrown out of every cache before each call, its null the 95th percentile of |C2 - C| a call as a fraction of the
median C a call); a band-leg is (band, leg); mark A "mean `none` at most 0.85 AND mean `natural` at most 0.95"; marks B,
C, D as (a)'s; **E** ((b) only, cold table): T minus C, median at most 100 ns a call, worst at most 250; F size printed.
The controls (C2): if C2 passes every mark, "the marks are weak" is printed beside the verdict; it moves no line. The
null band (C6): its T/C printed beside the leg's null, in no mark and no verdict clause. Every cell over 1.10 listed with
its cause (D233); every cell over 1 + its null in `slower.tsv`.

## Verdict (one line per compiler; gcc 15.2 -O2 and clang 21 -O2 on the x86 box decide)

- Bands 4 and 5 both pass: **LAND AT 4**; if 3 also passes on each half of its rows by sha256 (two halves of 15, each
  judged alone): **LAND AT 3**. Else band 5 passes: **LAND AT 5**. Else **KEEP 6** (no move for that compiler).
  `VERDICT b <compiler> LAND AT n | KEEP 6 | VOID <why>`.
- A line moves only its own compiler's number in the macro (D252: per-compiler limits are allowed inside the macro, each
  shipped only as the rule confirms it for that compiler; R-6). Any clang line other than KEEP 6 goes to main with its
  cells (clang's code would move).
- Vetoes (no-only): the Mac and -O3 on the x86 box, both compilers, each over the judged rows of the bands from n up to
  5: mean `none` over 1.00, any text's mean over 1.05, more than 5 % of natural cells over 1.15, or a wrong answer.

## Open items (before this rule can be FROZEN-READY)

1. **The population** is made at the unit's base (R-67 landed, (a) landed or dropped), by `earlier3.py`'s census; its
   sha256 is pinned here then.
2. **The band 3 to 5 against R-6's 3 to 8.** R-6 (main) accepted a row from 3 to 8 on rev 2's prototype base. Against
   R-67 as built, a gcc table arm at 6 to 8 writes a WL that R-67 does not (COORD-R2 (ii), (iii): 42 corpus sites would
   move gcc's loop with no judged band), and no outcome of this rule can set a limit above 5 (FLOOR-R1: 466 to 528 dead
   bytes a site at 6 to 8). The lane recommends 3 to 5; main rules. A 3-to-8 row would need a judged mover band at 6 to 8
   of its own.
3. **`bothform.py` re-run against R-67's built text** (bytes added a site and an artifact, compiles warning-clean under
   gcc-16 -Werror and clang, clang tokens equal R-67's), replacing rev 2's numbers, which were made against r67design's
   prototype.
4. **The near-cap sibling (FLOOR-R2):** a 3-to-5-compare walk under `--window-search-width=4095` built once at U1b,
   its delta stated against D240 addendum 2's bound.
5. **Where each number lives (FLOOR-R3):** the template's two literals with their D149 labels; the `#else` 6 rendered
   from `WF_WALK_TABLE_CMPS` or checked equal to it; how R-67's D252 check tells a template literal from a table row.
6. **The ESH-R4 sentence's other half:** (a)'s rule judged its W with R-67's compares at 3 to 5 compares; (b)'s report
   lists every (a) mover whose declined walk (b) moves, so the two verdicts are read together once.
