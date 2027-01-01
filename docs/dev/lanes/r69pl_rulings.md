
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
