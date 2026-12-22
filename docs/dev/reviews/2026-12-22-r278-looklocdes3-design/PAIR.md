# PAIR: critic text, round looklocdes3-design (r278)

## Findings

### PAIR-1 "What it moves with no other unit: 15" was counted with SPAN switched on; alone it is 13, and the x0.72 is over the wrong list
CONFIRMED. `bymovb.py`/`pairb.py` set only PROTO_PAIR, so every arm ran the prototype's SPAN rows (PROTO_DENY unset). Re-run of the 19 patterns of `bytemov2.pkl` with and without PROTO_DENY=1 (`R/PAIR/mov2.py`): PAIR alone moves **13** in byte mode. `(?:(?<=xw)a|(?<=yw)b)cd` and `(?<=foo)(?i)bar` move only with SPAN on (they are the two movers the SPAN section itself claims to gain), so they are counted twice.
The 57 cells are 19 patterns x 3 texts: 4 of the 19 are moved only by a price of 3 or 4 and sit at x1.00. Means: all 19 x0.721 (the text's x0.72); the 15 x0.661; the true 13 x0.684, 39 cells, 26 faster, 6 slower. The utf8 figure (14) has the same fault, not recounted.
Severity: doc (the figure is also in the owner's question and in the order of the build). Unit PAIR. Section "PAIR, What it moves"; "Not yet asked"; "Order of the build". Blocks: no, a text fix. Smallest fix: 13 patterns, 39 cells, 26 faster, 6 slower, x0.68; recount utf8 with PROTO_DENY=1.

### PAIR-2 PAIR can drop the early test of a rare required byte: x36 on the design's own key=value text, x181 to x213 on crafted text
CONFIRMED on a constructed pattern; no corpus mover does it. `(?i:t)e +y`, byte mode (`R/PAIR/drop.py`, kit.cost N against PAIR, 0 answer differences).
Today: run scan `@0` (the pair t/T), `REQ_WHY "emitted"`, memchr for 101, 84, 116 and **121**: the search first looks for `y`. With PAIR: scan `@1` (`e`), `REQ_WHY "dominated"`, handoff none, memchr for 101 only: the test for `y` is gone, because the run's scan byte is now the prefilter's own byte and the kit's P2 row calls the whole pre-check dominated (presence.c, `proof->byte == lead`).
| text | today | PAIR | |
|---|---|---|---|
| s_byte_keyvalue (holds no `y`) | 0.094 | 3.433 | x36.6 |
| English with y and z removed | 0.096 | 3.671 | x38.4 |
| `te ` repeated | 0.094 | 17.0 | x181 |
| `e ` repeated | 0.094 | 20.0 | x213 |
| English / C source / JSON as they are | | | x0.99 / x1.00 / x0.77 |
Loads stay linear (2, 4, 8 KiB). This is prior finding F5's second kind ("a second byte's test dropped"), which the manager ruled cured first. The design cures it for SPAN's `holds` only, and the PAIR section and the owner's question do not mention it ("Cured, nothing to decide"). D186 addendum 4's yes does not cover it: the cause is a dropped test, not the density of the new byte. In fairness, 0 of the 13 byte-mode corpus movers, 0 of my 68 class-sweep movers and 0 of 418 caseless words and phrases with table (b) lose a pre-check at a cost (one corpus mover, `(?:(?<=b)|(?<=x))cd`, loses it at x1.00).
SUSPECTED, not run (my compile cap was reached): the same on the attempt scan, where a dropped test was quadratic in r277 F1. To settle: `kit.py grow L byte '(?i:t)e.*y(?:$|^)' '' 746520 '' N,PAIR`. Expected x4 a step if P2 also fires there.
Severity: speed. Unit PAIR (and TABLE, which rides it). Section "PAIR". BLOCKS PAIR's build go: yes, until it is ruled and the growth cell is read. Smallest fix: name it in the owner's question with these numbers; or state the set's byte as REQUIRED where it leads today, as SPAN's kept test does. Add this pattern as a named cost cell either way.

### PAIR-3 At the window's mass pick "number of bytes = number of searches" is false: three or more bytes are one flat bitmap walk
CONFIRMED. `a_mass_choose` (memfn/src/window_stop.c) compares every core position that is not the full set, so classes reach it. A stop of 3 or more bytes is one table walk at about 6 to 8 instructions a byte whatever its count; one byte is about 0.18 + 0.41 per percent, two bytes are two memchr streams.
The price moves some of these the right way by accident (`[0-9]e` x0.22 to x0.42, `[A-Z][aeiou]` x0.63 to x0.71, `x[\x{e0}-\x{ff}]y` x0.06: 32 bytes at the 2 ppm floor x 32 just exceed `x`). With 16 bytes or 8 it does not:
`x[\x{e0}-\x{ef}]y`, `x[\x80-\x8f]y`, `x[\x01-\x08]y`, `"[\x01-\x08]"` stay on the class at **8.0 instructions a byte** under N and PAIR, where a search for `x` is 0.35 to 0.67. Slower cells in my class sweep are small: `[st][0-9]` x1.07 on English, `[A-F] ` and `[Q-Z] ` x1.05 on C source.
How common: of 600 corpus patterns holding a class or an alternation, 60 have a run with a stop, and 14 of those stop on a class of 3 or more with no memchr.
Severity: design (premise) and speed (not a regression: today does the same). Unit PAIR. Blocks: no, a text fix. Smallest fix: the section says the rule is a count of searches for one and two bytes only, and that for wider sets it is a heuristic with the cells above. General form: see Answers 2.

### PAIR-4 The plant for pcrec's estimate cannot fail on either witness the design names
CONFIRMED. The design's check is "the estimate and the emitted byte agree on `(?i)panną -e utf8` with the table, and on `(ab|cd)e`". pcrec's estimate is visible only through `REQ_BYTE`. On `(ab|cd)e` it is 101 with the price and 101 without; on `(?i)panną` 196 and 196 (`R/PAIR/plant.py`): when the unpriced pick lands on a pair, `req_byte` falls to the set's pick, which is the same byte. So the sabotaged build prints the same two bytes and passes.
A witness that works: `e(?i:t)(\d+)y`, byte mode, `REQ_BYTE` 121 without the price, 101 with it.
Also only one of the four kit sites has a plant. `after` (presence.c), set-leads and the window's pick need one each, with a witness that reaches the site; `[0-9]e` reaches the window's.
Severity: maintenance (a check that cannot red). Unit PAIR, "Plants". Blocks: no, a text fix. Smallest fix: swap the witness and list one plant a site.

### PAIR-5 Reds and contracts missing from PAIR's list
CONFIRMED by reading and grep.
- Three mech rows are anchored on lines PAIR rewrites: S461 (`return rate ? (uint32_t)m : uniform_mass(k);`, src/core/findings.c), S1097 and S458 (the `out->set_leads = kit_mass(...)` line, memfn/src/presence.c). The design lists only the test-memfn-rows plant.
- docs/spec/findings.md §4 is the contract of this pick and says it three times: PICK's "cost is the rate summed over its members", the scan member's row "a pair position costs its two members' summed rate", and "the same rule (least mass, ties to the higher position)". tuning.md 2.27 and 2.28 say "least-mass exact position". The design names one sentence of tuning.md. D80 wants these in the same change.
- memfn/include/memfn.h (the ranking, D157): "ordered by pcrec's prior rate, lowest first ... rank_ppm[i] is rank_pos[i]'s rate". `run_rank` (window_legacy.c:111) keeps filling the raw sum while the order becomes the price, so the two disagree on any run with a pair. No reader reads `rank_ppm` today (vrun.c reads only the order). The contract text must change, and main says whether it is an MF_SITE_ABI step.
- src/core/findings.h: "on cube candidates the two answer alike" (`pcrec_find_pick` and `pcrec_find_pos_pick`) becomes false. Every caller of the first passes single bytes, so nothing moves.
Severity: maintenance / doc. Unit PAIR, "Reds", "Spec". Blocks: no, a text fix.

### PAIR-6 The comparison with a factor of 3 or 4 leaves out what an owner's question about losses needs
CONFIRMED on `R/run/z/pair2_MAIN.pkl` and `pair2_PHRASE.pkl` (`R/PAIR/arms.py`), 660 cells:
| price of a pair | slower | faster | mean | slower and the new bytes not commoner (outside the owner's yes) |
|---|---|---|---|---|
| 1 (today) | 207 | 200 | x0.949 | 92 |
| 2 | 80 | 146 | x0.866 | 43 |
| 3 | 63 | 138 | x0.851 | 32 |
| 4 | 49 | 129 | x0.851 | 22 |
The owner is told "three or four times gains 2% on average and is a tuned number". He is asked to accept 43 losses and not told that a factor of 4 leaves 22. The text also omits the stronger reason for 2: factors 3 and 4 fail the criterion's own ASCII phrase test (x0.225 against x0.213, x1.056 of today's rule, where x1.02 was allowed).
And of the 5 "equally common" losses, all are one byte before and after at the same share; four are the lead byte of Russian, Greek or Ukrainian phrases. No pair was chosen, so they are not caused by a pair's price and do not belong under "One letter traded for an upper and lower case pair".
Severity: doc. Unit PAIR, "How it was chosen" and the owner's question. Blocks: no, a text fix.

### PAIR-7 SPAN's row 8 contradicts itself, and the prototype copies a rule the kit keeps private
CONFIRMED by reading. The table says row 8 reads the cheapest position "that a byte search can find" (one byte, or two that differ in one bit). The paragraph "Row 8 is an estimate" says it asks `pcrec_run_scan_index`, which picks over **every** position, classes included. The prototype does neither by that name: `rs_findable_pick` (srcP src/facts/facts.c) is a new hand-written pick. The kept test beside it uses the unrestricted one.
memfn/src/kit.h: "\"Findable\" is the kit's PRIVATE rule: no host reads it (D157)". So row 8 puts a second copy of it in pcrec, and "one rule then serves both" holds for the price but not for the candidates.
Severity: design. Unit SPAN. Blocks: no for PAIR; for SPAN the text must say which pick is meant and main must accept the copy (an estimate with a check that it agrees) or have the kit answer it.

## PROBED-AND-HELD

- **SIM-1.** The rule written from the text alone (`R/PAIR/sim.py`: rates from `u8flat.rxt`, sum times count, one byte or a one-bit pair, last on a tie) against the binaries, 418 fresh caseless words and phrases (seed 1777, 11 languages): picks differ on 0 of 418 for today's rule, 0 of 418 for the price, 0 of 418 for price 3.
- **The price on fresh words** (same 418; costs measured for 4,172 of 4,180 picks, the rest from the fit): today 147 slower, 116 faster, x0.966; price 59, 80, x0.900; factor 1.25 x0.958, 1.5 x0.917, 1.77 x0.916, 3 x0.892, 4 x0.893, 6 x0.895. Nothing below 2 beats it; above 2 the gain is under 1%.
- **The two-parameter rival** (fixed cost plus share, 0.18 + 0.41 s for a byte, 0.30 + 0.655 s for a pair, fitted on the coordinator's cells, tried on my draw): 46 slower, 71 faster, x0.892. It equals a factor of 3 and is 1% better than the price: not worth two constants. The fixed cost matters only below about 0.3% share and is about 0.12 instructions a byte.
- **The premise for one and two bytes.** A pair is two memchr streams in the emitted C. Slope ratio 1.6 on my fit, 1.77 in the design.
- **The two criteria.** Replayed on the re-run data: 207/200/x0.949 and 80/146/x0.866; "unexplained" 6 and 7; 37 + 36 + 5 + 2 = 80. The account that neither criterion chose the price is true.
- **The six byte-mode losses.** In each the new byte is commoner in that text (0.054% to 0.962%, 0.045% to 0.939%, 1.016% to 3.384%, 1.096% to 2.998%, 1.496% to 3.384%, 1.149% to 2.998%).
- **Answers.** kit.ans on 92 pattern-and-setting pairs that PAIR moves or that hold classes: 0 differences from libpcre2.
- **Goldens.** mass_check.c (44) and run_decide_check.c (15), built against the prototype's library, pass with the price on. They hold no case where the price changes the pick, so a new one is wanted.
- **Set-leads** cannot lose a test by the price: the run's side only gets dearer, the set's side is one byte. A-model's scan candidates are one byte only (`scan_ok`), so its raw sum is right.
- **No-rate** order: the uniform mass times the count is still ordered by count.

## Prior findings

F5: **fixed in part.** First kind (a byte traded for a pair): cured by half, 92 losses outside the owner's yes down to 43 on 660 cells; the rest is honestly put to the owner, with PAIR-6's gaps. Second kind (a test dropped): cured for SPAN's `holds`; PAIR itself brings a new case (PAIR-2). Third kind (same byte, longer compare): SPAN's, still asked. "One rule for TABLE's pick and SPAN's row 8": the price yes, the candidates no (PAIR-7).

## Answers for main

1. **Accept PAIR's price, at 2.** It halves the losses the owner did not accept, no rival I tried beats it by more than 1% on fresh words, and it needs no constant. Conditions: rule PAIR-2 first, and say in the text that it is a count of searches for one and two bytes only.
2. **One general rule for one and two bytes; a special case for classes.** The kit already prices a search by its form elsewhere: `a_parked_choose` (window_stop.c) takes C_MEMCHR (6) for one byte and C_BITMAP (116) otherwise, plan_cost.def. The general form is `kit_find_cost` = the cost of the form that will search: a stream a byte for one or two, the flat walk for three or more. It unlocks the x12 to x23 cells of PAIR-3. Do not build it now (D77, D212 addendum 1). Trigger: a real or predicate pattern whose window stops on a class beside an exact byte, or the kit's measured cards (D186 addendum 1, A1). File it as a register row on the kit request, so `kit_find_cost` is the one place it lands.
3. **Yes, a public switch.** D195 restates the rule: "a public deny flag only for a mechanism that can be SLOWER on real input". PAIR is x2.44 on C source and x36 on key=value lines. 26 bits are free. The switch must reach both sides: the kit by a site option, as `run-verify-wide` does, and pcrec's estimate. Without it, TABLE's and SPAN's switches promise only "the C after PAIR", goal 5 as now worded, and 13 byte-mode corpus patterns have no way back.
4. **Yes, its own unit and its own commit, before the other two, but under their go and not as a separate optimization.** Census (D191 addendum 1): 13 of 6,262 movers in byte mode, 0 under utf8 today, so alone it buys little; its value is as TABLE's and SPAN's base. D212 addendum 1 holds new optimization work, so its ground is that the owner chose table (b) (D215 addendum 2) and PAIR repairs that choice. D186: it is a choice change; its six byte-mode losses fall under addendum 4, PAIR-2 does not, and the 43 arise only with TABLE and wait for the owner's question.
D157: pcrec may keep an estimate priced like the kit's, because it is pcrec's own pick for its own facts and no method crosses the seam. What must not cross is the findable rule (PAIR-7). D207: no abi step is right for the artifact; memfn.h's ranking text is the kit's own interface (PAIR-5).

## Verdict

**PAIR: not ready until PAIR-2 is ruled and its growth cell is read; then ready with listed text fixes** (PAIR-1, 3, 4, 5, 6). The price itself is sound for what it was made for.
**SPAN**, row 8 only: ready with a text fix (PAIR-7).

## Not checked

- My compile cap (5,000) was reached, so: PAIR-2 on the attempt scan; how many shapes lose a pre-check (the scan for it stopped early, 2 found, both `(?i:t)e +X`); PAIR-2 without case folding on N; the utf8 mover count with SPAN denied.
- 114 compiles of the prototype for PAIR-1 (19 patterns, 6 settings) went straight to `R/bin/P3`, outside the kit's counter.
- pcrec's run choice (`rn_rarer`) prices class positions the kit never searches. It moved one corpus pattern, `(dog|cat|bird|fish)`, at x1.00. I found no pattern where it picks a worse run and did not search widely.
- The prototype's red suites were not re-run. No timing.

## End

CRITIC COMPLETE
