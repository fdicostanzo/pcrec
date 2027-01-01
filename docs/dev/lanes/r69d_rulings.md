# r69d rulings (kit manager -> lane)

R-0 (2027-01-01): charter as briefed. Design only, no src change, no timing run.

R-1 (main, 2027-01-01, on walk_bound.md section 10 at f1de0fd1f; each may still move if r447 finds otherwise):
- Q1: S6075 CONFIRMED. S5990-S5999 and S6017 keep their ids: none is on main, and every branch that holds them holds the same row names. Re-check by grep at the re-base.
- Q2: the 0.97 margin is ACCEPTED. It equals the null's own limit, a tie goes to the chain, and marks 2 and 3 guard the tails. If A's null comes out over 3 %, A is void as written; the mark does not move.
- Q3: the shared #if constant gets its OWN commit before the build, with the proof that no emitted byte moves (the kit's texts compared over R-67's census population). It lands in the same merge, and that commit is not an abi event.
- Q4: AGREED: the list lane may start beside the build once main has ruled r447. Seed, rule, draws and reader are committed before any cycle of A is read, and the builder does not see draw B before T is set.

R-2 (main, 2027-01-01: r447 RULED; every proposed disposition in docs/dev/reviews/2027-01-01-r447-memfn-walkbound-design.md is ACCEPTED except as changed here). Write rev 2.
1. THE BIT TEST LEAVES R-69: T = none, by main's ruling and not by a draw. This amends R-69's "only where it earns its place". Main's reasons:
   - it loses at three compares;
   - at four the reading is 0.870 against 0.915 for compares, a lead and about 5 %, which does not pay for a second row, a calibration draw, a two-population job and a landing that differs by outcome (D77);
   - PR4 expects no more than "roughly even" at four.
   So delete `wl_bits`, the row `walk-loop-bits`, §3, draw A, and S5994/S5998. One row remains, `walk-loop` (deny); the registry floor goes from 26 to 27. Keep the figures and the idea in memfn/docs/ideas.md, with the trigger "a measured loss at a four-compare site".
   F8, F14, F15's second half, F16, Q2 and Q5 then have no subject: answer each in one line. F15's first half stays: VOID means the same list runs again, unchanged.
2. F1: write the bound test at EVERY covered site, w = d included: one form, no special case for 3 rows. Correct the sentence, and report the w = d > 0 class apart.
3. F2: the census counts the bound's compare on the stop path per function and per inlined copy, with the w = d = 0 rows as its positive control. It must be shown red on S6075's object.
4. F3: a listing, not a gate; say so.
5. F12: R-67's rule verbatim plus a diff list. The clause "different matches between arms fail it, whatever the times" is not negotiable.
6. F17: one draw only (your draw B), with every input of the seed and order written down. The list lane may start once rev 2 is checked.
7. F20 and F27 (1): AGREED. One writer `kit_compiler_block`, in its own commit before the build, with byte identity over R-72's 684 rows (default, forced, denied) and R-67's 606. F19's check then follows from it. F27 (2): PLAN, with the trigger as written.
8. F23: the landing is an abi event because it adds macros. Main gives the number at landing (125 is unit C's).
THEN one fresh critic re-checks rev 2 (fix-induced lens, under r447, no new number). The build starts after main's word on that; its code round is r448.
R-1 Q2 (the 0.97 margin) and Q4's draw A have no subject now (R-2 item 1). Q1 and Q3 stand, with Q3 as refined by item 7.

R-3 (main, 2027-01-01: r447's rev-2 re-check RULED; review addendum 1, fixind_rev2.md). Write rev 3, then BUILD (D249's go); no further design round.
1. THE FOLD CENSUS (§4.3) BECOMES A LISTING, NOT A GATE: no red condition, no floor, no main decision before the run. This amends R-2 item 3. If gcc folds the bound back, the timing marks fail by themselves, and the listing then helps name the cause (D233).
   - FI-4 / Q6: neither UNREAD nor MERGED blocks the run; both are counted and their rows named. Say so in D6.
   - FI-1: drop "red on S6075". Keep a selftest of two small planted listings (one merged, one kept), nothing per compiler.
   - FI-2: pair by the marked loop's index, as dup4.py does.
   - FI-3: MERGED dominates UNREAD. No more work on that reader.
2. FI-5, FI-6 (the three columns written at draw time), FI-7, FI-8: FIX-NOW as proposed.
3. FI-9 to FI-15 as proposed:
   - FI-9: no constants; counts per macro at BASE, NEW equal to BASE, a floor above zero.
   - FI-10: a condition argument of NULL writes one arm; one writer of the #define line.
   - FI-11: both arms are finished text before the first print, so the writer cannot fail halfway.
   - FI-15 is part of the kit_compiler_block commit.
4. FI-16 NOTED: the merge is gated, not step (1).
5. ORDER: rev 3; then the list lane and the build side by side, with the kit_compiler_block commit first, carrying its byte identity; then code round r448 on the result. The builder does not see the draw before its text is frozen.
6. r448 is asked for: the owner's comment; the check that reds on S6075 (that one, on OUR text, stays a hard gate); and the S-row anchors in pffind.c.

R-5 (main via the manager, 2027-01-01): unit B's ANSWER leg also runs tests/mixed (the owner wants intersections and the newer features in the patterns that test an optimization). The report states how many of its patterns reach a WL site; 0 is an answer. The blinding is unchanged.

R-6 (main, 2027-01-01): R-69's abi number is **126**. Unit C (125) should land first, after its timing at 01:05 tonight; if it does not, main renumbers at the landing. So EVERY reader of the number, found by grep, goes in ONE commit of its own. Unit A's proof is accepted as stated; r448 re-reads it. The Linux items (run_landmark_walk.sh §5, inside the cloud `test`; S5990) go to the cloud ONCE from the built tip, with R-69's other rows. List every row id for that mechrows run in the report. The identity pins that need a Linux sha are OWED, with their exact command.

R-7 (kit manager; main AGREED): the PLACE CLAUSE uses option (2). The vector level's one-arm WL pair goes in its own bracket DIRECTLY AFTER the WL block, not after the WV pair, and bracket B does not move.
- Why: moving bracket B would move bytes at every vector-level window site (D77); this moves bytes only where WL exists.
- Add a short "rev 3.1 note (build)" to walk_bound.md §2.3 with the changed rule 1 and this reason, and no other design edit.
- Teach simd_floor_check.py's exclusivity lint the clause, as an addition to §12 B's file list.
- emit_sweep must show the ON movers are exactly the WL sites, with 0 vector-level sites WITHOUT WL moving.

R-8 (main, on R-7):
- (a) the lint's new clause gets a planted control that is RED when the one-arm WL pair stands BEFORE the WL block, and GREEN as built;
- (b) one built artifact per vector level at a WL site is RUN for answers against the scalar oracle, not only compiled. The Mac runs the levels it can; the x86 levels are OWED to the cloud or Linux with the exact command.
Both go in the report's charter table.

R-9 (kit manager; main AGREED): R-7's order stands; fix wrap_shape_check's walk-loop form instead.
- Find the WL block by its own #if/#define lines, read the WV definition IN FORCE at that block (the last `#define WV` before it, bracket B's or the base one), and judge the walk macro's body against that, not against adjacency.
- Keep the six in-script controls red, and add controls:
  - (i) a WL block with no WV definition before it is RED;
  - (ii) the portable layout stays GREEN;
  - (iii) (main) a WV REDEFINED between the WL block and its use is RED.
- Run it at all four targets (portable, x86-64, x86-64-v3, armv8-a) on the 8 witnesses and the covered corpus rows, with S6075 DETECTED at each.
- The report says the form was red at vector targets since B0, and why.

R-10 (main, 2027-01-01: r448 RULED; every proposed disposition in docs/dev/reviews/2027-01-01-r448-memfn-walkbound-code.md is ACCEPTED, HOUSE-4's rejection included). The fix lane r448fix:
1. CONTRACT-1: say "up to 1.27 times today's cycles on the 13 cells at one and two compares", citing cause.md. Use the same words in tuning §2.67¶2 and in walk_bound.md §6.1 (a design note).
2. CONTRACT-3: the clause goes IN, in all three places and §6.1: a later compiler owes a timing too, because the check reads our text only.
3. CONTRACT-2: say it is the census's range and what makes it larger; no new bound.
4. SHAPE-1..SHAPE-5 and ROWS-4: ONE per-clause table, each clause of the hard gate and of the lint with a control that is red THROUGH it, at the portable target and one vector target. No more than that.
5. EMIT-1, EMIT-2 and HOUSE-6 together: exact-size heap subjects, ASan, libpcre2, cells in parallel, ONE command. Main runs it on Linux.
6. HOUSE-5: NOTED, with no plan row now. The guide lessons: the first two are accepted. Put them where the kit keeps its review rules; main folds them into its own at the landing.
7. NO EMITTED BYTE MOVES: prove it by emit_sweep between 2e68a0b40 and the fix tip (0 movers). The FROZEN TEXT then stays 2e68a0b40.
8. The identity pins and regen_pins are MAIN's: main pins them on the fix tip and pushes one commit to lane/memfn-r69. Push NOTHING while main does so; main says when.
Notes: the cloud runners are about 3x slower today, so a cloud TIMEOUT is not a verdict. Main is at 2b4e64f41 (docs only); do not merge it.
