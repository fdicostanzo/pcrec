# CRITIC equiv, r439 finab-code

## Findings

### EQ-1 SUSPECTED-LATENT (no input reaches it today), maintenance, small. NOT in BASE.
src/opt/select_engine.c, `island_refusals[]` / `refuse_island` (`pcrec_ctx_fail(.., "%s%s%s%s", ..)`).
The refusal's own words are now `%s` ARGUMENTS. shared/message_fit.h's contract: a format's own text never gives way, `%s` arguments do (their middles are cut) once a message passes 255 bytes. In BASE the sentence was the format, so only the quoted need was cut; in SUBJECT the advice sentence can be cut.
Shown with the tree's own message_fit.c (equiv/fit.c): from a `need` of 86 bytes the texts differ: SUBJECT writes "needs the VM engine, which c...t read that word set yet", BASE cuts the need and keeps the sentence.
Not reachable today: the only variable text is why_text(registry `syntax`), see PROBED-AND-HELD for the bound. So today's answer is the same, by headroom and not by construction. Any longer row text or registry spelling spends that headroom silently.
Cheap cure: let the row carry a whole format per message, or say the bound where the table is. (`pcrec_span_refuse`, src/opt/span.c:196, already has the same shape in BASE, so this copies a precedent.)

## PROBED-AND-HELD

RAN (kit pair.sh; 7+1 hand, then lists l1 72, l2 180, l3 12 inputs, each on base, unit A, subject; 816 compiles; exit code, stderr, stdout and C compared): 0 DIFFERENT. More compiles than the few hundred asked for. Results in equiv/r1.txt, r2.txt, r3.txt.
- l1, `-e utf8 (*UCP)` boundaries x {default, dfa, vm, --no-captures, --no-captures vm, -fprefilter} with groups moving, fixed, nested, dead; \K, \1, (?>..), calls, lookarounds, start anchors. All four rows of island_refusals[] were reached.
- l2, 15 patterns (counted repeats, moving groups, lookarounds, \K, backreference, call, \G) x 12 option sets (-fprefilter, both collapse switches, --no-captures, vm, dfa, utf8 --ucp, --emit-facts=byte,utf8, --emit-ir, --size-cap=refuse). Reached: count-collapsed "forced", "dfa overflow retry", overflowed-prefilter, the split, the size-cap drop of the prefilter, state-cap refusals.
- l3: an `&` beside a UCP boundary is refused in the parse here, so that pairing did not reach selection; `&` with groups and with -fprefilter did; calls beside UCP boundaries did; two lookbehinds refused by postresolve or the parse

NOT RUN: .rxt sources, compounds chosen as such, the internal-error branches, allocation failure. For the first two the code argument below holds: one call site of pcrec_select_engine (compile.c:4292), one driver.

PROVED FROM THE CODE, unit A (subject line numbers)
- Inputs of the language: fit.chosen, cx->opt->flags, cx->collapse_reason, E1 facts kinds and nullable. Between selection's ask (select_engine.c:1978) and the gate (compile.c:4437) nothing writes them: job.fit's only later writers are compile.c:4446, 4480-4500, 4633-4634 and scan_choice.c:218, all at or below the gate; collapse_reason is seeded at 3604 before the parse; cx.opt is swapped only at 5014 (after) and in sub-parses (restored).
- fit.pflw is never NULL or stale at the gate: the ask and the gate have the same condition (pcrec_job_has_forward_scan; emit_dfa.c:469 wraps it), and neither fit.chosen nor fit.prefilter is written between. The fit is zeroed and selected again on every attempt; the pointer is to a static row.
- The ask is legal earlier: kinds and nullable are E1 facts, derived at pcrec_facts_seal_e1 (compile.c, before selection), cached; no allocation, no new refusal, no derivation. pf_check_e1 holds them equal to the lowered tree's. No fact deny is read differently: they are cached by then.
- `used` (--emit-facts) for nullable can now be set on an attempt that ends in postresolve's refusal or at the describe stop. Neither prints facts, and each attempt has its own record: not observable.
- prefilter_lang_why where it was 0: only an attempt that leaves between the points (postresolve, describe, the lowering and the E2 seal's internal errors). Its readers are the gate's trace (4493) and the VM stamp (emit_vm.c:12584), both after the gate. No fit_rungs[] row reads it. Not observable.
- run_possessify and run_revdet, now after the ask, read only fit->chosen. The first copy of the fit equals BASE's; the second differs by the two new answers only.
- Compile cost: one table walk moved, none added per attempt that reaches the gate.

PROVED FROM THE CODE, unit B
- With D = iv.mask has the DFA, M = mask has the DFA. not D: row 1 in both. D, not M, no node_why, groups tracked: row 2 in both. D, not M, anything else: row 3 in both, need = node_why, else why, else "this pattern", with the same place. D, M, --engine=vm: row 4. Otherwise no refusal. The four tests stand in BASE's order, so the 'first' is BASE's.
- Offset is iv->pos in all. Cause: BASE's formats and "%s%s%s%s" are both not "%s" and do not open with "internal error", so fail_is_internal is false in both: REFUSED.
- caps_verdict written earlier goes to the LOCAL fit; the job's fit is copied only after the refusals, so a refused attempt shows nobody a new value. Value unchanged from there on.
- `&` (from the code only, where a boundary stands beside it): span_refuse still runs before the island refusals, with the same arguments.
- EQ-1's bound: the message passes 255 bytes only from a need of 86. Need = the registry's syntax (longest VM-only: 36 bytes) + " at pattern offset " (19) + the digits (at most 20) = 75. The other two sources of `why` cannot arrive: dfa_overflow is not offered on an island route (fit_sel1_eligible, compile.c:1804), and a product lookaround beside the set takes row 1. Rows 1, 2 and 4 have constant text under 255.

## End
CRITIC COMPLETE
