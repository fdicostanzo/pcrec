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

The LIST branch's rulings follow (numbered on lane/memfn-r69list; its R-4 and R-5 are not the build's R-5 above):
R-4 (main via manager, 2027-01-01, to lane r69list; BINDING):
1. Main runs `fresh69.py list` then `check` on its Linux box. The lane freezes fresh69.py, texts69, verdict69 and rule69_gen.py with their sha256, pushes, and sends the commit sha, the two exact commands (from a checkout at /home/pcrec/projects/pcrec, with the build of c51bc6c0a), the five scratch paths, every file written. Main reads the script first, commits its output to lane/memfn-r69list, sends back counts only.
2. D7's log text: option (a), bytes 862144 to 1000000 of apache_logs.txt (137,856 bytes). Length and reason written into D7 before the freeze: natural text, fresh patterns, marks are ratios of two programs on the same text. No figure compares cycles a call across texts of different length (cycles a byte only); the repetitions change only as the rule requires; if the shorter text needs more calls for the same counted time, the rule says how many. texts69_check.py must then show 0 shared windows on all texts. The rule itself commits after main's draw (the D4 counts).

R-5 (main, 2027-01-01): the draw is at lane/memfn-r69list e3927fb12 (fresh69.tsv sha256 93ad66e12b32d460eda4f015299bd605af34c22d070034bdfc73ff6771536445; run from 0d5f5b04c, list rc 0, check rc 0).
Counts:
- 190 picked: c1, c2, c3 and c4 30 each, five 10, table 60; no short stratum;
- flags: default 95, --no-captures 95;
- frequency: common 43, mid 67, rare 80;
- the former bit-test class 32; d or w unread 0;
- all 190 made, none from the corpus.
CHECK PASS: every overlap 0 (pattern, loop text, stop set), all twelve lists non-empty, 12 of 12 plants and the 3 fresh3 plants caught.
The rule lane may now commit the rule from these counts. The draw and the list branch stay away from the builder.
For the BUILD, not the draw: unit B's answer leg also runs tests/mixed (the owner wants intersections and the newer features in the patterns that test an optimization) and counts how many of its patterns reach a WL site.

R-11 (main, 2027-01-01, on r69shape's finding): w=d=0 CELLS BEFORE LANDING. 280 of the 365 sites are that class, so a default that changes them cannot land with the class untimed; and "a find-first loss" cannot be a trigger when nobody measures it.
1. Tonight's 111 stands as it is. Its verdict covers the w>d shape only, and the report and the landing say so.
2. A SECOND POPULATION for w=d=0: a fresh draw by seed from the class, with the same arms (O, N, O2), its rule committed BEFORE any cycle, and its own verdict. R-69 lands only when BOTH verdicts hold. If only one holds, it goes back to main; there is no automatic narrowing to one class.
3. TEXTS, in pieces that each come once. Today's lesson: short texts called again and again are learnt by the processor, and that hid a 13 to 31 % loss in another work item. So: natural texts of 128 KB or more, as now; the SHORT cells as THOUSANDS of different pieces in one shuffled order, never a few repeated ones. Say in the report whether 111's "short" cells decide anything; if they do, name it, and do NOT change 111.
4. gcc folds the bound here, so the timed question is whether N's loop is no slower than O's in the shape users get. Read one w=d=0 listing and say what the loop costs a byte in each arm.
5. If build job 106 and timed job 113 (not before 2027-01-02T01:45) reach main read-ready by 18:00, they run tonight; otherwise tomorrow night. Do not hurry the rule for it.
6. The reader gap (`cmpb $imm,(mem)`): mend it with the rest, as a listing only.

R-12 (main, 2027-01-01, on r69zero's proposed rule differences; ruled before any cycle):
- R1 YES.
- R2 YES, with ONE PROOF IN THE RULE. On 3 patterns (one compare, four compares, a `test` row), the wrong guesses a call at 4,096 pieces must be within 5 % of those at 16,384. If not, take the number where they stop rising. The same order for every arm. The driver change is checked by equal answers in all arms.
  (Manager: branch misses are read on main's Linux box (perf counters). Write that proof as a small separate non-timing step or job that main runs, with its command and its pass line, before the rule is frozen. If it moves the number, the rule says so.)
- R3 YES: short is JUDGED in mark 1, and in mark 3 with its OWN 2 % line, not pooled with the made cells.
- R4 YES: mark 2 is dropped as a mark but still PRINTED. If the class is level, the landing says "no gain on find-first sites" in plain words.
- R5 YES.
- Item 3 is noted: 111's short cycles decide nothing.

R-13 (main, 2027-01-01): the draw is at lane/memfn-r69zero a922020ec (fresh69z.tsv: 133 rows, sha cff0430e..., CHECKZ PASS). It also holds the two spec-history fixes from 404c09230. The lane may push again.
Counts:
- c1 to c4 30 each, one/test 15/15 in each; five 10; table 3;
- args 67/66; rare 47, mid 49, common 37; bits 24.
PIECES PROOF: "R69Z PIECES MOVE K=16384 (8192 is not within 5 % either: the rise may not have stopped; a finding to main)". Misses a call at 4096 / 8192 / 16384: z0090 O 3.57 / 6.63 / 7.00; z0031 O 0.48 / 0.89 / 0.97; the N arms alike. So 4,096 pieces are half learnt.
RULED:
- K is NOT frozen until the rise has stopped. Extend texts69z.py past 16,384 (its assertion refuses 32,768 today: not enough text), using more of the same public texts, with no repeat.
- K is the smallest value within 5 % of 2K, tested at 32,768 and 65,536.
- In the proof, a row under 0.01 misses a call (z0000) passes by that floor, not by a ratio.
- Keep the file under the 1 MB L2 cache if K allows; if not, say so in the rule (it is the same for all arms).
- Send main the one command again; main runs it.
DISCLOSURE (main): the driver's line also printed cycles, and main saw them for two rows at 16,384. The marks were ruled before that and none changes; the figures are in no file of the lane's. The proof must DROP the cycle fields.

R-14 (main, 2027-01-01, on the R-13 pieces proof at 3eefd4617): the proof ended rc 1, "R69Z PIECES NONE (no K up to 32768 is within 5 % of 2K on every row and arm ...)".
- Only z0000 kept it from passing. z0031 and z0090 pass from 16,384 on (ratios 0.966 to 1.009).
- z0000 is `(?s)[\x00-`]|\n`, a stop almost at once. Its misses a call, arm O, at 4096 / 8192 / 16384 / 32768 / 65536: 0.0001 / 0.0001 / 0.0002 / 0.607 / 0.829. Arm N is alike (0.602, 0.833).
- So the text with the fewest branches a call is learnt the longest. The 0.01 floor would have hidden it: at 16,384 it reads near 0 BECAUSE it is learnt.
RULED:
- K = 65,536 for every row and arm, with no further search.
- The file is 1.65 MB, over the L2 cache, read in order and the same for all arms. The rule says so.
- The 0.01 floor GOES.
- Instead, 106 PRINTS, for every row and arm, the misses a call at 32,768 and at 65,536 (a listing, no cycles). A row where the two are more than 5 % apart is NAMED "may be partly learnt" beside the verdict. No row is dropped, and no mark changes.
- One counted repetition is at least ONE WHOLE PASS over the file, and the warm-up is ONE pass, not many.
ITEM 6 LISTING (main ran the mended reader on 105's draw listing): KEPT 93, UNREAD 27 (was 65 / 55), MERGED 0.
Main commits nothing for this proof; proof.txt's content is the text above.

R-15 (main, 2027-01-01): the rule at 77456e6af (sha 245aafdf) is read and ACCEPTED as frozen.
- Mark 1 (no text above 1.00) stays as it is, ON PURPOSE. A truly level class can fail it by noise. Main has seen two rows' cycles, so it loosens no mark now. A FAILS by less than the null comes back to main, as the rule says, and main decides it in the open.
- For that, verdict69z.py PRINTS the O2/O mean beside N/O on each text's mark-1 line. This is a print only, and it changes no mark or decision.
- If that print moves a pinned sha (the reader's sha in the rule or the jobs), do it BEFORE 106 is committed, and re-pin every reader of that sha in the same commit.
