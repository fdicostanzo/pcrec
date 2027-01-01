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
