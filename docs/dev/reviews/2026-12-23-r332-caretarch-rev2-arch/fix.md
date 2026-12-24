# fix, r332 caretarch-rev2

## Status of prior ids

- F3 FIXED: "Every row but the first is about a pattern that HOLDS a start anchor"; `(?<=,)x`, `(?<![\s\S])abc` are `no-anchor` (seen in the trace). But see FIX-3 for `(?:^|(?<=,))`.
- F4 FIXED: "No attempt machine takes the row now"; gate "byte-identical, exceptions named one by one (today: none)". My own start-pinned and does-not-fit outputs were identical too. S5's reason is worded too widely: FIX-6.
- F7 FIXED: S11 "AS-IS in this feature, U-B included: `(?m)^a|\Gb` reads it and stays"; "Not deleted: ... kit site MLINE".
- F11 FIXED: "It is NOT cured for the ModSecurity pattern in utf8" with both numbers; the size rung is design item 3.
- F12 FIXED: "It stays open for line starts and for `\G` on some branches ... Both issues are re-scoped at landing". Add the third group of FIX-3.
- F13 FIXED (unlock struck, as the finding allowed): "`pinned` keeps them on the attempt scan, which the stepped form does not have"; "Struck from U-A". The cannot-host question itself returns through the split's start part: FIX-1.
- F16 FIXED: "The table and its walks live at or below the lowest layer that asks them (selection, src/opt), never in the driver".
- F17 PARTLY: D168, D221 and [LOOK-LOCATE] are cited and S9 is what is left to pcrec; the "absent" part is given to the wrong row: FIX-7.
- F18 FIXED: "REQ-OPEN `line-start-go` ... asked when U-B is ready. U-A does not depend on it".
- F19 FIXED: "1.35 times; the split was recorded at 0.92 to 1.21"; "[MATCH-SPLIT] loses that witness for its trigger". The plan row's text agrees.
- F20 FIXED: "Its fix comes first and does not wait for U-B"; "S9 also joins K242's class".
- F21 FIXED: S4 names `left_abs` and `up_abs`, one home `sides_of`; the trial patch writes both.
- F22 FIXED: S3 "plus those readers"; the four named match `CTXROW_`'s 11 lines (D-1). One more input site is missing: FIX-5.
- F23 PARTLY: S19 is the AS-IS row, but "The scan edge and the pair proof still need one each". Both exist: FIX-8.
- F26 FIXED: both spellings are named and `line-start` now catches them ("A test for `(?m)^` alone misses both; the first then costs 8.01 times").
- F27 FIXED as text ("become splits, because RM-3 asks the property. Right answers, and cheaper"), and the text is now FALSE: FIX-1.
- F28 FIXED: RM-4 is S9's accessor, its own no-mover before U-B; "S4 has no unit of its own: with no row to read, there is nothing to move" is true (the bit is read only where `present` exists).
- F29 FIXED: rows 2, 3, 16, 17, 19, 22, 30, 52, 53, 6c, A-DFATOP, A-ENTRY and the three hub lines each have an outcome; read against the register and the roadmap, no false quote.
- F30 FIXED: both rows in the register's eight columns, one `noted`, the other with a non-circular event.
- F31 FIXED: D8, D63, D66, D147, D163, D191 add. 2 cited (D8, D63, D66 with D168 add. 2, D195, D207 read: right); the round-trip column answers yes/no; the at-landing list is there.
- Dropped rather than answered, rev 1 to rev 2: the line-start table's row "the new row alone, median 14.8" and rev 1's design item 7 (answer change on ill-formed UTF-8). Both harmless: line starts no longer move in U-A. The one loss that matters is RM-2's fact that atom 0 changes meaning on a machine with the row (FIX-6).

## Findings

### FIX-1 CONFIRMED. NEW WRONG ANSWER: match-here misses matches on K199's own witness, and the note's oracle run could not see it. (answer)
- Where: S13 + S8 + RM-3 together (note lines 68, 73, 119, 158). "What stays", "Answers checked" ("All 95 / 96 patterns on `ordinary` ... 0 different"), (e) "become splits, because RM-3 asks the property. Right answers, and cheaper".
- Observed: `(?<=key=)[a-z]+[^#]*d(?:$|^)`, byte, `key=ad`, `rx_match` at 4. libpcre2 from 4: (4,6). T: 2. NEW: **-1**. 3,000 random texts over `key= a d # space newline`, 28,358 positions, NEW against T: search 0 different, match-here **975** different (R/fix/w/fz.py). Same with `CARET_RM3=0` (no split): 0 different, and still the DFA.
- Also `^\s+|\s+(?<=a\s)$` on `a ` at 1: T 1, NEW -1. `(?:^|(?<=ab))b$` on `a1abb` at 4: libpcre2 1, NEW -1. T is right on both patterns in 1,500 random texts each.
- Cause: today `attempt-look` sends "start anchor beside a product look-behind" to the VM because "the attempt machine cannot prime" it (select_engine.c:302-303, 499-507). U-A lifts that for patterns the bound calls ordinary. RM-3 then makes them splits, and the split's start part is compiled for ONE ATTEMPT, so the fork puts that part on `pinned`, an attempt machine, holding the look-behind. The tree-level bound does not know the one-attempt request, so it answers "ordinary": exactly the "too seldom" the note forbids. The part's code is `goto *&&rx__f_dead` for its only start: it can never match. Search hides it (the part is asked only at 0); every match-here goes through it.
- Not K243: that one reports a match that starts elsewhere; this one loses a match. K243's fix, a test of the start, does not cure it, and "should land first" does not help.
- Why unseen: orc.py's text alphabet keeps letters, digits and ` ,;/#-` only, so no text ever holds `key=`. And orc.py files every match-here difference on a split under "K243 match-here only", which does not fail the run: it put my two other witnesses there.
- Fix sentence: "The tree-level bound answers `attempt` also for a compile that was asked for one attempt, so a start part with a product look-behind is not a DFA, the split declines and the pattern takes the plain ordinary scan; witness `(?<=key=)[a-z]+[^#]*d(?:$|^)` on `key=ad` at 4; the oracle's texts take their characters from the pattern's own literals, look-arounds included, and a MISSED match is never set apart as K243."

### FIX-2 CONFIRMED. The rung does not run under `-fprefilter` either: accepted today, refused with the feature. (answer level: a new refusal)
- Note lines 78 and 246-248: item 2 names only `--engine=dfa`; S18 "asked before any rung that leaves the DFA".
- `(^[ab]{14}a[ab]*c|d)(e|f)` with `-fprefilter`, and with `--engine=vm -fprefilter`: T rc 0 (28,863 and 28,861 bytes); NEW `pattern too complex for the DFA engine (>32000 states; try --engine=vm)`, rc 1. Same for `(?:^[ab]{14}(a)[ab]*c|d)e`. In auto both fall back and are byte-identical.
- Cause: `fit_sel1_eligible` (compile.c) is false under a forced engine or `-fprefilter`, so the walk reaches `refuse`, which is not a rung "that leaves the DFA". The table also serves the prefilter of a VM pattern, where no engine is left at all.
- SUSPECTED, same root: for a VM pattern the size rungs that collapse or drop the prefilter do not "leave the DFA", so a larger ordinary prefilter could lose the prefilter with the attempt scan never asked.
- Fix sentence: "`does-not-fit` is asked before EVERY row that would refuse, change the engine, or collapse or drop a prefilter, whatever option forced the engine; witnesses under `--engine=dfa`, `-fprefilter` and `--engine=vm -fprefilter`."

### FIX-3 CONFIRMED. `line-start` also keeps patterns with no line start, and they stay quadratic. (speed)
- Note line 106. Property: "every start after the first follows ONE byte value"; the row's scan is "attempt, with its newline jump", and all its costs, its noted deviation and U-B speak of line starts only.
- `(?:^|(?<=a))[a-c]+\d` takes the row: 67,203,174 instructions at 4,096 `a`, 1,074,118,897 at 16,384, before and after. Its two-byte sibling `(?:^|(?<=[ab]))[a-c]+\d` moves: 67,190,878 to 32,852 and 1,074,069,666 to 131,156. `(?:^|(?<=,))[^,]*;` takes the row too.
- So K199's class stays open for a third group that the note does not list, and one byte more or less in the set decides it. The corpus column (36) holds no such pattern, so the drill cannot show it.
- Fix sentence: "`line-start` asks for the newline: every start after the first follows a newline; any other one-byte look-behind beside `^` goes to `ordinary`", or the note names the group as staying quadratic, in (d) and at K199's re-scope.

### FIX-4 CONFIRMED. The table's own statement of what it asks is not true of three of its rows. (design)
- Note line 99: "Asked of the NFA." But `pinned` is "the walk `pcrec_start_anchor`", a tree walk, plus an option ("or the caller asked for one attempt"); `line-start` "is a walk over the pattern's leading factors", also the tree; `does-not-fit` is the outcome of an earlier attempt, known only on a retry. Only "holds a start anchor" and `gstart` are NFA questions.
- It matters: the one-attempt input is the one the tree-level bound lacks (FIX-1).
- Fix sentence: "Inputs: the NFA (holds a start anchor, holds `\G`), the tree (`pinned`, `line-start`), the caller's one-attempt request, and one bit from the ladder; the tree-level bound reads the last three as well."

### FIX-5 CONFIRMED by reading, latent. The machine memo is a site the map lacks. (maintenance)
- Missing from the site map beside S3 (line 63). src/opt/dfamemo.c, "THE KEY (entry_matches), and a new input must join it ... a reader added to either file that this key does not name is a stale-memo miscompile". "Does this machine take the `present` row" is a new input of `pcrec_build_dfa`; it is not in the NFA, so one NFA has two machines. `entry_matches` does not name it, nor do the note or the trial.
- No wrong hit found: the ordinary arm wraps the NFA before it builds, so today the two arms' NFAs differ. That is luck of the order, and S18 is what puts both kinds into one compile.
- Fix sentence: "S3 adds the row's admission to the memo's key."

### FIX-6 CONFIRMED by reading. S5's "none of them meets it" holds for attempt machines only. (design)
- Note line 65. Three of the six readers are also asked of ordinary machines: `pcrec_dfa_needs_seed` (known.c:376, emit_dfa.c:11336, 11392, 15342, 16227), `pcrec_dfa_boundary_start` (known.c:380, and through `start_beyond_seed` in `start_pinned_assert_routing`), `pcrec_dfa_interior_dead` (through `pcrec_dfa_pair_matches_nothing`). There atom 0 now means "no character", so `s0 == s1u[0]` always and `boundary_start` cannot be true: S15's restated assertion loses that half.
- No wrong answer found from it. `needs_seed` still answers right, at the price of a seed table and a read of the byte before.
- Fix sentence: "S5: AS-IS on attempt machines; on an ordinary machine with the row, atom 0 is `no character`, and the design says what each of the three answers there."

### FIX-7 CONFIRMED. The "absent" part is given to the wrong row. (doc)
- Note line 93: "its 'absent' part was left unbuilt until a reader needs it, and U-B is that reader ([CTX-FACTS-NEG])". D168 addendum 4 puts the absent cell on the lookaround ITEM ("The item has no form and no absent cell ... not built until a reader needs them") and says [CTX-FACTS-NEG] "keeps only what the item cannot state": `\b`/`\B`, the negative complement, past the end, thread context.
- Fix sentence: "the lookaround item (D168 addendum 4) gains its absent cell; U-B is its reader."

### FIX-8 CONFIRMED. The two missing S19 witnesses exist. (doc)
- Note line 205. Scan edge: `(?:^)?[a-c]+\d` is on `ordinary` and its artifact carries a scan edge (`RX_DFA_SCAN_EDGE` not `none`). Pair proof: the ten proven-empty matchers the note itself counts on `ordinary`, e.g. `ab\A`, `x\Ay`.
- Fix sentence: put both in the S19 witness line.

## PROBED-AND-HELD

- The table drilled with 23 compiled patterns of mine (one more was refused by the compiler): `^` in a look-ahead, look-behind, negated, atomic, captured, optional and counted (`{2}`, `{1,3}`), `(?m)^` beside `\A`, `\G` after `^`. Every row but `line-start` (FIX-3) took what its sentence says.
- libpcre2, byte: 30 patterns of that mix, 69,510 questions, 29 same, 1 K243 shape (`(?:^a|(?<=b)|c)$`, a match reported from elsewhere). utf8: 1 pattern, 7,018 questions, same; two more did not run (my shell's encoding). Texts are short: 0 to 7 pieces.
- "No pattern goes from the DFA to the VM" held for `^[ab]{14}a[ab]*c|d` and `^\w{16}\d\w*:|d$` in auto, the split kept; `--engine=vm` unchanged. `--engine=dfa` refuses, as item 2 says.
- The restart: four outputs that fell back (two DFA, two VM hybrids) differ from T only in the `#include` of their own file name. State that outlives it in the trial: `comp_state`, `late`, `raise_any`; no harm found, the size route was not reached (the caps are raise-only).
- RM-2's withdrawal, for attempt machines: `\A\Gx` is on `gstart` in the committed drill, byte-identical.
- Growth: longest text 16,384 bytes, shortest empty.
- Not reached: size-cap restarts, context-atom overflow under forced options, `&` programs, the stepped form.

## End
CRITIC COMPLETE
