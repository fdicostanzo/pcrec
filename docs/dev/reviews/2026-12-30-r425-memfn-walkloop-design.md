# r425 memfn-walkloop-design: design review of R-67 (the window search's loop as one loop for gcc)

This is the round coordinator's DRAFT. The dispositions are PROPOSED; the manager rules them.

## Subject
- Mode: design. Subject: `docs/design/memfn/walk_loop.md` rev 1, last changed in 310a900e4. The lane branch lane/memfn-r67 was rev-parsed at the freeze as 879061997 (the commit that adds the report's OWED line). Evidence: `docs/dev/lanes/r67design_evidence/` at that commit.
- Build commit: origin/main 129b49c1d. This is also the lane's merge-base. The local `main` (feb75f7a4) is an ancestor of origin/main, so it is behind it.
- Request: R-67 (`memfn/docs/requests.md` at 129b49c1d, binding) and D249. Rulings in force, from decisions.md at 129b49c1d: D155 add. 1, D240 add. 1-3, D195, D207, D210, D239, D77, D147 add. 8.1/8.2/8.4. decisions.md, plan.md and requests.md are byte-identical between 129b49c1d and the subject.
- Client: U3, lane/memfn-r64u3 at f3584b24e (r64u3fix WIP; not on main). It carries walk_vector.md rev 4.1 and review r424 (from lane/memfn-r64).
- Kit manager rulings the round tested against: `walk-loop-spelling` (Qs) and `walk-loop-tables` (B-walk-table included as its own judged stratum). Open with main: `r67-cover-c15`, `walk-loop-deny-class` and `walk-loop-u3-pair`.
- **FREEZE NOTE:** neither kit-manager ruling (`walk-loop-spelling`, `walk-loop-tables`) has a committed record that the round could see. They were given to the round by the launch message only.
- **Freeze drift at hand-back:** none. origin/main, lane/memfn-r67 and lane/memfn-r64u3 are unmoved. There is no change to decisions.md, plan.md, requests.md, src, cli, lib, memfn/src or tests between 129b49c1d and origin/main.

## Process (R-67: "a short design with one critic")
- There was exactly ONE critic (opus), with eight drills in an order the coordinator set, then one verifier (opus) over every CONFIRMED finding.
- Setup: a review tree at 129b49c1d built with gcc-16, and a U3 tree (a `git archive` of f3584b24e) built with gcc-16. The U3 tree let the critic test §4 on U3's REAL ON text and lint, not only on the evidence's stand-in bracket.
- **Evidence re-run (last lines):**
  - stage 1 Q and Qs reproduce `stage1.txt` exactly (Qs median 636, least 614, worst 722, n 605).
  - stage 2 over every 10th row (61) reproduces `stage2_Qs.txt` exactly.
- **The full-population re-run was NOT run.** This is stage 2 and u3comp over all 605 rows, about 5 minutes. It waited all round on the Mac suite lock, which another lane's mech batch held from 09:13. The population claim therefore rests on three things: the 61-row reproduction, the critic's 20 rows outside the population (drill 3/4), and its 365-site static scan (LOOP-12). See "Coordinator job results" at the end.

## The promises, and what the round found
1. **The `#if` picks the right arm on every compiler: HELD.** gcc-16 takes the gcc arm at c89, ansi, c11 -pedantic and gnu11. Apple clang arm64 and x86, clang -std=c89, bare `gcc` (Apple clang) and gcc -U__GNUC__ all take `#else`. Every compiler that takes the gcc arm accepts it, with identical diagnostics to today's at 8 compiler/std cells x 3 rows. No other C compiler is on the box.
2. **The gcc arm keeps today's contract (§2.2): HELD at d >= 0. NOT HELD as written at d < 0 (LOOP-3).**
   - At d >= 0 the round ran exhaustive strings up to length 8 at every start, flush against PROT_NONE pages, at 6 rows (83k-167k calls each), plus a 40-row guard-page find-all with 3 poison bytes. There were 0 differences and 0 faults.
   - §2.2's d < 0 limit admits a candidate past today's bound. Both signs of d form pointers outside the object.
3. **Answers are equal in every arm: HELD where the leg can see.** But the leg is blind in two places. S5992's claimed net does not fire (LOOP-1). The made subjects hold no match at wide-window rows (LOOP-8).
4. **Clang is unmoved: HELD** on 61 + 20 rows. Tokens are equal on both clang targets, and machine code is equal at -O2 and -O3 on arm64 and x86. The full 605 was not re-run (above).
5. **§4 composes with U3: HELD for shape, NOT for place.**
   - On U3's real ON text, both compilers take the two-step loop around `<H>wv`. The amended lint admits the pair, and the near-misses §4 names go red.
   - But the amended lint has no PLACE clause and no reverse direction. A WL pair after the use, or a missing WL pair, silently kills the vector walk under gcc. Only leg (b) run BY gcc sees it (LOOP-4).
6. **Size: HELD in substance; two figures wrong (LOOP-2).** The cost does not grow with the window (w 1..600: 655..703). No cap in limits.def is reachable at default options.
7. **The timing plan can decide before data: NOT HELD.**
   - U1b's trigger is miscounted, unfloored and aimed at the wrong pair (LOOP-5).
   - The stratum rule contradicts itself and loopwhy's "no exception" (LOOP-6).
   - The table stratum's best case is equality, which fails loopwhy's part-2 marks by construction (LOOP-7).
   - Eight 3-4-compare sites fold to a bit test and lose the hint (LOOP-12).
   - The `cover` cells contain no R-67 loop (LOOP-10).
8. **The B-walk-table stratum belongs: NOT HELD as a premise (LOOP-7).** Today's table loop already takes one taken jump a byte (9 of 9 sites, static, gcc-16 arm64).

No answer-level defect was found in any text that ships today or in the prototype's population. LOOP-3's bound error is in the design's written rule for d < 0, which no site reaches today.

## Lenses as run
| lens | model | its one question | why chosen |
|---|---|---|---|
| LOOP (soundness, with premise, measurement and the standing questions folded in) | opus | does R-67's text keep every answer and today's clang code, compose with U3, and can §5/§7/§8/§9 decide before data; eight ordered drills | R-67's process names ONE critic; the subject is emitted text under an identity claim (soundness), a population census (premise), a written-before-data timing rule (measurement), and a seam with a client's lint |
| VERIFY | opus | re-ran LOOP-1..12 as 7 grouped items, own repros | skill §6; interlocking static machine-code and lint claims |

## Which lens caught what
LOOP caught everything. VERIFY confirmed all of it, with two corrections:
- LOOP-12 is PARTLY: at c0032 the forward branch is taken on lowercase f-z and space, not on uppercase.
- LOOP-2: 722 is reached at three excluded sites, not one.

## Findings and PROPOSED dispositions

### Answer-leg nets
- **LOOP-1: S5992's net "gcc answers (make test; a window read past N)" does not hold.** CONFIRMED, verifier HOLDS. Severity: answer-net.
  - At a w = 0 site (c0005 `\b\w\b`), a limit one byte too far moves NO answer under any byte past N (0, 48, 65, 97, 255), because "found at N" and "miss" both return N. Only a guard-page run faults (SIGBUS).
  - At w > 0 the answer moves only when the byte past N completes a window (c0084: only at 'A').
  - The harness's subject buffer is `malloc(srclen)` with srclen >= N (tests/harness/driver.c `decode`), so `make test` reds the row only by heap luck.
  - **PROPOSED FIX-NOW (text):** §6's census answer leg gains a two-sided guard-page placement (the subject flush against a PROT_NONE page at each end; the critic's `gdriver.c` is 60 lines). Name it as S5992's net in §9.
- **LOOP-8: the made-subject answer leg is vacuous at wide windows.** CONFIRMED, verifier HOLDS. Severity: answer-evidence.
  - c0043 and c80443 (`[0-9]{24}`) get 0 matches over 404 made subjects. A plant that NEVER finds gives the same answer there.
  - Planted digit runs give today 3 matches and the plant 0.
  - **PROPOSED FIX-NOW (text):** the census's subjects gain matches generated from the pattern and near misses (one position flipped), at offset 0, mid and flush at N. The leg floors matches a row (>= 1; a row under it is a STOP, K35).

### The loop's text
- **LOOP-3: §2.2's d < 0 limit moves today's bound, and the gcc arm forms out-of-object pointers at both signs of d.** CONFIRMED by hand-execution, verifier HOLDS. Severity: design (a latent answer at d < 0; UB at d > 0).
  - Take d = -2, w = 3, N = 4. The formula gives L = S, P starts at S - 2, and C = 1 is tested where today's `C + w < N` admits C = 0 only. The verifier adds N = 2, w = 2, d = -1: today tests nothing, the design tests C = 0.
  - At d > 0 (c0084, lo = N), P starts at S + N + 2.
  - No population site has d < 0 (596 at 0, 7 at 1, 2 at 2). No answer moved at d > 0.
  - **PROPOSED FIX-NOW (text):** P runs over the candidate, `P = S + C`, `L = S + (N > w ? N - w : 0)`, and the stop is read as `P[d]`. This forms no pointer outside [S, S+N] at any sign, and drops S5993's plant class. Re-read the hot loop statically; it should cost one addressing immediate.
- **LOOP-12: gcc folds 3 or 4 equality stops into a bit test inside R-67's loop, loses the hint, and goes from one taken jump a byte today to two.** CONFIRMED static (gcc-16 -O2/-O3 arm64), verifier PARTLY. Severity: speed (forecast).
  - 8 of the 365 covered compare sites are affected, bands 3-4: n0569 `(?:[.!?])`, c0032, c0011, c0017, c0180, c0234, c0254, c0368.
  - At n0569 a forward `b.hi` is taken on every byte above '?'.
  - At c0032 it is taken on f-z and space, not on uppercase (the verifier's correction). Conclusion: slower than today on lowercase prose.
  - The fold, not the count, decides: `[jkxq]` is folded yet laid out well.
  - x86 gcc 15.2 is unknown.
  - **PROPOSED FIX-NOW (text):** §3's predicate reads the set's shape (the bit-test candidates), or the gcc arm spells such a stop itself. If the class stays in, the frozen list names it as a reported stratum, part 1 reports it apart, and S5995's band clause follows.

### Composition with U3 (question `walk-loop-u3-pair`)
- **LOOP-4: §4's EXCLUSIVITY amendment has no place clause and is one-directional.** CONFIRMED, verifier HOLDS. Severity: speed (the vector walk is silently lost under gcc), maintenance.
  - The WL pair moved after the statement's use is admitted by the amended text lint. gcc-16 then calls `<H>wv` 0 times, with answers equal. Leg (b) reds it only under gcc-16; under clang, or the Mac's bare `gcc`, it passes.
  - The WL pair MISSING where OFF holds WL and ON holds the WV pair is likewise invisible except to a gcc leg (b).
  - Conversely, U3 renders a vector walk at FIVE-compare sites (`[jkxzq][a-z]`), where R-67 writes no WL, so the pair must NOT be written there. §0 and §4 word it unconditionally.
  - Verifier caveat: the prototype's transform writes WL at the 33 five-compare rows too, so no prototype witness models §3's exclusion. §7 admits this for size.
  - **PROPOSED FIX-NOW (text):** §4 states the pair's place ("directly after that site's admitted WV pair") and the lint reads it at its position, as U3's WV order rule does (r424 C18-3). State both directions: WV pair at a site whose OFF holds WL <=> WL pair. Add a sabotage row "the WL pair after the use", whose net is the text lint, independent of $CC. The recommendation on `walk-loop-u3-pair` should carry these clauses when it goes to main.
- **LOOP-9: leg (d)'s own trigger fires, and §4 answers it with an enumeration.** CONFIRMED by reading plus count, verifier HOLDS on the header. Severity: maintenance/design (general form).
  - routing_shape.py (U3) defers "every `#define` in a body" until "a second macro family written by the kit". WL and WT are that family.
  - 0 `#define`/`#undef` lines in any function body over 605 R-67 texts and 10 U3 ON artifacts, so the general rule reds nothing today.
  - D240 add. 3 does not ask for narrowness.
  - **PROPOSED FIX-NOW (text):** §4 takes the general form (no `#define`/`#undef` of any name inside a function body) for U3's re-pin, or states why WL/WT are not a second family and names a new trigger.

### The timing plan (§8, §12)
- **LOOP-7: the premise that B-walk-table sites gain fails statically.** CONFIRMED static, verifier HOLDS at 9 of 9. Severity: speed/design. This is against the kit manager's `walk-loop-tables` ruling.
  - TODAY's table loop is already a 6-instruction loop whose only taken branch on a non-stop byte is the `cbz` back edge: one taken jump a byte. R-67's is the same, or 7 instructions at a guard site.
  - The cure README's "table" rows were compare sites made into tables, and equal today within spread.
  - Under loopwhy's part-2 marks (`none` <= 0.90, naturals <= 0.92) an equal stratum FAILS when judged alone. Judged on the whole, it pulls naturals to about 0.91 against 0.92.
  - **PROPOSED FIX-NOW (re-rule):** the kit manager re-asks `walk-loop-tables` with this evidence BEFORE the frozen list is drawn, since it decides 40 of the >= 120 patterns. The coordinator's recommendation is "no": the band 1-4 rule loopwhy froze. The alternatives are a stratum reported beside and never judged, or naming and running first the near-miss measurement that would show a table gain (D77). The "no" saves about 640 bytes at 207 sites.
- **LOOP-6: "judged on the whole" (§8.1) contradicts "if that stratum fails, the row narrows" (§12 Q3), and "marks word for word" cannot hold without F.** CONFIRMED by reading, verifier HOLDS. Severity: measurement.
  - One run gives two verdicts. Narrowing after the data is the exception loopwhy forbids ("No exception is picked from this run") unless it is frozen as "each stratum judged alone; the row is the union of the strata that hold".
  - Part 1 mark 3 names F, which §8.1 removes.
  - The five-compare null has no consequence if it moves.
  - The heading says "after 01:00"; the body and loopwhy say 01:15.
  - **PROPOSED FIX-NOW (text):** one frozen verdict procedure, mark 3 re-worded with the change stated, the null's consequence stated, and 01:15 throughout.
- **LOOP-5: U1b's trigger cannot decide before data.** CONFIRMED, verifier HOLDS. Severity: measurement/design.
  - (a) The class is 22 distinct sites, not 27: 17 left + 10 right, with 5 sites holding both. §2.3's "3 sites" is the every-5th sample's count; over all 22 guard sites Qs exceeds loopwhy-Q at 8.
  - (b) Nothing floors the class in the frozen list. About 4 such patterns are expected in 120, and possibly none (K35).
  - (c) The trigger compares Qs with O, but the price §2.3 names is Qs against loopwhy-Q (the second counter). The two can fire for different reasons.
  - **PROPOSED FIX-NOW (text):** the right count; a floor (for example >= 10 guard patterns, both kinds) counted by the job; and a decision on which question U1b answers, with its arm.
- **LOOP-10: R-67's loop runs in NONE of the 12 `cover` cells, so §8.2's re-run cannot decide R-67, and §12 Q1's recommended wording is a clause over an empty set.** CONFIRMED at main, verifier HOLDS for main. The capu4d4 `sp` arm was not built. Severity: measurement.
  - At 129b49c1d, 0 of 12 cover patterns emit a walk. A capturing pattern takes no walk at main at all; the verifier's control is `\b(\d{4})\b` with captures, which gives 0 walks.
  - The eleven non-c15 cells read about 110 cycles per 4 KB in both arms, about 0.03 cycles a byte: no byte loop.
  - **PROPOSED FIX-NOW (text plus a question to main):** before the run, §8.2 counts the cover cells whose merged-tree artifacts hold `_WL(` (expected 0). If the count is 0, it says the clause is vacuous and recommends on `r67-cover-c15` that the cover cells leave R-67's done-when, staying the switch's with c15's own item.

### Size and doc
- **LOOP-2: §7's "eight name uses" is walk_vector's closed form, copied.** CONFIRMED, verifier HOLDS with one correction. Severity: size/doc.
  - R-67's text writes the handle about 43 times (+43 bytes at h = 12, measured by renaming).
  - The worst, 722, is reached at three FIVE-compare sites outside the row (c80448, c80449, c80450). The covered worst is 704 (median 636, least 614).
  - **PROPOSED DOC:** fix §0/§7, and the spec figures the build copies, to 614..704 and about 43 uses. Say that h >= 2 is unreached by any artifact.
- **LOOP-11: both forced arms break on pcrec's own text at SIMD-target artifacts, not only on glibc headers.** CONFIRMED, verifier HOLDS. Severity: measurement/doc, minor.
  - clang -U__clang__ at an x86 vector level takes the GCC pragmas, and the AVX intrinsics fail.
  - gcc-16 -U__GNUC__ fails inside its own arm_neon.h.
  - **PROPOSED FIX-NOW (text, small):** §6 scopes the forced arms, or uses the `#if 1`/`#if 0` edit of R-67's own condition line everywhere, which touches no other `#if`.

### Disposition counts (PROPOSED)
- FIX-NOW: 11, all design-text items for rev 2. LOOP-7 is a re-rule of `walk-loop-tables` by the kit manager, and three findings carry a recommendation to main (LOOP-4 on `walk-loop-u3-pair`, LOOP-10 on `r67-cover-c15`, LOOP-9 for U3's re-pin).
- DOC: 1 (LOOP-2).
- PLAN, REJECTED, NOTED: 0.
- Verdict PROPOSED: **REVISE (rev 2), then a short re-check.** The text, place and size items are mechanical. The timing plan (LOOP-5, -6, -7, -10, -12) decides what the build's done-when is. The re-check can be a single critic on §2.2, §3, §4 and §8 only.

## PROBED-AND-HELD (critic, with counts)
- **The `#if`:** 8 compiler/std cells x 3 rows (above). "Neither, or both" -> `#else` holds. The gcc arm needs nothing today's artifact (statement expressions, computed goto) does not already need.
- **The contract at d >= 0:** exhaustive strings over 3-4 letter alphabets up to length 7-8 at every start, guard pages at both ends, gcc-16 -O2/-O3 and clang -U__clang__ against today, at 6 rows. Hashes equal, no fault. 40-row guard-page find-all with 3 poison bytes: four arms equal 40 of 40. S's type is `const unsigned char *` at 606 of 606 rows.
- **Outside rows (20):** `-fmemfn-simd`, `-e utf8`, w up to 600, d up to 20, a vector span call inside WT, `[jkx]`/`[jkxq]`/`[jkxzq]`. Clang tokens and -O2/-O3 code equal on arm64 and x86, gcc moved, answers equal, no warnings. No artifact with a walk at handle >= 2 exists; a synthetic h = 12 builds clean.
- **§5's anchor:** a deny leaves no stamp, so OLD-equals-BASE can hold and can fail. S5990 moves clang tokens, so the census can fail. S5993 moves answers at both d > 0 rows.
- **§4 on U3's real text:** 7 patterns x 3 targets. The unamended lint reds (as it must); the amended lint is clean; leg (b) needs the `#if 0` edit (1 issue without it); (c) and (d) are clean. Answers are equal under gcc-16 and clang arm64, and under clang x86 at x86-64 and -v3 (Rosetta). Near-misses red: a byte off, the gcc line copied, no WV pair, `#undef` alone, the pair inside the selector. The §4 yardstick spelling exists in U3's options.def and keeps the slot at all three targets.
- **Size:** constant in w. No limits.def cap is reachable at default options (population max 24,085 bytes).
- **Not reached:** x86 gcc (none on the Mac), any timing, pcrec-bench rows, lane/capu4d4's own artifacts.
- **Witness sizes reached:** subjects 0..4,096 bytes (exhaustive 0..8), w 0..600, d 0..20, artifacts 11,693..944,980 bytes. The critic made about 2,800 compiler/pcrec invocations and the verifier about 130.

## Coordinator job results
- The 605-row stage 2 (Qs) and u3comp re-run: NOT RUN. It waited from 10:14 to 11:21 on the Mac suite lock (`owner r64u3fix 2026-12-30 09:13 mech batch S5975-...`, still held, at about row 6 of 15). The coordinator stopped the waiter at hand-back. It never held the lock, so no stale lock is left. To re-run it (about 5 min, under the lock): `.coord/fulljob.sh`, then read the last lines of `kit/results/stage2_Qs_all.out` and `u3comp_all.out`. The review worktree is pruned (the brief requires it), so a re-run first re-creates `worktrees/crit-memfn-walkloop-design` at 129b49c1d and builds it (`make CC=gcc-16`, about 3 min). The kit reads that path.

## Recommendation (not a critic)
- No D27 spec-first author for this design. The contract is "today's answers", and the round's exhaustive and guard-page drivers are the right tool. Recommend that the code round's COMMON ship `loop/gdriver.c` and `loop/exdriver.c` as kit items.

## Lessons for the guide / skill (PROPOSED)
1. **A design that changes a byte loop's bounds or start:** the run kit ships the two-sided guard-page find-all driver AND an exhaustive short-string driver at every start. Today the skill names the guard driver for FILTER designs only (r251). Here it found LOOP-1 and settled LOOP-3's "no answer moved" in minutes. Motivation: LOOP-1, LOOP-3.
2. **A design whose answer evidence uses MADE subjects:** the coordinator counts matches per row at setup. A row with 0 matches is a vacuous witness, and COMMON names those rows. Motivation: LOOP-8.
3. **A design whose evidence prototype rewrites a population:** at setup, diff the prototype's rewritten set against the design's own predicate. Here the prototype rewrote the 33 five-compare sites the design excludes, so its size worst (722) and the composition witnesses described a site outside the row. Motivation: LOOP-2, the LOOP-4 caveat.
4. **A one-critic round** (a request's process): give the critic ordered drills, cut from the bottom, and append as it goes. Here that delivered 12 findings in 51 minutes with no stall. See the framework note in process.md.

## RULINGS (kit manager, 2026-12-30 ~11:45)
- **Verdict:** REVISE to rev 2, then a one-critic re-check of §2.2, §3, §4 and §8.
- **Dispositions:** every PROPOSED disposition is ACCEPTED.
- **LOOP-7:** the kit REVERSES its walk-loop-tables ruling. R-67's loop applies to the 1-4 compare walks only, and B-walk-table sites keep today's text (D77). Main has been asked to drop the table stratum from its frozen list.
- **LOOP-10:** the cover cells hold no walk. Main has been told that R-67's done-when cannot rest on them, with the recommendation that loopwhy part 2 on main's frozen list alone decides R-67.
- **LOOP-12:** rev 2 must give the 3-4 compare sites where gcc folds to a bit test a form that keeps one taken jump a byte, or keep today's text for them. It must state which, with static evidence on arm64 and on x86 via clang -target where gcc-16 is absent.
- **LOOP-4:** the WL pair gains a PLACE clause and works both ways, as r424 C18-3 does for U3's WV pair.
- **Not run in the round:** the 605-row clang re-census. Rev 2 runs it IN FULL as its own evidence.
