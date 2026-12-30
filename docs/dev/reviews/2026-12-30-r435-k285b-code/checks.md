# checks critic, r435 k285b-code

## Findings

### CHECKS-1 CONFIRMED, maintenance (a vacuous reach assertion), effort: minutes, blast radius: the test only
tests/codegen/run_fallback_table.sh:1037-1042, "K285 witness reaches drop-end-mark after the ladder". The glob
`*"unroll-rescue "*"drop-end-mark "*` reads the rows of ALL THREE runs of the compile (the given --tune, then two more).
Runs 2 and 3 each OPEN with drop-end-mark, so the pattern is met by "ladder of run 1, first row of run 2" whether or not a
row follows any ladder. Plant (checks/pl/noendfinal): `fit_end_mark_applies` also asks `s->st_phase != ST_FINAL`, so the row
never fires on a FINAL attempt. Trace rows then: `drop-end-mark prefilter-collapse drop-prefilter drop-handoff
unroll-rescue prefilter-collapse ... refuse drop-end-mark ...`; the assertion prints PASS, and all seven assertions of
section (i) pass. The witness could stop reaching its site and nothing would say so (S6010 then has no detector).
Fix shape: ask for the two rows ADJACENT, `*"unroll-rescue drop-end-mark "*`: true on the subject, false on the plant.

### CHECKS-2 CONFIRMED, doc (contract sentence), effort: one sentence, blast radius: docs/spec/limits.md:403 (8.4 paragraph 1d)
"It then goes back to the first attempt ..., so what the rungs after that attempt dropped, the prefilter for one, is in the
artifact again, and its stamps do not name them." FALSE where the factor the ladder chose is still past a limit with those
parts: the rows then fire again after the ladder and the artifact ships without them, and its stamps and notes name them.
Shipped limits, subject binary, pattern = `(foo|far|bazz|quux|fool|fib|bar){2}(alpha|beta|gamma|delta|eps|zeta|eta|theta){3}`
58 times (file checks/g/specs.txt), run.sh with no option: rc 0, ENGINE_SEL "size-cap-retry", VM_PREFILTER "none",
VM_PREFILTER_WHY "size cap retry, hybrid 1110032 > 500000", UNROLL_K 1 "size-model", three notes (handoff, prefilter and
alternation islands dropped). Trace of the sibling input spec231.txt: prefilter-collapse drop-prefilter drop-handoff
drop-islands | unroll-rescue | prefilter-collapse drop-prefilter drop-handoff drop-islands. BASE ships the same rows: the
behaviour is right, the sentence is not. It is true on w_c.txt (selected / hybrid / size-model), on late_pf at 146 and
on `(\w+\s){3}((a)|ab){4}(?:ab){3}(\s+){2}` x 60 then `(x)$`. 3 of 19 accepted late compiles of my shipped-limit sweep
contradict it, 5 of 19 at the lowered limits.
Fix shape: "... so the rungs after that attempt are asked again at the chosen factor: a part that fits there (the prefilter,
for one) is in the artifact and no stamp names it."

### CHECKS-3 CONFIRMED, maintenance (two record assertions do not see the check they are for), effort: small, blast radius: test + one row
compile.c:4888-4901 and run_fallback_table.sh:1073-1087. The `remeasure` record says "asked", not "compared". Plant
checks/pl/nocompare (the comparison made dead, the record kept): 7 of 7 assertions of section (i) pass. S6016 and S6015 only
stop the LOOP reaching the entry. No other file of tests/ names the message (grep "state leaked", "re-emitting": only the
comment of section (i)), and no sabotage row plants the comparison itself; S5067 and S6014 see it only together with a
leak (with S6014 AND the dead comparison, witnesses a and b pass and only c's stamp fails). So the identity control
the driver's comment calls "a verified property" can be lost silently.
The record cannot be printed without the comparison by any INPUT: it stands after it in the same iteration.
Fix shape: put the compared figures in the record (nodes/code/total of both sides) and let section (i) compare them, or a
sabotage row that skews one ladder figure (`st_code[i] + 1`) and expects the internal error on NEST8.

### CHECKS-4 CONFIRMED, maintenance (margin; fails loudly, not quietly), effort: minutes
Witness c (run_fallback_table.sh:1050, 66 units) needs every default-factor form past 500,000 code bytes. The smallest,
without a prefilter, is 500,861 (`-fno-size-term`): margin 861 bytes, 0.17 %, 13 bytes per unit. Any small emitter saving
turns it red ("... default" or no late ladder): loud, but a false red on unrelated work. 72 units give the same three stamps on
the subject and `selected none size-model` on base, with 544,480 (margin 44,480). Fix: 66 -> 72.
Others: a 877,650 (K = 1 404,413, refused by subject_ceiling 2); b 978,302, smallest factor 514,577 at K = 1 (margin 14,577,
2.9 %; if it fitted, rc1 = 0 or a compile: loud); K285 547,460 (margin 47,460).

### CHECKS-5 CONFIRMED, maintenance (coverage of the late restore), effort: small, blast radius: tests only
S6014 plants ONE cell of RowState (`dfa_disabled`). One plant per cell, that cell alone kept out of `*rs = late.rows`
(checks/pl/c_*), section (i) run by hand. Assertions: 1 K285 refused; 2 K285 rows; 3 a; 4 b; 5 c; 6 record NEST8; 7 record a.

    plant                       1 2 3 4 5 6 7
    subject                     P P P P P P P
    base                        F P F F F F F
    S6010                       F P P P P P P
    S6014 (= c_dd)              P P F F F P F
    S6015                       P P P P P P F
    S6016                       P P P P P F F
    S5067 (flags+xdeny)         F F P P P P P
    c_flags                     F F P P P P P
    c_collapse_reason           F F P P P P P
    c_size_drop_rung            F F P P P P P
    c_fit_nseq                  F F F F F P F
    c_fit_fired                 F F P P P P F
    nothing restored            F F F F F P F
    saved one attempt too late  F F F P F P F
    c_xdeny, c_overflow_why, c_comp_state, c_size_cap_bytes, c_size_cap_limit, c_dfa_was_engine, c_budget_fallback,
      c_nfa_cap_arrival, c_look_why, c_fit_seq_rows, c_fit_seq_cells:   P P P P P P P
    rs not cleared per run      P P P P P P P
    S649, S651                  P P P P P P P   (seen by sections (a)/(b): run, both differ there)

Of the eleven unseen cells:
- xdeny: visible at shipped limits, 8 of 19 accepted late compiles of my sweep. Two end in the internal error; SIX SHIP
  SILENTLY without the alternation islands (RX_VM_ALT_ISLANDS 40 -> 0, no note). Only run_size_term.sh 3d (S5067) covers it,
  by the internal error (c_xdeny alone fails there too: run).
- size_cap_bytes: visible at shipped limits, NO CHECK SEES IT. checks/g/scb133.txt (`(?:a(b)c){3}(alpha|beta|gamma|delta|eps|zeta|eta|theta){3}` x 80 then `needle`): with the plant
  RX_VM_PREFILTER_LANG_WHY says "size cap retry, exact 1032323 > 500000" for 1032373. size_cap_limit: the same reader
  (emit_vm.c:12533), SUSPECTED visible where the two carries met different caps (500,000 of code, 1,000,000 of source); not built.
- budget_fallback: the plant prints a FALSE note ("auto route's DFA attempt exceeded the work budget") on
  `((a)|ab){4}[^a]{4,20}` x 90 then `c$` with a compiler whose built-in PCREC_MAX_AUTO_DFA_ELEMS is lowered and the option
  at 508,788. The option is raise-only, so not reachable that way at shipped limits; no shipped input found.
- dfa_was_engine, overflow_why, nfa_cap_arrival, look_why: no input shows it (0 moved in the sweeps below). The first three
  are written again by the overflow that must come before they are read; look_why only by a row before any VM attempt.
- comp_state: the late ladder does follow `drop-compound` (2 of 52 compounds dropped at a tiny cap); neither moved.
- fit_seq_rows / fit_seq_cells: cannot show: entries below the restored `fit_nseq` are never rewritten.
"rs not cleared": visible (sw.py input 37: a VM_PREFILTER_WHY figure of the wrong run at lowered limits; the trace build
stops on fit-once), and caught by section (a) seq-decldfa (rows `drop-premul refuse refuse refuse`: run).
Fix shape: a plant that restores all but size_cap_bytes/limit with scb133's pattern and its exact figure compared with the
refusal's; or, cheaper and for every cell at once, the trace build asserts `memcmp(rs, &late.rows, sizeof *rs) == 0` after the
restore (it is one assignment, so this only guards a later return to a cell list; low priority).

### CHECKS-6 CONFIRMED, doc (cells.tsv comments), effort: two sentences, blast radius: comment only
tests/growth/cells.tsv:45-51. (a) "so that `drop-end-mark` is taken AFTER the unroll ladder has chosen K": not in the LIMIT
cell. At 499 the rows are drop-end-mark prefilter-collapse drop-prefilter (drop-handoff with a main), K 8 "default": no
ladder runs. The site is reached from 501 up. BASE passes both limit cells (end_tail 499; late_pf 146, shipping there
without its prefilter): only the two `_past` cells see K285. Say so. (b) late_pf names PCREC_MAX_VM_EMIT_CODE_BYTES as THE limit
the pair sits at, but 146/147 is the capacity rule's edge: K = 1 at 147 is 396,790 bytes of code, well under the cap, and is
declined because its `subject_ceiling` goes from 0 to 2. The comment gives this reason rightly; the `limit` column does not, so
a change of the emitted-code cap will not move this pair and a frame-capacity change will.

## PROBED-AND-HELD

- Growth figures, with the shipped compiler, --features all, without / with --emit-main: end_tail 499 ok/ok, 500 ok/refused
  (500,620), 501 refused (500,762) / refused, 550 refused; late_pf 144-146 ok/ok, 147-150 refused in both; 146 ships K = 1 with
  its prefilter. All refusals say "emitted code". 28 compiles. The library driver itself was not run (CLI only).
- The `_past` cells fail on S6010 (501) and S6014 (147): internal error, which does not contain "emitted code".
- "K = 1 would bound the subject": true (--unroll=1 at 147 compiles with subject_ceiling 2; at 146 it is 0).
- "no other row that retries without restarting can follow the ladder": held. A build that prints the phase of every fired row,
  400 inputs at lowered and 300 at shipped limits: on a FINAL attempt drop-end-mark is the only non-restarting row.
  (Overflows do fire after a late ladder has run once, but on a restarted DEFAULT attempt.)
- Pattern `"0 0x"*` and `[ "$got" = "0 " ]`: `%#x` prints 0 as "0", LC_ALL=C sort puts "0" before "0x..": they mean "asked with
  no row fired, and with some" and "only with none", as the comment says. They do not say how often, nor in which run.
- Re-anchored rows S1709 S253 S3984 S4567 S4569 S5067 S649 S651 S905 and S6010 S6014 S6015 S6016: BEFORE occurs once each
  (SAB_COUNT 1). Built and run on a witness, same defect as described: S1709 (fit-once abort), S253 (one note missing), S4567
  (drop-islands fires twice), S4569 (drop-premul under its denial), S649 (overflowed-prefilter), S651 (selected), S5067 (internal
  error on run_size_term.sh's WORDS). S3984 and S905 built and read only: same expression with `rs->`.
- SAB_SUITES: the arms fallbacktable, sizeterm, tunedial, compound exist in run_sabotage_matrix.sh; the first runs
  run_fallback_table.sh from the sabotaged tree, whose reference builds take that tree's sources. S5067 names sizeterm only; section (i)
  now sees it too (assertions 1 and 2), so adding fallbacktable is possible, not needed.
- Unseen-cell sweeps: lowered limits 500 inputs (84 late) plus a second part cut off by its time bound; shipped limits 300 inputs, 19
  accepted late compiles x 8 plants; compounds 625 inputs. No internal error in the subject in the 700 inputs of the phase sweep.

## End

CRITIC COMPLETE
