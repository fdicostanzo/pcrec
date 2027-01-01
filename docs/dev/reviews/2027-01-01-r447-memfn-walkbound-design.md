# Review r447: memfn-walkbound-design (DESIGN) — R-69's walk_bound.md rev 1

- **Subject:** `docs/design/memfn/walk_bound.md` rev 1 @ f1de0fd1f (lane/memfn-r69; one commit on c51bc6c0a). Build tree: main
  c51bc6c0a (= origin/main; abi 124, R-72 landed). Rulings frozen at c51bc6c0a (decisions/plan last touched 416e1d553).
- **Coordinator:** one opus coordinator; 5 critics (4 opus, 1 sonnet), all complete, all lanecheck DONE rc=0; verify inline
  (`review/verify.md`). Critic texts: `review/{sound,sim,checks,rules,objects}.md`, COMMON: `review/COMMON.md`.
- **Prototype:** the design's §2.3 applied to R-67's code 40810e1a3 (R-67 is not on main; `proto/mend`), plus R-67 as built
  (`proto/r67` = S6075's planted form). It reproduces §2.1's example byte for byte; over the 606-row census it differs from R-67 in
  exactly the WL define on 365 of 365 WL rows.
- **FREEZE NOTES:** FN1 `docs/dev/lanes/r69d_evidence/` is in the lane's namespace but not on the launcher's denylist; the design
  cites it, so it was treated as allowed. FN2 S6075 "reserved by main; the brief names it": the reservation is recorded nowhere in the
  tree at c51bc6c0a (RULES-11); main skips S6075, which is consistent. FN3 the design's text sits on "R-67 re-based onto main", which
  does not exist at the freeze, so every probe ran on R-67's base a8c7020f0.
- **FREEZE DRIFT:** none. origin/main is still c51bc6c0a and lane/memfn-r69 is still f1de0fd1f at hand-back, with no decisions/plan/src change.

## Lenses as run

| lens | model | question | why chosen | found |
|---|---|---|---|---|
| sound | opus | is §2's loop text answer-identical to the `#else` arm at every site class, guards in force | the mechanism, the identity claim | F10, F11, F9 (part) |
| sim | opus | do the T rule and the timing rule pick and judge what they claim | selection rule + measured quantity | F12-F17 |
| checks | opus | do the shape check, S6075 and R-67's riding rows fail for their reason and reach their site | check + planted row (the only planting lens) | F1 (part), F2 (part), F4-F9 |
| rules | opus | agreement with every binding ruling and the request; standing questions | rulings relied on, D252, abi, spec | F18-F27 |
| objects | sonnet | clang objects equal to today's; does gcc keep the bound | the clang identity claim, the fold census | F1, F2, F3, F5 (part) |

Not staffed: complexity (the loop is O(N) a call, and the subject adds no superlinear walk), adversary (no trust boundary), and a
separate seam lens (the seam question is D252's, so the rules lens took it).

## Findings and PROPOSED dispositions

No finding is at answer level. Answer identity and clang's objects HOLD (see PROBED-AND-HELD). The blockers to a build go are checks
that cannot fail or that are weaker than the ones they replace, and rule text that is missing for the outcome the design itself predicts.

**F1 (OBJECTS-1, CHECKS-6 second half; verified PARTLY, V-A). §2.2's claim "at w = d gcc drops the test" is false.** On gcc-16 arm64
the stop-path branch survives at w = d. At w = d = 0 (280 of the 365 WL rows) gcc merges it into a compare R-67's text already has:
0 extra instructions in rx_search and +1 csel in rx_next. At w = d > 0 (3 rows) the stop path gains add, cmp and a branch. §4.3
excludes w = d and §7 never reports that class apart. Severity doc/speed (small). **FIX-NOW:** correct the sentence, count w = d
rows in the census, and report the w = d > 0 class apart in §7. Whether to skip the test at w == d is the design's call (a general
fact, the two bounds being one), and it should be argued rather than assumed.

**F2 (OBJECTS-3, CHECKS-6 first half). §4.3's fold census cannot go red.** It compares NEW's object with S6075's object, and the LIM
text differs between the two, so the objects always differ: 82 of 82 w > d rows, and 8 of 8 witnesses at -O2 and -O3. It cannot tell
a fold from a coincidence, and it passes a partial fold in one inlined copy. Severity design (a gate that cannot fail). **FIX-NOW:**
count, per function and per inlined copy, the presence of the bound's compare on the stop path (as r69d's own probe.txt counted),
with the w = d = 0 rows as a planted-known positive control that must read "folded/merged".

**F3 (OBJECTS-4). §4.3's "owed x86 scan" is not defined well enough to implement.** The function, the loop recovery, what counts as
"byte-loading", "inside it" by address, and the red condition are all unstated. **FIX-NOW** (define it, with a hand-made sabotage
object as control), or state plainly that it is a listing and not a gate.

**F4 (CHECKS-1). §6.2 as written is weaker than R-67's walk-loop form, which it amends.** Three fear-class edits stay GREEN under
§6.2's substrings: the fold moved into the loop head, L lowered in the for-init, and the hint dropped. R-67's `wl_gcc_arm` literal
with two spans mended (LIM from d, the bound from `#else`'s w) reds all six edits and all four controls, and is GREEN on 365 of 365
population rows. **FIX-NOW:** specify §6.2 as that two-span mend of R-67's literal. Its floors and its undo stand.

**F5 (CHECKS-2, OBJECTS-2 text leg). The `$CC -E -P` leg is comparable only with `-D__clang__` on BOTH sides,** because that define
also reroutes the SDK and glibc headers (2 lines differ on 8 of 8 otherwise). It also adds nothing R-67's undo does not already pin.
**FIX-NOW (text):** use the same flags on both sides, or drop the leg and cite the undo.

**F6 (CHECKS-3). S6075 as specified:** its REACH asserts only one of its two edits, and its natural witness (w = d) is one where the
LIM edit moves nothing. SAB_BEFORE2 names only the format span of a two-line `kb_printf`; cut that way, the arguments shift and the
generated C fails to compile, so the suite reds for the wrong reason. **FIX-NOW:** REACH_EXPECT both lines at a d = 0, w > 0 witness
(and the d > 0 LIM at a d > 0 witness), and SAB_BEFORE2/AFTER2 spanning both lines.

**F7 (CHECKS-4; verified V-C). Two of R-67's riding rows break, and §6/§10 Q1 names neither.** S5992's REACH greps the window-bound
LIM, so it is UNREACHED on the mend (its plant keeps its reason). S5990's SAB_BEFORE is the `gnuc_if[]` line that §4.1 deletes.
Re-anchored on the shared constant, the plant also flips R-72's `#if`. **FIX-NOW:** re-aim S5992's REACH, and re-anchor S5990 with
both forms named (or one row per reader).

**F8 (CHECKS-5). The interim default T = 4 breaks R-67's bit-test pins.** At T = 4, 43 of the 91 bit-test sites become chains, and
the literal, two R-67 witnesses and S5994/S5998's REACH go red or UNREACHED. S5998 becomes equivalent at k = 3. `walk-loop-bits`'s
deny/force and T get no planted row. **FIX-NOW:** give the check its own written T constant, moved in the same commit as §7.4's
re-set; put S5994/S5998's witnesses at k >= T; add a row for T off by one or the deny unread, or say why not.

**F9 (CHECKS-7, SOUND-3). Three gaps in §6.2's wording:** at w = 0 (280 of 365 rows) the bound is `c < n`, not `c + 0 < n`; the
"LIM written with w" control cannot bite at w = d; and the witness's d is the kit's stop choice, not a fact of the pattern.
**FIX-NOW (doc).**

**F10 (SOUND-1). §6.3's "cutting the bound alone ... the answer tests and ASan see" is wrong about the answer tests.** ASan saw it
on 5 of 5 w > d rows, but the answers differed on 1 of 5 (every start offset, about 580 to 950 subjects each). **FIX-NOW (doc):**
"ASan and the shape check's bound-cut control; the answer tests only by chance".

**F11 (SOUND-2; verified V-B). No LIM is given for d < 0.** Substituted literally, the text writes `S + (N > -1 ? N - -1 : 0)`, which
is L = S: an empty loop that misses every match. Today that cannot happen, only because `loop_walk_holds` (window_ren.c:519)
requires d >= 0, and the design does not cite that. **FIX-NOW (doc):** cite the eligibility and write the test as `d > 0`.

**F12 (SIM-1). §7 is not "R-67's rule word for word with four substitutions".** Eight clauses are dropped, above all "Different
matches between arms fail it, whatever the times" and "No pattern leaves the list and no cell is excluded after any time is read".
At least four more changes are made: extra unjudged arms, "the run does not start until main rules", new reported classes, and a
shared job. **FIX-NOW:** r69time_rule.md = r67time_rule.md verbatim plus an explicit diff list.

**F13 (SIM-2; verified V-G). The Window sum is 20,320, not 20,300.** No row has three distinct N texts, so "identical N texts are
timed once" is the rule needed. The real job is about 14,700 programs, about 9 to 12 minutes at the night's measured 36 ms.
**DOC.**

**F14 (SIM-3, SIM-7). When T is set, and T = none.** §3.4 says T is set before B is read, and §7.4 sets it after. §7.4 has no branch
for a failed re-set object check. The design's own PR4 predicts T = none, and that landing is unwritten: one row, no ¶4, a registry
floor +1, the S-row deletions, and the judged arm built with a flag the landed kit no longer has. **FIX-NOW:** add a §3.5 "landing at
each T", and have the §7.4 check name the T = none comparison over A, B and the 606 rows.

**F15 (SIM-4). VOID with two populations in one job is unspecified:** what re-runs, and whether T is re-read. **FIX-NOW:** T is
fixed by the first non-VOID A, and the re-run scope is stated.

**F16 (SIM-5). §3.4's marks drop R-67's made texts** (mark 1's "no text above 1.00" and the made-cell 5 %), and a 1.15 loss on a made
text can still earn 4. The stated reason for 0.97 ("the noise limit") is wrong: it is the per-cell threshold, about 30 standard
errors for a 160-cell mean. Mark 2's allowed count depends on the stratum size. **FIX-NOW (a)**, **DOC (b, c)**; Q2 stays main's.

**F17 (SIM-6). §3.3 does not fix the draw.** The hash input bytes, the digest order, fresh3's own seeds 67/3 and its caps, the fill
order between A and B, and the meaning of "disjoint in loop text / stop set" are all unstated. The planted-known control must grow
past 9 of 9. `named_lists()` reads Linux scratch that may have been pruned. Draw A is FEASIBLE: about 140 k = 3 and 100 k = 4
candidate stop sets. **FIX-NOW.**

**F18 (RULES-1; verified V-F). §6.1 cites evidence that is not on main.** The figures also cite the wrong file: "0.15 to 1.84" is
cause.md's RESULTS, and "1.27" is the night's cells.tsv. By r454 F9's precedent, **FIX-NOW:** the r69why report and evidence land
with R-69, and the citations are re-pointed.

**F19 (RULES-2). The shared `#if` constant takes the emitted conditions out of the D252 check's net.** compiler_agnostic_check (c)
would see one definition and no readers. D252 itself is not breached: a constant is form text, not a table. **FIX-NOW:** a READERS
clause (every use is a form writer), a PFWALK witness in (d), and a red control. F27 is the general form.

**F20 (RULES-3). The constant move edits R-72's protected `#if`** ("BEFORE ANY CHANGE TO ... ITS `#if` ... A NEW TIMING IS OWED").
No check over R-72's population proves "moves no byte". **FIX-NOW:** a byte-identity leg over R-72's 684 rows (default, forced and
denied `walk-rotated`) in the commit that moves the constant (answers Q3: its own commit).

**F21 (RULES-4; verified V-E). The registry floor is 26 at main, not R-67's 22.** Both rows are new at main, so 26 becomes 28 (27
at T = none), and "the two `pair` rows" becomes three. **FIX-NOW (doc).**

**F22 (RULES-5). The D80 hunk list is incomplete.** Missing: cli.md §2.4¶1/§2.16¶1 (their citation now points at R-72's §2.66¶2),
tuning §2.43¶3c, R-67's §2.66 ¶3 (the byte figures move) and ¶4 (stale), and registry's `walk-loop` row. **FIX-NOW.**

**F23 (RULES-6). The abi claim HOLDS by R-72's precedent** (abi_changelog 123 to 124), but the design does not name that it reverses
R-67's own "abi: none". "Moving T is not an abi event" rests on an unruled reading of §6¶17 against ¶18, and the abi_changelog
reader is missing. **FIX-NOW (doc)**, plus a new **Q5 to main** (is a T move an abi event?).

**F24 (RULES-7). The request's "its wait is over" facts go unanswered.** Those are covchoice's 31 of 118 R-67 losers, cause 3's
range jump, and D257 item 2. **DOC:** one paragraph, cause by cause, on what the mend does and does not mend, and what "what follows
it" owes.

**F25 (RULES-8). D233 is narrowed.** The text says "where it is new", and mark 2 lets cells over 1.10 pass with no cause. **FIX-NOW:**
every cell over 1.10 on B, under HOLDS or FAILS, carries D233's four parts.

**F26 (RULES-9). The family's sibling is left unsaid.** The design never states that "the same two for R-70's loop" was discharged by
R-72 (pffind.c note, run_landmark_walk.sh §5, S6074). The "a timing is owed before ..." lists differ three ways, and R-69's note
omits the macro and T. **FIX-NOW (doc):** one sentence shared by both notes and both spec sections.

**F27 (RULES-10). General form and unlocks.** (1) A single kit compiler-block writer `kit_compiler_block(name, params, A, B)`. There
are two instances now, so it is not ahead of need. It unlocks F19 by construction, the PLACE CLAUSE, the `-E -P` check, and D252's
processor-arm observation. Trigger: this landing. (2) A declared table of protected forms. Trigger: the third protected loop; D77,
not now. **PROPOSED:** (1) FIX-NOW as the shape of Q3's own commit, if main agrees; (2) PLAN with its trigger.

**NOTED:** RULES-11's views on Q1 to Q4 (confirm S6075 in the lane's rulings file; keep 0.97; Q3 as its own commit with F20's
proof; Q4 agreed, provided candidacy is computed from the stop set by a definition written in the rule, since main's text has no WL).
Also OBJECTS-2's point that §4.2's "== BASE default .o" term needs a binary at the lane's merge base; default == deny is weaker.

## PROBED-AND-HELD (summary; details in each critic text)
- Answer identity (sound): 365 WL rows × (gcc arm, `#else`, ASan/UBSan) under a find-all driver at every start offset, 0 arm
  differences. Pass 1 ran 381,301 subjects / 2.4M calls; pass 2 ran 551,927 subjects / 6.2M calls, with edges N <= w, N = w + 1,
  empty subjects, start = N, and matches ending at N. 22 hand RAISE rows: 0 differences. The libpcre2 oracle agreed except for 16
  PCRE2 compile failures (`\p{Block=}`). N.bnd byte for byte: 9 of 9. S6075's form is answer-identical on 82 w > d rows (1.0M calls).
- clang (objects): 365 rows × {default, deny} × {arm64 -O2, arm64 -O3, x86 -O2}: 0 of 1,095 pairs differ, and the `-U__clang__`
  control differs 40 of 40. `clang -E -P` of the default equals the deny's, 50 of 50.
- The T rule partition is complete and first-match (8 constructed outcomes). §3.1's figures recomputed from cells.tsv: 6 of 6. Draw A
  is feasible. fresh3's classify on main reproduces R-67's 60 c3/c4 strata.
- Rulings HELD: D249, D252 (1)-(3), D155 add. 1 with r454 F1 (file-scope block), D147 add. 9, D77, D258, and the abi event (F23).
  Owner quotes checked word for word: 3 of 3. Paths at c51bc6c0a: 8 of 8. Spec anchors: 5 of 5. "34 commits" holds.
- R-67's riding rows: all 11 anchors occur once in both trees. REACH passes 11 of 11 on r67 and 10 of 11 on the mend (F7). S6017
  stays shape-only. The ids S5990..S5999, S6017 and S6075 are free on main.

## By-id completeness
sound: SOUND-1→F10, SOUND-2→F11, SOUND-3→F9. sim: SIM-1→F12, SIM-2→F13, SIM-3→F14, SIM-4→F15, SIM-5→F16, SIM-6→F17,
SIM-7→F14. checks: CHECKS-1→F4, -2→F5, -3→F6, -4→F7, -5→F8, -6→F1+F2, -7→F9. rules: RULES-1→F18, -2→F19, -3→F20, -4→F21,
-5→F22, -6→F23, -7→F24, -8→F25, -9→F26, -10→F27, -11→NOTED. objects: OBJECTS-1→F1, -2→held+NOTED+F5, -3→F2, -4→F3.
Counts: 27 consolidated findings. FIX-NOW 24 (F1-F12, F14-F23, F25, F26), DOC 2 (F13, F24), F27 split (part 1 FIX-NOW if main
agrees, part 2 PLAN), NOTED 2 groups (RULES-11, OBJECTS-2's BASE term), REJECTED 0.

## Lessons for the guide
1. A design that AMENDS an unlanded design needs a PROTOTYPE on the unlanded branch: every check and identity finding here came from
   `proto/mend` (about 2 min of builds). The same point as r132, for design mode on an amended branch.
2. A "fold census" that compares whole objects of two texts which also differ elsewhere cannot fail. The check-adequacy brief should
   ask: "does the compared pair differ ONLY in the property the gate names?"
3. A design that claims "R-X's rule word for word" gets a sentence-by-sentence diff lens: 8 clauses were dropped here, one of them
   the answer-fail clause.

## ADDENDUM 1 (2027-01-01): rev 2's fix-induced re-check, per main's ruling
- The ruling: one fresh critic, the fix-induced lens, under r447 with no new number.
- The subject: walk_bound.md rev 2 at lane/memfn-r69 2a9f6a388. The critic text is `fixind_rev2.md` in this review's directory.
- No separate verifier ran.
- No finding at answer level. The prototype was re-run with identical output, and Appendix A is verbatim.
- Blockers:
  - FI-1: S6075's "red" holds by construction, and the w=d=0 control depends on gcc's layout, so it needs a listing-level planted control;
  - FI-2: the per-function "at least copies pairs" can pass a merged copy;
  - FI-3: UNREAD overrides MERGED in the reader;
  - FI-4: Q6 is answered nowhere;
  - FI-5: the draw's r447 list reads a ref that lacks the file;
  - FI-6: the D8 classes are not columns of the draw table.
- Main rules the dispositions.
