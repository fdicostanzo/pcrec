# Review r389: lane/joinphase1 1c77dceeb, join plan phase 1, code

RULINGS (main, 2026-12-26): F1, F2, F3 and F5 a, b, c FIX-NOW, by lane joinp1fix, which also builds the second landing (question 8) over lane/capu4d3fix 0e11b1ea5. F4 PLAN (a row under the join plan). F5 d and question 4's plain-make form REJECTED as proposed. The two split witnesses of question 8 go to U4d-iv's row. Cloud test joinphase1a's three reds (two file counts, checkers-d27 W3.5) are the same lane's.

VERDICT: LAND after F1 and F2 (both small). 0 movers holds. No wrong answer found.
Builds: borrowtree copies of 5fc9d7e05 and 1c77dceeb, a plant copy, all returned; the trial merge with 82f81a06c stays in merged/. Scripts and logs are here.
## Findings, ranked
**F1 (CONFIRMED, medium) The new accessor itself is not sealed: asked too early it gives a quiet, wrong "yes".** `pcrec_scan_says` (emit_dfa.c).
The facts stop the compile; the three questions do not. Planted before `pcrec_build_nfa`: SPAN says yes on `(?>(ab)|a)c$`, `z(?=(a))`,
`(a|ab){3}@` (collapsed) and `^(?>(ab)|a)c`; the truth is no on all four. NEEDS says yes on `z(?=(a))` (truth no), because it asks SPAN first. LOOSENED says no
on the collapsed one (truth yes). The compile goes on. The cause: `erased` is 0 until the lowering writes it. No reader asks that early today. This is
the plan's condition 2, for the question the phase is about; S5563 and S5564 plant only the run.
PROPOSED: FIX-NOW. SPAN and NEEDS refuse unless E5 is sealed. Tried: 21,306 corpus compiles in 3 arms and 8,000 generated, 0 moved, and the plants stop.
LOOSENED cannot be held so (it may be asked of a failed attempt); say that at the accessor. One sabotage row.
**F2 (CONFIRMED, medium) Three of the six LOOSENED readers can ask the wrong question and the witness test stays green.** Planted
"is the span wider" for "was a count loosened", K262's own confusion, one reader at a time; `scan_asks_check.py` is green for:
one-attempt (108 of 21,306 compiles move), size-retry (1), size-warning (2). Red, as it should be, for end-marks, jump and listing-loosened.
The test's header says "one that asks another question" is red. Their "no" witnesses have an exact span, so both questions answer no.
PROPOSED: FIX-NOW, three witness lines with truth "no" and a wider span, each tried and each differs under the plant:
one-attempt `^(?>(ab)|a)c`; size-warning `(?>(ab)|a)c`; size-retry `(a{1,40}b){420}(?=(c))`.
**F3 (CONFIRMED, low) A row can state a false answer and stay green.** `run-pinned`, `run-pinned-bounded` and `offset-set-bounded` written
`SAYS_NEXT(PF_SCAN_NONE)` ("looks for nothing"): 0 of 20,323 corpus and 12,000 generated compiles move; cand_rows, cand_oracle, dfa_stamps and core are green.
`ofs_test_of` decides "offset row" by `emit_block == NULL`, a second mark for the same answer. Not new here: the old field had it too.
PROPOSED: FIX-NOW if the file is open, else PLAN: `ofs_test_of` reads `scans != PF_SCAN_OFS`. Tried: 0 of 14,204 move; the false `run-pinned` then moves 117.
The other false answers tried: 8 on LOCATE rows and 5 on NEXT rows move 4 to 6,028 of 21,306 compiles; `memchr` as SET moves none, but cand_oracle is red.
**F4 (CONFIRMED, low) [scan-raw] sees two spellings only.** It counts `fit.prefilter_collapsed` and `nfa.erased`. A read through a pointer is not seen:
`bn->erased` in src/opt/dfamemo.c:351 is on no list (harmless, another machine). `prefilter_lang_why >= PFLW_FORCED` says the same as LOOSENED.
PROPOSED: PLAN: any `erased` or `prefilter_collapsed` read; the header says what is left.

**F5 (text, low)** (a) facts_listing 4.6¶5 ties `loosened` to the stamp `_VM_PREFILTER_LANG`; a hybrid that became an empty DFA artifact lists `search match .. loosened`
and has no such stamp (`x\P{N}.\dfoo(?:a){1,3}(\p{L}x)((?i:k))$c -fprefilter-collapse`). (b) Report, decision 6: "their defects are the same" is not so for S4802
(was: no engine chosen; now: seals out of order; the old defect is S4797's). S742 now plants S140's line and lies to `jump-gstart` too. (c) locate_finish.md:1076 still names
`u.locate.presence`. (d) `scan_asks.def` holds `dominated`, whose question the accessor refuses. PROPOSED: FIX-NOW a, b, c (one line each); d REJECTED, the lever needs it.

## The eight questions
1. ZERO MOVERS: held. Output, messages and exit code of the shipped pcrec, base against lane: 46,000 patterns of my own grammar and 20,000 corpus draws under 0 to 3 of
   49 options (dial, part layout and inline ranks, budgets, raised limits, unroll, engines, trace, encodings, kit switches); 8,000 on pcrec-harness under 7 levers;
   280 patterns built for the size ladder; 393 .rxt files (385 exit 0, 28 files written). 0 differ. Refusals were compared too (about 10,000).
2. ONE PLACE: held but for F4. Left raw and stated: the stamp, cover's C4, the trace record. Also decided from how the scan was made, and unchanged by the lane's word:
   the scan-choice row's `front` (`scan_keeps_front`, `rev_end_drops_test`). No choosing reader asks the wrong fact today.
3. THE SEAL: held for facts, not for the accessor (F1). `req_whole_run`, `never_matches`, `search_needs` stop the shipped binary on the unanchored, the anchored and the no-scan
   route, on attempt 2 after a retry, and in each part of `^foo|bar` and `\Gfoo|bar`; no fallback row swallows the error.
4. THE TIE: held for a missing macro or argument. The gap (a row that is only its macro) does no harm: it has no route, so no walk reaches it. A plain-make form is cheap in
   code (make name and routes macro arguments) but rewrites 57 rows and their anchors. REJECTED, `[cand-row-ties]` is enough. A false answer: F3.
5. LEVER, WITNESSES: 52 sub-checks green; F2. I planted S5563, S5564, S5567, S5569, S5572, S5577 to S5582, S4797, S4798, S4802: each fails for its stated reason. S140, S476,
   S742, S5304, S5307 move 2 to 709 corpus artifacts. The other changed rows by reading: same defect, but for F5b.
6. SIMPLER? **Partly: it is safer, not smaller.** src and cli grew by 290 lines (513 in, 223 out; about 150 of the added are comments or blank).
   - A new way to walk or to find: one row, and the build stops if it leaves an answer out. A new lowering: nothing but its `erased` bit. That is what was bought.
   - A new reader of a known question: one .def line, its call, one witness.
   - A new QUESTION is not one row: the .def line, the enum, a case with its function, the witness. Captures split needs exactly this (four places, tried in the merge).
   - Character step: its row exists; NEEDS answers "none" for its machine until the walk reads characters, and the `island` yes/no is still read all over (left out by the plan).
   - Loop-mend's branch touches nothing under src/ or memfn/src/, so it meets none of this yet.
   - Still double: `emit_block` beside `scans` (F3); `prefilter_collapsed` beside the machine's COUNT bit. About 80 lines (the NEEDS walk) serve listings only, by R-1.
7. SPEC: held but for F5a. The examples in 4.6 are true. NEEDS "yes" was run: 400 wider prefilters, 23.6 M texts without a needed byte or run, 0 accepted. The plan's dated line is true.
8. SECOND LANDING, tried: the only text conflict is the generated cloud_mech_shards.tsv. With a MACHINE question for the guard it builds; all anchors resolve; 7,102 corpus
   patterns equal lane/capu4d3fix, lever off and on; run_split, dfa_stamps, cand_rows, cand_oracle green. core is red, loudly, on two lines the merge owes: the new reader's
   witness and the raw count of emit_dfa.c (2,2) -> (2,3). S5608 planted: the MACHINE guard stops it, a SPAN guard lets it through. Beyond R-2:
   facts_listing 4.6¶2 says `search` is a DFA artifact's own scan, and a split (engine vm) lists `search` too. When U4d-iv turns the split on, the witnesses `(a)$` and `(a|b\n)$`
   go red (vm-window, projection, dominated) and need patterns that do not split. PROPOSED: PLAN, in the merge brief and in U4d-iv's row.
## Not verified
The sabotage matrix itself, a whole make test, strict, S595 (my sweep hung on its plant and I stopped it), the other changed rows by a run. No timing.
