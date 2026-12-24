# r327 widearch2: aggregation critic

## Read

COMMON.md, note rev 2 whole, r325 review + rulings, widearch2_rulings, D227, D134.

## Status of prior findings

- **W1 PARTLY.** S13, the condition table, D164 "crossed", design items 2 and 7. `rev-end` is right against the code (locate_rev_end_applies reads `end_pin`, emit_dfa.c:5477). Open: `empty`'s cell is false (AGG-1), and the walks of the inner slots that read less are not in the condition (AGG-2).
- **W2 FIXED.** S21. Conjuncts A4/A5 (compound.c:283-297) are as the note says; Q is a compile of its own and `end_pin` is a fact of that compile. `^a|\p{L}$` is `RX_COMPOUND "split"` today (run). `Ctx.xdeny` is carried into parts (compound.c walk_part), so a key set on P reaches Q; Q yields first, so nothing changes.
- **W8 FIXED.** "Differs from T4 as ruled (D130), and why": six differences, a reason each; quotes checked against ucp_design.md:115-117.
- **W9 FIXED.** S5 plus the `yields` row give D134's row a place, and D134's trigger is read clause by clause. A shape remark: AGG-6.
- **W12 PARTLY.** Two keys, dial as a row's condition: right, and the spec sentence is kept. But the rescue cannot be done by the key alone (AGG-3).
- **W14 FIXED.** S11 is WIDEN, RM-2's rows carry `NfaLower`; `exact_lo` and the three `island ?` choices (compile.c:3948, 3962, 4086, 4097-4099) are listed as deleted.
- **W16 PARTLY.** The three survivors are named and the test is stated. A fourth exists, `raise_any` (AGG-5).
- **W17 FIXED.** S12, the D129 item 4 / D139 item 2 rows, P-1.
- **W18 PARTLY.** The requirement, the figures and "part of the feature" are there. S14's site list and class are wrong (AGG-4).
- **W22 FIXED.** S15 names the one-row attribution cell (compile.c:2264-2266); the way back names the 16 `decline-product` pairs (counted: 16), the attempt formula and the two switches (2147, 3467).

## Findings

**Verdict: READY WITH LISTED TEXT FIXES (AGG-1 to AGG-6).** AGG-1 to AGG-4 must be in before the note is accepted: built as written, AGG-1 and AGG-3 do not work. None changes the shape. The form table, its row order, the two keys and RM-1/RM-2 all stand; what changes is one cell, two missing lines, and the class of two sites.

### AGG-1. CONFIRMED (by reading). `never_matches` is NOT known when the form table is asked
- Note: the condition table, row `empty`: "the `never_matches` fact (E2): known". design; effort S; blast: the `yields` row, S13. TEXT FIX.
- Code: src/facts/kset.c:701-706, `if (!j->machines_final) pcrec_ctx_fail(... "internal error: the never_matches fact was asked before the machines were final")`. `machines_final` is set at compile.c:4172, after every machine is built; the table is asked before the first NFA (RM-2, S22). Its E2 tag names the stage of the fact record, not when it may be asked. Built as the note says, EVERY pattern that reaches the `yields` row ends in an internal error.

- Consequence for the design: there is no pre-build "matches nothing" fact. A way that needs none: `empty` goes ABOVE `char-step` in `cand_rows[]`, since its test (`pcrec_dfa_pair_matches_nothing`, dfa.c:4689) reads the built pair and its accept half already has a stepped arm (dfa.c:4020). SUSPECTED only: not run on a stepped machine; it would also move bytes of a forced pattern that matches nothing.
- Replacement for the cell: "`never_matches` reads the finished machines (kset.c:704) and cannot be asked here: NOT known. The design finds a tree-level test, or puts `empty` above `char-step`, which today would be wrong for no pattern's answer but moves such forced patterns' bytes." S13's "order kept" becomes "order kept but for `empty`, if the design takes that way".

### AGG-2. CONFIRMED (run). The condition lists LOCATE rows only; the walks that skip text INSIDE `composite` are missing, and one of them is D227's own example
- Note: condition table; S13 "its front CONDITIONAL on the design"; design item 7 "whether". speed, grows with the text; effort S in the note; blast: S13, item 7, answer 4. TEXT FIX.
- `composite` is one row, but its PRESENCE slot (required byte or run) and NEXT slot (memchr, offset set, run) do the skipping. char-step outranks composite and asks neither. Instructions per call (200 less 0), ASCII text without the byte, 10k/20k/40k:
  - `x\p{L}+` (NEXT; `REQ_WHY "dominated"`, no pre-check emitted): today 1,047 / 1,988 / 3,863; stepped 160,050 / 320,050 / 640,050.
  - `foo\p{L}+` (required run emitted): today 34,510 / 68,956 / 137,901; stepped as above.
  - The note's own G-3 has the same for `\p{L}+@` and `\p{L}{2,30}@`, neither of which is `landmark-walk` today (`\p{L}+@` is `DFA_SCAN "unanchored"`, run).
- Ruling R-2 keeps `landmark-walk` in the condition because "0.1 against 16 instructions a byte is the same kind of loss". This is the same 0.1 against 16, so by that ruling it cannot be an open "whether". Read strictly, `\p{L}{2,30}@` would then yield and the feature would lose the owner's example, exactly the situation S14 resolves for match-here. NEXT is not named anywhere in the note: item 7 speaks of "a skip to the first possible start" without a figure.
- Fix: add two lines to the condition table: "a required byte or run tested in front (PRESENCE: `\p{L}+@`, `\p{L}{2,30}@`, `foo\p{L}+`)" and "a skip to the next possible start (NEXT: `x\p{L}+`)", each "known when asked? the required-byte facts are E2; the NEXT selection reads machines: not known", and "removed by a front on the stepped search". S13: "its front is NEEDED by the feature, as S14 is, or these patterns yield". Item 7: from "whether" to "which front". `emit_island` refuses a pre-check today (emit_dfa.c:16679), so it is a site.

### AGG-3. CONFIRMED (code read, witness run). The `--tune=2` rescue is not a row that sets a key: under `auto` the retry would still run the VM
- Note: S6 "ROW, two of them"; S7; "The rescue retries it stepped"; "Each ladder row also owes...". design/answer to "no position refuses more"; effort M in the design; blast: S6, S8, answer 3, item 6. TEXT FIX: table, keys and condition stand; the site's class and what the row writes are wrong.
- When today's form is refused under `auto`, `sel1-*` or `decline-dfa-size` has already set `dfa_disabled`. `FitDdCell` has KEEP and SET only (compile.c:1240), and `forces_dfa_overflow` (select_engine.c:419) then gives the VM alone. `preferred` needs "the DFA was chosen", so the retry with K-dial set repeats the refused VM compile.
- Witness: `\p{L}(?:W)`, W = 1,700 random six-letter words, `--max-emit-bytes=4000000`. Today at `--tune=2`: refused, "630656 bytes of emitted code (limit 500000)", a VM refusal reached after the DFA was declined. Stepped: compiles, 2,997,094 bytes. So without a real rescue, position 2 refuses what position 0 accepts: tuning.md [5.5¶1] broken. The note's own example (`--engine=dfa`) works only because no row fires before it there.
- More of the same: (a) the internal and flag denials, `collapse_reason`, `size_drop_rung`, `fit_fired` and the size-term state of the failed run also stand. (b) If the rescued stepped build crosses a limit, `decline-form` fires, today's compile runs a second time, and `once` rows fire twice, which the trace build aborts on (compile.c:2386). (c) The final text would then be the last attempt's, not today's refusal. (d) SUSPECTED, no witness found: the late unroll ladder (K207) runs inside the `refuse` action, so a row placed just before `refuse` takes the arrival first, and a pattern that `--tune=2` ships today only through that ladder would ship stepped, against "wherever today compiles". A pattern reaching `refuse` with `late.armed` would confirm it.
- The tree has the right model: `LateLadder` (compile.c:2517-2545) saves a run's entry state, goes back to it, and keeps the first refusal's text. Fix, S6: "ROW for `decline-form`; WIDEN for the rescue: it goes back to the compile's entry state, which no `sets` cell can do (`dfa_disabled` is only ever set); the late ladder's saved state is the model, and is shared, not copied". Way back, K-dial: add "asked after the late ladder has also failed; a stepped attempt that fails here ends the compile with today's own refusal and takes no other row". Answer 3: "two ladder rows" becomes "one ladder row and one return to the start". Item 6 adds "which arrivals it is asked on: VM limits as well as DFA ones".

### AGG-4. CONFIRMED (by reading). S14's class and site list are wrong: `verify-at` needs no change, four other places do, and it is a unit
- Note: S14 "ROW (`verify-at` admits an anchored stepped machine)", command C-3; "Not remodels". design; effort S; blast: S14, the order of units. TEXT FIX.
- `finish_available` (emit_dfa.c:11181) reads only `anchored_ok`, so the row admits the machine as it is. What must change: (1) the driver's `if (island)` arm, which builds no anchored machine (compile.c:4131); (2) `build_anchored_dfa`'s unconditional `pcrec_scanedge_dfa` (compile.c:694), which on a stepped machine is hazard H2: `build_notempty_dfa` has the guard at 718; (3) `pcrec_emit_dfa_anchored_match` (emit_dfa.c:17204), which derives a byte form and needs the arm `pcrec_emit_dfa_retry` has at 17231; (4) the table pool `isl_helpers` (16664-16668), which declares forward, reverse and retry tables only. Then the stamp `DFA_MATCH` on stepped artifacts, and match_api.md §3.2¶6.
- No second mechanism if said: the anchored stepped walk already exists, `isl_forward` from a start state, used by the search and by `emit_island_retry`. The note should say S14 reuses it. Checked and safe: `cover` refuses a stepped NFA by name (known.c:337); the landmark build is in the byte arm only.
- It is a mover for today's forced patterns, so it needs a gate of its own (answers against libpcre2, a match-here growth check, the `abi` question). Without it on main first, `preferred` has nothing to say for `\p{L}+`.
- Fix: S14 class "NEW WALK FORM, by reuse of `isl_forward`; `verify-at` AS-IS", the four places listed; under "Not remodels": "S14 is the feature's first mover unit: after RM-1 and RM-2, before `preferred`, with its own gate."

### AGG-5. CONFIRMED (by reading). A fourth thing survives a declined attempt: `raise_any`
- Note: "What survives an attempt today is `fit_fired`, `find_union` and `meas_union` (C-23)". doc; effort S. TEXT FIX.
- `size_raise_note` (compile.c:2553, called at 3309 on every failed attempt) records which byte limits an attempt crossed, and the last refusal's advice prints them (3458). A stepped attempt over the size cap, declined, then today's form refused for another reason: the text can differ from a compile with K-form set. So "identical" fails on stderr there. Not run.
- Fix: add "`raise_any`, which chooses the advice in a final refusal" to the list.

### AGG-6. CONFIRMED (by reading). `yields` is two decisions in one row, and has no key
- Note: general-form table, `yields`: "the condition below, or D134's measured regime"; key "none". maintenance; effort S. TEXT FIX.
- The first is a ruled bar (a walk today never takes). The second is a measured preference between two correct forms, of the kind D46/D119 give a deny, a sweep and a sabotage row, and it does not exist yet. In one row, a denied or wrong measurement cannot be told from the bar, and the bar itself has no test lever.
- Fix: "`yields` holds the ruled condition only. D134's row, if the measurement asks for one, is a row of its own after `at-max-speed`, with its own key." And one line: "a test must be able to turn `yields` off, or its sabotage row has no control."

### The two standing questions
- **Is it a sibling of a family already in the tree?** Yes, and the note finds it: `decline-product` (an optional DFA form, a budget, a way back) is the model for `decline-form`, and the kit's `ROWS` for the dial as a condition. Two siblings are missing from "Siblings in the tree": `LateLadder` for the rescue (AGG-3) and `emit_island_retry` for S14 (AGG-4). Both are cases where the note would otherwise build a second mechanism or a copy.
- **Is the general form there, with unlocks and triggers?** Yes: the table form is the general one, U4 and [UCP-LOOKBUDGET] are shown to fit, and three of the four unlocks have a trigger that can fire. "Minimized stepped machines: a state count over the utf8 corpus" names a measurement, not an event; say who asks for it (for instance: the first covered pattern that declines on states or table entries). One unlock to add: a front on the stepped search (AGG-2) also serves today's forced patterns (`\bab` under `--ucp`).

## PROBED-AND-HELD

38 compiles, refusals included; 12 instruction series (4 programs x 3 lengths).

- LOCATE rows `char-step` outranks, witnesses: `rev-end` on a DFA inside a compound (`^a|\p{L}$`) and on a hybrid's pre-filter (`\p{L}{2,30}$`, `DFA_SCAN "rev-end"`): run, `end_pin` is right for both. `empty`: `\p{L}+$a` is `char-step` forced, run. `cover`: no witness looked for beyond the note. FINISH: `prio-const` needs an end-pinned walk and `nomatch` an empty one, so both follow those two lines; `verify-at` is S14.
- After a ladder decline to the VM: the table is asked only where a DFA scan is built; with "chosen is the DFA" false it gives `erase`. `end_pin` is a tree fact and does not change between attempts.
- `--tune=0`: stepped, over a limit, `decline-form`, today's compile. It cannot loop: the key is set once, `preferred` cannot apply again. Being non-degrading, `--size-cap=refuse` does not deny it. The base refusal equals today's but for AGG-5.
- `--engine=vm`: no DFA scan, table not asked, neither ladder row can apply. Same at every position.
- `--engine=dfa`: `\p{L}{2,30}@` refused today at `--tune=2`, stepped compiles (34,883): both run. There the key alone is enough.
- `--tune=2 --size-cap=refuse`: `x\p{L}+` is refused today (1,305,149 bytes), stepped is 31,964. The size rows are denied, so `dfa_disabled` is not set and the key alone is enough, provided the rescue is marked non-degrading; the note leaves the place to item 6, correctly.
- `yields` before `at-max-speed`: a pattern that yields gets today's form at every position, so no position differs. `lmwalk_conj[]` does not read the dial.
- `-fprefilter` under `auto` refuses a DFA pattern before any machine is built (run): no contact.
- The machine memo cannot mix the forms: a stepped build bypasses it (dfamemo.c:513).
- `(?m)^\p{L}+` and `\G\p{L}+` are excluded by the start anchor (run), so the attempt route's start skips are not lost.
- No LOCATE, ladder or exclusion site found that gains a private copy beyond AGG-3 and AGG-4.

Not checked: any stepped emission with an anchored machine (nothing was built); `drop-anchored` on a forced stepped artifact once S14 exists; gcc time.

## End

CRITIC COMPLETE
