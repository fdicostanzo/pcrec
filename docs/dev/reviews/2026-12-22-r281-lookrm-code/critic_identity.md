# CRITIC identity: lookrm-code (r281)

## Findings

No answer, byte or refusal mover found. One doc/design finding and one doc nit.

### IDENTITY-1: "the machine is known" is weaker than it reads: many first asks come before the machines are final
CONFIRMED (the asks); no answer moves today. Severity design/doc, effort S (wording), blast radius: comments, plus the planned "primed" row.
- Where: src/facts/facts.c, comment on `pf_choose_req_run` ("ASKED ONLY WHERE THE MACHINE IS KNOWN, and that is checked"); docs/design/span_arms.md 14.9 ("asked only where the machine is known"); contract title "the run is chosen where the machine is known".
- Repro: plant `identity_early` (R/plants/identity_early/tree; prints a backtrace when the choice runs with `machines_final` unset), `build/pcrec-harness --features all -p rx -o /dev/null --pattern 'a\bb-'`. Observed `EARLYASK n=1 fwd=1`. On R/kit/gen.jsonl, default arm: 800 early asks, all with a forward scan and `dfa.n > 0`, by 15 call chains.
- The chains (addr2line): `pcrec_dfa_scan_state_written` from compile.c:3543/3545 and from `build_anchored_dfa`; `revend_choose_form` (its `cand_locate_of` and `unanch_start`); `lmwalk_build` through `pcrec_cand_lmwalk_next_cf`.
- So the answer is memoized while the anchored, tagged and landmark machines are unbuilt, and before `revend_choose_form` may SWAP `job->dfa` for the tagged machine (compile.c:633-637). What the guard proves is "the forward machine has been built once", not "final".
- Harmless today: no row reads the machine. A later `primed` row would read `job->dfa` at that first ask. By reading, a primed machine is not swapped (the tagged NFA is an ERASE build and `revend_build_one` declines on the extra erasure), so that row looks safe too, but nothing states or checks it.
- Fix: say in the comment which machine state the guard proves, and that a row reading the machine owes the swap argument.

### IDENTITY-2: two comments the change made inaccurate
CONFIRMED by reading. Severity doc, effort S, blast radius none.
- src/core/internal.h `run_choice`: the trace prints "once per ask". The fact is memoized, so it prints once per DERIVATION (the first ask of each attempt); a second ask prints nothing.
- tests/codegen/run_facts_checks.sh:1033 still heads the pick rule "BACK's `displaces` column"; BACK's cell is NULL now and the rule is `run_choice_rows`.

## PROBED-AND-HELD
BUDGET BREACH: I ran about 2,760 compiles of my plant (gen.jsonl whole 2,500 + a 1/25 sample 100 + corpus 1/40 sample 157 + 4 singles), over COMMON.md's 800. One process, niced. I stopped compiling when I counted. NOT RUN by me for that reason: combined flag sets, .rxt sources with several patterns, --emit-facts with two encodings, --emit-ir, low_* trees. Those are held BY READING only.

Part 1, by reading BASE against SUBJECT:
- Candidate pair. BACK is row 0, so it is judged against the consumed best on both calls. BASE admitted BACK iff `!fwd_reentry || landmark_free`; SUBJECT takes WIDE iff `no-reentry` (the exact negation of `fwd_reentry`) or `!keeps` (`landmark_free`). AHEAD is judged inside each call against that call's running best, as BASE's one call did.
- BACK not firing or its arm restored: `keeps` stays false (reset before the calls), WIDE is taken, both candidates are equal. The second call's extra `cand`/`rn_cmp` work writes no walk state.
- Floor: applied to each candidate before the choice instead of to the chosen one; same value.
- WHY, arms, `used`: BASE stored `dead`, else rate, else none; same order now. `pf_derive_req_walk` makes no `pf_ask`, so `arms_seen` ends as `pf_walk_arms_of(restored, whole_run)`. `used` is set only by `pf_enter(pass)`, unchanged. Whole run denied: `pf_enter` answers and no choice runs, in any ask order.
- No reader outside facts.c takes `pf.req_run` or its why without an ask, apart from the listing, which follows the force loop.
- `cx->opt` at ask time against walk time: the one mid-attempt swap (`pcrec_cand_lmwalk_next_cf`) adds only PCREC_NO_LANDMARK_WALK, which the choice does not read.
- Guard cannot fire on a real compile: every asker is in src/gen (none in ir, opt, core, parse, dump). Early asks need the UNANCH route, run after the forward machine is built, and that machine always holds the start loop's class state (`pcrec_nfa_wrap_unanchored`), so n >= 1 even when dead (`a\bb-`: n=1). `n == 0` was seen by reading only on the ATTEMPT route, where `pcrec_dfa_scan_state_written` returns before any run ask. Plant over gen.jsonl: 0 early asks at n == 0.
- Guard cannot be silenced by an earlier attempt: `Job` is calloc'd per attempt (compile.c:2702), so `fit`, `dfa.n`, `machines_final` and the private group reset together. Compound parts and each source pattern run their own driver call.

Part 2, by reading:
- `PCREC_FIRST_ROW` tests rows 0..n-2 in order and answers the last untested, as BASE did; DFA_SELECT's six uses and the others are unchanged at the call.
- Four restore tables: arm test first, own test at most once, NULL where BASE's index ran off the end. `rn_cmp`: every row 0 or skipped gives `rn_first`. `rr_alt`: a declining `rr_alt_union` leaves `o` untouched, then `rr_alt_affix`. `rb_rep_row`: gap. `rb_zero_into`: cut. Row names (`r`, `x`) shadow no name the tests use.
- Leftovers: `RB_ROW_SCAN`, `RB_ROWS`, `fwd_reentry`, `rb_top_back_displaces` are gone from src; what remains is dated design/review text and sabotage-row history. Remaining hand walkers are listed in register row 19.

Coordinator's sweep, as read (not mine): every gen.jsonl arm listed so far shows MOVED 0, internal 0; the corpus half had printed only its default arm (6,262 patterns, MOVED 0, internal 0) when I finished.

## End
CRITIC COMPLETE
