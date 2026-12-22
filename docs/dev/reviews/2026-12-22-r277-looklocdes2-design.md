# r277: looklocdes2-design: the lookbehind search choice and the UTF-8 rate table (design round 2, re-check)

**Subject.** `docs/design/memfn/look_locate.md` rev 2 at cc8824f51 (lane/looklocdes2) and `docs/dev/lanes/looklocdes2_evidence/`. Units RM, TABLE, SPAN. Previous round: r275.
**Build tree.** main 98e1a5253 merged with lane/k192fix2 56e4670f8. Its src, cli, lib, memfn/src and tests equal the design's tree N, so no cite moved.
**Date.** 2026-12-21, from 21:42. Critic texts and `verify.md`: `review/`.

## Verdict (proposed)

| unit | verdict | what decides it |
|---|---|---|
| RM | **ready with listed text fixes**, and it can be built first, alone | F6, F7 (a sentence each) |
| TABLE | **ready with listed text fixes** | F8 (four red checks not listed, one of them needs a change in `analyze/`), F9, F3 |
| SPAN | **not ready** | F1 (a linear search turns quadratic by row 6). The owner's yes excludes growth by name. The fix is one condition, built and tested in this round |

The timing table needs one edit for both units (F3).

**The owner answered both questions while the round ran:** table (b) (D215 addendum 2) and yes to `dense-in-new-byte` (D186 addendum 4), with neither being a build go. "Freeze drift" maps the findings onto the answers. Three kinds of loss are outside his yes and need a ruling (F5).

**Overall: RM may go to build after its text fixes. SPAN and TABLE need one short revision, not a new design.** A single critic can re-check it.

No answer moved and no search newly gave up in any test of this round.

## Lenses as run

| lens | model | question | why | findings |
|---|---|---|---|---|
| SOUND | opus | can RM or SPAN move an answer, give up, or grow | launch questions 1 and 2 | 4 |
| TABLE | opus | do the statements on tables (a) and (b) hold on other words and text; readers of the rates; `table-order` | questions 3 and 6 | 10 |
| VERDICT | opus | is the timing verdict fixed; is SPAN's cost told truly; `dense-in-new-byte` | questions 4 and 6 | 7 |
| READYRS | opus | can RM and SPAN be built from the text | question 5 | 9 |
| READYT | opus | can TABLE be built from the text; the rulings | question 5 | 6 |
| verifier | opus | 13 items, own inputs | | 12 hold, 1 in part, 0 refuted |

The coordinator built the fix for F1, ran the check scripts named in F8 and F10, and re-ran the lane's evidence (see "Held"). No finding came from two lenses independently; F3 joins TABLE and VERDICT.

## Findings

Dispositions are PROPOSED. "Verified" means reproduced by the verifier or the coordinator with their own input.

### SPAN

**F1. Row 6 (`no-landmark`) makes a linear search quadratic on a default compile.** SOUND-1. Verified by the coordinator on five patterns, default and forced hybrid. FIX-NOW, blocks SPAN.
`(?<=key=).*d(?:$|^)` on `key=ab ` repeated, no `d` in it. Loads at 2, 4, 8 KiB: today 2,044, 4,095, 8,190; with SPAN 2.1, 8.4, 33.5 million.
- *Cause.* Today the search looks for `d`, finds none and stops. With the wide run the kit drops the test for `d`, because the lookbehind's `=` is rated rarer. That is harmless on the ordinary scan, which reads the text once. A pattern with a `^`, `\A` or `\G` that can be reached inside it uses the attempt scan, which starts again at every position; there the dropped test was what ended the search.
- *Same class as r275's F1:* a row takes the wide run without asking what the old search was doing. The lane's growth cells hold no pattern with a reachable `^`.
- *Only row 6 is exposed.* The same shape by `holds` is stopped by `no-restart`, which comes later in the table (4 patterns tried).
- *Fix, built and tested:* row 6 does not apply when the engine is `PCREC_ENG_ATTEMPT`. All five patterns return to today's loads. The coordinator then drew 954 lookbehind patterns, most with a reachable anchor (byte, utf8 with (b), hybrid): 204 moved, 816 growth cells; rev 2 grows newly on 72 of them, all by row 6 on the attempt scan; with the fix 0. Of the 42 and 39 corpus movers none changes. Add the pattern to rowgrow.py and as the row's negative test.
- *A bug that exists today, for its own K entry:* `(?<=key=)[a-z]+[^#]*d(?:$|^)` already reads 23.9 million loads at 8 KiB on main's code, through row `landmark-free`. The general cure is to state the necessary bytes as required on the attempt scan (`req_pres_spans`, src/gen/emit_dfa.c, whose comment says "a DFA scan proves absence itself"). That moves C outside this design.

**F10. SPAN's reds and texts, incomplete.** READYRS-2, 7, 8, 9, READYRS-5; SOUND-2, 3, 4. FIX-NOW (text).
- `test-memfn-deleg` goes red: `(?<=xy)abc+` in tests/memfn/c10_presence.tsv, and two of the check's own planted controls with it. The coordinator ran it: 3 fails on the prototype, 0 on the table's stand-in. Cure: keep the row with the switch, add a default row.
- A test for a second byte can vanish under row 9 too. `(?<=key=)on[a-z ]*,` on text without a comma is x211. It is linear, also over a whole find-all. `holds` does not mean "nothing tested today is lost"; say so.
- "With no landmark at all: yes" in row 9 can never be reached, as row 6 takes that case first. "Up to x3 the loads" is x9 on `(?<==)abcdefgh(\w)\1`.
- Spec texts missing: facts_listing.md §4.1.2 (its paragraph 8e, new with unit 4, not on main yet), tuning.md §2.41¶8a, and the timed rows of §2.57 that SPAN will age. The switch's floor in `scripts/emit_sweep.py` (test-axes). `one-run` can only be tested by row name.
- The two new fact edges belong to SPAN, not RM, and row 9's read of `req_set` needs `pf_ask`; the prototype has neither.

### The owner's questions

Both were asked and answered during the round. F2 and F4 are kept as the record, and as what the design's text must say.

**F2. `dense-in-new-byte`, as written in rev 2, understates the loss and leaves out half of what it asks for.** VERDICT-3, 4, 7. Verified. DOC: the owner was shown about x400 and x12 on JSON before he answered (D186 addendum 4), so the answer stands. He has not seen the x46 on a real JSON file.
- *Size.* "On text made of nothing but the new byte, about 200 times ... about 280." The measured text was half that byte. On nothing but the byte it is about **400 times** for either half (x403, x393).
- *Text left out.* "At most 1 on any other real file" is true of the four files measured, but none is JSON. On a real JSON file of this repository 7 of 8 everyday lookbehinds lose, the worst x46 (0.11 to 4.9 instructions a byte): `"` is 12.8% of the file. HTML has losses too (x2.6 to x5). 
- *Frequency.* Only the lookbehind change in byte mode is given. Missing: the same under `-e utf8` (61 of 343 slower, mean x0.48), and the table: (a) 445 of 1,280 slower, (b) 27.
- *The two answers depend on each other.* With table (a), this yes also accepts 17 languages where many words get slower. "The gains are larger and more frequent than the losses" is false there and on JSON.
- One clause for the loss where the byte stays the same (`(?<=Content-Length: )\d`, x1.14 and x1.27).

**F4. `table-order` is true in its numbers but not a fair picture.** TABLE-1, 2, 3, 7, 8. Verified, TABLE-7 in part. DOC. He chose (b). Nothing here argues against that choice, but the record does not show that he saw the point on word length; one sentence to him is enough.
- *"(a) hurts 17 languages, (b) one"* gives no rule. It means more than a quarter of the words get slower. In four of the 17 (Vietnamese, Arabic, Polish, Greek) the average word still gets faster; so does it in (b)'s Polish. By average, (a) slows 13 languages and (b) none.
- *Word length.* Outside Latin letters (a) makes short words about a quarter slower on average (x1.23 and x1.24 on two other draws; x1.55 for 2 and 3 characters in the design's own data). Long words come out between about even and twice as fast (x0.90 and x0.53), and phrases gain (x0.60 and x0.48; under (b) x0.77 and x0.71). On both draws the two tables then tie on the mean (x0.66 to x0.69; x0.98 to x0.95). It is a tie of unlike things: (a) is large wins and large losses, (b) is mostly no change.
- *Counts, not times.* No sentence says that these are instruction counts, or that the bench has never timed (b).
- *The bench run is reported for one of four pattern sets.* Log lines: x0.26, no loss. Literal runs on near-miss text: x2.37, 82 of 243 slower, worst x302. Both tables should do the same there, since the patterns are ASCII.
- *`(?i)москва`, "11 times faster"*, is not typical: of the design's 20 drawn caseless Russian words 5 gain, 14 are even, 1 loses. The bench timed it x18 slower on Chinese and Japanese text.

What stands: (a) harms many languages and (b) almost none; common short words lose under (a); (b) never loses on a plain non-Latin word (0 of 276 words by use and 0 of 92 long ones; x1.00 on the verifier's 222).

**F5. Some losses are not explained by the byte's density, so the owner's yes does not cover them.** TABLE-10, SOUND-2, VERDICT-7. Verified. FIX-NOW: needs the manager's ruling.
D186 addendum 4: the exception covers "a loss explained by the density of the newly chosen byte", not "a loss with another cause".

| loss | unit | size | way out |
|---|---|---|---|
| one byte traded for a caseless pair that is no commoner | TABLE (b) | up to x1.8; 32 of 77 losing caseless words in four languages | give the table's pick SPAN's own rule (row 8: never trade a byte for a wider set), or ask him. The general form is one rule for both |
| a second byte's test dropped by `holds` (F10) | SPAN | x211, linear, only where nothing matches | the cause is partly the density; ask, or keep the test |
| the byte stays, the compare gets longer (`(?<=Content-Length: )\d`) | SPAN | x1.14, x1.27 on a crafted near miss | ask; it is small |

The design's sentence "in every loss the new byte was commoner" is false for the first.
`(?i)panną` x1.65, `(?i)poprawić` x1.75: one byte is traded for a pair, and a pair costs two searches at the same share. SPAN does not have this: its row 8 refuses such a trade.

### Timing

**F3. The verdict table: an owner row that cannot fire, no limit on a loss, and stops caused by noise.** VERDICT-1, 2, 5, 6; TABLE-10. Verified; the noise part on the bench's noise only. FIX-NOW, both units.
- *Row 7 is dead.* It needs that the owner has not said yes, and he now has. So "all four are row 7" is wrong: by the text they are row 8, GO.
- *After the yes no loss is too large.* A real file with x500 is GO. *Fix:* row 7 becomes "a cell loses by more than 1.5 times its counted ratio".
- *Noise stops a good unit.* Row 4 stops on one cell above 1.05, and only first readings of 1.02 to 1.08 are read again. On the bench's noise a false STOP is likely for table (b) (up to 1.00) and possible for SPAN (0.4). The null rule breaks sooner: 42 to 96 null cells must all lie within 3%. The noise of the paired protocol on a quiet box is unknown. *Fix:* do not time a cell whose C is unchanged but for the stamp; re-read every cell that would give row 4; ask for a share of the nulls, not all; say how often a run may be repeated.
- *A byte traded for a pair* (F5) needs a class of its own that goes to the owner's row, not to STOP. No named cell is of this kind today.
- *Files.* 23 of the 32 language files have no hash. Two SPAN files come from the box's own translation files, not Common Voice. `csource` is a file SPAN edits and main has already changed, so the run would be void by its own rule: take it at a named commit. The utf8 random files are claimed and were not run. No hybrid cell is named.

### RM

**F6. Commit (a), the shared row walker, leaves a choice open.** READYRS-1. Verified. FIX-NOW (text).
`PCREC_FIRST_ROW` takes the last row untested; `RB_ROW_SCAN` tests every row and can find none. A plain swap would take an untested row. Register row 19 has the answer: one walker with a fallback policy, LAST-ROW-UNTESTED or NONE. State it, where the restored-arm test goes, and that the note's fallback-row check lands here or is a departure.

**F7. RM's checks need three named details.** READYRS-3, 4, 6. Verified. FIX-NOW (text).
- The "harness-only trace" of each row has no mechanism: name a harness lever (with its `harness_levers.def` row) or the trace build.
- The guard's core test must set the chosen engine to DFA with an empty machine, or the guard never fires. No core test calls the second seal today.
- S3677's planted text uses the deleted field. Give the new text.

### TABLE's build

**F8. Four checks go red that the design does not list.** READYT-1, 2. Verified: the coordinator ran the scripts. FIX-NOW (text), blocks the build start.

Run on both stand-ins, (a) and the chosen (b): the same fails.

| check | fails | cure |
|---|---|---|
| test-knowledge R5 | 2 fails | `pcrec-analyze --dump-doc` keeps one block per kind and loses the first `freq`. That is product code (`analyze/count.c`), which the design never names. `bundle-digest` must take the encoding |
| run_landmark_walk.sh (test-codegen) | 2 fails, `a+b` | keep with the switch, add a pair |
| run_presence.sh (test-memfn-finder) | 1 fail, `(?:é.\|ü.){2,3}(?i:cat)` | the same |
| run_pres_picks.sh (test-cand-oracle) | 3 fails, `ba` and `x.*abc` | the same |

**F9. What ran, and smaller build texts.** READYT-3, 4, 5, 6; TABLE-4, 5, 6, 9. FIX-NOW (text).
- "Reds, from running the suites" covers about a dozen of 88 sections, several under (a) only. The owner chose (b), so the pair check, test-rxtsource, the full test-findings and test-registry must be read again on (b)'s stand-in. Name the sections not run. Make a full `make test` and `make test-axes` on the stand-in the first step of TABLE and of SPAN. This round ran more of them: see "Sections run".
- The generator refuses a file without exactly two blocks, and today's has one: its first run refuses. The property check and the digest pin have no suite named.
- A caller's bundle with `include <default>` and the switch gets no rates and no note (READYT-4). One identity rule for both.
- `HORS_MIN` does flip: `\b[a-z]{8}\b` goes from 21.3 to 7.1 instructions a byte on English. No stamp shows it, so the text's trigger can never fire. It is a gain nobody claimed.
- "The continuation bytes that can follow it" can be read two ways; one gives 254 of 256 rows. Say "of any character that starts with it".
- Private-use icons move TO their shared lead byte, they do not "still" search it (x1.94 on icon-filled text). The mover list lacks `REQ_HANDOFF` (139) and six other stamps.
- Spec: findings.md §1 ("at most one data block per kind"), §8.1, §8.2, §8.5; third_party/CLAUDE.md step 3.

## Prior findings of r275

| fixed | in part | open |
|---|---|---|
| F2, F3, F5, F8, F10, F12 (one phrase), F13, F14, F16, F17, F19 | F1 (its shape yes, its class no: F1 here), F4 (three of four sets unreported), F6 (utf8 random files), F7 (F2 here), F9 (F3 here), F11 (a new dead branch), F15 (F8, F10 here), F18 (F9 here) | none |

## Probed and held

- **RM is answer-identical.** The coordinator re-ran it on the final build with SPAN's switch: 0 of 6,262 corpus patterns differ in byte and in utf8, 0 of 2,799 generated ones under six settings. SOUND added 73 of its own (219 cells, 0 differ). The guard: 0 internal errors.
- **SPAN's counts reproduce** on the final build: 42, 40, 39 and 6 movers, by the same rows, no re-entry lost. `rowgrow.py`: 0 new growth on its cells. Both give-up cells answer 0. The real-file counts were made on an earlier build; every mover's C is the same on both.
- **Answers:** 1.8 million cells against libpcre2 on SOUND's own patterns, invalid UTF-8 included: no difference that today's compiler does not also have. 720 generated lookbehinds on whole find-all loops: new growth only by F1.
- **The recipe** gives 256 of 256 rows of both tables from the text alone. (b) uses no measured input.
- **The table comparison holds in kind** on other words and text: 14 languages harmed under (a), Polish alone under (b).
- **The bench table's** values and counts match the store. All named cells re-counted: same figures, apart from x13.88 now 13.89 and x3.38 now 3.39.
- **The verdict table** as coded equals the text on 200,000 constructed outcomes.
- **Sabotage rows:** of 85 rows with a utf8 probe exactly the seven named stop reaching. The witnesses of SPAN's rows all reach their row. The bit positions, the switches' identity rule and the registration lists hold.
- **Units are separable,** in either order of SPAN and TABLE. No ruling is broken.

## Sections run by this round

On private copies of the lane's trees, for SPAN's prototype (S4) and table (a)'s stand-in. Nobody had run these.
- **Red, SPAN:** test-memfn-deleg. **Red, table (a):** test-memfn-finder, test-cand-oracle, test-knowledge, run_landmark_walk.sh. All are in F8 and F10.
- **Red as the design says:** test-lookaround (it stops at the blinded listings; its last check, d27_restart, run alone, passes on both).
- **Green on both:** test-memfn-stamps, -forms, -rank, -rows, -reach, -arms, -guarded, -d27region, -d27frame; test-fallback-table, test-prefilter-collapse, test-partlayout, test-endmark, test-tune-dial, test-assertions, test-island, test-possessify, test-ucp, test-compound, test-core, test-spec, test-examples, test-findall, test-startbnd, test-entry-shape-identity, test-search-pinned; 15 scripts of test-codegen; test-clskit, test-dfa-uniform-fold, test-vm-frameless, test-start-landing, test-resource, test-premul-table, test-anchored-match.
- **SPAN only, green:** test-knowledge, test-memfn-finder, test-cand-oracle, run_landmark_walk.sh. **Table (a) only, green:** test-memfn-deleg.
- test-uprops passes, but the stand-ins do not hold the generated product, so it says nothing about TABLE's generator.
- **Never run by anyone:** test-corpus, test-vm, test-prefilter and the other sections that neither this list nor the lane's names; test-axes; mech; anything on (b)'s stand-in beyond the lane's list and the five scripts of F8 and F10.

## Freeze drift

Freeze: main 98e1a5253. Hand-back: main e8dcdc97f. src, cli, lib, memfn/src and docs/spec did not move; tests/ci and one codegen script did (cloud shards), and no file the design names is among them. The three lane branches are unmoved. Rulings that landed:

| ruling | settles | opens or changes |
|---|---|---|
| D215 addendum 2, 21:55: table (b) | F4 (no question left); F3's false-STOP figure for (a); every "(a) or (b)" in the text | The text must become (b) only. Reds, moved counts and the digest are to be read on (b). The new check it asks for holds today: on (b)'s stand-in `ตลาด`, `日本語` and `Москва` search 0x94, 0x9E and 0xB0, their last bytes |
| D186 addendum 4, 22:50: yes to `dense-in-new-byte` | F2; the design's "WAITS ON" line | It excludes growth, so F1 blocks. It excludes other causes: F5. Row 7 of the timing table is dead: F3 |
| D215 addenda 1 and 3 | nothing here | Addendum 3 stops committing language text. The timing section says its language files move to committed text once [UTF8-LANG-TABLES] lands; that is no longer so: name them by commit and hash (F3, files) |
| D216 | nothing here | none |

## Not checked

Times (counts only). The noise of the paired protocol on a quiet box. No plant was built, no mech row run. READYRS-5, 7, 8, 9, READYT-3, 6, TABLE-3, 4, 5, 9 and VERDICT-6, 7 were read by the coordinator at most, not re-run by the verifier.

## By-id completeness

SOUND 1 F1, 2 to 4 F10. TABLE 1 to 3 F4, 4 to 6 F9, 7 and 8 F4, 9 F9, 10 F5 and F3. VERDICT 1 and 2 F3, 3 and 4 F2, 5 and 6 F3, 7 F2. READYRS 1 F6, 2 F10, 3 and 4 F7, 5 F10, 6 F7, 7 to 9 F10. READYT 1 and 2 F8, 3 to 6 F9.

## Lessons for the guide

- A growth cell set needs each SCAN SHAPE (ordinary, attempt, VM, hybrid) per row, not only each row (F1).
- A list of reds must name the suites that did not run beside those that did (F8, F10).
- A verdict row whose condition is also a precondition of the build is dead (F3).
- "Text full of byte X" must state the share of X. Half was measured, all was written (F2).
- An owner question that names a count of harmed groups must state the rule for "harmed" in the same sentence (F4).
- An exception the owner grants has a cause in it. Sort the counted losses by cause before asking, or some fall outside the answer (F5).

## Dispositions (manager, 2026-12-22)

All as proposed, with these rulings.
- F1: ACCEPTED, the one-condition fix. The case main has today is K199 (re-run by the manager: x4.0 per doubling from 8 to 32 KiB); its general cure is judged there, not in SPAN.
- F5: CURE FIRST, ask after. (1) A byte traded for a caseless pair: one rule for TABLE's pick and SPAN's row 8, priced or refusing, chosen by its gains and losses on caseless words. (2) The dropped second-byte test: keep the test where the new find can end nothing by its absence, or show by counts why not. (3) The same-byte near miss stays as it is. What remains of (1) to (3) is one owner question with its numbers.
- F3: ACCEPTED: row 7 fires above 1.5 times the counted ratio.
- F2, F4: the owner has answered; no text left to ask. He was told on 12-21 that on a wider word mix (a) and (b) tie on average, that short words lose and long ones gain under (a), and that on JSON 7 of 8 lookbehinds lose, worst x46.
- RM goes to the owner for a build go once its texts (F6, F7) are in; SPAN and TABLE after a single-critic re-check.
- Fix lane: looklocdes3.
