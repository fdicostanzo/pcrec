# r69shape: what R-69's unit P listings say about a user's build (reading plus small Mac probes; NO TIMING)

Lane r69shape (opus), branch `lane/memfn-r69job` (worktree r69job, from d42e8a1b6). No time, instruction count or jump count
of a timed run was read (none existed when this was written). Inputs: job 105's Linux outputs
(`r69job_evidence/linux/`: gcc 15.2), the Mac's (`r69job_evidence/mac/`: gcc-16, DIRECTIONAL), `r69run.sh`, the stop-path
reader `r69build_evidence/stoppath.py`, walk_bound.md rev 3 §2.2, §3.2, §4.3, §7, r69why's report. Probes and their outputs:
`r69shape_evidence/` (`probe.sh PCREC OUT` regenerates A.txt to D.txt; 11 s on the Mac).

## The answers, in plain words

**Main's premise does not hold: the build does not decide KEPT or MERGED. The pattern's class does.** The 606 reads
MERGED on 218 rows and the draw on 0 because the 606 holds 280 rows where the window is one byte (w = d = 0), and the draw
holds none: all 190 of its rows have w >= 1 (w = 1 to 6). That is by construction. Every PLAIN and GROUPED shape in
`fresh69.py` has at least two positions, and all 190 drawn rows are `made`. Within one class the two populations read
alike. Linux -O2 w > d, d = 0 in the 606: KEPT 50, MERGED 2, UNREAD 24. The draw, all w > d: KEPT 65, UNREAD 55.
Of the Linux 606's 218 MERGED rows, 216 are w = d = 0 (C.txt).

**(1) Which text is a user's build nearer to?** Both are the same library text, and a user's build is that text too. A
user calls `rx_search(s, n, startpos, caps)` with a subject and length known only at run time (match_api.md §3.1¶1).
The draw's objects are built `-O2 -shared -fPIC` and called through the driver's `dlsym`, so subject and length are
run-time values. The 606's `--emit-main` adds one caller, `main()`, which passes `argv[1]` and `strlen(argv[1])`
(cli.md §1.10¶1). That is a run-time subject too, not a fixed local one. Nothing in either build lets gcc fold the bound.
- **Probe A (DIRECTIONAL, gcc-16 16.2 arm64, -O2 and -O3).** Four rows emitted both ways: c0000 `[ab]|[cd]` (w = d = 0),
  c80439, g0030 and g0032 (w > d). Each read by the job's own reader. The verdicts are identical with and without
  `--emit-main` in every library function, at both levels. c0000 is MERGED in `rx_search`, `rx_search_in`, `rx_next`,
  `rx_next_n` and `rx__one_local` in the library build as well; the extra `main` copy only adds one more MERGED. The other
  three rows are KEPT both ways. On Linux too, the MERGED copies sit mostly in the library functions: `rx__search` 149,
  `rx_next_n` 125, `rx__one_local` 117, against 65 in `main`.
- **What makes gcc fold it.** At 270 of the 280 w = d = 0 rows, the window test `RX_MF1_WT(..)` is the text `(1)`: the
  stop byte IS the match (C.txt). After a stop, both outcomes of the bound leave the loop and differ only in the value
  returned. So gcc writes the bound as a select (`cmp; csel`) and not as a branch. Every MERGED row on the Mac (254 of
  254) and 214 of 216 w = d = 0 MERGED rows on Linux are of this kind.
- **Probe B (the one change, `r69shape_evidence/wl2.c`, DIRECTIONAL).** The same hand-reduced WL loop (d = 0, the mend's
  bound `c + W < n`), compiled `gcc-16 -O2 -S` with only the window test changed:

  | window test | W | run-time (s, n) caller | constant length 64, inlined |
  |---|---|---|---|
  | trivial `(1)` | 0 | `cmp x2, x1; csel`: no branch (MERGED) | `cmp; csel`: MERGED |
  | real byte test | 0 | `cmp x1, x2; bls L5`: the branch is there (KEPT) | gone (the loop's own `c < 64` exit implies it) |
  | real byte test | 1 | `cmp x1, x2; bls L5` (KEPT) | `cmp x0, 63; beq L22` (KEPT) |
  | trivial `(1)` | 1 | `cmp; csel` (MERGED) | `cmp; csel` (MERGED) |

  So the bound's compare is present or absent according to the window test, not the build. A constant length is the one
  build fact that also removes it, and only at w = 0 with a real test, where the bound is exactly the loop's own exit
  condition. The real emitted texts have no w >= 1 row whose test is trivial.

**(2) Does the MERGED shape need its own timing cells? No cells now. A named later trigger (D77).**
- **When a user's build produces it.** Always at a w = d = 0 site whose window test is `(1)`, whatever the build: library,
  `--emit-main`, a constant length, inlining, LTO. Also at a w = 0 site with a real test when gcc can see that the bound
  is the loop's exit. Probe B shows this with a constant length through inlining; c0040 and c80436 `(?m)\s$` show it on
  Linux with no constant. No build merges a w >= 1 bound with a real test: probe B at W = 1, and probe A's three rows.
- **Why it needs no cells for the bound.** At a `(1)` site the loop stops once per call (the first stop is the match).
  There is no run of failing stops, and failing stops are the only place where r69why's cause lives (one fewer branch a
  stop, more mispredicts). The merged bound costs one `csel` per call.
- **What the DONE WHEN, as ruled, does not cover.** The DONE WHEN (R-69: "R-67's own marks ... on patterns neither run
  has seen") is met by the draw in its words. But neither R-67's draw nor R-69's ever held a w = d = 0 row: the samplers
  cannot make one. At those 280 census sites (77 % of the 365 covered rows), R-69 also changes the hot loop itself, from
  today's index walk to R-67's pointer walk. So the find-first one-loop form is untimed there, separately from the bound.
  This is a population gap in the sampler, not a MERGED question.
- **Recommendation.** No cells tonight: the rule is frozen and the gap is not the bound's. Main should name the gap in
  the verdict's report. Trigger (D77): the first timing whose population holds w = d = 0 rows (a draw that admits
  one-position shapes or corpus rows), or a measured loss at a find-first site. Either one owes a timing of the one-loop
  form at w = d = 0.

**UNREAD on Linux (draw 55 of 120, Mac 4): mostly a gap in the reader's x86 port. The rest is not read yet.**
- **Class A, 30 of the 55: the whole c1 stratum.** These rows have a one-sided stop set, `x <= N` or `x >= N`. On x86 the
  compiler tests the byte in memory with one `cmpb $imm, (reg)` and no byte load. `stoppath.py`'s x86 table counts only
  `movzb*`, `movsb*` and `movb` as byte loads, so it never finds the walk loop. It finds only WT's loops, whose stop paths
  hold no marker, and the row reads UNREAD. On arm64 the byte is always loaded (`ldrb`), which is why the Mac reads these
  rows.
  - Evidence (DIRECTIONAL): clang, targeting x86 and reading gcc's arm (`-U__clang__`), reproduces it on 30 of 30 c1
    rows and on 0 of 30 c2 rows, the same split as gcc 15.2 (D.txt). The listing shows `cmpb $-18, (%rdi)` as g0000's
    stop test with the marker at the stop (`g0000_clangx86_excerpt.txt`).
  - The 606's Linux-only UNREAD rows are the same kind: 52 of its 57 w = d = 0 UNREAD rows have stop sets built only from
    one-sided compares.
- **Class B, 25 of the 55: c3 17 and c4 8, chains with a range term.** The cause is NOT read. On the Mac, clang on x86
  reproduces only 7 of them, so this is gcc-specific. 14 of c3's 17 are in the former bit-test class (`bits=1`; c3 reads
  UNREAD on 14 of its 19 `bits=1` rows, against 3 of 11 `bits=0`).
  - HYPOTHESIS: gcc 15.2 turns the chain into a bit test, and the reader cannot pair the loops.
  - Reading it needs the Linux listings: job 105's `pre/sp_draw-O2/<id>/` on the Linux box. This lane did not reach them.
- **Does it weaken tonight's claim?** Not the verdict. The listing has no red condition (§4.3), the marks read times, and
  the hard gate on the bound is the shape check on our text (§6.2, S6075). It does weaken D233 cause-reading for c1 and
  for the 25 class-B rows. If a c1 cell lands over 1.10, the listing cannot say whether the bound survived on x86, so the
  x86 listing must be read by hand. That stratum is where R-67's one-compare losers were: g0018 `[\x00-&]{2}[a-z]\b` and
  g0023 `([\x00-"]{5})(?=\W)` are both one-sided.
  - The fix is listing-only: add the compare with a memory operand (`cmp[b]`/`test[b]` with an immediate and a `(..)`
    operand) to the x86 byte table as a load.
  - It is not this lane's to make: `stoppath.py` is a job input, frozen. The pre-run's object check is the same reader's,
    so main rules whether it lands before or after the run.

## Also found
- Linux -O2 reads 2 w > d rows MERGED that the Mac reads KEPT: c80439 `\b[0-9a-f]{32}\b` and c80466 `\b[0-9a-f]{8}\b`
  (`-e utf8`, former bit-test class, in `rx__next`). Their cause is not read, and they are not in the draw.
- The Mac arm64 reading of the same w = d = 0 rows has all 10 real-test rows KEPT and every `(1)` row MERGED or UNREAD.
  That matches walk_bound.md rev 3 §2.2's list of 10 KEPT rows exactly: that list is the real-test rows.

## Standing questions (docs/design/CLAUDE.md)
Measurement regime: compile-only listings. No time was read or needed; the Mac ones are DIRECTIONAL. Independent control:
the class split uses `wdcensus_mend.txt` (r69d2) and the emitted text's own `RX_MF1_WT` token, not the reader. Probe B
changes one token. What moves when data is regenerated: the draw's w distribution moves only with `fresh69.py`'s shapes.
The 606's class counts move with the census.

## STATE AT HANDOFF
- STATE: done. Three answers written, probes committed in `r69shape_evidence/` (probe.sh, wl2.c and its four listings,
  A.txt to D.txt, the clang x86 reading, the g0000 excerpt).
- No job file and no file under `r69job_evidence/` was changed. pcrec was built at N's source into lane scratch only
  (`/var/tmp/pcrec-claude/scratch/r69shape/bN`).
- No rulings file named; none applied.
OWED: none (nothing of this lane's is owed; the probes ran and are committed).
- OPEN for main: class B's cause (25 draw rows, c3/c4), which needs job 105's Linux listings (`pre/sp_draw-O2/<id>/{subj,cut,mark}`)
  read by hand or by an instrumented `stoppath.py reread`; main's ruling on the x86 byte-table fix to the reader (after
  the run, listing only).
