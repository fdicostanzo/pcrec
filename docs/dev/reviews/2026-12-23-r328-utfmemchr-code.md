# r328: utfmemchr (code), 2026-12-23

STATUS: RULED (main, 2026-12-23); rulings at the end.

Subject: lane/utfmemchr at 74d2b1fa7, base b07c7064a (its merge-base with main). Two changes: (1) a DFA start state that no prefilter owns may carry a stay skip; (2) under utf8 the search machine's start gate node is built only where an empty match can lie before a non-ASCII byte. DRAFT: every disposition below is PROPOSED.

**In short.** The claim "no pattern answers differently" held everywhere it was run, and the new check refused no valid pattern. The speed side did not hold: change 1 makes a search for `(?s).*` under byte cost time in the length of the text where it was constant, takes a skip slot from a state that needed it (3.7 times slower), and makes two corpus patterns slower on ordinary prose than ruling R-1 allows (F3). A fix of about 8 lines cures the first two and was run. Landing should wait for it and for a ruling on F3.

## Lenses as run

| lens | model | question | why |
|---|---|---|---|
| ANS: answers, general form (bug fix) | opus | does leaving out the gate change any answer, and can the check refuse a valid pattern | the claim is answer identity |
| FORM: emitted vs replaced, check adequacy, complexity (small) | opus | what does the new text do worse, and would the checks and sentences notice | emitted code moved, sabotage rows moved, a new walk |

ANS found the seal gap and the doc gaps and no answer defect. FORM found every speed finding. Both found F4, F5 and F6 independently. The coordinator refuted FORM's proposed fix for F1 and built another.

## Findings

**F1 (FORM-4), speed. FIX-NOW.** `(?s).*` and `[\s\S]*` under byte: one search over n bytes goes from 8 instructions at any size to 30015 at n = 10000; find-all from 121 to 30124. The machine's step reads no table there, so gcc deleted the old loop; the new skip reads a table of 256 ones per byte. utf8 is unmoved. The critic's fix (no skip on a state that stays on all 256 bytes) is wrong: it takes the skip from `$[^\n]*`, S5283's own witness. The fix that holds: no start-state skip where every step of the machine has one target.

**F2 (FORM-1), speed. FIX-NOW, same edit.** `pick_skip_states` has four slots and breaks ties by state number, so the start state displaces a later state: `(?<=a)|b[^c]*c[^d]*d[^e]*e[^f]*f` goes from 70167 to 260069 instructions at n = 10000 (3.71 times). Fix: the unowned start state takes a slot only when no other state wants it, which makes change 1 purely additive.
Both fixes together were built on a private tree and run: F1 and F2 back to base, `$[^\n]*` and `(?<=a)|b` keep their gain (0.52, 0.54), the same mover counts on the corpus, 108,559 answer runs with 0 differences from base and libpcre2. Each needs a witness in run_codegen_tests.sh; no check sees either today.

**F3 (FORM-5, FORM-6), speed. RULING NEEDED.** Slower movers that the fix above does not change. On a 20,000-byte English text, find-all, all 114 corpus movers: 40 faster by over 2 percent (many near 0.6), 68 even, 6 slower:

| pattern | encoding | subject / base | from |
|---|---|---|---|
| `(?m)\bx*$` | byte, utf8 | 1.341, 1.124 | change 1 |
| `\w*(?<=\w\w)\b` | byte, utf8 | 1.039, 1.033 | change 1 |
| `(?m)$` | utf8 | 1.074 | change 2 |
| `(?:$\|[^abc]){2,}` | utf8 | 1.112 | change 2 |

Outside the corpus: `(?<=[a-z])(?=[A-Z])` (a split at camel case) 1.19 under utf8 on dense text; `(?<=a)` byte 1.20 to 1.26 on dense text (critic's figure). A stay skip pays from a run of about 3 bytes. Change 2 on dense candidates: `$|a` 1.29 on text of `a` only, against 0.02 where no `a` occurs; byte already makes that choice.
Against the rulings: R-1 says no mover slower beyond 2 percent, else stop and report. `(?m)\bx*$` and `\w*(?<=\w\w)\b` break it for change 1. R-2 accepts `(?:$|[^abc]){2,}` as THE ONE named loss (+8.2 percent on mixed text; it is 1.50 on `xa` repeated); `(?m)$` and `$|a` are not named. Proposal: accept, with these names recorded beside the gains, since the losses need runs under 3 bytes and the gains are larger and more frequent; a run-length rule for a start-state skip only on a measured need.

**F4 (ANS-1, FORM-8), maintenance. FIX-NOW.** facts.h and facts.def call `nullable_before_high` an E1 fact "forced at the seal". `pcrec_facts_seal_e1` does not ask it and `pf_check_e1` does not compare it, so it is first derived on the lowered tree. No pattern was found where that matters. One ask, one comparison, one column in run_facts_checks.sh.

**F5 (ANS-2, FORM-7), doc. FIX-NOW.** facts_listing.md 4.1.2¶5c says `no` where every empty path crosses `$` or a test for a particular ASCII next character or the end. `(?=ab)|c`, `(?=$)|c`, `(?![^a])|x`, `(?s)(?!.)` and a call to a group that is only `$` all list `yes`. Say that `yes` is an over-estimate, that only `$`/`\Z` and one-character ASCII tests count, and that a call to a nullable group is `yes`.

**F6 (ANS-3, FORM-3), doc. FIX-NOW.** Comments still give the gate node to `pcrec_startgate_needed`: internal.h's K50-NULLGATE block and the PCREC_WRAP_GATE_COMPILE comment, widths.c near the empty-path masks, the headers of S234 and S236.

**F7 (FORM-2), doc. FIX-NOW.** `--list-axes`, axis `prefilter`, row `none`, still says "no skip is sound there" of an accepting start state. match_api.md was reworded and this text was not.

**F8 (FORM-9), pins. FIX-NOW, at landing.** No abi step is owed (match_api.md 6¶18, D207). The identity gate's pin (529874185) is owed a move: the critic found all 23 byte movers equal to it on base and none on the subject. The gate itself was not run.

**F9 (FORM-11), test. DOC.** The arm of `nullable_walk` that tests an `A_CTX` set for a non-ASCII member has no artifact witness: with it deleted, 2,609 corpus patterns emit the same bytes; only the listing under byte moves. Say so in the comment. Also: `$|a` and `$|\n` are now S5282's only findings, and since the exemption went, nothing fails if they leave the corpus: add both to WITNESSES in enc_hot_loop.py. The measured figures beside the floors in run_encoding_checks.sh are old (264 and 69; the run says 193 and 65).

**F10 (FORM-10), general form. NOTED, or a ride-along.** src/opt/scanedge.c still refuses a scan edge at a non-accepting start state because "the candidate-start prefilter already owns that position", the premise change 1 found false on seeded machines. Not measured. `dir->prefilter_owns_start` is redundant at its one reader if the fix of F1 and F2 does not use it (the private tree does).

**F11 (ANS-4 and its family answer), speed. NOTED.** A gate is still built where it is not needed for a call to a group that is only `$`, and for `(?:$|(?=ab))`; base gates these too. Two other places ask plain nullability: ENG_ATTEMPT's `continue` in emit_dfa.c (`^a|$` under utf8), and `start_set.nullable`, which leaves `$|a` under --engine=vm without a start scan in both encodings. Trigger: such a pattern in a loss list.

## Probed and held

- Answers, coordinator: the corpus (5,004 distinct patterns), every mover over 781 texts at every start position, match-here and find-all: utf8 91 movers, -i 93, --ucp 91, --ucp -i 93, byte 23, byte -i 25, --engine=vm 0. Base against subject 0, against libpcre2 0. No exit code changed; the 4 message differences under --ucp are byte counts in the large-artifact warning.
- Answers, ANS: 9,039 generated patterns over 30 zero-width constructs (1,369 movers), ill-formed text included; samples under nine flag sets, rx_next_n, VM hybrids with -fprefilter (200), `&` (17 movers), rev-end (240 movers), larger shapes (82): 0 differences.
- The check: no internal error on a valid pattern; it fires under plant S236.
- Plants: S5282 and S5283 go red for the reason their headers give; the codegen, encoding (ENC_MAX_BLOCKS=20) and cloud population scripts are green on the subject.
- Cost of the second walk: linear, within 2 percent, and less where the machine shrinks (FORM).

Not covered: compound artifacts' parts; callouts and variables were compared as C, not run; the mech arms, the facts suite and the identity gate were not run.

## By id

ANS-1 F4, ANS-2 F5, ANS-3 F6, ANS-4 F11. FORM-1 F2, FORM-2 F7, FORM-3 F6, FORM-4 F1, FORM-5 F3, FORM-6 F3, FORM-7 F5, FORM-8 F4, FORM-9 F8, FORM-10 F10, FORM-11 F9.

## Freeze drift

Main moved from b07c7064a to f8d4c8527 during the round (oom2 landed, D228 recorded, the wide-class note). No ruling this subject rests on changed. A trial merge conflicts only in tests/ci/cloud_mech_shards.tsv (regenerate); facts.c, internal.h and match_api.md merge by themselves.

## For the guide

1. Before a skip or a table is added to a loop, ask whether the old loop was already free: gcc deletes a loop whose step reads nothing (F1). Measure one search at three sizes, not only text throughput.
2. A change that makes one more state eligible for a limited set of slots is measured on a pattern that fills the slots (F2).
3. "None slower" over a mover list names its texts: runs of 0 to 2 bytes and dense candidates among them (F3).

## Rulings (main, 2026-12-23)
- **F1, F2 FIX-NOW** with the coordinator's edit (f1f2_fix.patch), not the critic's: it takes S5283's own witness. Each gets a witness in run_codegen_tests.sh and a plant; F1's witness counts one search at three sizes.
- **F3 ACCEPTED, named.** R-1 and R-2 are replaced by this: a mover may be slower where its runs are under about 3 bytes or its candidates are dense, by up to x1.35 on ordinary text. The six rows and the three outside the corpus are listed in K237's entry beside the gains (40 of 114 faster by over 2 percent). No run-length rule now; it needs a measured loss on a realistic pattern. Anything over x1.65 comes back to main.
- **F4 to F7 FIX-NOW.** **F8 at the landing,** by main. **F9 FIX-NOW** (the comment, two WITNESSES, the two old figures). **F10 NOTED:** a line in [START-SET]'s row, for the next work on the scan edge; keep `prefilter_owns_start` only if the fix reads it. **F11 NOTED,** its trigger as written; `^a|$` goes to lane caretarch's successor, the design of [ENG-ABS-CARET].
- Landing: after the fixes, test, asan, ubsan, mechrows, axes and recidentity in the cloud. Main reads the diff; no further round, since the edit was built and run here over 108,559 answer runs.
- Process: SC-59 and the new EMIT rule accepted.
