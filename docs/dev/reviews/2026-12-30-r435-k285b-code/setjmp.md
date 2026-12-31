# setjmp critic, r435 k285b-code

## Findings

No answer, crash, refusal or stale-value defect found. Two doc findings.

- **SETJMP-1**, CONFIRMED (by reading), severity doc/maintenance, effort: a few words, blast radius: none in code.
  docs/dev/guide/coding.md:45 (rule 1.4) still says "Anything crossing a setjmp/longjmp boundary is `volatile`" and "every scalar that survives the retry loop", with a stale line range. The subject adds a second lawful form (an object in the caller's frame, reached by an unmodified pointer), so the guide now calls RowState a violation, and a reader could "repair" it or not know the form is allowed only outside the function that calls setjmp.
  Fix: add to 1.4: "or stands in the CALLER's frame (`RowState` in `CompileRun`), reached by a pointer never written after the first setjmp".
- **SETJMP-2**, CONFIRMED (by reading), severity doc, effort: one line. src/core/compile.c:3431-3435, the comment on `dmemo`: "Not `volatile` for `overflow_why`'s and `st_k[]`'s reason: an aggregate whose address is taken lives in memory". `overflow_why` is now a RowState cell and its reason is the other one (not the function's own object), so the comment cites a reason that no longer exists there. Fix: drop `overflow_why`'s from the sentence.

NOTE, older than the change and not made worse: under strict C11 7.13.2.1p3 the non-volatile locals of compile_driver that an attempt changes AFTER its setjmp and its landing then reads are indeterminate: st_k/st_ok/st_code/st_total/st_nodes/st_fc/st_sc/st_whylen[0] (written at "if (st_phase == ST_DEFAULT)", read by unroll_could_fit and the `late` copy after refuse_code_size longjmps), dmemo, find_union, meas_union, cx, top. "An array is never register-allocated" is a fact about gcc, not the C rule. gcc 15.2 -O2 keeps every one in memory (optimized dump: 0 SSA names for each).

## PROBED-AND-HELD

- (14:55 note, below, stands; also checked at -Os, -Og, trace and ASan+UBSan flags. Control for the warning: with the volatile removed from st_*, late_on and attempt too, gcc names only `own`, so -Wclobbered's silence is weak evidence and is not what the claims below rest on.)
- Object table. rs's cells: in `CompileRun run` of compile_fitted, live through all three compile_driver calls (compile.c:5219, 5231, 5274, the only calls), so not local to the function with the setjmp; sound by the C rule, and inlining would not change that rule. rs itself: written once before the first setjmp; sound without the volatile. defo.flags: written before each attempt's setjmp, not between it and a longjmp; sound. defo.unroll_k: written before the setjmp or in the landing; sound. st_phase, st_idx, st_final_k, st_fired, st_past_nodes, st_rescue, st_capexcl, late_on, late_own, split_denied, attempt: volatile. late, late_ref, late_err, raise_any: written only in the landing, before the next setjmp; sound. st_* arrays, dmemo, find_union, meas_union: the NOTE above.
- Object code at -O2 (objdump and the optimized dump): the only values carried across _setjmp as non-memory variables are user_prefix, user_unroll_k, size_term_bar, size_term_threshold, st_rescue_ok, all never written after it. No cell of RowState is cached across the call.
- Inlining: compile_driver stays a separate symbol beside compile_fitted at gcc -O2, -O3, -O2 -flto, -O3 -flto -fwhole-program and clang -O3.
- Runs, one argv0 and one output name for all builds, comparing exit code, whole stderr and artifact md5 with the subject at -O2: 0 differences, 0 timeouts, 0 sanitizer reports.
  low-limit builds (-O0, -O3, -O2 ASan+UBSan+leaks, -O3 LTO whole-program): sweep.py's fz 0..499, 500 inputs, 141 with a retry, 72 with the late ladder.
  shipped limits (-O0, -O3, -O2 ASan+UBSan, the kit's subject-asan, -O2 LTO): 22 named (w_a, w_b, w_c, w_550; end_tail 499/501/550; late_pf 146/147/150; three option sets on the families), 32 of set ship, 24 of set big; 20 late in named, 11 in ship 100..115.
  low limits, clang -O3 and two variants with RowState made a LOCAL of compile_driver (with and without volatile on the other scalars), fz 0..399: also 0 differences. So the runs cannot tell the sound form from the unsound one with this gcc; the soundness rests on the C rule above, not on the runs.
- Order: job_cleanup reads the attempt's Job (find, meas_consulted) and writes find_union/meas_union; it reads no RowState cell and calls nothing that can longjmp. The arrival's FitSel holds copies.
- Half-written struct: fit_row_write cannot longjmp. pcrec_decline_render takes a const Ctx and its row writers get (buf, n, prefix, arg), no Ctx; pcrec_build_trace_decline is an fprintf; fit_record's invariant failure aborts (trace build only).
- Pointers: fit_seq_rows/fit_seq_cells point into the static fit_rungs[]. cx.fit_seq points at the struct's array; its readers (select_engine.c:1527-1542, 1702; emit_vm.c:12529) run inside an attempt, and the array changes only in the landing, after the last reader, by an append past cx.fit_nseq or by the whole late restore. Nothing dangles.
- Cost: sizeof RowState 536, LateLadder 616, CompileRun 1,728 bytes. One copy is in the driver frame (late.rows), not two; the other is in compile_fitted. -fstack-usage at -O2: compile_driver 12,352 to 12,224, compile_fitted 4,000 to 4,544; net +416 bytes per nested part compile. Copies happen at most twice per run. Does not matter.
- (interim 14:55) -Wclobbered -Wextra on compile.c, base and subject at -O0/-O1/-O2/-O3 (subject also -Os/-Og, trace build, ASan+UBSan): 0 warnings each. Without the `volatile` on `rs` gcc 15.2 warns "variable 'rs' might be clobbered" at -O2, -O3 (not -O1): a false positive by C11 7.13.2.1p3 (rs is never modified after the setjmp), so the qualifier is needed for `make strict` only and the comment on it is true.

## End

CRITIC COMPLETE
