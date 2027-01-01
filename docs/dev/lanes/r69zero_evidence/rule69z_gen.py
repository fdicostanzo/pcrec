"""python3 -I rule69z_gen.py R69RULE OUT COUNTS.txt PROOF.txt: writes docs/dev/lanes/r69ztime_rule.md, the rule of R-69's SECOND population (the
w = d = 0 class; main's R-11; lane r69zero), from the FROZEN first rule (r69time_rule.md, sha256 5ccb72b2...) by exact replacements,
each asserted to hit once. The replacements ARE the diff list (Z1..Z13 below); `diff r69time_rule.md r69ztime_rule.md` shows them.
COUNTS.txt: the draw's counts (main's run of fresh69z.py), one paragraph, written into the population section.
PROOF.txt: the pieces proof's outcome (main's run of pieces_proof.sh, R-12 R2), one paragraph, written into the Short paragraph."""
import hashlib, sys

src, dst, counts, proof = sys.argv[1:5]
b = open(src, 'rb').read()
if hashlib.sha256(b).hexdigest() != '5ccb72b272c0521636a7c3188c1f783c5029cc0262d70de354b49be3c42ca4e4':
    sys.exit('rule69z_gen: the source is not the frozen r69time_rule.md')
s = b.decode('utf-8')


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)


# Z1 the title (the job reads "FROZEN before any pattern" on line 1)
rep("# r69time: the reading rule for the window search's one loop with its stop-path bound (R-69; FROZEN before any pattern of the list was timed)",
    "# r69ztime: the reading rule for R-69's SECOND population, the w = d = 0 class (main's R-11; FROZEN before any pattern of the list was timed)")
# Z2 who wrote it, what was seen
rep("Written 2027-01-01 by lane r69list, which did not build the loop. SEEN before it: R-67's timing result (`r67time_result/`), r69why's\n"
    "report and evidence, walk_bound.md revs 2 and 3, review r447 with its re-check (`fixind_rev2.md`). NOT seen: any time or\n"
    "any instruction or jump count of R-69's text on any pattern of the list.",
    "Written 2027-01-01 by lane r69zero, which did not build the loop, from r69list's rule (`r69time_rule.md`, FROZEN) with the\n"
    "differences this population needs and no others (`rule69z_gen.py` is the list; `diff r69time_rule.md r69ztime_rule.md`). SEEN\n"
    "before it: everything r69list saw, r69shape's report and evidence (compile-only listings of job 105) and r69job's Mac validation\n"
    "records. NOT seen: any time or any instruction or jump count of R-69's text on any pattern of either list (job 111 had not run).\n"
    "One Mac smoke of the new driver printed a figure of O's text on one smoke pattern that is in neither list; no N text was run.\n"
    "The pieces proof's BRANCH-MISS figures (three rows, arms O and N, quoted in main's R-13 and R-14) were read; they are counts of\n"
    "wrong guesses on the short text, not times, and nothing of this rule moved after them except as R-13 and R-14 rule.\n"
    "**Why a second population (R-11):** 280 of the 365 covered census sites are w = d = 0, and no pattern of the first draw is (its\n"
    "shapes all have two positions or more). R-69 changes the hot loop there too. So the class gets its own draw, rule and verdict;\n"
    "R-69 lands only when BOTH verdicts hold, and if only one holds it goes back to main (no automatic narrowing to one class).")
# Z3 the population
rep("`r69list_evidence/fresh69.tsv` (walk_bound.md rev 3 §3.2), N patterns (N = the row count of `fresh69.tsv`, printed by its draw; the table's counts below are the QUOTAS, and a stratum with fewer rows in `fresh69.tsv` is short: it is judged with the rows it has, `c` together), columns `id src cmps pattern_esc args stratum freq share d w bits`.",
    "`r69zero_evidence/fresh69z.tsv` (`fresh69z.py`: fresh69.py's code with the one-position shapes, a new seed and the class filter d = w = 0; its exclusions are fresh69.py's plus the first draw), N patterns (N = the row count of `fresh69z.tsv`, printed by its draw; the table's counts below are the QUOTAS, and a stratum with fewer rows in `fresh69z.tsv` is short: it is judged with the rows it has, `c` together), columns `id src cmps pattern_esc args stratum freq share d w bits wt`. Every row is w = d = 0 (d and w are both 0). `wt` is `one` when the window test is the text `(1)` (the stop byte IS the match) and `test` otherwise; each stratum is drawn half of each where it has both.")
rep("The draw (main's run, `r69list_evidence/draw.out`, `fresh69.tsv` sha256 93ad66e12b32d460eda4f015299bd605af34c22d070034bdfc73ff6771536445) picked N = 190 patterns: c1, c2, c3 and c4 30 each, `five` 10, `table` 60; no short stratum. Flags: default 95, `--no-captures` 95. Frequency: common 43, mid 67, rare 80. The former bit-test class: 32. Rows with d or w unread: 0. All 190 are made, none from the corpus.",
    open(counts, encoding='utf-8').read().strip())
# Z4 before the timing: the census only
rep("clang -O2 and -O3 give equal object code for O and N. Compile only, also: the object check (walk_bound.md rev 3 §4.2) runs; the stop-path bound listing (§4.3) and the x86 jump listing (§4.4) are printed and committed. A row the object check fails is a finding to main before the run. Neither listing blocks the run: a row the stop-path listing reads MERGED or UNREAD is counted and named, and the run goes ahead. A row that fails is a finding to main before the run; the list does not change.",
    "clang -O2 and -O3 give equal object code for O and N (the build job's census, r69ztime_prep.py). The object check (walk_bound.md rev 3 §4.2) and the two listings (§4.3, §4.4) are NOT run again for this population: job 105 ran them on the 606, whose 280 w = d = 0 rows are this class, and they block nothing. A row that fails is a finding to main before the run; the list does not change.")
# Z5 the texts: short as thousands of pieces, judged
rep("- **Natural** (`prose log source records`, plus `short`): `r69list_evidence/texts69.py REPO DIR` at the pinned commit; its hashes are\n  `texts69.sha256`.",
    "- **Natural** (`prose log source records`, plus `short`): `r69zero_evidence/texts69z.py REPO DIR` at the pinned commit; its hashes are\n  `texts69z.sha256`. Its four natural texts are texts69.py's byte for byte, the FIRST population's texts (`texts69z.py --check` shows their hashes equal `texts69.sha256`'s): main's R-11 item 3 keeps them (\"natural texts of 128 KB or more, as now\"); this population's patterns are fresh, and every mark is a ratio of two programs on the same text.")
rep("(`short` alone is a call figure, is never compared across texts, and holds 7,680 bytes because the log is shorter).",
    "(`short` alone is a call figure and is never compared across texts).")
rep("- **Made** (`none late dense near freq`)",
    "- **Short** (main's R-11 item 3; it REPLACES texts69.py's 7,680-byte `short`, whose 256 subjects were called again and again and can be learnt by the processor): 65,536 pieces of 8 to 40 bytes (main's R-14), 16,384 cut in turn from each natural text's SOURCE FILE, starting at the natural text's first byte and going on through the file, wrapping once (R-13: more of the same public texts, with no repeat), every piece different from every other, in ONE order shuffled by a fixed seed (random.Random(6911)), recorded in `short.order` (hashed in `texts69z.sha256`). The file is 1,652,830 bytes: OVER a 1 MB L2 cache, read in order, the same file in the same order for every arm (R-14). The driver (`r69z_drv.c` = u2time's with one change) calls the matcher once on each piece, the piece alone as the subject, in the file's order; a pass is the 65,536 calls, and the figure is cycles a call. For `short` the warm-up is ONE pass and each counted repetition is at least one whole pass (R-14). The driver change is checked by the arms' answers (different matches between arms fail it, below). `short` is JUDGED (below).\n"
    "  **The pieces proof (main's R-12 R2, R-13, R-14), run before this rule was frozen:** " + open(proof, encoding='utf-8').read().strip() + "\n"
    "- **Made** (`none late dense near freq`)")
# Z6 the null covers the judged cells, short included
rep("Per judged stratum: the 95th percentile over its cells of how far O2 is from O.",
    "Per judged stratum: the 95th percentile over its cells (`short` included) of how far O2 is from O.")
# Z7 the marks: 1 and 3 with short; mark 2 gone
rep("## Marks (word for word loopwhy's; stratum `c`)\n"
    "1. mean over patterns, N against O: no text above 1.00;\n"
    "2. natural texts together at most 0.92, `none` at most 0.90;\n"
    "3. natural cells above 1.10 of O: at most 2 %; made cells above 1.10: at most 5 %.",
    "## Marks (loopwhy's marks 1 and 3; stratum `c`)\n"
    "1. mean over patterns, N against O: no text above 1.00 (`short` is a text here);\n"
    "3. natural cells above 1.10 of O: at most 2 %; `short` cells above 1.10: at most 2 %, a line of its own, pooled with neither; made cells above 1.10: at most 5 %.\n\n"
    "Mark 2 (natural texts together at most 0.92, `none` at most 0.90) is NOT a mark for this population (main's R-12 R4): it asks\n"
    "for a gain, and main's R-11 item 4 asks whether N's loop is no slower than O's in the shape users get; marks 1 and 3 are that\n"
    "test. Mark 2 is still COMPUTED AND PRINTED on its own line. If the class is level (marks 1 and 3 hold, mark 2 not met), the\n"
    "landing says \"no gain on find-first sites\" in plain words. The numbers stay 1 and 3 so a reader of both verdicts compares like\n"
    "with like.")
rep("Natural = `prose log source records`; made = `none late dense near freq`; `short` is reported (median cycles a call), never judged.",
    "Natural = `prose log source records`; made = `none late dense near freq`; `short` is judged by marks 1 and 3 as above, on its\n"
    "own line in mark 3 (its median cycles a call is also printed).")
# Z8 reported apart
rep("Reported beside the verdict: the `five` stratum, short calls, undecided cells. The w = d > 0 rows, the w > d rows (d = 0 and d > 0 apart), and R-67's former bit-test class (three or four compares within one 64-value span, by walk_bound.md rev 3 §3.2's definition) are each reported apart with their counts, never judged apart.",
    "Reported beside the verdict: the `five` stratum, undecided cells. The `one` and `test` rows (column `wt`), the rare, mid and common rows (column `freq`), and R-67's former bit-test class (three or four compares within one 64-value span, by walk_bound.md rev 3 §3.2's definition) are each reported apart with their counts, never judged apart. Rows the build job's pieces listing names \"may be partly learnt\" (R-14) are printed beside the verdict; they stay in the list and are judged like every row.")
# Z9 outcomes
rep("`c` HOLDS: R-69 lands (walk_bound.md rev 3 §5, §6 in the landing merge; code critic round r448). `c` FAILS: no row; today's loop stays (walk_bound.md rev 3 §8).",
    "`c` HOLDS: this population's verdict holds. R-69 lands only when this verdict AND the first population's (`r69time_rule.md`, job 111) hold (R-11 item 2; walk_bound.md rev 3 §5, §6 in the landing merge; code critic round r448). `c` FAILS: R-69 goes back to main, whatever 111 says; there is no automatic narrowing to one class.")
# Z10 the reader
rep("`r69list_evidence/verdict69.py TIMES.out fresh69.tsv` (`--selftest`: 9 of 9 plus one case per D8 class; the D8 report-apart lines read the `d`, `w` and `bits` columns written at draw time, never a time, never a build).",
    "`r69zero_evidence/verdict69z.py TIMES.out fresh69z.tsv` (verdict69.py with Z1 to Z3 of its header: `short` judged with its own mark-3 line, mark 2 printed and not judged, the report-apart lines read `freq bits wt`; `--selftest`: 13 of 13 plus 7 of 7 for the classes; the report-apart lines read columns written at draw time, never a time, never a build).")
# Z11 the arms: the same commits as the first population
rep("O and N differ only by the lane's commits: R-67's re-based, `kit_compiler_block` and R-69's.",
    "O and N differ only by the lane's commits: R-67's re-based, `kit_compiler_block` and R-69's. They are the first population's commits (O c51bc6c0a27c, N 2e68a0b40), built again by this population's build job.")
# Z13 a short cell's figure is a call
rep("**Every cell over 1.10** is listed with its cycles for 4 KB before (O) and after (N),",
    "**Every cell over 1.10** is listed with its cycles for 4 KB (a call, for `short`) before (O) and after (N),")
# Z12 the first rule's own history stays, marked
rep("**AMENDED by main, 2026-12-30 about 11:30,",
    "**Carried from the first rule (it holds here unchanged): AMENDED by main, 2026-12-30 about 11:30,")
open(dst, 'w', encoding='utf-8').write(s)
print('wrote', dst, hashlib.sha256(s.encode('utf-8')).hexdigest())
