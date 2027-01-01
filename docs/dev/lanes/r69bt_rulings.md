# R-69 v2 rulings (main, 2027-01-01, with the OWNER'S GO)

R-0 THE OWNER, verbatim: "Go on trying a new thing with the loop. Time when available". R-69 gets a SECOND VERSION.
1. BUILD P1 first (r69zwhy_report.md "Proposal only"): ONE loop for every row, `while (p < l && !STOP(*p)) p++;` then the stop block, on a NEW branch from lane/memfn-r69 (9bfb41d76). lane/memfn-r69 stays as it is. P2 (the #else walk where WT is (1)) is the FALLBACK ONLY, if the listing shows that P1 cannot meet the bar. Main: "I would rather have one shape than a case."
2. THE BAR, by listing and BEFORE any time:
   - no row takes more taken jumps a byte in N than in O;
   - the `wt test` rows keep the single back edge.
   It is read on gcc 15.2 x86 (main runs the listing script on Linux) and on gcc arm64 (the Mac, gcc-16). There is ONE script that takes both build dirs and prints the count per row for ALL rows of BOTH populations (fresh69.tsv 190 and fresh69z.tsv 133), not only the 19. Objects under clang must be equal to O's, or explained.
3. Start writing now. FREEZE the text only when the x86 listing of TODAY'S N (2e68a0b40) has CONFIRMED the cause (N 2 taken where O 1; Nelse reads as O). If it REFUTES the cause, STOP and tell the manager.
4. THE TIMING: both site classes (w=d=0 and w>d) in ONE job with ONE rule, frozen before any cycle, on patterns that NEITHER population has shown (a fresh draw). The seen rows may be PRINTED beside it, never judged.
   - The null has to be able to HOLD. Decide from today's void runs how (more placements, or a figure per cell that placement cannot split), say why, and keep the marks.
   - Short is 65,536 pieces, as now.
5. BOX: building and timing any time before 19:45 today, or after 01:05 tonight. Files go to main as before; main reads, dry-runs and queues them. Linux pins and cloud runs come only after a HOLDS.
6. A code critic round on the new text before landing; MAIN runs it.

R-1 (main, 2027-01-01):
- abi: KEEP 126. Main renumbers at the landing if the order turns.
- Job names: 107-kit-r69v2build (not timed; it must END before 19:45) and 114-kit-r69v2time-gcc (not before 2027-01-02T01:05; main takes the time out if it is ready sooner).
- The build job's files must reach main by 18:30 for tonight's timing. If that slips, it runs tomorrow. Do NOT shorten the draw check or the null choice for it.
- Main's data lands on lane/memfn-r69data at about 13:50.

R-2 (the kit manager, in-build, 2027-01-01; from main's R-2 to lane r69b: "a mend that only works for one of the two classes may also land for that class alone, if the new timing's marks hold for it and the other class keeps today's text"):
- verdict69b.py prints one VERDICT line PER CLASS, `VERDICT c.wd=HOLDS|FAILS|VOID` and `VERDICT c.z=HOLDS|FAILS|VOID`. Each decides ITS OWN class.
- The combined line (FAILS if either fails, else VOID if either is void) comes LAST.
- The rule says so.

R-3 (main, 2027-01-01, after its x86 run of today's N): THE CAUSE on x86 is mostly the INSTRUMENT, not N's text. Stop any w>d mend.
1. The listing (jumps_all at ce851baf1), today's N:
   - fresh69: 190 read, fail 0, ok 169, unmatched 21;
   - fresh69z: 133 read, fail 2 (z0098 O 1 N 2 on 218 of 248 bytes; z0101 O 1 N 2 on 205), ok 109, unmatched 22;
   - g0004, g0024 and z0071 are ok, one taken jump in both arms; Nelse: fail 0.
   The output (scratch/r69b_x86.tgz) comes on lane/memfn-r69data.
2. WHAT DIFFERS is where the loop SITS. mkso's `.skip` at the top of the file does not reach N's loop, because a `.p2align 6` earlier in N's assembly takes the padding up again.
   - In the timed objects, N's loop head is at offset 48 of its 64-byte line (z0071, g0004, g0024, z0098) or 44 (z0065, z0074) in ALL FOUR placements, and the loop crosses the line.
   - O's loop moved for most rows, or was pinned in a good place (z0071 O: 32 in all four).
   - So the four placements never varied N.
3. CHECKED by moving only the function (padding in the .s right before rx__search, offsets 0/16/32/48; 3 repeats, cycles a byte, prose then none in one process; figures are none's): N costs more ONLY where its loop crosses the line.
   - g0004: O 1.01 in all four; N 1.01, 1.01, 1.01, and 2.01 at the crossing. g0024 is the same.
   - z0065 and z0074: O 2.01; N 2.01 and 3.01.
   - z0069: O and N both 1.51 and 2.01. z0067 and z0070 are the same as z0069.
4. REAL LOSSES left at equal positions:
   - z0098 1.36 to 2.20, z0101 1.29 to 2.14 (the 2 jumps; P2 mends them);
   - z0071 1.51 to 2.01 and g0060 1.51 to 2.01. These take one jump each and are NOT explained yet. Both appear only when another text ran before in the same process; run alone they are 1.51 and 1.51.
SO: 111's FAILS and 113's two VOIDs were read with an instrument that held N in one bad place. They stay recorded as they are, nothing lands from them, and the new timing decides.
FOR v2:
(a) KEEP P2; no mend for w>d for now.
(b) The placements: pad RIGHT BEFORE the function that holds the walk, in the .s, and PROVE before any cycle, by listing, that in every row and arm the loop head takes all four offsets.
(c) That does not guarantee the same number of crossing positions per arm; PRINT them per arm.
(d) List which earlier verdicts used this mkso (R-67, R-71, R-72), with whether N or O was pinned; change nothing.
(e) Explain z0071 and g0060.
Main commits the data and runs the draw now, then the P2 reading.

R-4 (main, 2027-01-01):
- The v2 draw is on lane/memfn-r69bt at fc8b8be6c (fresh69b.tsv, draw.out, check.out), one commit on 8b3e8c53b.
- A .skip before the file is taken up again whenever the object's .text is ALIGNED to 32 or 64. Main's own unit C timings have it too: of 250 patterns, 77 had main's function at one offset in all ten placements.
  - The audit (r69pl) reads each object's SECTION ALIGNMENT (`objdump -h`), not only the listings.
  - The placement proof (r69bt) reads it too.
- A `.p2align 6` INSIDE the walk's function is different: it pins the loop whatever the padding, and that is a real property of the text. The proof COUNTS those rows separately and does NOT fail on them.
- Queue: main's own re-timing (115, about 20 to 30 min) also wants the box before 19:45. 107 goes first if it is there first.

R-5 (main, 2027-01-01), the v2 NULL is ACCEPTED:
- The figure: per placement the MEDIAN of its 4 rounds (the mean of the middle two), then the MEAN of the 4 placements, the same for every arm.
- The 3 % void limit and the marks are unchanged. The two classes are judged apart, each with its own null; the combined line comes last.
- Main recomputed it from the raw times.out, O and O2 only (absolute ratio over all cells), giving null p95:
  - by the mean of mins: 3.89 / 3.38 / 2.38 %;
  - by the mean of medians: 1.82 / 1.63 / 1.61 %;
  - by the median of medians: 1.40 / 1.42 / 1.49 %, with worst cells of 47, 50 and 38 %.
  The same conclusion, and the reason for rejecting the median of medians holds.
CONDITIONS, both PRINTED and neither judged:
1. Today's figure (the mean of mins) is printed beside the judged one, for every stratum and class, so a verdict that turns on the choice of figure is seen as such. If the two disagree on a class's verdict, that class's line says so in its comment; the NEW figure decides.
2. PER ARM: the share of (cell, placement) whose 4 rounds fall into TWO LEVELS (max over min above 1.10), and the share of rounds at the upper level. If N is at the slow level clearly more often than O, that is a real cost that a median of 4 can hide, and main reads it before landing.
The rule STATES that the figure was chosen after reading 111 and 113, O against O2 only, and that the v2 draw was not timed before the rule's commit.
The rule is COMMITTED only after main's P2 x86 reading.

R-6 (main, 2027-01-01, after its three runs):
1. P2 (6def6554c) PASSES the x86 bar: fresh69 fail 0 (ok 169, unmatched 21); fresh69z fail 0 (ok 111, unmatched 22); fresh69b fail 0 (ok 232, unmatched 38). z0090 and z0071 read 1 jump each; z0098 and z0101 no longer fail.
2. The branch hypothesis is REFUTED: endback.py refused, because P2's z0071 is already END.
3. Main TIMED P2 against O on fresh69z only: 111 matched rows, four offsets with the function padded, cycles a byte on `none`, the mean of rows, alone then after prose.
   - END->BYTE (37 rows): O 1.95, P2 1.28; after prose 2.31 to 1.35; 33 faster, 0 slower by over 0.2.
   - BOTH->BYTE (7): 2.36 to 1.22.
   - BYTE->BYTE (39): 1.34 to 1.36; 2 slower by about 0.25.
   - END->END (26): 2.05 to 2.04; 1 slower by 0.25 (z0033).
   fresh69b was NOT timed. The RULE DISCLOSES that main read P2's cycles on fresh69z before the rule's commit, with these figures. The marks do not move.
4. smoke_place: so COMPLETE 36; PLACE PROOF FAIL 4 of 9 (z0065 and g0004, arms O and O2). The walk function rx__search takes 0/16/32/48 and its loops all four offsets, but the exported rx_search after it is pinned. MEND: judge ONLY the function that holds the walk, and PRINT the others.
NEXT: mend the proof; freeze the tip (the manager's mover check against 6def6554c); commit the rule; queue 107 (it must END before 19:45) and 114 (not before 01:05). Main reads 107's proof before 114 runs.
