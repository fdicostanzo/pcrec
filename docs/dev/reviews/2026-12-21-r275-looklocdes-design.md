# r275: looklocdes-design: the lookbehind search choice and the UTF-8 rate table (design round 1)

**Subject.** `docs/design/memfn/look_locate.md` rev 1 at f21028a31 (lane/looklocdes) and `docs/dev/lanes/looklocdes_evidence/`. Units RM, TABLE, SPAN.
**Build tree.** main 0bf833dad merged with lane/k192fix2 56e4670f8 (which contains lane/u4merge bdb3c77eb).
**Date.** 2026-12-21, 20:03 to 20:21. Critic texts and `verify.md`: `review/`.

## Verdict (proposed)

| unit | verdict | what decides it |
|---|---|---|
| RM | ready with listed text fixes | F14, F16, and dropping or defining its timing cells (F9) |
| TABLE | **not ready** | F3 (losses on ordinary Thai, Hebrew, Russian text), F4, F8, F13, F15 |
| SPAN | **not ready** | F1 and F2 (a search turns quadratic, a "no match" turns into an error), F5, F6, F10, F14, F15 |

**Overall: not ready for the owner's build question.** One revision should do it. SPAN's main defect has a small fix (delete one row). TABLE needs an owner answer on its numbers.

No matched span moved in any test. The one answer-level defect is F2: a search that answered "no match" now returns an error.

## Lenses as run

| lens | model | question | why | findings |
|---|---|---|---|---|
| SOUND | opus | do RM's and SPAN's rows do what the text says without moving an answer; the off switch; routes without rates | launcher's questions 1 to 3 | 6 |
| TABLE | opus | is the table what was ruled, reproducible, and are all its readers listed | question 4 | 10 |
| PERF | opus | which patterns lose, on what text; is the owner question true; the verdict table | questions 5, 6 | 9 |
| READY | opus | can each unit be built from the text, and would its checks go red | question 7 | 12 |
| RULE | sonnet | agreement with the accepted note and the rulings; goals; standing questions | accepted note, eight rulings | 9 |
| verifier | opus | 14 items covering the findings that would change the design, own inputs | | 11 hold, 3 in part, 0 refuted |

Found by two lenses: F3 (TABLE, PERF), F5 (PERF, RULE), F12 (TABLE, RULE), F17 (TABLE, PERF, RULE).

## Findings

Dispositions are PROPOSED. "Verified" means the verifier or coordinator reproduced it with their own input.

### Answer and growth

**F1. SPAN's row 6 (`no-scan`) makes a linear search quadratic on a default compile.** SOUND-1. Verified on three patterns, two of them the verifier's. FIX-NOW.
`(?<=user=)(.*)host=\1`, text `host=` then `user=` repeated, at 2, 4 and 8 KiB: today 0.016, 0.031, 0.063 M instructions; with SPAN 39.7, 159.2, 637.0. Row 6 gives every VM pattern the wide run and never asks what the narrower run was doing: today's search ends when the last `host=` is behind it. This breaks goal 2 and the design's own stop number. "0 growing" is true of the corpus movers, which hold no such shape.
*Fix:* delete row 6; row 8 becomes "has a forward scan and cannot restart", so a VM pattern goes on to rows 9 to 11. The verifier looked for growth left behind by this fix and found none, by reading. Re-count the 15 VM movers and add this shape as a growth cell. `((?<=qz)e)\1` then tests `holds`.

**F2. The same row turns "no match" into the step-limit error.** SOUND-2. Verified with a second pattern. FIX-NOW, cured by F1's fix.
`(?<=therein)(?:[a-z ]|[a-z ][a-z ])*quux(\w)\1` on `quux#` + `therein ` x 40 (325 bytes): today 0, as libpcre2 with its limit raised; with SPAN -2 (`PCREC_ERR_STEPS`). The design's answer check uses short subjects, so no budget is reached. Add this as a named answer test.

### Speed and the owner's question

**F3. The table makes ordinary words slower on ordinary text of several scripts.** TABLE-1, PERF-3. Verified with 15 words and paragraphs of the verifier's own. FIX-NOW in the text; the numbers are an OWNER question.
- Verifier: 8 of 15 words lose more than 5%, 4 gain, 3 are even; worst x14.4 (Thai `ตลาด`). PERF, words from the bench's Russian pool: 9 of 18 slower, median x1.13, worst x11.7. TABLE: Thai x5.2 and x3.5, Hebrew x3.0.
- Cause: without rates the search takes the last byte. The table orders continuation bytes by how many characters are assigned to them, which says nothing about use. For Thai that picks the byte every Thai letter shares; for Russian often 0xBE, the letter `о`.
- The earlier check ("0 bad blocks at 30%") could not see it: it counts any continuation byte as good (`u8rules_report.md`, "Per-block check"). The design measures French, English and `é` only, though the ruling is "based on all utf".
- *Two ways to go.* (a) Keep the ruled table and tell the owner these losses. (b) Give every continuation byte one rate, with lead bytes just above: ties then keep today's last byte. In the verifier's 15 words this gives x1.00 on all, and the lookbehind repair stays; the table's gains on literals go (4 of the 15, up to x0.07).
- *Coordinator's lean:* (b). It is close to D160's original text and serves goal 4 without the harm. Either way add Thai, Hebrew, Russian, Japanese and emoji cells. Rule this first: it changes F12, F18 and every digest pin.

**F4. The gate on the bench's six-table run was dropped.** RULE-3. Verified. FIX-NOW.
The accepted note says the numbers wait on `six-table-run` "or a ruling to go without". The plan row says read the result, then design. The design says only that no result is recorded, and its order has no gate. F3 is just what that run was to show. State the gate, or ask the owner.

**F5. SPAN's predicted verdict contradicts its own count, and goal 3 is missed.** PERF-1, RULE-1. Verified in part. FIX-NOW.
`(?<=ab)(?i:cdef)` is x3.8 in one section and "0.8 to 1.5" in the cell table; x3.8 on a common text is STOP by the first-match table. The design does say its two at-risk cells "can turn it to STOP". 8 of 30 patterns lose over 5% on its English sentence against goal 3's "no more than 5%". PERF-9 adds the cause: that text is one 70-byte sentence with one `b` and no `f`. On 0.8 MB of real English PERF read the same pattern at x0.49. *Fix:* re-count on real, named files and predict from that count.

**F6. Two of five measured text classes are left out of "Cost by regime".** PERF-2. Verified by a re-count of the first class; the coordinator read both in the lane's log. FIX-NOW.
Text that holds the lookbehind but not what follows: 23 of 30 worse, median x128, worst x233. Text that holds only what follows: one worse, x5.02. The utf8 run is not reported either. Print all five classes, both encodings. TABLE has no such table at all and needs one.

**F7. The owner question shows the wrong examples and is not complete.** PERF-4, RULE-9. Verified with six other everyday lookbehinds. FIX-NOW.
- The everyday loss is a common key with a rarer value: SPAN searches the `=`. `(?<=status=)failed` on `key=value` lines x3.18; the verifier's `(?<=level=)error` x2.23. The question shows only `(?<=qz)e` on text full of `z`.
- It omits the common-text losses (F5), the same-byte loss (`(?<=a)a(\w)\1`, x2.2) and F3.
- "The loss is bounded" means linear. The factor reaches about x330.
- It should also give the gain fairly: PERF found 56 of 81 everyday cells faster, 18 slower.
- "For that pattern only" is short: addendum 6 records his reason as general, as precedent and not as a standing yes.

**F8. `-e utf8` ASCII patterns can lose, and the French prediction is wrong.** PERF-8, TABLE-1. Verified. FIX-NOW.
`x86_64` x3.12 on English (small in absolute terms); `(?<=é)e` find-all on a French paragraph x1.82, predicted "under 0.5". It searches 0xC3, the byte goal 4 says it avoids. Correct goal 4, the prediction and the "at most 1.00" cell.

**F9. The timing verdict table is not fixed before the data.** PERF-5, PERF-6, PERF-7. Verified; PERF-5 in part, since each listed cell does have a regime. FIX-NOW.
"Common" and "dense" have no number, no text file is named, a same-byte loss has no row and falls to GO, and the owner row has no size limit. There is no rule for repeats or noise. No cell covers a VM pattern, utf8 for SPAN, the `no-landmark` row, or the random-like text that D186 addendum 2 requires. *Fix:* pin files; class each cell by a computed byte share; add the rows and cells; state a re-read rule.

### SPAN's rows

**F10. `holds` accepts a landmark that is only in the lookbehind.** SOUND-3. Verified. FIX-NOW.
`(?<=qx)a.{3}x` takes the wide run because the lookbehind has an `x`; `(?<=qz)a.{3}x` does not. The match's own `x` is dropped. Cost is mixed (x1.50 to x0.4). Look only from the first consumed position on, and add such a pair as the row's negative test. Also state what the row answers with no landmark at all; the text and the prototype differ (READY-2).

**F11. Text corrections on SPAN and RM.** DOC.
- SOUND-4: "naming an analysis never reaches row 5" is false: a bundle with byte rates only reaches it. The behaviour is right, and it is a test of row 5 that needs no switch.
- SOUND-5 (SUSPECTED): the second half of row 7 cannot hold. Drop it, or count it with a trap at the build.
- SOUND-6: a lookbehind of 32 bytes or more (11 Thai or Japanese characters) keeps today's search. Say so as a limit.
- RULE-7: list as departures that the choice reads rates and that row 9 states the narrower run; file the kit request the note asks for.
- RULE-8, confirmed by the coordinator: row 9 predicts the kit's pick and can be wrong. `(?<=ab|xyz)c` moves by `holds`, yet the emitted search is for `c`, a consumed byte (x1.04). 1 of the 31 byte movers by that row that have a search site, and 1 of 29 under utf8. Say it is an estimate and add a check that counts disagreements.

### TABLE's construction

**F12. The table's definition and its ruling record are incomplete.** TABLE-5, TABLE-6, RULE-5. Verified. DOC.
The text gives neither the scale, nor the rounding, nor what the 30% is a share of: characters, before lead bytes are raised. In the result non-ASCII bytes hold 72.2% of the mass and 0xF0 is the most common byte of all. With the choices known, TABLE's own integer script gave all 256 rows and the digest. D160 is superseded in shape, not only "in form"; its addendum 1 also names an acceptance floor that is neither run nor mentioned.

**F13. Four construction defects.** Verified. FIX-NOW.
- TABLE-2: a marker comment inside a bundle is a parse error, so the default file would not load. The generator should replace from the second `freq` line to the end.
- TABLE-3: the caller's note "declares no query" can never print again, and the switch does not bring it back, so the listed cure stays red.
- TABLE-4: the prototype's switch tests the name `default`, so it silences a user's own bundle of that name. State the rule by identity.
- TABLE-7: say which `source` the block carries. A named source needs `bytes`, and without `fidelity synthesized` it would tell the kit the rates are measured. test-uprops' sandbox lacks `src/findings` (by reading).

**F18. Readers and texts not listed.** TABLE-8, TABLE-9, TABLE-10. Not verified separately. FIX-NOW for the lists; PLAN for the thresholds.
Put TABLE-8's reader table in the design with a mover count per row. Two fixed thresholds were fitted to byte-mode rates and now read ASCII 3.6 times rarer; no flip was seen in 12 patterns. Eight texts become false, the public header among them. 0xEE and 0xF4 have no row, so private-use icons still search their shared lead byte.

**F17. Goal wording.** RULE-2, RULE-4, RULE-6. Verified except RULE-4. DOC.
Goal 5 is false for `-e byte`: the switch also removes byte-mode rates, so `foo\d+bar` changes. The design discloses that elsewhere; the goal and the owner's briefing must say it. Goal 4: `😀` still searches 0x80, which the note recorded as a known miss. [SPAN-PICK-UTF8] is only half answered: re-scope it, do not close it.

### Readiness

**F14. Checks that cannot go red.** READY-1, 2, 3, 9, 10. Verified by reading. FIX-NOW.
- `no-restart`: both witnesses are caught by row 9 when the row is gone. Use `(?<=z)ee*` and `(?<=(zq))bar`.
- `no-landmark`: both are caught by `holds`. Use `(?<=abc)\d --engine=vm -fprefilter`.
- S3484 goes silent under row 6; F1's fix restores it.
- RM's guard test on a fresh attempt errors with or without the guard: ask after `pcrec_facts_seal_e2` and require the guard's own message.
- RM's `req_restored` plant is not seen by the check named; `[facts-look]` sees it.

**F15. Reds the design does not list.** READY-4, 5, 6. Verified. FIX-NOW.
SPAN has no list of failing suites. 15 rows of the blinded table `l3d27_listing.tsv` move, and `run_facts_checks.sh:1180`. For TABLE, test-lookaround (53 lines) and test-rxtsource are certain reds, not "not reached". The blinded tables are never edited, so each moved row is re-judged against its specification, which is work to plan. S3485 stops reaching, and the search command misses it. Run the suites on both stand-ins before the build question.

**F16. Registration, anchors, order.** READY-7, 8, 11, 12. Verified except READY-8 and 11. FIX-NOW.
The public switches need `axes.def`, `PCREC_FLAGS_KNOWN`, a `--list-axes` row each (TABLE's switch has no table to sit in), `AXES_PIN` and a CHANGELOG line. The `no-rate` test uses TABLE's switch, so it cannot compile if SPAN lands first. S1707 and S1712 are not at the moved predicate; S474 and S494 are and are unnamed. The moved predicate should not also replace the hand-written assertion that checks it.

**F19. The counts were taken on older code.** Coordinator. PLAN (a gate on the build).
Between the design's tree and the build tree, `src/gen/emit_dfa.c` changed the kept gates (56e4670f8): `req_gates_kept` no longer asks whether the run holds a part. SPAN adds re-entries (19 to 36 DFA movers), which is where those gates run. Re-run the growth and mover counts there. No function the design names moved.

## What the owner would need to answer

1. The table's order of continuation bytes (F3): keep the ruled table with these losses, or one flat rate.
2. Whether to ship without the six-table bench result (F4).
3. `dense-in-new-byte`, rewritten with a `key=value` example, a non-Latin example and the true size of the loss (F7).

RULE found that neither the two new public bits nor D212 addendum 1's hold needs a new ruling.

## Probed and held

- 17 moved patterns: 1.5 million comparisons of the base with SPAN (search, match, captures, find-all, invalid UTF-8, sanitizers), all equal; 0 differences from libpcre2.
- SPAN's switch is exact: rows 1 to 4 equal RM by construction; the coordinator re-ran all 108 mover rows with it, 108 equal the base. (The lane's own run of that was on an earlier SPAN binary.)
- The mover lists reproduce: 55 and 53, same rows, 30 and 27 first bytes. RM's 0 of 7,396 was read from the log, not re-run.
- The new guard: 0 internal errors. Row 5 covers every route without rates that was found.
- No new growth on DFA or hybrid patterns.
- The bit claim (59 up, 24 free), 14 spec cites, "Abi: none", and the owner quotes.
- The prototype binaries' sources match the committed diffs.

## Not checked

No timing; instruction counts only. No plant was built. No suite was run. No binary holds TABLE and SPAN together. Variables, callouts, `.rxt` compounds. The full 936-mover list was not re-run (compile cap). Compiles used: 1,005 of 1,200.

## By-id completeness

SOUND 1 F1, 2 F2, 3 F10, 4 to 6 F11. TABLE 1 F3/F8, 2 to 4 F13, 5 and 6 F12, 7 F13, 8 to 10 F18. PERF 1 F5, 2 F6, 3 F3, 4 F7, 5 to 7 F9, 8 F8, 9 F5. READY 1 to 3 F14 (2 also F10), 4 to 6 F15, 7 and 8 F16, 9 and 10 F14, 11 and 12 F16. RULE 1 F5, 2 F17, 3 F4, 4 F17, 5 F12, 6 F17, 7 and 8 F11, 9 F7.

## Lessons for the guide

- A census over the corpus sizes a population; it does not clear a row of growth. A row that skips the "what was the old choice doing" question needs a crafted text where the old choice ended the search early (F1).
- A row's witness must get a different answer from the rows below it. Two of ten did not (F14).
- A proxy check ("not a lead byte") was later read as "a good byte" (F3). Say what a check cannot see next to its zero.
- A measurement script's classes and the document's table should be compared by count (F6).

FREEZE DRIFT: none. main, lane/u4merge, lane/k192fix2 and lane/looklocdes were unmoved at hand-back.
