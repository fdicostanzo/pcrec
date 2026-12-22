# RETRY: critic findings, round earlyref

## Findings

### RETRY-1 CONFIRMED: the analysis note is printed twice when a compile runs again
Severity maintenance (caller-visible stderr; contradicts THE PROMISE "the only caller-visible change is the refusal text"). Effort small. Blast radius: every accepted compile that has a stopped attempt and a selected analysis with nothing to say under `-e`.
Input (shipped limits): `python3 -I R/kit/kit.py RETRY emit subject '(((((a|b){17}){17}){17}){17}){17}' out.c --engine=vm -e utf8 --analysis default`, and the same with `{41}`.
Observed: both trees exit 0 and ship K=1; SUBJECT prints `pcrec: note: analysis 'default' declares no query under -e utf8; ...` TWICE, BASE once. Also seen lowbase/lowsubj, `((((a|b){41}){41}){41}){41}` with --max-emit-code-bytes=60000. Expected: once.
(Correction: the first version of this entry cited a shipped-tree command I had not yet seen the result of; it was refused, the flag being raise-only. The witness above replaces it.)
Cause: compile.c:3179 `pcrec_find_resolve(&cx, attempt == 0)` prints on the first attempt of a RUN, and `compile_driver` (compile.c:4185) makes two runs, so `attempt == 0` is no longer "once per compile". The class is every `attempt == 0` test: the others (3100 self-check, 3166 `pcrec_memfn_opts_check`) print nothing. Both note writers behind it (rxt_find.c:175 `find_note`, :345) repeat. Fix shape: notes on `attempt == 0 && early`.

### RETRY-2 CONFIRMED: a refused pattern still spends 3 GB when the unroll ladder fits but the complete run refuses
Severity size/speed plus a false spec sentence. Effort small to medium. Blast radius: VM patterns with nested counters whose DEFAULT unroll factor fails for a reason that is not a size cap (the emitted-node limit here).
Input: `((((((a|b){41}){41}){41}){41}){41}){41}` with --engine=vm, shipped limits.
Observed: BASE refuses (`VM exceeds 131072 emitted nodes`) at peak 2974 MB, SUBJECT refuses with the same text at peak 2975 MB. lowsubj, where no rung fits its cap, refuses at 11.5 MB. `--unroll=1` on SUBJECT accepts at 11.6 MB.
Mechanism (read from code, consistent with the above): run 1 stops the default attempt early, the ladder fits K=1, compile.c:3997 returns COMPILE_AGAIN, and run 2 (no floor) builds the whole default attempt until the node limit refuses it. Acceptance is right (BASE refuses too), but docs/spec/limits.md 8.1 par. 5, "a refusal's memory follows the limit and not the pattern", is false here, and accepted ones pay it too (5 levels of {41}: 376 MB BASE, 381 MB SUBJECT, CPU 1.03 s to 1.42 s).
Expected: either the early memory bound holds in run 2, or the spec states this exception.

### RETRY-3 CONFIRMED: an accepted pattern is newly REFUSED: `drop-handoff` is skipped after an early stop
Severity answer (acceptance; breaks THE PROMISE "no accepted pattern is newly refused"). Effort small. Blast radius: `--engine=vm`/auto-VM patterns with a required-run handoff whose best unroll rung misses the code limit by less than the handoff text.
Input (low-limit trees, the SHIPPED 3x stop rule): `emit lowbase|lowsubj '((((a|b){41}){41}){41}){41}' out.c --engine=vm --tune=2`.
Observed: lowbase exit 0 (29744 code bytes, K=1 "size-model", note "dropped the VM's required-run handoff"); lowsubj exit 1, `at least 90023 bytes of emitted code (limit 30000)`. Expected: lowsubj accepts the same artifact.
Mechanism: compile.c:1351 `fit_handoff_applies` reads false after an early stop, and its comment says "rightly", because the handoff lies outside the VM program. That holds for the stopped attempt but not for the compile: the row also RESTARTS the size term (compile.c drop-handoff `sets`, restart true). BASE: K=8 far over, ladder, every rung (K=1 included) over by the handoff's bytes, so FINAL re-emits the default K=8; that refusal takes `drop-handoff`, the ladder runs again and K=1 fits without it. SUBJECT: that FINAL default attempt stops early, `req_handoff_vm` was never set, the row is not asked, `refuse`. The first run refuses, so no second run corrects it.
Fix shape: ask the row after an early stop as `fit_islands_applies` does (as if present, unless already dropped: it needs its own fired test), or set the flag from the plan before the program is emitted.

RETRY-3 on the SHIPPED trees (base/subject, no compiled-down limit): pattern file R/RETRY/f.txt = `((((((a|b){17}){17}){17}){17}){17})` + `(?:a|bc)d` written 600 times + `needle`. Command `emit base|subject @R/RETRY/f.txt out.c --engine=vm --max-emit-code-bytes=520915` (a RAISE of the 500000 default).
Observed: base exit 0, 520894 code bytes, K=1, the handoff note; subject exit 1, `at least 1563317 bytes of emitted code (limit 520915)`. The accepting window here is about 50 bytes of limit (K=1 with the handoff 520936, without it 520886, measured with --unroll=1 +/- -fno-req-handoff at a high limit); in the --tune=2 low-tree witness the handoff is at least 257 bytes (29744 accepted at 30000 without it). Narrow, and by the same reasoning (not run) a pattern of the right size would meet it at the unraised limit.

### RETRY-4 SUSPECTED: the trace build's sequence table does not know the order an early stop can create
Severity maintenance (trace build only, aborts). Effort: one table row. compile.c:2085 `fit_seq_legal[]` has {DROP_HANDOFF, DROP_ISLANDS} but nothing after DROP_ISLANDS. After an early stop `drop-handoff` is skipped and `drop-islands` fires (compile.c:1262); if the complete retry then misses the limit, `drop-handoff` fires after it, which `fit_record` reports as an illegal sequence and aborts. The default build is unaffected (600 random eight-letter words + `Z`, --engine=vm, limits 276000 and 269500: IDENTICAL lowbase/lowstress).
To confirm: a -DPCREC_CAND_TRACE build of lowstress on that pattern at --max-emit-code-bytes=269500 (the kit has no trace tree). At the shipped 3x stop the program with islands must be over 3x the limit while the one without is near it; my islands were only 1.18x the chain, so I have no 3x witness. A fix of RETRY-3 that asks handoff first removes this order.


## PROBED-AND-HELD

175 of 200 compiles used. No answers were run (byte identity only), so there is no maxlen. "Accepted after an early stop" below is inferred from the default attempt's size, not traced.
- Entry refusal (a): no counter-example. By reading: every compile route requests INFO (`entry_default_req`), only compound parts send a request without it and they skip the refusal; `.pattern` writes at least one byte per pattern byte on a code line (emit_dfa.c:3588), and the check reads the raised limits; the count route skips it. Run: 2 long patterns on the low trees (30001 bytes over the text limit, 30000 bytes at it), both refused by both. NOT run: .rxt sources, --list-callouts, --emit-facts.
- Floor (b), read: SIMD text, bitmap-reading lines, comments and tables are subtracted, and nothing in the VM body I found is removed later; prefix is the placeholder at both measures. Run identical: -fno-comments, a one-letter prefix, --size-cap=refuse, --tune=-2, the ir listing. --trace, --no-captures, -fno-size-term: both refuse. NOT covered: SIMD text (my -fmemfn-simd=avx2 run was refused by both trees with equal text), compound shells.
- Rows of fit_rungs[], read: collapse, prefilter, decline-dfa-size, end-mark, landmark, anchored, premul and compound read fields set by selection or the machine builds, before the VM program is emitted; islands is special-cased; handoff is the one that is not (RETRY-3).
- Counter bit: `vm_rungs` is set at emit_vm.c:10950, before the first floor test (the restore sum, :10995).
- size_term_choose with invented figures: the first run's candidates include every rung the measured run can take. With --size-cap=refuse only the fewest-nodes rung is tried; K=1 has the fewest copies, so I expect no loss there (argued, one run).
- lowbase against lowsubj/lowstress: about 60 pattern-and-flag pairs: nested counters, recursion, islands, hybrids, collapse after overflow, DFA-overflow fallback. About 25 were accepted at K=1 or after dropped islands, all IDENTICAL with the same drop notes; the one acceptance difference is RETRY-3.
- Second run's state: nested {41} five deep, engine=2, library entry: ir and C identical base/subject/asan, ASan+UBSan+LSan clean. Notes other than RETRY-1's print on the final attempt only.

## End

CRITIC COMPLETE
