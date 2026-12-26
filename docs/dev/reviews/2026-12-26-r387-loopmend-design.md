# r387: loopmend a9b72abd9, the byte loop's table form (design round, read-only). 2026-12-26

RULINGS (main, 2026-12-26, before any timing), lane loopfix: F1 FIX-NOW: a wrong answer from another compiler prints VETO, a void or incomplete file OWED, each with a selftest. F2 FIX-NOW: "compares written" in the design, the report and the row's condition; the owner is told. F3: NO mark moves. A landing condition of MAIN's instead, stated now: every single cell over 1.10 is read with its cause before the kit row is built, and a cell over 1.25 on `none` or `late`, or a `short` mean over 1.00 with more than a quarter of its cells over 1.10, goes to the owner, whatever the verdict line says. The smaller points: README line, the job's last line repeats verdict.txt's first, the design's four readers. The stop offset below 0: the planned G2 case is a condition of the build.


**Verdict: GO for tonight's run after F1 (ana.py, 1 line). No finding moves a mark. The Mac bundle is SAFE TO RUN.** No time was read or is quoted.
Tools and repros: `/var/tmp/pcrec-pcrec/scratch/crit-r387/w/` (sim.py, sim2.py, boot.py, k.py, cmpk.py, corp.py, edge.py, proto.diff).

## Findings, ranked
**F1. FIX-NOW (ana.py; the rule is right, the script is not). A wrong answer from another compiler does not veto.** The rule: "A veto: ... or a wrong answer". Made-up data with clang's answers differing
(sim2.py, first case) prints `VERDICT: LAND AT 3, unless another compiler vetoes`, then `RED: no verdict` for clang: the word VETO never appears. Same for a clang or Mac file with a missing round. A noisy Mac prints VOID
under a standing LAND line. Proposed: for a compiler that can only veto, a wrong answer prints `VETO: wrong answer`; missing round or VOID prints `OWED: this compiler is not read`; a selftest case for each.
**F2. FIX-NOW (words, before the owner reads them again). "Compares" are the ones WRITTEN, not the ones gcc makes.** `kit_set_test` writes a range as two; gcc makes it one, and merges further (`k.py`, loop compiled alone with -O2;
the real programs of n037, n063, n069, n109, n211 read too). `[A-Za-z0-9]`, the report's example "by six comparisons on every byte", is two in the machine code; `[A-Za-z]` is one (written 4).
| written | gcc's compare instructions in the loop: patterns | with a bit test |
|---|---|---|
| 3 | 1: 1, 2: 29 | 1 of 30 |
| 4 | 1: 12, 2: 17, 3: 1 | 7 of 30 |
| 5 | 1: 11, 2: 12, 3: 7 | 17 of 30 |
| 6 | 1: 2, 2: 14, 3: 14 | 10 of 30 |
So `[0-9-]` (3) and `[A-Z0-9]` (4) cost gcc the same two, and 3 against 4 is not a step in work. The rule judges written compares, consistently, and stays valid. Proposed: report and design say "written"; the design's
regime line says gcc, not only clang, makes bit tests; when the run is read, main prints the gain by gcc's count beside the groups, as a report only (the rule forbids taking a number from it).
**F3. OWNER/main, only before the run: harmful rows that pass** (sim.py, all give LAND). (a) `none` or `late` have no limit on one cell: 6 of 30 patterns at 1.6 on `none`, or 4 of 13 at 2.0 on `late`, pass, since C and D do not list them.
(b) 13 of 30 patterns at 1.24 on `short`, the rest 0.87: pass (mean 1.03, none over 1.25). Unlikely from the study's figures. Proposed: leave the marks; ana.py already prints each cell over 1.10, so main reads those lines before landing.
**F4. PLAN. `near` is thin, and it is where the study's mend lost (2.00 and 1.42).** Patterns with a `near` text: 14, 12, 5, 10, 11 at 3, 4, 5, 6, 7+. In group 5's judging half it is 1, so mark B skips it there (as it skips `late`, 3).
Only path 2 (LAND AT 5 or more) uses halves. Proposed: a landing at five by path 2 says so. New patterns now would reopen the population: not worth it.
**F5. FIX-NOW (README line, no change to run.sh). The bundle fails in a directory whose path has a space:** the text list is unquoted; every program prints BAD and it ends rc 1 (run, `mac/sp ace`). Say "unpack it where the path has no space".
Also say that with only Apple's compiler (`gcc` is clang there) one compiler is timed: the rule names gcc and clang on the Mac, and the script does not say that gcc is missing. gcc-13 to gcc-17 are looked for by name.
**F6. PLAN (job). A second run is refused:** the rule has a void run repeated once, but `--dry-run` stops when `timing/result.tsv` exists. Say in the job's header to move the directory by hand. The job also ends rc 0 on RED, VOID or DROP: read `verdict.txt`, not the rc.
It reads ana.py from the lane's worktree: do not prune that before the run.
**F7. FIX-NOW (design text). Two gaps in "What moves":** readers of the id or of the stop's test kind, `memfn/tests/g2/g2_win_gen.c`, `run_g2_win.sh` (its counts for B-walk), `d27_frame.c` line 1018, S2992, are not listed;
and the new row is keyed by WALK, so D1w sites reach it too (one member, one compare: never picked; a sentence).

## The questions
1. **Rule and script agree** on: yes at 3, 4, 5, 6; drop; a loss in one text only; wrong answer here; missing round; null of 5 %; one cold cell over. Exceptions: F1. **By chance:** the frozen marks A to D over the study's committed
night data (its own-cursor-and-table arm; its texts, no `freq`, `short`, `cold`): groups 4, 6 and 7+ pass as they are, group 3 fails (B on `dense`, C). 2,000 redraws of 30 for group 4: 96 % pass; with 2 % more noise a cell 79 % (C is what fails);
with 5 % 12 %, but then the null voids the run first (its limit is 5 % at the 95th percentile). So C is the tight mark, not a dead one; A decides little at four and up; the controls fail in every made-up case, as they should.
2. **Population:** none of the 143 is in it by pattern. By STOP SET, 5 of 30 at four are ones the study timed (`[A-Za-z]`, `[a-z0-9]` with a condition beside them), 3, 2, 4, 6 at 3, 5, 6, 7+: new patterns, partly known loops; acceptable, say it.
The thirty at four are what people write (identifiers, hex, separators, quotes, digits with signs); 21 distinct sets. Texts: natural cells at four spread over stop densities from under 0.1 % to over 70 %, `freq` gives random clusters.
Not there: calls on 1 to 4 KB texts. `short` is the harder case for the table, so not asked for.
3. **The arm is the row: yes.** K equals today's compiler output byte for byte, 170 of 170 (two line breaks round the loop apart). R equals the design's text; I built the design's row (proto.diff, in a borrowed tree, returned): kit text = timed text on
199 of 199 patterns at four or more, 116 of 116 below unchanged. K and R agree on 509,545 calls: empty subjects, a stop on the last byte, starts up to and past the end. The table's 256 bytes are in F, its cold cost in E.
**Offset below 0: in no pattern of the run and in none of the corpus's byte loops** (corp.py, 7,102 patterns, with and without groups), so only the planned G2 case will ever test it: that case is required, not optional.
4. **The design works in the code.** With the prototype both askers work; the corpus: 14,204 builds, 217 gain the table, 13,987 byte-identical, no refusal, no other change. The rule for the check is enough: a predicated row placed under the plain one is
refused too. `w->table[]` is filled before the predicate asks. The reply to pcrec carries no `ren`, so ask and define cannot differ by it. Other readers of `ren_search[]` (`wf_arm_pick`, `wf_ren_check`, `wf_stmt_row`) skip E-find or are changed by the page.
The count equals the written text at 0, 255, one byte and inverted sets. The form is the simplest that keeps the ruled shape.
5. **Mac bundle: safe to run.** Read line by line and run traced: it writes only in the directory named (the compiler uses the system's temporary directory, as always), leaves the bundle untouched, opens no socket, installs nothing, no personal name, path or address in
998 packed entries (the archive's owner field says `pcrec`). It equals the committed run.sh and drv.c. If no compiler is installed macOS itself will offer to install one: decline.
6. **Job:** dry run rc 0, 7,140 programs; est 800 s and cap 1,500 s fit its own arithmetic; core 6 only (builds are one at a time, not pinned); a failed build or a missing text says so and ends rc 1. It leaves about 700 small built files under `timing/`.

## Not verified
Any time; the Mac itself (its cache-flush lines, bash 3.2: read only, nothing newer used); whether the null holds; sanitizers on the prototype; `make test` on it.
