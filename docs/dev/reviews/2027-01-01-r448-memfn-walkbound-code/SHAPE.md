# SHAPE

## Findings

### SHAPE-1: the undo clause is the only guard on a bound written from the wrong offset in BOTH WL arms, and no control reaches it
CONFIRMED. Severity: answer (the gate misses a weakened stop-path bound once its one clause is edited away) / check design. Effort: small. Blast radius: every covered site, every target.
- Site: tests/memfn/wrap_shape_check.py wl_shape, `if undone != deny:` (the "not the deny's text" clause); the controls in wl_controls.
- Mutation: that clause deleted (my copy, SHAPE/mut/m2_undo.py). It survives everything: subject green (8 witnesses x 4 targets, 2 nulls x 4, all 9 controls red/green as required, corpus sample), S6075 still red at 4/4 targets, V2 still red.
- Why the look-alike control does not cover it: "the #else bound changed" edits the `#else` arm only, so the literal goes red (w is read from the edited `#else`) before the undo matters.
- What only the undo sees: wf_loop_define writing the bound from d (the walk's offset) instead of w, in the gcc arm, `#else` and one-arm together. The deny keeps wf_bound's w (window_find.c:894).
- Repro (text, 0 compiles): SHAPE/mut/simU.py. At `\d{8}` it replaces `rx_mf1_c + 7 < rx_mf1_n` with `rx_mf1_c < rx_mf1_n` in the block (2 arms at portable, 3 at armv8-a, GUARDED kept consistent). Original: red, with ONE problem, the undo's. Undo deleted: `[]`, green. This is the d-for-w mix-up the mend is about, and it reads past the window.
- Fix: add a control that edits the bound in every WL arm at the d=0<w witness and must read red with the literal green. Better, assert that the red comes from the undo line itself.

### SHAPE-2: the one-arm byte-copy clause guards the LIVE loop at a vector level, and nothing reaches it
CONFIRMED. Severity: check design (at vector levels it is answer; guarded again outside this form). Effort: small. Blast radius: the 3 vector targets.
- Site: wl_shape `if m.group("pair") and m.group("o1") != m.group("o")`.
- At a vector level the gcc arm is `#undef`'d, so the one-arm is what every compiler runs.
- Repro (SHAPE/mut/simA.py): cut `if (!(rx_mf1_c + 7 < rx_mf1_n)) break; ` from the one-arm only, GUARDED count adjusted as the kit counts it, at armv8-a, x86-64 and x86-64-v3. Original: red, by this clause ONLY. Clause deleted (m/o1_copy.py): green. The o1_copy mutant also survives witnesses, controls, corpus, S6075 and V2.
- A plausible slip: `kit_compiler_block(out, rc->WL, pa.p, NULL, g.p)` at window_find.c (the one-arm call). No in-script control or row plants it.
- simd_floor_check.py's wl_pairs would not admit a non-copy pair (read, not run): a second guard exists, but outside the hard gate.

### SHAPE-3: every walk-loop control runs at the portable layout only; R-9's vector-layout reading has no in-tree control
CONFIRMED. Severity: check design. Effort: small. Blast radius: the 3 vector targets.
- main's control loop compiles the witness flags `fl` with no `-fmemfn-simd`. So (i), (ii), (iii), "moved" and the two bound controls never see `force != base` or a pair.
- The pair-dropped clause (`vector and not pair`) is reached only by the coordinator's out-of-tree plant V2. My V2 run: 24 reds = 8 witnesses x 3 vector targets, all from this clause.
- Deleting the clause (m/vec_nopair.py) survives subject, S6075 and all controls; only V2 kills it.
- Related: at the vector targets S6075's red reads the dead gcc arm. The reds are real on OUR text, but they protect nothing the portable red does not.
- Fix: run the controls at one vector target too, and add "the pair dropped" (red) beside (ii) (the vector layout green).

### SHAPE-4: control (iii) is red through the undo, not through the clause R-9 (iii) asked for
CONFIRMED. Severity: check design. Effort: small. Blast radius: the (iii) clause.
- Clause deleted (m/redef_clause.py): every control still red, subject green.
- A control mutant that puts the redefinition AFTER the use, which is not "between", still reads red (m/ctl_redef_after_use.py). The control reds on any text inserted into the default alone.
- The clause's own population is a redefinition present in BOTH arms.
- Repro (SHAPE/mut/sim.py, cases C and C'): the same `#undef/#define WV` put between the block and the use in the default and before the loop in the deny. At armv8-a (vector body) and at portable (a scalar body over another set): original red by clause (iii) alone, clause deleted green.
- Fix: plant the redefinition in both texts.

### SHAPE-5: the two naming clauses have no control
CONFIRMED. Severity: doc/maintenance. Effort: trivial. Blast radius: S6075's reading.
- "bound folded" deleted (m/folded_msg.py): S6075 stays red with 32 "not the design's literal" lines instead. S6075's SAB_EXPECT=DETECTED reads the simdfloor suite's rc (c18 + wrap + wrapl), not that line. So the docstring's and §6.2's "S6075 reads 'bound folded'" is asserted by nothing.
- "witness lost its class" deleted (m/class_check.py): survives too.
- The class clause itself WORKS. A mutant swapping the w=d>0 and 0<d<w mapping gives 8 "witness lost its class: declared w=d>0, read 0<d<w" lines (m/class_const.subject.out).

## PROBED-AND-HELD

- **Budget.**
  - 413 pcrec compiles in total, 0 C builds.
  - Subject: checker copy at `--every 200` (236 compiles). S6075 and V2: `--every 100000` (88 each). One emit.
  - Every mutant then ran against the disk-cached texts (SHAPE/mut/runner.py memoizes compile_stream_c): 0 further compiles.
  - 44 mutants x 3 trees. Table in SHAPE/mut/results.txt, plus m2_undo and m2_else_opt.
- **S6075's red is real at each of the 4 targets.**
  - My run: 8/8 witnesses x {generic, x86-64, x86-64-v3, armv8-a} "bound folded" (32 lines), plus 8 holds-substring reds.
  - The coordinator's 375 at `--every 1` adds up: 330 corpus movers + 32 witnesses + 8 holds + 5 controls (bound cut x2, LIM-with-w x2, (ii)).
  - Its passed count is 14: 2 corpus cells, 8 nulls, 4 controls.
- **Subject green at every target.** 51 passed, 0 failed.
- **Corpus population is counted.**
  - At `--every 1` (the make tier's default, run_simd_floor.sh EVERY=1) the floors are 222/108 and equal the measure, plus the population-0 clause.
  - At `--every K>1` there is no floor. My every-200 sample held 0 movers in both encodings, so the witnesses carry the reach there (documented, r415 F5).
  - The make tier runs the corpus at the portable layout only. The lane's macchecks.txt shows `--target` runs at the 3 vector levels, green, 222/108.
- **The WV-in-force reading holds for the PLACE CLAUSE layout and for the use.** At armv8-a `\d{8}`:
  - Layout: base WV at line 67, bracket B at 105-106, WT at 107, the block at 108-112, the pair at 113-114, the use at 126.
  - Readings: placed is true, vector is true, the pair is required and is a byte copy, and no WV redefinition stands between block and use.
  - The literal is built from the BASE (scalar) walk. The in-force body decides place and vector-ness. That is right, because the in-force vector body is not B-walk's. R-9's "judge against the one in force" is met for placement, and the docstring says so.
  - V1 (pair before the block) is red by several clauses.
- **Killed mutants (16).**
  - wl_wv_at: placed forced true, force=base, base=force.
  - wl_shape clauses: placed, literal, GUARDED adjustment.
  - wl_gcc_arm: LIM from w, want without the bound, w=0 bound form, RAISE clamp.
  - wl_class: mapping swap, raise never read.
  - Control mutants: bound cut as a no-op, bound cut weakened, (i) as a no-op, controls only at `\d{8}` (caught by nctl=9).
- **Survivors held as not findings.**
  - band5, band_any, mem_none, want_none: the nulls at every target red on the kit side (a band or table plant); the checker-side clause is redundant there.
  - nowv_clause: the `continue` leaves the use unreplaced, so WL_ANY and the undo still red it. Shown in simC.py.
  - else_names: the undo catches it.
  - novec_pair: the GUARDED clause backs it.
  - m2_else_opt: removing the bound from the WL arms through wf_bound breaks the gcc arm's C.
  - Self-guards (movecall, nomove, holds, null_eq, nctl, wcount, tg4) and ctl_ii_skip: redundant with the witness cells, or reached only by kit plants or checker edits, which neither S6075 nor V2 is.
  - site_ok and use-count uniqueness: single-site artifacts cannot reach them (as WV form r415 F3).
- **Stated limit, held.**
  - wf_bound writes both the WL arms' bound and the deny's (window_find.c:708, :894). An edit there moves both, and the form stays green by design: w is read from the artifact (F9 (c)). It belongs to the answer tests and ASan.
  - memfn_one (the B0 fix) does not touch walk-loop (no DEFAULT_EXTRA).

## End

CRITIC COMPLETE
