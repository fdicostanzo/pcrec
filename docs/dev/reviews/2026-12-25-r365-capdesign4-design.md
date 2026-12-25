# r365 capdesign4-design: captures step 4 (U4d, the split), design round

Subject: fixcap_design.md 4.1, 4.2, 4.5, 4.7 (with 5, 6, 9) at 601386ed6, read against the built U4a, U4b, U4c (83e02f54e). One critic (opus), also the
coordinator. S = /var/tmp/pcrec-pcrec/scratch/crit-u4d. TRIAL = `trial4.patch` ported by me onto 83e02f54e (S/trial; `S/port.patch`, `sel.py`, `hdr.py`).
"today" = the same binary with the split off. Costs are instructions, never time.

**VERDICT: NOT READY to build as written. No wrong span was found. F1 breaks two promises (match-here unchanged; D158). F1 to F4 are text repairs; a
small re-check by main is enough, no new round.**

## Findings

**F1 (HIGH, CONFIRMED). The split changes match-here, through the unroll factor.** The size term picks `RX_UNROLL_K` from the size of the WHOLE artifact;
the split changes that size. 4.2's table lists `size_term_applies` as "the ARTIFACT: right as they are". It is not right. `bash S/f1.sh`:
`(a)x*foo([a-c][b-d] nine times)(?:(?:[a-c]x|[b-d]y){2,30}(?:[a-c]x|[b-d]y){2,8}){1,2}` with `--tune=-1`: K 8 today, 1 split. Match-here on a 176-byte
match costs x3.4, and needs 87 trail entries where today needs 10: a caller's `_match_in` buffer that answers today gives up (D158, no allowance).
At the default dial it goes the other way (`S/thr5.py`, `S/thr3.py`): K 1 -> 8, code text 49,018 -> 121,579 bytes, object 44 -> 77 KB.
G2 ("463 of 463 equal") is true because no census pattern can show it: of the 105 split census patterns (byte) with a `{`, 0 have a live counter loop
(`S/cnt.py`).
Disposition: FIX in 4.1. Cheapest: a split attempt whose VM program has a live counter loop (the size term's own test) takes `decline-split`; census cost 0.
Settling K on the unsplit attempt first is the general cure, for later. Both patterns become witnesses of the match-here identity.

**F2 (HIGH for speed, CONFIRMED). A slower class section 5 does not list: a rare match late in a long line, x2 to x24, on ordinary patterns.** Today the VM
hands its pre-check's position to the scan as `search_from`, so the reverse walk stops there. In the split the scan holds `handoff_position` itself, and
its reverse walk still stops at `search_from`; with a tail like `.*` it reads the whole text back. `bash S/f2.sh`, one match after 4,000 bytes, no newline:
`(?i)error: (.*)` 1,212 -> 29,011 on dashes, 15,140 -> 42,862 on JSON; `"code":(.+)` 34,940 -> 73,178. With newlines every 115 bytes still x1.54.
5.2's "one match in 4 KB, worst 2.30" did not have the text. The `--no-captures` twin has the same cost today.
Disposition: FIX FIRST, as its own small change for both: the reverse walk's floor is the handoff position (no match starts before it). Planted by hand in
three artifacts: 1,002, 14,797 and 34,868, all at or under today. Then add the regime (one long line) to 5.2 and one guard to section 6.

**F3 (MEDIUM, CONFIRMED). "Six patterns" understates the no-match loss; it is every pattern the window search takes.** Of 46 ordinary patterns I wrote
(`S/cost.py`, `S/cost.txt`) 14 are worse by more than 4.4 % in some search regime, F2's one included. Single classes with no word edge are among them:
`([^a-z ])` x1.66, `([.!?])\s` x1.33 to x1.66, `\b(\d{4})\b` x1.42, `([+-])\d` x1.94 (and x1.31 on dense find-all). All also gain, x0.2 to x0.75, when the match is at hand.
The page tells the owner "four strings of classes and two at a word edge". Section 6's row 2 excuses only the five named guards.
Disposition: FIX the page and 5.2's wording ("a pattern of fixed width made of classes, one class included"); main tells the owner, since his answer
rested on the smaller count. Add `([^a-z ])` and `\b(\d{4})\b` as guards.

**F4 (MEDIUM, CONFIRMED). `--engine=vm -fprefilter` gets split.** Conditions 1 to 5 all hold: `S/q.sh --engine=vm -fprefilter --pattern '(a)b'` -> MOVED, the
DFA finishes the search. 4.5 says `--engine=vm` is not split and does not mention the pair. cli.md §1.13¶1 calls `vm` do-or-die, and tuning.md §2.5¶1 names this very pair as the
way to ask for a VM behind a prefilter; eleven test files name both flags on one line (run_mrl_tests.sh, run_vm_tests.sh, run_axes.sh among them).
Disposition: FIX: a condition in 4.1, "the caller did not name the VM"; one witness, one sabotage.

**F5 (MEDIUM, by reading). The flag and the size switch are not fully specified.**
(a) "Setting it returns today's artifact" was written before U4c. Now `-fno-fixed-groups --engine=dfa '(a)b'`, and the flag beside `&`, need an answer. Proposed:
the flag denies the split only. The name then misleads (D174: groups at fixed places are still filled); it should say what goes, the search without the VM.
(b) Not said: is the bit masked out of `rx_info.flags`? It must be, or 4.7's two identity gates fail on every artifact. Also its dial cell and its
`--list-axes` row (tuning.md's table has a column for each).
(c) `--size-cap=refuse` with a split over a limit: the trial declines it and ships today's artifact, which is right by G3. limits.md should say so, and that `RX_VM_SEARCH
"vm"` is the only trace.
Disposition: FIX (text of 4.5 and the U4d hunk list).

**F6 (MEDIUM, by reading). Gates that can pass on nothing, or miss.** Both identity gates and the edge check take their population from the artifact's own
`RX_VM_SEARCH`: with nothing split they pass. State a floor for each (463 census artifacts) beside the manifest. The gate list has no sabotage REACH sweep, which BOILERPLATE
asks of any change that makes a strategy fire in new places: 471 patterns stop running the VM's windowed search, and rows that reach it through a plain `(a)b` may go quiet.
Disposition: FIX (two lines in 4.7 and the U4d row).

**F7 (LOW, by reading). 4.5's per-hand need has two readings.** The FINISH table holds a need per ROUTE (`needs[route]`), and `verify-at` on the VM's route takes both
the search's span and match-here's position. "The need belongs to the HAND" may mean a second column, or moving the search cells off the row to the place that starts the
VM's search. The trial does neither (an `if` on the hand). Disposition: DOC: name one; I would take the second (one writer, no new column).
The tie's scan is stated well enough; add that an anchored scan with no accept is an internal contradiction, and what it returns.

**F8 (LOW, by reading). Sentences the built code has overtaken.** 4.1 "the loop gains a second AND": it exists (`others`), but is a local; U4d must keep it.
4.2's reader table: `emit_dead_group_fill` no longer asks, `gf_none` does. 4.2's site table: FIXED, row 54 and the group fill are built; my port needed no edit in the
fill. 4.2 "`product.dfa` is set here too": its comment says "here and only here". `decline-split` "after `nomem`": the block is now `FIT_L_BROKEN`, and its comment says
a new landing goes below it. 4.7's rows for 4.6 (`rf2_chk`, NCAPS) landed with U4c. Disposition: DOC, one pass.

## The questions, where no finding answers them
- **1, r359.** ASKERS-1 is repaired at the class (a rule on the edge, checked on the text). ASKERS-2 too, but for F7's wording. COORD-1, ASKERS-3, ASKERS-4, REC-3, COVER: held;
  `readers4.py` on 83e02f54e gives the same 37 calls in 28 functions, `gf_none` for the old name. The two memo keys still key on `chosen`, as 4.2 says.
- **6, size.** Four units, each green. (i) F2's floor. (ii) No mover: T3's walk moved up, the per-hand need, `dfa_walks`, the memo keys, register row 7a. (iii) DARK: the
  search's engine, `decline-split`, the product lowering, the tie's scan, the stamp (the one abi step), and the flag as a pair whose default is off; every gate of 4.7 runs with it
  forced on. (iv) THE SWITCH: the default, the manifest, re-pins, one spec sentence; no abi step (D207: selection only). The night run then times landed code,
  on against off, and a bad class costs one line. I recommend this over one landing; U2 and U3 of [CHECKERS] went this way.
- **7, general form.** Keep the search's engine as a small enum (VM, span), not a bool: the tagged stage adds a value, and 4.1 becomes its first-match list. Nothing is built twice: the
  tie's scan is the landmark verify's second client. Tag edges and registers share the fill table and `decline-split`; no more.

## What held
- **Answers**, my own grammar (`S/fz.py`, `fzb.py`: `^ $ \b \B \A \Z \z \G`, multiline, lookarounds, lazy and nullable parts, `--tune` -2, 0, 2), every start, with and without a span
  array, `_search_in` with zero-size buffers, against libpcre2 10.46; find-all against today's artifact: 1350 split patterns in byte, 1350 in byte with `-fprefilter` (nullable ones
  included), 120 in utf8, 30 with --ucp: 7,796,430 calls, 316,768 matches, 547,919 find-all steps, 0 wrong, on 1,437 patterns that matched something. 0 newly refused.
- The test can fail: one constant moved in ten artifacts gives 838 bad calls.
- Declined splits are today's bytes in every case tried, `--size-cap=refuse` included; captures with callouts and variables are not split. 16 option sets: no new refusal.
- Not covered: match-here against libpcre2 (its text is F1's subject); UCP and utf8 only thinly (compiles are slow); any time; no suite was run.

## Rulings (main, 2026-12-25)

- F1 FIX as proposed: a split attempt whose VM program has a live counter loop takes `decline-split`; both patterns are witnesses. The general cure (settle K
  on the unsplit attempt) is named, not built.
- F2: seen by main in time too: `(?i)error: (.*)`, one match at the end of a 60,000-byte line: 410 ns with captures (VM behind the prefilter), 11,982 ns under
  `--no-captures` today. A unit of its own BEFORE the split (U4d-i), for both; it changes emitted searches, so it waits for the owner's word.
- F3 FIX the page and 5.2; the owner is told now, and U4d's switch waits for his answer to the wider count.
- F4 FIX. F5 (a): the flag denies the split only, never the full move of U4c; the design proposes a name that says what goes (the search without the VM).
  (b), (c) FIX. F6 FIX. F7: the second reading (the search cells sit where the VM's search starts; one writer, no new column). F8 DOC.
- The build is four units: (i) F2's floor; (ii) no mover; (iii) the split dark, default off, the one abi step; (iv) the switch, which alone waits for section 6.
- NOT READY until main has re-checked the revision; no new round.
