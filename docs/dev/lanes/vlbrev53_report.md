# vlbrev53 report: [VLOOKBEHIND] stage 2 design rev 5.3 (review r124 vlb5 applied)

Lane vlbrev53 (opus), 2026-12-01, branch lane/vlbrev53 cut from main e5128a7a5. Design text only:
no edit under src/, cli/, lib/, memfn/src/ or tests/. The deliverable is `docs/design/vlookbehind.md`
rev 5.3 (REVISION 5.3 block, inline `[r124 <ID>]` marks, §16h).

## STATE AT HANDOFF

- DONE: every disposition in `docs/dev/reviews/2026-12-01-r124-vlb5.md`'s "Manager rulings"
  applied to `docs/design/vlookbehind.md`; committed on lane/vlbrev53.
- Rulings file `docs/dev/lanes/vlbrev53_rulings.md`: empty at every re-read. Last R-n applied: none.
- STOP RULE (a counterexample to the CLEAN mark): NOT triggered. The soundness argument is written
  (§6.2.2, "Soundness"); no case was found where a memoized group's result depends on the path or
  on the lookbehind. One near miss is written into the design as the reason the mark is set at
  RETURN and not at ENTRY: an inline-open group reached by reference (witness
  `(?<=(x\2(?<=c+)))(b\1)y`, libpcre2 ERR 125 @0, run here; marking at entry gives @8).
- PREMISE TEST: HOLDS. The worktree was built once (`nice make -j2` after `scripts/boxlock status`
  printed "free"; rc 0). `()(\1\1)(\2\2)...(\19\19)(?<=\20)x` (k = 20, 145 bytes) is refused at HEAD:
  "a lookbehind containing a backreference, a variable or a consuming callout is not implemented
  ... (pattern offset 136)", rc 1, 0.00 s CPU, 8,052 KB RSS
  (`/usr/bin/time build/pcrec -p rx --features all -o $S/premise.c --pattern "$(cat $S/premise_k20.pat)"`,
  `S=$PCREC_TMPDIR/scratch/vlbrev53`).
OWED: none

- OWED RUNS: none. Validation for a text lane: the pre-commit staged checks (52 passed) on each
  commit, and `scripts/lanecheck`.
- Next (the review's recommendation): ONE fix-induced critic on the CLEAN mark's soundness, the
  evaluation order and a complexity re-derivation; then V7's extract re-cut and the build lane.

## FINDINGS APPLIED

- COMPLEXITY-1: applied. The per-group CLEAN mark, set at return, shared across lookbehinds;
  the soundness argument (F1 any stop ends the compile; F2 a re-met open unit always stops; the
  invariant; the four stop kinds; order 3 vs 4 vs L; running sums; why not at entry); total cost
  O(N + R + C); explicit path stack; gate 10 (a); SV20, SV21; new §6.2.5 rows. §6.2.2.
- COMPLEXITY-1 (err 135): applied as ruled: both sides written, REQ-OPEN **lb-budget**, not
  decided (OPEN QUESTIONS).
- COMPLEXITY-2: applied in the general form: SCC condensation in reverse topological order, one
  evaluation per trivial component, Gauss-Seidel inside a nontrivial one, no row cap; the false
  "the parser bounds" premise struck (greps run here); the three sibling comments listed for V1;
  publish by per-target site list; SV14 re-aimed. §6.2.1, §6.2.7, §6.2.9.
- COMPLEXITY-3 (term 3): applied: group-number indexing, a group → index array. Terms 1-2:
  K164, cited, not fixed. §6.2.1.
- COMPLEXITY-4: K165 cited (the describe path's cost). §6.2.4.
- COMPLEXITY-5: applied: growth families and run_vm_identity.sh's population in the describe
  measurement; the stop-before-select_engine choice handed to the manager. §6.2.4.
- COMPLEXITY-6: applied: FIFO rows closure; the L factor removed by the mark. §6.2.1, §6.2.2.
- COMPLEXITY-7: applied: first-unchanged-round exit, internal error at the bound; "the path
  bounds this" restated. §6.2.1, §6.2.2.
- V12-1: applied: the role-sentence readers and the grep-the-role rule. §6.2.9 additions.
- V12-2: applied: the three DEFINE-is-`{0}` sentences on V2. §6.2.9.
- V12-3: applied with AGG-2: the guarded clamped pair, one walk parameter, a sat_arith_check.c
  row, readers. §6.2.1, §6.2.3.
- V12-4: applied: `Ctx.callgraph`'s comment and run_recursion_identity.sh's message. §6.2.1.
- V12-5: applied: possessify re-cited (`FK_CAPG` frames, explicit stack). §6.2.1.
- V12-6: applied: the `A_LOOK` arm stated as it is (follows a nested lookbehind). §6.2.1.
- V12-7: applied: the table's columns as a new bound encoding; facts.h census line. §6.2.1.
- V12-8: applied: `PCREC_W_UNBOUNDED`'s header names the exception. §6.2.1.
- V3-1: applied: the feature-gate hand-off, `allow_code`, `want_caps`, explicit stop mode. §6.2.4.
- V3-2: applied: the callers and "parse only" readers on V3; run_vm_identity.sh in the
  measurement. §6.2.4, §6.2.9.
- V3-3: applied: internal.h's two declarations and compile.c's comment on V3. §6.2.9.
- V3-4: applied: `pcrec_has_bref`'s reader re-pointed to kinds.c. §6.2.9.
- V3-5: applied: four HEAD offsets marked; SV19's reading note. §6.2.2, §6.2.5, §6.2.7.
- V3-6: applied with TESTS-2: RDY-5's pair labelled a trade; gate 7 pin with K142. §6.2.2,
  §6.2.5, §6.2.6.
- V3-7: applied: S413, S136 and S169's count condition. §6.2.7, §6.2.9.
- TESTS-1: applied: "all five" compile at HEAD. §6.2.5.
- TESTS-2: applied (with V3-6).
- TESTS-3: applied: fuzz.py's stage-2 class retires in the landing (five sites). §6.2.9 V5.
- TESTS-4: applied as a specified re-cut (the sentence, DC-5's cell, the Kelvin-first cell).
  The extract itself is NOT edited here: this lane's declared file is vlookbehind.md, and the
  extract is re-cut at stage 0 (docs/design/CLAUDE.md). §6.2.9 V7.
- AGG-1: applied as ruled: §6.2.9's register paragraph in the architect skill's paragraph form
  IS row 4's note. §6.2.9.
- AGG-2: applied (with V12-3).
- AGG-3: applied: the edge step on the READS column; `pcrec_cwmin` on the TEXT row; row 5
  rides. §6.2.1, §6.2.3, §6.2.9.
- AGG-4: applied: rows 3 and 11 not carried (reasons), 6a's rule applied, 20 rides. §6.2.1,
  §6.2.4, §6.2.9.
- AGG-5: applied: quotation marks dropped, the plan row cited. §6.2.
- AGG-6: applied: the D189 addendum line at landing. §6.2.9.
- AGG-7: applied: G21's unlock (7) re-worded, (8) and (9) added with triggers. §16f.
- AGG-8: not applied here: the plan row is the manager's (ruled "corrected by the manager now").

## OPEN QUESTIONS

**lb-budget (for the owner; REQ-OPEN in §6.2.2).** Should pcrec refuse a lookbehind that
libpcre2 refuses as "lookbehind is too complicated" (err 135), or compile it with correct answers?
- TODAY (libpcre2 10.46, `python3 -I docs/dev/lanes/vlbrev53_evidence/lbbudget.py
  /home/pcrec/projects/pcrec/worktrees/vlbrev53`, run here): the doubling chain
  `()(\1\1)...(?<=\k)x` compiles at k = 2000 (21,787 bytes, 0.014-0.017 s CPU (two runs)) and is refused at
  k = 2001, offset 21788; the single chain `(a)(\1)...(?<=\k)x` compiles at 2000 and is refused at
  2001, offset 12896. The review: a 1500-group chain with 1000 lookbehinds is refused at the FIRST
  lookbehind (offset 14900), 100 lookbehinds compile, so it is not a depth-only count. pcrec at
  HEAD refuses every pattern of the family (backreference in a lookbehind).
- RUN EXAMPLE: `()(\1\1)(\2\2)...(\2000\2000)(?<=\2001)x` (21,799 bytes). libpcre2: refused at
  21788. Side A: pcrec compiles it and matches `x` at [0, 1) (hand-worked). Side B: pcrec refuses
  it at 21788.
- Side A (accept past the budget): a third stated accept-set divergence (pcrec-only accepts,
  answers correct); no limits.def row; costs nothing at run time (the marked walk is linear).
- Side B (refuse at a matching cap): a limits.def row; matching libpcre2 exactly needs a
  pcre2-reader note on what err 135 counts (asked only under B); any other quantity diverges near
  the boundary in both directions, stated.
- This lane does not lean (the brief: an owner question).

**Manager choices handed on (not decided):**
- whether the describe route may stop before `pcrec_select_engine` (§6.2.4); the build greps
  select_engine's refusals and its writes postresolve reads, and reports;
- the describe path's acceptance bound on the growth families (§6.2.4), from the build's
  measurement.

**For the manager's record (not this lane's files):** K140's witness list lacks
`(a+)(?<=\1{0}x)y` (TESTS-1); register row 4's status update is the landing's (AGG-1).

**Readings to test (claims made by reasoning, not run) for the next critic:**
1. The soundness argument itself (§6.2.2): F1, F2 (a) and (b), the invariant, and the four
   stop kinds. Attack especially F2(b) (an inline-open group re-entered by reference always
   stops) and the claim that the walk's edges only disappear over time.
2. That inline descent may set and read the mark (not only reference entry) without changing any
   stop.
3. The total cost O(N + R + C), and "each group body at most once, plus once in the one walk that
   stops".
4. The hand-worked doubling-chain counts: 2^k − 1 entries unmarked (group j 2^(k−j) times); k
   entries and 2(k − 1) + 1 reference tests marked.
5. That Gauss-Seidel in Tarjan's finishing order reaches the same greatest fixpoint as Jacobi in
   no more rounds (monotone recurrences, descent from the top), so published `minw`/`cwmax` move
   no byte.
6. The two hand-worked SCC shapes (§6.2.1): the forward chain is all trivial components; the
   `{0}`-closed cycle settles in round 1 and confirms in round 2. Is there a component whose
   rows descend one per round in finishing order (the stated worst case)? If none exists for these
   recurrences, the in-component bound can be tightened; if one does, it is SV14's missing
   in-component witness.
7. That the per-target site-list publish keeps every opaque reader's value (the published
   `u.call.cwmax`/`minw` read by endwin.c, startanch.c, `pcrec_minw`).
8. That `want_caps = false` on the driver route leaves the count unchanged.
9. SV21's witness under the CORRECT build gives @0 with the unbounded sentence (order 4); the
   libpcre2 half (ERR 125 @0) was run here, the pcrec half cannot be until V3 exists.
10. That the side-A answer for the run example (match `x` at [0, 1)) holds.
11. That gate 10 (a)'s k = 2000 cell finishes well inside the harness timeout on the build
    (expected milliseconds).

## SELF-CHECK

- Scope: only `docs/design/vlookbehind.md`, this report and the history index line were written in
  the worktree; scratch files (`build.log`, `premise_k20.pat`, `premise.c`, `lbbudget.py`,
  `ora1.py`, `t.c`) are under `$PCREC_TMPDIR/scratch/vlbrev53/`, uncommitted. No `/tmp` use, no
  edit under src/, cli/, lib/, memfn/src/, tests/.
- Every finding id of the review has one line above (34 ids incl. AGG-8, not applied by ruling).
- Every "today" number carries its command or names the review's run it repeats (COMPLEXITY.md,
  kit/ora.py, kit/pc.sh); hand-worked claims say so; the reasoned claims are listed above.
- No new IDs were minted (K164, K165, K140, K142 cited); the abi stays "the next number at
  landing" (none needed: §6.2.9 "abi and identity" unchanged).
- No docs/spec line cites and no plan.md file-and-line cites were added (grep of the diff).
- The build go is cited from the plan row without quotation marks (AGG-5).
- The STOP RULE was checked, not assumed: the one candidate counterexample found (marking at
  entry) is a reason for the specified form, with its oracle run.
