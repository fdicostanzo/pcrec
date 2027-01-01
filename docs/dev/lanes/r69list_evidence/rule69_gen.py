import sys
src, dst, mainsha = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding='utf-8').read()


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)


# D1
rep("# r67time: the reading rule for the kit's one-loop text (R-67; FROZEN before any pattern of the list was timed)",
    "# r69time: the reading rule for the window search's one loop with its stop-path bound (R-69; FROZEN before any pattern of the list was timed)")
# D2
rep("Written 2026-12-30 by lane r67list, which did not build the loop. SEEN before it: loopwhy's results (a hand-made form on other\n"
    "patterns) and the kit design's static counts (`docs/design/memfn/walk_loop.md` rev 1 on `lane/memfn-r67`). NOT seen: any time or\n"
    "any instruction or jump count of the kit's text, or of any arm on any pattern below.",
    "Written 2027-01-01 by lane r69list, which did not build the loop. SEEN before it: R-67's timing result (`r67time_result/`), r69why's\n"
    "report and evidence, walk_bound.md revs 2 and 3, review r447 with its re-check (`fixind_rev2.md`). NOT seen: any time or\n"
    "any instruction or jump count of R-69's text on any pattern of the list.")
# D3
rep("The default text of the kit's R-67 branch, compiled by gcc: the window search's byte walk as one loop.",
    "The default text of the kit's R-69 branch (`lane/memfn-r69`: R-67 re-based, `kit_compiler_block`, the mend), compiled by gcc: the window search's byte walk as one loop with its stop-path bound.")
# D4
rep("`r67list_evidence/fresh3.tsv`, 190 patterns, columns `id src cmps pattern_esc args stratum freq share`.",
    "`r69list_evidence/fresh69.tsv` (walk_bound.md rev 3 §3.2), N patterns (N = the row count of `fresh69.tsv`, printed by its draw; the table's counts below are the QUOTAS, and a stratum with fewer rows in `fresh69.tsv` is short: it is judged with the rows it has, `c` together), columns `id src cmps pattern_esc args stratum freq share d w bits`.")
EXTRA = open(sys.argv[4], encoding='utf-8').read().strip() + ' ' if len(sys.argv) > 4 else ''   # the draw's counts, written by the commit that adds the rule (R-4)
rep("Classes were read from the emitted text of the pcrec of commit `dec1063a3`.",
    EXTRA + "Classes were read from the emitted text of the pcrec of commit `%s`." % mainsha)
# D5
rep("O and N differ only by R-67's commits (R-68's limits are not in N).",
    "O and N differ only by the lane's commits: R-67's re-based, `kit_compiler_block` and R-69's.")
rep("- **O**: today's loop: pcrec built from the merge base of the kit's branch with main (main without the branch).\n- **N**: the kit's branch, its default.",
    "- **O**: today's loop: pcrec built from the merge base of the kit's branch with main (main without the branch).\n- **N**: the kit's branch, its default. ONE N arm: no T, no per-T arms.")
# D6
rep("clang -O2 and -O3 give equal object code for O and N. A row that fails is a finding to main before the run; the list does not change.",
    "clang -O2 and -O3 give equal object code for O and N. Compile only, also: the object check (walk_bound.md rev 3 §4.2) runs; the stop-path bound listing (§4.3) and the x86 jump listing (§4.4) are printed and committed. A row the object check fails is a finding to main before the run. Neither listing blocks the run: a row the stop-path listing reads MERGED or UNREAD is counted and named, and the run goes ahead. A row that fails is a finding to main before the run; the list does not change.")
# D7
rep("`r67list_evidence/texts3.py REPO DIR` at the pinned commit; its hashes are\n  `texts3.sha256`. New stretches, neither u2time's nor loopwhy's.",
    "`r69list_evidence/texts69.py REPO DIR` at the pinned commit; its hashes are\n  `texts69.sha256`. New stretches, neither u2time's nor loopwhy's nor R-67's. The `log` text is bytes 862144 to 1000000 of `apache_logs.txt`, 137,856 bytes, not 262,144 (main's ruling R-4 (a)): the one part of that 1 MB file that neither R-67's, u2time's nor loopwhy's log uses, and every longer stretch shares 4 KB blocks with one of them. It stays natural text, its patterns are fresh in any case, and every mark is a ratio of two programs on the same text. Every figure is cycles a BYTE (a 4 KB figure is 4096 times that); no figure compares cycles a call across texts of different length (`short` alone is a call figure, is never compared across texts, and holds 7,680 bytes because the log is shorter). The program repeats a text until MIN_NS of counted time, so the log takes about 1.9 times (262144/137856) the passes of the others for the same time; rounds, placements and MIN_NS are R-67's and do not change.")
# D8
rep("Reported beside the verdict: the `five` stratum, short calls, undecided cells.",
    "Reported beside the verdict: the `five` stratum, short calls, undecided cells. The w = d > 0 rows, the w > d rows (d = 0 and d > 0 apart), and R-67's former bit-test class (three or four compares within one 64-value span, by walk_bound.md rev 3 §3.2's definition) are each reported apart with their counts, never judged apart.")
# D9
rep("A loss goes to\nthe owner only with its exact cause read from the emitted code (D233).",
    "A loss goes to\nthe owner only with its exact cause read from the emitted code (D233). Every cell over 1.10, under HOLDS or FAILS, goes to main with D233's four parts: the emitted loop or instructions that cost more, the row that chose them, a check that changes one thing and moves the figure, and whether the same loss exists today on another route.")
# D10
rep("`c` HOLDS: the kit's row as designed, 1 to 4 compares. `c` FAILS: no row; today's loop stays.",
    "`c` HOLDS: R-69 lands (walk_bound.md rev 3 §5, §6 in the landing merge; code critic round r448). `c` FAILS: no row; today's loop stays (walk_bound.md rev 3 §8).")
rep("not R-67's.", "not R-69's.")
# D11
rep("`r67list_evidence/verdict3.py TIMES.out fresh3.tsv` (`--selftest`: 9 of 9).",
    "`r69list_evidence/verdict69.py TIMES.out fresh69.tsv` (`--selftest`: 9 of 9 plus one case per D8 class; the D8 report-apart lines read the `d`, `w` and `bits` columns written at draw time, never a time, never a build).")
# D12
rep("**Main ruled (2026-12-30, before any time was read): every loopwhy text stays judged, `dense` and `late` included; none is report-only.**",
    "**Carried from R-67's rule (main's ruling of 2026-12-30, before any time was read, holds for R-69 unchanged): every loopwhy text stays judged, `dense` and `late` included; none is report-only.**")
open(dst, 'w', encoding='utf-8').write(s)
