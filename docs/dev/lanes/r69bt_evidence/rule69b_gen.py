"""python3 -I rule69b_gen.py R69ZRULE OUT COUNTS.txt FIGURE.txt: writes docs/dev/lanes/r69btime_rule.md, the ONE rule of R-69 VERSION 2
(both site classes; main's r69bt_rulings.md item 4; lane r69bt), from the FROZEN second rule (r69ztime_rule.md, sha256 245aafdf...) by
exact replacements, each asserted to hit once. The replacements ARE the diff list (B1..B15 below); `diff r69ztime_rule.md
r69btime_rule.md` shows them.
COUNTS.txt: the draw's counts (main's Linux run of fresh69b.py and mklist69b.py), one paragraph, written into the population section.
FIGURE.txt: the null's choice (item 2 of the brief, ruled by main), one paragraph, written as the section "Placements, rounds, figure"."""
import hashlib, sys

src, dst, counts, figure = sys.argv[1:5]
b = open(src, 'rb').read()
if hashlib.sha256(b).hexdigest() != '245aafdf31985faeb4ff7fef73762cf4f1aee2cb49c0d8a8d4031c53b6ff9958':
    sys.exit('rule69b_gen: the source is not the frozen r69ztime_rule.md')
s = b.decode('utf-8')


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)


def cut(start, end, new):
    """replace the text from `start` (once) up to, not including, `end` (the first after it)"""
    global s
    assert s.count(start) == 1, start[:80]
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + s[j:]


# B1 the title (the job reads "FROZEN before any pattern" on line 1)
rep("# r69ztime: the reading rule for R-69's SECOND population, the w = d = 0 class (main's R-11; FROZEN before any pattern of the list was timed)",
    "# r69btime: the reading rule for R-69 VERSION 2, both site classes in ONE population (main's r69bt_rulings.md item 4; FROZEN before any pattern of the list was timed)")
# B2 who wrote it, what was seen, why a second version (the disclosure)
cut("Written 2027-01-01 by lane r69zero,", "\n## Under test",
    "Written 2027-01-01 by lane r69bt, which did not build the loop, from r69zero's rule (`r69ztime_rule.md`, FROZEN) with the\n"
    "differences this version needs and no others (`rule69b_gen.py` is the list; `diff r69ztime_rule.md r69btime_rule.md`).\n"
    "**SEEN before it (DISCLOSURE):** everything r69list and r69zero saw; job 111's VALID verdict (the first population, `FAILS`) and its\n"
    "`times.out`; job 113's two VOID runs (`verdict.txt` and `times.out` of each); 113's `pieces.tsv` and `pieces_learnt.txt`; the\n"
    "x86 listings of r69zwhy's command; r69zwhy's report and evidence. Those files hold CYCLES OF THE OLD POPULATIONS (fresh69.tsv's\n"
    "and fresh69z.tsv's rows, arms O, N of lane/memfn-r69 and O2): they were read to design the null (the section \"Placements,\n"
    "rounds, figure\"), and the null's figures below are of arms O and O2 only. ALSO SEEN, BY MAIN, before this rule's commit\n"
    "(r69bt_rulings.md R-6): version 2's text (P2, 6def6554c) READ by listing on x86 over all three lists (fresh69 fail 0, ok 169,\n"
    "unmatched 21; fresh69z fail 0, ok 111, unmatched 22; fresh69b fail 0, ok 232, unmatched 38), and P2 TIMED against O on\n"
    "fresh69z's rows only (111 matched rows, the function padded at four offsets, cycles a byte on `none`, the mean of rows, alone\n"
    "then after prose): END->BYTE 37 rows O 1.95, P2 1.28 (after prose 2.31 to 1.35; 33 faster, 0 slower by over 0.2); BOTH->BYTE\n"
    "7 rows 2.36 to 1.22; BYTE->BYTE 39 rows 1.34 to 1.36 (2 slower by about 0.25); END->END 26 rows 2.05 to 2.04 (1 slower by 0.25,\n"
    "z0033). Those rows are SEEN rows here, printed and never judged; the marks did not move for them. NOT seen by anyone: any\n"
    "time of any row of `fresh69b.tsv` on any arm: the v2 draw was not timed before this rule's commit.\n"
    "**Why a second version (the owner, R-0: \"Go on trying a new thing with the loop. Time when available\"):** R-69's first text\n"
    "FAILED on its first population (111) and was VOID twice on its second (113). r69zwhy read the cause in the emitted loop: N's\n"
    "gcc-only pointer loop placed the step after the test, so a \"not a stop\" exit took two jumps a byte where O takes one.\n"
    "Version 2 is the kit branch's text at its frozen tip (P2: main's R-3 (a), its x86 listing passed the bar in R-6 1). Both site classes are timed in ONE job under this ONE rule, on a\n"
    "FRESH draw that neither earlier population has shown (rulings item 4); the seen rows are timed beside it and PRINTED, never\n"
    "judged. A failed mark is a verdict.\n")
# B3 under test
rep("The default text of the kit's R-69 branch (`lane/memfn-r69`: R-67 re-based, `kit_compiler_block`, the mend), compiled by gcc: the window search's byte walk as one loop with its stop-path bound.",
    "The default text of the kit's R-69 VERSION 2 branch (`lane/memfn-r69b`, cut from `lane/memfn-r69` 9bfb41d76: R-67 re-based, `kit_compiler_block`, the mend, then version 2's commits), at its FROZEN tip `ba9473e618c0906ee73cc4acad4ce42fde5b3655` (the jobs' N_SHA; frozen by the kit manager with 0 movers against P2's 6def6554c over all 593 rows, `.h` files included), compiled by gcc: the window search's byte walk as the kit's branch writes it there (main's R-3 (a): P2, the `#else` walk where the window test is `(1)`, is KEPT; no mend for w > d for now, so a `wd` row's loop may be today's R-69 loop). Its listing bar (rulings item 2: no row takes more taken jumps a byte in N than in O; the `wt test` rows keep the single back edge; gcc 15.2 x86 and gcc arm64, every row of both earlier populations) is main's, read BEFORE any time; it is not this page's and no time reads it.")
# B4 the population
cut("`r69zero_evidence/fresh69z.tsv` (`fresh69z.py`:", "\n\n| stratum |",
    "`r69bt_evidence/timed69b.tsv` (`mklist69b.py`): the FRESH rows of `r69bt_evidence/fresh69b.tsv` (`fresh69b.py`: fresh69.py's and fresh69z.py's code, BOTH draws' shapes for every class, a new seed, the class filter below; its exclusions are fresh69z.py's plus the second draw, by pattern, loop text and stop set), column 14 `fresh`, and the SEEN rows (every row of `r69list_evidence/fresh69.tsv` and `r69zero_evidence/fresh69z.tsv`), column 14 `seen`. Columns `id src cmps pattern_esc args stratum freq share d w bits wt cls set`. Column `cls` is the site class, read from O's old text at draw time: `z` when d = w = 0 (the second population's class) and `wd` when w > d (the first's). `wt` is `one` when the window test is the text `(1)` and `test` otherwise; each z stratum is drawn half of each where it has both. The table's counts below are the QUOTAS a class; a stratum with fewer rows is short: it is judged with the rows it has. `args` is `-` (default flags) or `--no-captures`; each row is built `pcrec -p rx --features all ARGS`.")
rep("| `c1` `c2` `c3` `c4` (1 to 4 written compares) | 30 each, 120 | together, as `c` |\n"
    "| `table` (6 or more written compares; the walk reads a table) | 60 | never (AMENDED): its text should not move |\n"
    "| `five` | 10 | never; their text should not move (a second null) |",
    "| `c1` `c2` `c3` `c4` (1 to 4 written compares) | 30 each, 120 a class | a class together: `c.wd` and `c.z`, each judged on its own |\n"
    "| `table` (6 or more written compares; the walk reads a table) | 10 a class | never (AMENDED): its text should not move |\n"
    "| `five` | 10 a class | never; their text should not move (a second null) |\n"
    "| the SEEN rows (fresh69.tsv 190, fresh69z.tsv 133) | 323 | never: PRINTED in their own block, in no null |")
cut("The draw (main's run on the Linux box, `r69zero_evidence/draw.out`", "is judged in the stratum listed, and is named.",
    open(counts, encoding='utf-8').read().strip() + " Classes were read from the emitted text of the pcrec of commit `c51bc6c0a27c`. A row whose class differs in the build timed stays,\n")
# B5 the arms
rep("- **O**: today's loop: pcrec built from the merge base of the kit's branch with main (main without the branch).",
    "- **O**: today's loop: pcrec built from c51bc6c0a27c, main without the kit's branch (both earlier populations' O; the jobs check it is an ancestor of N).")
rep("- **N**: the kit's branch, its default. ONE N arm: no T, no per-T arms.",
    "- **N**: the kit's R-69 version 2 branch at its frozen tip, its default. ONE N arm: no T, no per-T arms.")
rep("O and N differ only by the lane's commits: R-67's re-based, `kit_compiler_block` and R-69's. They are the first population's commits (O c51bc6c0a27c, N 2e68a0b40), built again by this population's build job.",
    "O and N differ only by the kit's commits: R-67's re-based, `kit_compiler_block`, R-69's and version 2's (the build job's dry run prints the code diff).")
# B6 before the timing
rep("The object check (walk_bound.md rev 3 §4.2) and the two listings (§4.3, §4.4) are NOT run again for this population: job 105 ran them on the 606, whose 280 w = d = 0 rows are this class, and they block nothing.",
    "The object check (walk_bound.md rev 3 §4.2) and the two listings (§4.3, §4.4) are not run by these jobs: the listing bar of rulings item 2 is main's, read before any time.")
# B7 placements, rounds, figure: the null's choice
cut("## Placements, rounds, figure (loopwhy's)\n", "\n## Texts",
    "## Placements, rounds, figure (the null that can hold: rulings item 4)\n" + open(figure, encoding='utf-8').read().strip() + "\n")
# B8 texts: the second population's, unchanged
rep("this population's patterns are fresh, and every mark is a ratio of two programs on the same text.",
    "this population's patterns are fresh, and every mark is a ratio of two programs on the same text. R-69 version 2 reads texts69z.py's texts UNCHANGED (from r69zero's commit 4cf7165ee): the natural texts, `short` at 65,536 pieces (its default) and the made texts.")
# B9 the null, per judged unit
rep("Per judged stratum: the 95th percentile over its cells (`short` included) of how far O2 is from O. Over 3 %: that stratum is VOID and the whole run is\nrepeated unchanged.",
    "Per judged unit (`c.wd`, `c.z`): the 95th percentile over its cells (`short` included) of how far O2 is from O, each cell's O and O2 read by the figure above. Over 3 %: that unit is VOID; if no unit FAILS, the whole run is\nrepeated unchanged.")
# B10 the marks, per unit
rep("## Marks (loopwhy's marks 1 and 3; stratum `c`)", "## Marks (loopwhy's marks 1 and 3; each judged unit, `c.wd` and `c.z`, on its own)")
rep("Mark 2 (natural texts together at most 0.92, `none` at most 0.90) is NOT a mark for this population (main's R-12 R4)",
    "Mark 2 (natural texts together at most 0.92, `none` at most 0.90) is NOT a mark (main's R-12 R4, carried to both classes)")
rep("All marks hold, or the stratum FAILS.", "All marks hold, or the unit FAILS.")
# B11 reported
rep("Reported beside the verdict: the `five` stratum, undecided cells.",
    "Reported beside the verdict: the `five` and `table` strata of each class, undecided cells, and the SEEN ROWS in their own block (per earlier list: N/O per text, cells over 1.10; never judged, in no null, no mark reads them).")
rep("each stratum also prints its mean cycles for 4 KB per text, O, N, O2.", "each unit also prints its mean cycles for 4 KB per text, O, N, O2.")
# B12 outcomes
rep("`c` HOLDS: this population's verdict holds. R-69 lands only when this verdict AND the first population's (`r69time_rule.md`, job 111) hold (R-11 item 2; walk_bound.md rev 3 §5, §6 in the landing merge; code critic round r448). `c` FAILS: R-69 goes back to main, whatever 111 says; there is no automatic narrowing to one class.",
    "EACH CLASS DECIDES ITS OWN (the kit manager's R-2, from main's R-2 to lane r69b: \"a mend that only works for one of the two classes may also land for that class alone, if the new timing's marks hold for it and the other class keeps today's text\"): `c.wd` HOLDS lets version 2's text land for the w > d sites, `c.z` HOLDS for the w = d = 0 sites, each after main's code critic round on the new text (rulings item 6) and, only after a HOLDS, its Linux pins and cloud runs (rulings item 5; walk_bound.md rev 3 §5, §6 in the landing merge). A class that FAILS keeps today's text and goes back to main; a FAILS is never re-run. A class that is VOID is timed again, unchanged, from the same build. The combined `c` (FAILS if either fails, else VOID if either is void, else HOLDS) is printed last.")
# B13 the reader
cut("`r69zero_evidence/verdict69z.py TIMES.out fresh69z.tsv`", " Its input is `ptime.py`'s line format",
    "`r69bt_evidence/verdict69b.py TIMES.out timed69b.tsv` (verdict69z.py with B1 to B4 of its header: the fresh rows judged by class with a VERDICT line each, the seen rows printed, the figure above, the D8 lines per unit; `--selftest`: its cases plus the D8 classes of both units; the report-apart lines read columns written at draw time, never a time, never a build).")
rep("Its last line is `VERDICT c=..`.", "Its last three lines are `VERDICT c.wd=..`, `VERDICT c.z=..` (each decides its own class) and `VERDICT c=.. (wd=.. z=..)`.")
# B14 the carried table paragraph reads per class
rep("Only stratum `c` decides.", "Only stratum `c` decides (here: `c.wd` and `c.z`).")
# B15 the one-time "Why a second population" sentence went with B2; the 280-of-365 fact stays true and is in r69ztime_rule.md
open(dst, 'w', encoding='utf-8').write(s)
print('wrote', dst, hashlib.sha256(s.encode('utf-8')).hexdigest())
