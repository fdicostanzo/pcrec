# r313, 2026-12-23: PAIR, a pair of bytes is priced as two searches (code round)

**Subject.** Branch lane/pairprice at ea841c91f, base 00e0ba799 (its parent). Memfn request R-60, owner ruling D221 with addendum 1, design docs/design/memfn/look_locate.md, "PAIR". Freeze: main 2873ccf56; at hand-back main is e8f6aff23 and origin/main dc5b11cf3 (decisions.md unchanged). The branch did not move.

**Verdict.** No wrong answer and no refusal moved. The switch is exact. The rule does what it says in the default build. Three things stand before landing: the price also changes WHICH run is stated, which buys nothing and can turn a fast search quadratic (F1); vector builds lose by a cause the owner has not been shown (F2); and the timing run cannot end in a plain GO, so his answer is needed anyway (F3).

## What was checked at setup

- Identity, 6,411 corpus patterns, 11 arms (byte and utf8, default and forced VM, `-fmemfn-simd`, `--analysis weblog` under both encodings, hybrid, no captures, KEEP denied): the subject with `--memfn=no-pair-price` equals BASE in stdout, stderr and exit code, **0 differences**. The same for `--emit-facts=byte,utf8` (0 of 6,411). The composition route (`--source`) was not swept.
- Movers, subject against BASE: byte 16, byte VM 14, utf8 0 and 0, no refusal moved.
- 28 planted compilers: the 7 new rows, 11 re-anchored ones, 10 of the coordinator's (one per reader of the price). All 27 sabotage rows that name a changed function apply and compile.
- On the subject, run by the coordinator: `test-memfn-g2`, `test-memfn-finder` and `test-cloud-population` pass (rc 0). BASE's G2 run was stopped once the subject's was green. No other suite was run here.

## Lenses as run

| lens | model | question | why |
|---|---|---|---|
| emitted vs replaced | opus | what does the new search do worse than the old, beyond the accepted cost? | emitted C moves |
| check adequacy | opus | what wrong code would every changed or new check still pass? | 7 new and 12 re-aimed rows, about ten moved pins |
| contract and seam | opus | is every sentence true of the compiler, and can the two sides part? | four spec files, a new kit function |
| harness fidelity | opus | is the thing timed the thing gated, keyed, recorded and judged? | the script decides the landing; this lens alone saw it |
| complexity and structure | opus | simplest right shape, bounded cost? (with sibling of a family, general form) | the owner's standing item |

F1 was found by three lenses from three sides (speed, spec text, a missing row), F2 by two, F5 by two.

## Findings, with PROPOSED dispositions

### F1. The price also chooses WHICH run is stated. FIX-NOW: leave that choice at the summed rate
EMITTED-2, CONTRACT-2, CHECKS-1. VERIFIED by the coordinator. Speed, growth.

At equal information the estimate ranks whole runs (`rn_rarer`, src/facts/req.c). The spec (tuning.md 2.28¶4) still states the old rule for that choice, 2.60 does not mention it, and no test or sabotage row covers it.

- **Growth.** ` *(?i:g)e +(?i:e)c(?:(\w+)\1)?`, default route, on spaces then `ecx`: BASE 0.39, 0.31, 0.26 instructions a byte at 4, 8 and 16 KiB; subject 12,334, 24,622, 49,198. The new byte occurs once in that text, so its share is not the cause. Stated fairly: the pattern was quadratic before on the mirror text (spaces then `ge c`), where the subject is now fast. The class of the pattern is not new; which text is slow is.
- **It buys nothing.** The coordinator drew 277 patterns of two caseless-and-exact runs with a gap; 30 change run. On six texts, priced against unpriced run choice: mean x1.005, 82 cells slower, 75 faster, worst x34.6, best x0.06. In 29 of 30 the handoff appears or disappears with the choice, and the price does not look at it.
- **The fix, tried.** Plant X4 (the run choice at price 1, all else priced): the growth witness has BASE's run again and is linear (0.13 M instructions at every size). One corpus mover is given up, `(dog|cat|bird|fish)`, where only a stamp moved. It removes `price` from two structs, and makes 2.28¶4 true as written. The pins 16 and 14 become 15 and 13.
- It departs from the design's sentence that the run choice asks the priced estimate, so main rules it. If main keeps the price there: the spec text, two rows (`(?i:z)ee.*qq(?i:e)`) and X4 as a sabotage row are owed, and the cause is one D220 does not name.
- Either way, a test row for that pattern and X4's opposite as a sabotage row.

### F2. In vector builds a pair is ONE search, so the price is wrong there. DOC now, PLAN row, and tell the owner
EMITTED-1, EMITTED-3, STRUCTURE-1. VERIFIED. Speed, opt-in builds only.

With `-fmemfn-simd` the masked compare finds both members at once. `(a(b|c)(d|e))` on JSON: 1.20 to 1.71 instructions a byte, and with `=x86-64-v3` 0.37 to 1.71 (x4.6), although the new byte is the RARER one there. On English x2.2 and x5.7. Seven of ten movers read lose the vector function whole. The wide level's second filter byte is also reordered by the price; that is a wash on real text (x0.85 to x1.03).

D210 keeps vector code off by default and makes scalar speed the measure, so the default build is not touched. But D220 accepted a commoner byte, and this is another cause. Turning the price off for every vector build is not the fix: the window search's gains hold there too (`x[\x{e0}-\x{ff}]y` 6.0 to 0.4). Proposed: one sentence in tuning.md 2.60¶4 naming the switch for vector callers; a plan row "price a pair as one search where the vector run function will render", trigger the first vector user or a vector bench; the false comment at vrun.c:43.

### F3. The timing cannot give a plain GO. ASK THE OWNER now
HARNESS-1. VERIFIED from counted.tsv and the script's rule.

Two named cells are counted above his x1.65 bar: `a[\18]b` on C source, x2.45, and `(ab|cd)e` on text of nothing but `e~`, x105.7. D221 addendum 1 sends such a cell to him before landing. He has seen "x2.4 at worst" (D220) and the kind of loss on text full of the new byte, but the bar came later. Asking on the counts now saves a wait after the run. The other rows: 1, 3, 5 and 6 are in effect decided by the counts; 2, 4 and 7 are open.

### Checks

- **F4. The "utf8 an exact 0" pins cannot fail.** FIX-NOW. CHECKS-2, verified: both are floors of 0 (`differ < 0`). Move the two utf8 cells to `ASSERT_ZERO` in emit_sweep.py; correct the comment in memfn_arm.py.
- **F5. The number 2 is written on both sides, and nothing compares them.** FIX-NOW. STRUCTURE-3, CHECKS-7, verified: with 3 on pcrec's side the new test passes 17 of 17. The comments say the kit is asked for the price; it is asked only whether the row is denied. Proposed: the kit hands out the price (`mf_pair_price(opts)`, 1 or 2) and `mf_opt_denied` goes. That changes R-60's wording, so main rules; the smaller cure is a test row whose pair costs between two and three times the byte.
- **F6. pcrec's estimate for three or more members has no reader.** FIX-NOW, one row: `[jqz]vve\d*X`, REQ_BYTE 118 (88 where three count as two). CHECKS-3. VERIFIED that the witness moves (BASE 88, subject 118); the critic's own plant was not re-run.
- **F7. S5202's arm sees a refusal, not a value.** FIX-NOW: add memfnfinder to its suites. CHECKS-4; STATUS agrees (all its corpus movers are refusals).
- **F8. Losses of reach not said.** DOC. The run-pick witnesses of run_encoding_checks.sh are now both made up, where one was a corpus pattern; three of the 16 movers are the change's own test patterns; tests/memfn/d3_floor.tsv explains its new numbers by KEEP and not by the two patterns added here (coordinator).
- CHECKS-5 (G2's window reference never sees the switch) and CHECKS-6 (the price passed for exact-only candidates can do nothing, plant X1 moves 0): NOTED.

### Text

- **F9. The spec's list of what the switch moves is short.** FIX-NOW. CONTRACT-1, verified: `(?:(?<=b)|(?<=x))cd` moves the scan form from `unanchored` to `cover` with five more stamps, and neither of the two the table names.
- **F10. "Strictly rarer" is false for the lead.** FIX-NOW. CONTRACT-3, STRUCTURE-4, verified: `(?i:zzz).*x --engine=vm` now looks for `x`, the commoner by the rates, first. Sites: registry.md, options.def, the `set-leads` row, memfn.h (two), finder.c, presence.c, window_legacy.c, vrun.c, kit.h:517, req.c:539, emit_dfa.c:1711 (its argument holds for another reason). Two are printed by `--list-axes`, so its pins move.
- **F11. Figures in tuning.md 2.60¶4 and the CHANGELOG.** FIX-NOW. CONTRACT-4, CONTRACT-6: "up to twice as common" holds by the rate table only (on C source the byte is x25 the pair); 13 patterns is the count before this change's own three; x2.44 is the worst of three texts, and another log gives x4.39 (`(?:x(?<=ax)|y)cd` on the synthetic log, re-run).
- **F12. findings.md §4 has no row for the window search's stop**, and its new text points there. FIX-NOW, one row (CONTRACT-7).
- **F13. The register row R-60 asked for is in no ledger with its trigger.** PLAN (CONTRACT-8). The structure lens measured the case: `[|&;]n` costs 13.0 instructions a byte where the same shape on the byte costs 1.6 to 1.9. It suggests counting the trigger once from the window candidate records.
- CONTRACT-9 (the new sentences name the kit): NOTED. The neighbours do the same; one sweep, not here.

### Structure

- **F14. The window trace no longer decides the stop.** FIX-NOW, small. STRUCTURE-2, cites verified: trace_format.md promises that equal records mean the same stop; `[0-9]e` with and without the switch breaks it, and the stored mass now serves the trace alone. Store the cost instead of the mass and read it in the pick.
- **F15. Names.** PLAN, with SPAN, which adds readers: `pcrec_find_pos_mass` and friends return a cost now (STRUCTURE-5); `rate` and `price` travel together and could be one value (STRUCTURE-6).
- **F16. Two helpers were rewritten, and the commit does not say why it matters.** DOC, one line. STRUCTURE-7: equivalent on 308,192 inputs, not needed by the price, and they cut compile work by 6% to 44%.

### The timing script (before its window)

- **F17. The record.** FIX-NOW. HARNESS-2, -3, -4: a repeat truncates the earlier run's file, null rows included; the file names no compiler, no noise result and no verdict, and drops a first reading that was replaced; counted.tsv is checked against cell names and not against the C. One file per run, the commit and verdict in it, both readings, a hash of each cell's C.
- **F18. Three population cells time one program against itself** (`(dog|cat|bird|fish)`: only a stamp differs). FIX-NOW; they vanish with F1's fix, and the list of 13 movers must then be re-read. HARNESS-5.
- **F19. Print, do not judge:** the load at the end of the run, null cells at the end, timed over counted, and whether a stop's cell was counted near x1.00. FIX-NOW, small. HARNESS-6, -10, -11. The frozen table is not touched.
- **F20. Two sentences of the protocol.** DOC: which search gives the class (by the letter one cell would read STOP), and why the counts differ from the predicted column (whole files, not ASCII cut at 256 KiB). HARNESS-8, -9.
- HARNESS-7 (the set helper reads one byte of a two-byte search; no class moves here): PLAN, before SPAN and TABLE are timed.

If F1 is fixed as proposed, movers_byte.txt, counted.tsv and the pins are taken again before the window.

## Probed and held

- Answers: 0 differences from libpcre2 at every start offset, over 26 pattern and flag sets (emitted lens) and the 16 byte movers under `-fmemfn-simd=x86-64-v3` (coordinator), about 3,700 cells each, subjects to 24 bytes. Weak: `x[\x{e0}-\x{ff}]y` and `e(?i:t)(\d+)y` had no matching subject in the vector run.
- Growth: 19 dense cells on DFA, cover, VM and hybrid scans are linear. The attempt scan was not tested: no mover was found on it.
- Compile cost: no family passes x0.94 of BASE at n, 2n, 4n. No new loop.
- The dropped NULL test: six callers, all hold a site. The sum fits 32 bits because rates are normalised to 1,000,000.
- "No abi event" is right under D207; the interface step has no reader left behind but the sentences of F10.
- Both sides read one option string (9 strings through the library, a two-target source file).
- The script's drills and nine planted faults: no constructed outcome reads a plain GO where the design or the addendum says stop or ask.
- Every kit reader of a set's mass was listed and judged; the four moved ones are the right ones, but for the vector filter of F2.

## By-id completeness

EMITTED 1 F2, 2 F1, 3 F2. CONTRACT 1 F9, 2 F1, 3 F10, 4 F11, 5 F10, 6 F11, 7 F12, 8 F13, 9 noted. CHECKS 1 F1, 2 F4, 3 F6, 4 F7, 5 and 6 noted, 7 F5. HARNESS 1 F3, 2 to 4 F17, 5 F18, 6, 10 and 11 F19, 7 plan, 8 and 9 F20. STRUCTURE 1 F2, 2 F14, 3 F5, 4 F10, 5 and 6 F15, 7 F16.

FREEZE DRIFT: none in the rulings (decisions.md is unchanged). But main took landstack6 during the round: code in src/, tests and pins. A trial merge of e8f6aff23 with the branch conflicts in five count files only: cloud_mech_shards.tsv, d3_census.tsv, d3_floor.tsv, run_rxtsource_tests.sh, manifest_s2_vm_forced.tsv. The source files merge by text; the merged tree was NOT built or swept here. After the merge, take those counts, the movers and the switch's identity again (landstack6 adds test patterns).

## Lessons for the guide (proposed)

1. A change to a shared estimate: list what each reader DECIDES, not only where it is read. "Which position" and "which run" are different decisions, and only the first was argued for.
2. A pin of 0 in a table of floors is no check; ask for the exact-zero form.
3. A price that counts searches is asked again for every form that can render the search, vector ones included.


## Rulings (main, 2026-12-23)

- F1: FIX-NOW as proposed: the run choice stays at the summed rate, so 2.28¶4 is true as written. The design's sentence that the run choice asks the price is struck, with the reason (it buys nothing: 30 of 277 patterns, mean x1.005; and it can lose the handoff). A test row for the witness and a sabotage row that prices the run choice.
- F2: DOC as proposed (tuning.md 2.60¶4 names the switch for vector callers; vrun.c's comment), PLAN: part (a) of a note in the existing row [MEMFN-POSCOST]. The owner is told.
- F3: asked of the owner on the counts (`pair-losses`), before the window.
- F4, F6, F7: FIX-NOW.
- F5: the first form: the kit hands out the price, `mf_opt_denied` goes. R-60's wording is changed by main with this review as its reason; no second reader of that function exists.
- F8, F16, F20: DOC, same pass. F9 to F12, F14: FIX-NOW.
- F13: PLAN: part (b) of the same note, with the trigger R-60 names and the lens's figures.
- F15: PLAN, carried by SPAN's brief. HARNESS-7: the same, before SPAN's timing.
- F17, F18, F19: FIX-NOW; the frozen verdict table is not touched.
- Also owed to the fix lane, from the cloud run (not known to the round): test-memfn-simdfloor's population floors, red on the branch: every lost cell named.
- Lane pairfix (branch off ea841c91f, main merged first). No second round: main reads the diff and the retaken counts.
- Process: 1 to 4 ACCEPTED (SC-37, SC-10, EMIT-6, CHECK-32), and the trial merge at hand-back (SC-47).
