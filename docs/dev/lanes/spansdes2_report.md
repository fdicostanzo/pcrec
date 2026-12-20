# spansdes2 — spans_design.md rev 0 -> REV 1 (r259's ruled findings), lane report

Lane spansdes2 (opus), 2026-12-20, branch lane/spansdes2 (cut from lane/memfn-spans at 1022bd6ed). DESIGN ONLY:
no edits to memfn/src, src, cli or lib. Subject: docs/design/memfn/spans_design.md. Review:
docs/dev/reviews/2026-12-20-r259-memfn-spans-design.md (+ critic texts). Evidence:
docs/dev/lanes/spansdes2_evidence/.

## Summary

Rev 1 fixes every r259 finding as ruled. The answer-level findings came first. Each admitted form now names its EXACT
per-byte test. No form uses a borrow (`haszero`) test. Each form is an EXISTING member of the kit:
- D1's libc `memchr` (one member, forward);
- PAIR's leapfrog (two members, forward, regime-gated);
- V1's one-shot word test (a sign range or the complement of one byte, both directions, regime-gated).

The forms were prototyped from the rev 1 TEXT and checked against the plain loop:
- 3,199,251,564 calls, with 0 failures and 0 out-of-window reads;
- rev 0's four texts used as negative controls, and all four fail;
- two splices into real emitted sites, with answers identical (8,288,031 per pattern for PAIR; 2,603,786 for V1).

The bound is stated in `PcrecFind`'s spelling through the kit's EXISTING hooks (`s`, `n`, `end_back`, `floor`). No
new `end` fact is added. Every form opens with the bound's exit.

F13 is adopted:
- slot STAY is ADMISSION only;
- the form question is slot FIND's one row set, with its scope widened per walker.

U1 is byte-identical by construction:
- the admitted site's define path is TODAY's (`fd_find` returns FD_NO_ROW and the arm walk reaches `generic`);
- pcrec's sorted ask-until-CAP equals today's greedy for ANY verdict (8,687,926 simulated cases, 0 failures).

U6 is split into three steps: census (first; it is the gate, R1), delegation, then choice. The Linux legs are a job
spec feeding a drilled verdict reducer.

## Premise test

Both findings reproduce, so the review's answer findings stand and the lane proceeded:
- **F1:** `premise/f1_rev0.c` runs rev 0's reverse haszero + clz. The minimal case "aaaaaaxy" (c 8, end 0) gives
  plain 7 and form 8. Exhaustive over 9-byte subjects on {x, y, 00, 80, ff}: 926,115 failures in 107,421,875 calls.
- **F3:** `premise/f3_view.sh` probes `a.*b\b`. Subject `abc` enters the view stay loop at c=3, n=3, end=2, so rev
  0's `memchr` length `end - c` is 18446744073709551615.

## Finding map F1-F27

- F1 FIXED: no borrow test anywhere. The reverse few-member form is RECORDED with the exact zero test, NOT admitted
  (D197), and S-prime-swar's |EXIT| arm is dropped ("The forms", "The decision for the forms"). Evidence: forms.c, the
  negative control (991,474 failures).
- F2 FIXED: the haszero complement is removed. Not-in-one uses pure XOR, and not-in-{2,3} uses the exact non-zero test
  (recorded only). Controls: 583,360 fwd / 477,210 rev.
- F3 FIXED: "The bound". c may exceed the end at entry, every form opens with the exit, and `n - end_back` is formed
  inside it. The F3 control (71,535,620 out of window) is in forms.out. The splice at the real view site (c = n) gives
  identical answers.
- F4 FIXED (traced): at U1, FD_NO_ROW keeps the arm walk, and no renderer row is added. At U3+, the ADVANCE renderer
  rows go first and conjoin handoff, and D1w/R7w are keyed op == FIND ("The define path...", "The FORM question").
- F5 FIXED (traced): `wf_arm_pick(&generic_arm)` stays FF_UNSTATED. The new routed-only arms are appended after
  `generic`.
- F6 FIXED: a new ask branch answers exists 0 for step, and the STEP-define is refused ("Slot STAY").
- F7 FIXED: the reach readers are named:
  - U1 does not route, and its ASK records are declared in `--map`;
  - `fd_slot_name[]` for `mf_finder_rows`;
  - the writers that must state `walker` (arm_fixtures, d27_frame case 14, g2_gen);
  - the MF_TRACE ask record gives S192/S-step reach.
- F8 FIXED: ask in sorted order and stop at CAP. Asks ≤ E ≤ 32,000 (~72 ms worst, Mac); 5 asks on the product witness
  (N6). One reusable site per machine. rc -1 fails the compile.
- F9 FIXED: landmark is a DFA_STAY reverse site; `kit_pos_exit` lands at U3 (D77); the `-fno-scan-edge` floor is
  measured; the census is 81.
- F10 FIXED: register row 52's ride-along is CARRIED in U1's pcrec hunk.
- F11 FIXED: the absent class is HOOK (decline), not refusal; EDGE and VMSTRIDE fall to the walk.
- F12 FIXED: each form is mapped onto its member (D1/PAIR/V1). There is no new `fd_form`, and the PREVENTED entries are
  carried. The SWAR head on one-member rows is dropped (pure libc, D1).
- F13 FIXED (ADOPTED): slot STAY carries the admission column; slot FIND carries one row set with the scope widened per
  walker; one deny per form row. "Departures from the accepted note" names the superseded note sections.
- F14 FIXED: the forms rely on no target fact (memcpy plus folded bswap), and vrun.c is the one writer of the word test.
  `kit_pos_sign` lands with U4.
- F15 FIXED: U6a census (gate, R1), U6b delegation (byte-moving; answer identity plus (B) re-pin; plants (a)-(d)),
  U6c choice.
- F16 FIXED: S-seed is at ≥ 32, not ≥ 1 (≥ 1 fires DIS-3/SP-1 on 7 machines). The quote is re-attributed to landctx.
- F17 FIXED: G2 is restated. The vectorscan ratio is reported, and x3 needs Q-2 (HELD).
- F18 FIXED: the job spec (five runs, A2, emit diff first, runs.tsv into verdict_reduce.py) is drilled, PASS 9/9. The
  cards are in kit-grid.tsv.
- F19 FIXED: the spike's candidate arms are quoted per box (A/B), with WM quoted correctly.
- F20 FIXED: the threshold band is ~21,700-43,300 ppm (median = mean x ln 2), UNMEASURED and Mac-only.
- F21 FIXED: Q-1 is rewritten with D186 add. 2 and [UTF8-RATE]. The leaning (B) narrows add. 2, so the owner decides.
- F22 FIXED (text): H9 is unchanged, and the OFF-arm options rows follow D144 item 4 / D195. The IDENT_MEMFN check is
  main's row (R3, Q-7).
- F23 FIXED: Q-2/Q-4 are PCREC rows, HELD (R2), with triggers. No kit unit needs them; G2's x3 does. Q-6 asks main to
  confirm that the fact hunks are exempt.
- F24 FIXED: PAIRSTOP's charter is met by PAIR, and its pricing half goes to [MEASURE-SET]. PAIRSIMD is superseded into
  U7.
- F25 FIXED: the register table is per unit (rows 47, 48, 33, 50, 51, 52, A-SKIP, H-SITES, H-ABI).
- F26 FIXED: the U5 witness is `a(?:$|.)*` (|EXIT| 1, VIEW); `=[^\n]*!` has |EXIT| 2.
- F27 FIXED: corrections made:
  - `ctx_exact` refusal home;
  - 81 patterns;
  - the `\W` gloss (18 of 24);
  - 14 % of the loss;
  - the N4 generator is not committed (U6a commits it);
  - Q-4's lar mixes F3 and F4;
  - quotations (R-53, R-55 landctx, D169 "or irregular").

## What changed in the design

The "REVISION 1" block at the head of spans_design.md lists the changes. In outline:
- **Forms:** rebuilt with exact tests.
- **The bound:** existing hooks.
- **Slots:** F13.
- **U1:** ask branch, today's define path, sorted ask, ride-along.
- **U6:** split.
- **Measurement plan:** job spec and reducer.
- **Questions:** Q-1..Q-7 rewritten.
- **Register:** table per unit.
- **New section, "Departures from the accepted note":** supersedes spans_arch.md's General-form sentence (step as an
  FF_NONE pick in KS1), PREVENTED's "second selection table" clause, and KS7/H2's render-path alternatives.

## Questions for main and the owner

- Q-1 (owner): which rate may a regime row read. Leaning (B), a caller-named `--analysis` only. U4 and U6c are
  conditional on it.
- Q-3: the priming row-walk jump, designed after U6a.
- Q-5: the MF_SITE_ABI steps 32-35. Row 47 is NOT carried; serialise with [FLAG-DEMOTE].
- Q-6: are the pcrec fact hunks of U3/U4/U5 kit-exempt under D212 add. 1?
- Q-7: the IDENT_MEMFN row (R3).
- For main: confirm that d27_frame.c case 14's `walker` line is a mechanical seam update; accept the F13 departures
  named; accept that no new `fd_form` value is added (the forms reuse FF_LIBC/FF_PAIR/FF_V1).
- Q-2 / Q-4: HELD.

## Charter-vs-committed checklist

- [x] Every F1-F27 fixed as ruled (Finding map).
- [x] F1-F3 first; each form names its exact per-byte test (design "The forms").
- [x] Prototyped from the rev 1 text, exhaustive over the borrow alphabet, both directions, c = end + 1, lengths 0..600
  (forms/forms.out, VERDICT PASS).
- [x] One form spliced into a real emitted site (two done: splice/splice.out, VERDICT PASS).
- [x] Evidence committed with VERDICT lines (premise, forms, splice, u1/order_sim, linux drill).
- [x] U1 argued byte-identical; first-match order and arm identity traced (F4, F5); F8's bound stated.
- [x] Linux legs as a job spec feeding the verdict rule (reducer drilled).
- [x] DESIGN ONLY: `git diff --stat` touches docs/ only.
- [x] Today numbers carry their commands (P1-P4, N1-N8).
- [x] Sabotage ids are cited as S-TBD (plants named, ids from main).
- [x] F13 departures named.
- [x] CLAUDE.md lines updated (docs/design/memfn, docs/dev/lanes, history index).

## STATE AT HANDOFF

- Rev 1 is committed on lane/spansdes2, with evidence under docs/dev/lanes/spansdes2_evidence/. NO BUILD GO.
- Last ruling applied: R3 (main, 2026-12-20), the IDENT_MEMFN check is main's plan row.
- The Mac lock was taken for builds and prototypes and released, and no process is left running.
- Scratch is /var/tmp/pcrec-claude/scratch/spansdes2/ (not committed).
- owed: none.
