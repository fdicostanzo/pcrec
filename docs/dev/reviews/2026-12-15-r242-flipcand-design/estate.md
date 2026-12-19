# CRITIC estate: flipcand (r242)

## Findings

### ESTATE-1 CONFIRMED (design) -- the SEED FACT's reading "reached only by a seed, so it holds look-behind context only" is false for 98.5% of the states it marks
Section: (E) "WHAT pcrec STATES", the SEED FACT bullet (and Design summary 5, Units 6).
Claim tested: q in the primed/seeded start-index column (non-s0) => q is reached only by a seed. Instrument:
$R/estate/py/a_seed.py over the 555 artifacts (/var/tmp/pcrec-pcrec/scratch/fliparch2/ek), parsing every machine's
byte_class/next_state/is_accepting/seed column, s0 taken from the emitted initializer (NOT state 0: see ESTATE-2).
Observed (forward machines with a primed column, 263 parsed): 1,424 non-s0 seed states; 1,403 are ALSO the NEXT target
of another state; 1,396 are reachable from s0 by NEXT alone; 389 self-loop (stay>0), of which 386 are also NEXT
targets and 381 reachable from s0. Of the 21 forward seed states staying on >= 32 bytes, ALL 21 are NEXT targets
of other states (in-degree 1..25 cells). Anchored: 72 non-s0 seeds, 24 NEXT targets (all 14 self-looping ones);
reverse 13/2; retry 3/2. Concrete C28 witnesses: `(?<=[^a])x` (3a0c71030d.c) seed state 1 (stay 126) is entered FROM
s0 on 127 bytes and from states 2..8; `(?<!(?i)[a-z])x` (80cc2d00b3.c) state 1 (stay 52) from s0 on 51 bytes;
`(?<=ab)z|\bw` (19a017a017.c) state 1 (stay 62) from s0 on 61 bytes and from 2..5. The seed column is "the state the
machine is in after reading this left context", and an unanchored scan reads the same context ordinarily, so the
column's members are ordinary scan states. Only `\w*(?<=\w\w)\b` (b1312243c1.c, state 3) is not entered from s0,
and even it has NEXT predecessors 1 and 2.
Consequence: membership does not separate C28's states from [OPT-3-RUNEND]'s general self-loops; it IS those
self-loops in every look-behind machine. A kit row "admit forward-seed states below 192" admits states that the walk
re-enters mid-subject after every exit byte (a C28 state like `(?<=[^a])x`'s is left on 'a'/'x' and re-entered on the
next non-a byte), i.e. exactly the short-run population opt3_dfa_scan_measurement section 7 / D13 names as the hazard.
Among primed forward machines' non-s0 states staying on 32-191 bytes, 18 are seeds and 9 are not: the bit splits
that band on context-relatedness, not on run length. Answer risk: none by itself (the three exclusions still apply);
the risk is SPEED and the D186 row's condition being a fact that does not mean what the row needs.
Fix shape: drop the "reached only by a seed" gloss; either state the fact as what it is (membership: "q can be the
entry state at a re-entry") and let C-E1's run-length census, per state and per entry kind (seed entry vs NEXT
entry), carry the separation; or define the fact the reading needs (q has no NEXT predecessor other than itself:
21 of 1,424 forward seeds) and expect it to cover almost none of C28. C-E1's STOP rule should count runs per
ENTRY (seed vs NEXT), since the same state is entered both ways.
Effort: S (doc) / M if the fact changes. Blast radius: E's wiring unit (6), the KR text for R-54 (2), C-E1.

### ESTATE-2 CONFIRMED (doc; census instrument) -- C-T5's "192+ for 5" vs "3 artifacts with a `_stay[256]` table": the 5 is 2 picked + 2 scan-edge declines + 1 MISREAD s0; the 3 is 2 seed picks + 1 NON-seed pick
Section: "Today numbers" C-T5; (E) ORDER ("RM-1 ... reproduces today's selection"); $R/R/evidence/seedcensus.py.
Repro: python3 -I $R/estate/py/ct5.py /var/tmp/pcrec-pcrec/scratch/fliparch2/ek and $R/estate/py/why.py (s0 read from
the emitted initializer `rx_forward_state forward_state = ... : N;`, scan heads from `rx_forward_is_stop`'s `>= Nu`).
The five machines seedcensus.py bins as 192+:
- 2d02fc11fe `(?<![\s\S]{2})c+` seed state 2, stay 256: PICKED today (rx_forward_stay2).
- 2e1e860306 `c|\z\w+(?<=[^a]b)` seed state 3, stay 254: PICKED (rx_forward_stay3). Its s0 is state 1, not 0.
- a5df7a51e5 `(?<=\w\W|\W)\w+` seed state 1, stay 193: DECLINED by `scan_span != 0` (state 1 is a scan-edge head,
  is_stop >= 1), not by the threshold.
- d4059661f3 `(?<=(?s).{3})x` seed state 4, stay 255: DECLINED by `scan_span != 0` (head row 4).
- 332c1fcd12 `(?<!cc)c{8}d` "seed state" 11, stay 255: it is s0 (initializer `: 33`, premultiplied by 3; [OPT-EDGE]
  moved the heads, s0 among them, to the top rows). seedcensus.py hardcodes s0 = state 0 (`if s==0: continue`),
  so it counts s0 as a non-s0 seed. Excluded today by prefilter_owns_start (and scan_span).
The 3 "artifacts with a `_stay` table" (counted only inside the primed loop) are 2d02, 2e1e and 7a0ef1b299
`.+(?<=a|bc)\b`, whose picked state 3 (stay 253) is NOT in the seed column. So today picks a seed state in exactly 2
primed machines, and with the s0 correction the 192+ bins are 4 machines / 4 states (my parse: 263 primed; 3
accept-folded machines lack `is_accepting` and are skipped: 1934fd6689, 5c937d646d, 850292e869). The 32-191 band
(18 machines, C-E1's population) is unchanged by the correction.
Why it matters: (1) the C-T5 line reads as "5 eligible-by-count seed states, 3 taken", but two of the gap are the
scan-edge exclusion, a soundness exclusion the design keeps pcrec-side, so the kit's per-state verdict never sees
them; (2) C-E1's instrument is described as this script's population; any reuse must read s0 from the artifact (2 of
263 primed forward machines have s0 != 0 here, both scan-edge machines, and the long-lookaround/edge population grows).
Fix: correct C-T5's text (4 states at 192+, 2 taken, 2 scan-edge declined; 3 stay artifacts include one non-seed
pick) and make the census read s0 and the head range from the artifact. Effort: XS. Blast radius: C-T5, C-E1.

### ESTATE-3 CONFIRMED (design; check coverage) -- RM-1's identity claim HOLDS, but the flip population cannot witness it, and the DIS-3 trigger is already met by a toy pattern under today's rule
Section: (E) "WHAT pcrec KEEPS, AND THE CAP (DIS-3)", ORDER paragraph; Small refactors RM-1 (gate: emit_sweep).
Today's selection, read from emit_dfa.c at 5db3bfe8b (pick_skip_states 5505-5568, caller dfa_form_derive 14568): up
to 4 passes; per pass `bestcnt = 191` RESET, scan i = 0..n-1 skipping (1) i == exclude (= d->s0 iff
dir->prefilter_owns_start, a static per-direction flag: TRUE for forward and landmark, FALSE for reverse, anchored,
lmverify and the retry machine), (2) state_acc_varies, (3) scan_span != 0, (4) already taken; stay = sum of byte-class
sizes whose transition is i; take i iff stay > bestcnt (strict, so lowest index wins a tie). No other test exists
(nskip is written only at 14568; the skip list is read at 14600, 14862, 15078). Because bestcnt resets each pass the
192 threshold is a pure FILTER: the picks are the first 4 of {eligible, stay >= 192} sorted by (stay desc, index asc),
a function of the eligible set alone; the threshold does not interact with the order. So "kit answers skip iff
stay >= 192, pcrec greedy + cap 4" is identical by construction, given the kit's verdict is a function of the stay
set alone (see the note below).
Simulation ($R/estate/py/b_sel.py): all 870 parsed machines (forward, anchored, reverse, retry, landmark, lmverify)
of the 555 artifacts; eligibility reconstructed from the artifact (s0 from the initializer, heads from is_stop, accept
variance from `_is_accepting_by_class`). Today-simulated == emitted `_stay<K>` list (set AND order) on 870/870;
design-split == today on 870/870. BUT the population exercises almost nothing: 5 machines pick any state, none picks
more than one, no tie, the cap never binds (0 machines with > 4 states at >= 192). An emit_sweep identity gate over
this population would pass a wrong order, a wrong tie-break or a wrong cap. Witness that does exercise them (1 compile):
`a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f` (byte mode): forward states 1-5 and 7 stay on 254 (6 accepted), today emits
stay1..stay4 in forward, reverse and anchored alike (cap binds, ties broken lowest-first); the design split reproduces it.
So (i) RM-1's gate must include a cap/tie witness like this (and the corpus check that one exists, K35); (ii) the DIS-3
TRIGGER ("a census showing a machine with MORE THAN 4 KIT-ACCEPTED STATES", C-E1 over the flip population) is met TODAY
by this toy under the 192 rule: the trigger needs its population named (the flip population? the .rxt corpus? bench
cells?) or it is either already fired or never measured where it fires.
Note (SUSPECTED, scope): today's pick reads no memfn state; an `mf_ask` verdict is "the CLASS of the text mf_define
WOULD render ... under ... the art's state (denies, opts, measures, layer)" (memfn.h 1608-1636). If the kit's
skip-or-step row conditions on the layer (SIMD on, D210) or opts, picks move under those arms; RM-1's stated gate
(emit_sweep both bases, utf8, start arms, -fno-long-lookaround-dfa) does not list a SIMD-layer or memfn-opts arm.
Confirm by: the kit's R-54 row text naming its condition columns. Effort: S. Blast radius: RM-1 gate, DIS-3 trigger.

### ESTATE-4 CONFIRMED (doc; seam content) -- "THE BOUND's content, D11 rule 1 ... carried today as the view's `more` hook" is true of the FORWARD skip only
Section: (E) "THE BOUND's content" bullet (DIS-5's bound fact).
Code at 5db3bfe8b: dir_fwd_skip (emit_dfa.c 10542) passes `more` = "scan_position + 1 < subject_length" under a view,
"scan_position < subject_length" without: the D11 n-1 rule IS in `more`. dir_rev_skip (10573), used by the reverse
and landmark directions, passes `more` = f->scan_more, the FLOOR (dir->bound, or `<name>_floor`, the moving floor of a
RESOLVE machine, dfa_form_derive "U2e-2 (b)"), and puts the view's n-1 rule on the ENTRY guard
(`&& rewind_position + 1 < subject_length`), outside the kit's text. So the "bound" pcrec would state has two shapes
(a ceiling folded into `more`; a floor in `more` plus a caller-side entry guard), and a moving floor on resolve
machines. A bound fact defined as "D11 rule 1" alone would mis-state the reverse/landmark sites, and a kit form that
derived its stop from the stated fact instead of the `more` hook would read past the floor (answer risk only if the
kit ever stops trusting `more`; today it renders `more` verbatim).
"Unbounded is always true for a DFA self-loop": HOLDS (stay_advance 10520-10536 hardcodes `.span = MF_SPAN_UNBOUNDED`;
a DFA state carries no counter). Fix: state the bound per direction (ceiling/floor, and whether the view test is in
`more` or the caller's entry guard) or say the bound fact is the `more` hook itself. Effort: XS. Blast radius: the
DIS-5 carrier text, KR wording.

## PROBED-AND-HELD

- C-T1 re-run (4 compiles, `-e utf8`, $W/build/pcrec at 5db3bfe8b, parsed by $R/R/evidence/stay.py): `(?<!.)x` 127,
  `(?<!(?i)[a-z])x` 52, `(?<![^a])x` 127, `(?<![\x{0}-\x{10FFFF}])x` 128 stay bytes at non-s0 seed state 1; 0 `_stay[256]`
  tables in all four. HELD. My own parse adds: in all four state 1 is NOT acc-varying and NOT a scan-edge head
  (no is_stop), so "Today the 192 rule declines all four C28 cells" is exactly true (the threshold, not a soundness
  exclusion, is what declines them). Side note: in BYTE mode (no -e utf8, 4 compiles) none of the four has a forward
  machine at all (anchored only), so C-T1 is a utf8-only premise; the design's command says -e utf8, consistent.
- "Unbounded is always true for a DFA self-loop": HELD (stay_advance hardcodes MF_SPAN_UNBOUNDED; 1 site).
- Cites at 5db3bfe8b: pick_skip_states 5505, bestcnt 5511/5563, stay_set 5574, dfa_form_derive 14481, call 14568,
  dir_fwd_skip 10542, dir_rev_skip 10573, emit_stay_table 5584, "5 pcrec callers" of mf_ask (emit_dfa.c 8033, 9514,
  9928, 12780; known.c 462): all HELD (6 cites + 1 count).
- The three soundness exclusions are today's complete list: HELD by code read (no other test in pick_skip_states,
  nskip written once) and by simulation (today-sim == emitted on 870/870 machines). prefilter_owns_start is a STATIC
  per-direction flag (true for forward/landmark even when NEXT selects `none`), so "the prefilter owns s0" is a
  dispatch exclusion rather than a soundness one; harmless to the identity.
- RM-1 identity (design split vs today): 870/870 machines identical + 1 synthetic cap/tie witness identical in 3
  machines. Analytic: the 192 threshold is a pure filter (bestcnt resets per pass), order = (stay desc, index asc).
- mf_ask / site construction purity (pcrec_memfn_site, pcrec_memfn_advance_site, check_use): asking a STAY site for
  every eligible state leaves no art state (memfn.h 1608-1636; arena allocation only). HELD by code read.
- Seed-fact counts are structural (table graph), no subject involved; no "no wrong answer" claim is made, so no
  witness length applies. Compiles used: 9 (4 utf8 + 4 byte + 1 synthetic) of estate's 400; no timing run.
- Denylist: nothing denied was opened.

## End
CRITIC COMPLETE estate
