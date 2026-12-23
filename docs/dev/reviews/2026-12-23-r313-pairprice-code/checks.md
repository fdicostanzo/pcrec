# checks critic, r313 pairprice (code)

## Findings

### CHECKS-1 CONFIRMED (maintenance + doc; effort S; blast radius: one row, one test line, one spec sentence): the fifth place that reads the price, the RUN CHOICE, has no row
The price also decides WHICH run ships: src/facts/facts.c:302 `.price` -> src/facts/req.c:408 `rn_pos_row` -> `rn_scan_mass` / `rn_rarer`. Plant X4 (`.price = 1` there) is the wrong code.
Witness, not in the corpus: `(?i:z)ee.*qq(?i:e)`. SUBJECT stamps REQ_RUN `717145@1/ffffdf`; switched, and under X4 as emitted, `5a6565@0/dfffff` (X4's C is the switched C, sha ad284861). Same for `(?i:k)ee.*vv(?i:e)`, and under --engine=vm.
What sees X4 today: no text row of pair_price.py names a site for it (its docstring says "one row per place that prices a position"); mass_check.c and run_decide_check.c pass on X4's library; [facts-tie-min] (`ze.th`) and S4892 hold exact bytes only. The ONE existing check I found that would is the OPT-IN axes sweep: of the 16 byte movers X4 moves only `(dog|cat|bird|fish)`, back to the denied text, so the count reads 15 under the floor 16 (vm 13 under 14). That is a count one new corpus mover hides, never run by `make test`. S5205 does not stand for it: it breaks the shared function, which the REQ_BYTE row sees first.
The same omission is in the spec: tuning.md 2.60 para 2 lists four kit places and "the run's position"; the table (line 175) and para 5 say the switch moves REQ_RUN's `@`. On these patterns (one of them in the corpus: `(dog|cat|bird|fish)`, `[636469][616f7273][64676874]` against `[62-6466][61696f][6772-74]`, no `@` at all) it moves the RUN.
Fix: two TEXT rows with `(?i:z)ee.*qq(?i:e)` (byte 113; both spellings), a sabotage row = X4, "which run" added to 2.60 para 2, para 5 and line 175.

### CHECKS-2 CONFIRMED (maintenance; effort S; blast radius: 2 pins): the "utf8 an exact 0" pins cannot fail
scripts/emit_sweep.py:657,659 pin utf8 c-default and c-vm as `(0, 0, None)` in DIFFER_PINS; the test there is `differ < 0` (line ~2546) and no manifest, so ANY number of utf8 movers passes. tests/axes/memfn_arm.py:194 likewise: floor 0 is `nc >= 0`. Both comments say "utf8 an exact 0". emit_sweep.py has the right tool: ASSERT_ZERO (line 699), per (base, flag, stream) cell, which refuses any mover.
Wrong code that passes: a price that acts without rates. What is left to see it is pair_price.py's five SAME patterns (c-default only). The claim is a spec sentence (2.60 para 3).
Fix: move the two utf8 cells to ASSERT_ZERO. memfn_arm.py's ASSERT_ZERO is per row, not per cell, so there say "floor 0, not asserted" or leave it to the first. (The older `no-lone-byte` c-vm zeros have the same shape; not this change's.)

### CHECKS-3 CONFIRMED (maintenance; effort S; blast radius: one row): pcrec's estimate for a set of THREE OR MORE has no reader, though the kit's has
mass_check.c pins kit_find_cost at three members (9882), so X5 and X6 are red there. `pcrec_find_pos_mass` (src/core/findings.c:655), which findings.h says "must price as the kit does", has no unit check. My plant O2 (`k > 1 ? m * price : m`, three counted as two; source and compiler in R/checks/own.glbR/O2-three-up-as-two) passes pair_price.py 17 of 17. Witness: `[jqz]vve\d*X`: SUBJECT REQ_BYTE 118 (`v`), O2 88 (`X`), REQ_RUN `@2` in both. (O1, three or more unpriced, IS seen, by the `e(?i:t)(\d+)y` row.) D77 rules the FACTOR for three or more a rough guide; this is about the two sides parting, not the factor.
Fix: a TEXT row `[jqz]vve\d*X` 118.

### CHECKS-4 CONFIRMED (maintenance; effort S; blast radius: comments, or one row): "the run's next position" rows test a refusal, and the two rows cannot differ
`et(?i:z)[^c]*j` gives the SAME C as emitted and switched (sha db10ab41 both), so neither TEXT row can show a wrong value. Under S5202 the as-emitted row reads "refused: ... a position ranked twice", and the corpus says the same (33, 63, 44 artifacts moved, ALL refused). The detection is the kit's own ranking guard. The docstring says so honestly; the gap is that wrong code which orders `next` wrongly WITHOUT ranking a position twice is not seen by S5202's arm (memfnreach). mass_check.c does compare the walk (S5202: "PRICE 2 the run decision's third: got 1, want 2"), but in arm memfnfinder, which S5202 does not name.
Fix: SAB_SUITES='memfnreach memfnfinder' on S5202 (S5201 and S5207 are red there too, by 4 and 1 cells).

### CHECKS-5 CONFIRMED (maintenance; effort XS): the switch in the WINDOW family is held by one row
g2_win_ref.c's new `price()` always multiplies by the member count and g2_win_gen.c never states `no-pair-price` (its only `opts` are span-loop's), so G2's window reference checks the price and never its absence. What holds the denied window stop is pair_price.py's `[0-9]e` switched row plus the DIFFER floors. The reference itself stays INDEPENDENT: its own mass, its own card, 64-bit, `mass * k` against the kit's `m * (1 + (k-1)(price-1))`; it shares the rule, not code.
Fix: none needed; say it in the reference's comment, or give the reference the switch when a stream is next added.

### CHECKS-6 SUSPECTED, low (maintenance): X1's argument is dead
window_verify.c:80 passes kit_find_price to a verify-NO decision whose candidates are KIT_CAND_EXACT, one-member positions only (kit_pos.c, kit_run_member), and kit_find_cost of one member is the mass at either price. So X1 is an EQUIVALENT plant: no check can see it, and none is owed. Not seen by the as-emitted TEXT rows or mass_check.c. Confirmed if STATUS shows X1 with 0 corpus movers in every arm.

### CHECKS-7 CONFIRMED (maintenance; effort S; blast radius: one row): pcrec's own copy of the number 2 is held by nothing
src/gen/memfn_sites.c:501 writes `denied ? 1 : 2` itself; the kit is asked only whether the row is denied. X10 sets 3 on both sides and all five as-emitted TEXT rows still pass, the estimate row included, and that row reads pcrec's side alone. mass_check.c pins the kit's 2 ("PRICE no switch: 2"), never pcrec's. So a price changed in the kit and not here, or here and not there, passes both scripts. Same class as CHECKS-3: the two sides are said to price alike and nothing compares them.
Fix: an estimate row whose pair costs between 2 and 3 times the byte's rate (closes this), or the kit hands out the price itself (closes the class).

## The ten extra plants
Read by me on the as-emitted TEXT rows (R/checks/xtext.py), the mass_check column from the linked libraries. STATUS.md had no X row when I closed, so their corpus movers are NOT read here, except X4's on the 16 byte movers.
| plant | pair_price.py (as emitted) | mass_check.c | verdict |
|---|---|---|---|
| X1 verify-NO member | not seen | not seen | equivalent by reading (CHECKS-6) |
| X2 run options | scan position, estimate | not seen | held |
| X3 REQ_BYTE pick | estimate | not seen | held |
| X4 run choice | not seen | not seen | GAP but for the opt-in axes floor (CHECKS-1) |
| X5 three as two | not seen | red | held, arm memfnfinder |
| X6 only pairs priced | window's stop | red | held |
| X7 stop, stretch only | window's stop | not seen | held |
| X8 lead, one side | the lead | not seen | held |
| X9 kit price 3 | not seen | red | held, arm memfnfinder |
| X10 both price 3 | not seen | red (kit half) | pcrec half is a GAP (CHECKS-7) |

## (a) The sabotage rows, one line each
All: SAB_BEFORE occurs once; every SAB_REACH stated holds on the unplanted SUBJECT (run by me); on the planted compiler the probe text goes away except S329 (its probe is a stamp its plant does not move).
- S5201: reaches; memfnreach runs run_handoff_reach.sh, which runs pair_price.py; seen as a COMPARISON (`(ab|cd)e` @0 for @2) and by two refusals. In the corpus almost all of it is refusals (57 of 58 byte).
- S5202: reaches; REFUSAL only in its arm (CHECKS-4).
- S5203: reaches; 0 corpus movers in the three byte arms, 1 in utf8-weblog (STATUS), so the script row is its only detector; site is P4's compare, no overlap with S5201 (mass_check blind to it, as expected).
- S5204: reaches; window stop; the only row on that site.
- S5205: reaches; breaks the shared estimate, so it covers REQ_BYTE's pick but does not show the run choice (CHECKS-1).
- S5206, S5207: reach; the two halves of the switch, distinct (pcrec's side, the kit's side).
- S1095: meaning kept (tie row, not price); run_decide_check 8 fail with the plant, as its figure says.
- S1097 and S458: the SAME plant on the same line (as before this change); they differ in arm (candoracle, prechecks). Meaning kept; now also red in pair_price.py.
- S294, S329: meaning kept (ties), witnesses are single-byte ties, the price cannot touch them; movers 77 and 20 byte.
- S3006: meaning kept, zero corpus movers as designed; read by the caller census. Its plant prices like the original, so it stays a pure bypass.
- S3009: meaning kept, read in G2 only, zero pcrec movers as designed; run_g2_pres.sh's own copy of the plant re-anchored too.
- S3042: meaning kept; its probe runs the harness binary and holds.
- S3413: meaning kept; 40 byte movers.
- S461: re-planted, not only re-anchored: `k = 1` drops the count from the mass AND the factor, which is the old meaning (every position one member). Without the second half it would have been a new, weaker plant. 0 movers in STATUS because no arm there is plain utf8; its probe and prechecks line 1748 hold the witness.
- S4889: meaning kept (counts scans), zero movers as designed, read by the resource arm.
- S4535: new witness reaches both ways (byte @0, utf8 @3).
No new row duplicates another.

## (b) The trades
- DIFFER_PINS and memfn_arm.py: 16 and 14 are the measured counts (the setup sweep agrees). 3 of the 16 are the patterns this change itself adds to presence_deny.rxt; not said. utf8: CHECKS-2.
- lone_byte.py: `(?i:t)e +y` left COST. Given up: a counted reading that the lone test adds no loads there. Measured now: 8190 loads as emitted, 8194 switched, so it is neither "same" nor "more"; it cannot stay as either. The two TEXT rows hold what is left (`y` tested, and not when denied). Fair, and said.
- run_encoding_checks.sh: the admission's witnesses are now both SYNTHETIC (`(?:Qat|qat)s` and its lookbehind twin); before, `(?:cat|bat)(?<=[cb]at|a{1,3}t)s` was a corpus pattern. Given up: the corpus reaching that shape. Floor still 2, met only by the injected pair. The letters are said; the loss of the corpus witness is not.
- k50_gate_refinement.txt: two exceptions retired, a stricter check. Good.
- d3_census/d3_floor: +2 members, +3 compiles, both from the added patterns; bands stay 0. Good.
- run_g2_pres.sh: seven hashes re-pinned with the cause shown (price 1 gives the old seven back). I did not run it.
- g2_pctx_gen.c: the odd sites state `no-pair-price`. Given up: half that stream never runs the priced pick, and no odd (SIMD-rung) site does. Said in the header, with the reason. The answers there are checked by brute force at either price, so the loss is reach, not truth.
- mass_check.c: 44 to 65, floor pinned at 65; my build reads 65 ok. The older cells moved to price 2 and kept every expected value, so they do not test the price; the new cells do.
- startset manifest, presence_deny.rxt: +3 rows, answers from the oracle generator, and the deny loop runs them switched. Good.

## PROBED-AND-HELD
- SAB_REACH of the 7 new rows and of the re-anchored rows that state one (S3009 not run: its probe is a suite runner): all hold unplanted. S1095, S1097, S3006 state none (as before).
- mass_check.c + run_decide_check.c linked with the SUBJECT and all 28 plants' libraries: SUBJECT 65 ok, 0 fail. Red: S5201 (4) S5202 (1) S5207 (1) X5 (1) X6 (1) X9 (1) X10 (1) in mass; S1095 (8) in decide.
- 12 patterns searched for a run-choice witness (3 found); 28 for a three-member estimate witness (4 found for O2). Longest witness reached: 17 characters.

## End

Not run: any suite, G2, the matrix; every "arm X sees it" for a suite is read from the script plus the parts run by hand.

CRITIC COMPLETE
