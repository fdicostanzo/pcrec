# looklocdes5: revision 5 of the search-choice design, the text fixes of review r280

Lane looklocdes5 (opus), 2026-12-22, from 03:13. Design only. Subject: `docs/design/memfn/look_locate.md` rev 5. Evidence: `docs/dev/lanes/looklocdes5_evidence/`. All figures are instruction or load counts, not times.

## Summary

- **KEEP, PAIR, SPAN and TABLE can each be built from the text.** All thirteen findings of r280 are folded in.
- **SPAN's condition is back, asked of the kit through one function.** Built on the corrected KEEP tree and counted again: no answer differs, nothing newly grows, and the corpus C is that of rev 4's prototype. No fault of r277 or r278 came back.
- **The condition matters more than r280 saw.** Rev 4's text without it was slower on 9 of 144 class-ended lookbehinds. It also threw away 252 of 1,042 good moves on generated ones, x0.51 in the mean.
- **One SPAN figure is worse than rev 4 printed, and KEEP's corrected row is the reason,** not the condition: the key=value file, x0.81 to x1.04 in byte mode, x37 at worst.
- **F12 holds:** the five searches find the same byte and then compare another stretch of the word. I read the C of all five.
- **The two searches "without a cause" have one:** the pair is dearer than the double count assumes. The owner's text no longer says "I have no cause".
- **The x1.023 in the adopted record depends on a reading floor.** See "for main" at the end of the next section.

## Dispositions of r280

| finding | done | where in the design |
|---|---|---|
| F1 | The reply field `pres_lone`; `lone-test` reads it alone. The new switch, alone and with `no-fd-pres-g1`, gives the C of the build without the row: 0 of 6,262 in three settings, 0 of 2,088 in three more | KEEP, kit side, pcrec side, Switch |
| F2 | "Implied" reads the tested stretch. The witness: 29.7 million loads at 8 KiB today, 8,190 after | KEEP, The rule |
| F3 | 29, 51 and 25 movers, 0 in the forced VM, 23 and 22 with a prefilter, all re-run; the utf8 price row counted on the 51; the first step says what to expect | KEEP, What moves; First step |
| F4 | The clause is deleted, its plant replaced by one that hands the start over | KEEP, kit side; plants |
| F5 | `P1` is not used; `MF_CLASS_V` 12; the chain head | KEEP, kit side |
| F6 | The record, word for word | KEEP, The price bars |
| F7 | The price is one more pass up to the next needed byte, x2 the limit; the 27 patterns on 7 files re-run (x0.70, by line x0.84, x1.62 at worst); 16% of ordinary patterns | KEEP, What moves |
| F8 | P4's two dead witnesses, the `foo.*bar` plant, the `rdom` record (built and run), S288 and S317, the nine places, `test-memfn-g2`, the floors, [KIT-DENY-CLASS]; the timing table has the new cell and the "above what was shown" rule, and is drilled: 19 outcomes, all 7 rows reached, none wrong | KEEP, Building it; Timing verdicts |
| F9 | TABLE says that it needs KEEP, with the witness; the question says it too | TABLE, first paragraph; Question |
| F10 | The condition is back in row 8 | SPAN |
| F11 | The question starts from r280's text | Question |
| F12 | Checked and confirmed, with positions and costs | TABLE, "Five losses are its own" |
| F13 | `keep.py` left the recount gate; KEEP states its kind, K199 and D212's hold | Order; KEEP, top |

"What each go briefing must add" is in the design's order section, unit by unit. KEEP's departure from the architecture note is recorded as accepted.

**For main, on F6.** I put the record in as written. Its x1.023 on JSON and x1.005 over all count a cost under 0.02 instructions a byte as 0.02. Without that floor they are x1.018 and x0.998, inside both bars; one pattern, `(?m:^a)$`, which costs almost nothing, makes the difference. In utf8 with the table JSON is x1.027 either way. The design states this under the record and does not rely on it. The owner's sentence "it just missed a limit" stays; it is the stricter reading.

## SPAN with the condition back

**The function.** `int mf_pos_findable(const uint8_t set[32])` in the kit returns the kit's own rule. src/facts may not include memfn.h, so pcrec reaches it by a door in the style of `pcrec_memfn_opts_check`. pcrec holds no copy. The sentence in the kit's kit.h that no host reads the rule must change, and the kit request says so.

**Against rev 4's text** (no condition), KEEP and PAIR on both sides:

| | byte | utf8 with (b) |
|---|---|---|
| corpus movers of SPAN | 44, the same C | 41, the same C |
| class-ended lookbehinds, 144 | 9 `(?<=[=:] )...` keep today's C; they were x1.06 in the mean, x1.12 at worst on six files | the same 9; x1.06, x1.14 |
| generated lookbehinds, 2,340 | SPAN moves 1,042; without the condition 252 of them stay on today's C | 1,002; 252 |
| what those 252 are worth, 60 of them on six files | x0.51 in the mean, x0.15 on English, x3.5 on key=value | the same |

**Checks on the build with it:**

| check | result |
|---|---|
| switch set, forced VM, handoff off | 0 movers in forced VM (byte and utf8) and with the handoff off; 6 in the hybrid, all `no-landmark`, as in rev 4. With SPAN's switch set, 0 of 6,262 corpus patterns differ from rev 4's prototype with it set, in byte and in utf8 with (b) |
| answers against libpcre2 | 236 patterns, 751,308 cells in byte; 233, 777,332 in utf8 with (b); 0 differences; 3 refused by libpcre2 in each |
| growth | 1,065 pattern-and-setting pairs, 146 moved, 438 texts, 0 newly growing |
| the two give-ups | both answer 0, as today and as libpcre2 |
| pcrec's estimate against the kit's pick | 0 of 883 and 0 of 840 searches start outside the lookbehind |
| a needed byte's test lost | none in 1,150 and 1,107 movers; without KEEP 384 and 346 |
| price, corpus movers and everyday patterns on 7 files | every figure as in rev 4; by line x0.74 in the mean, x2.7 at worst |
| the timing table on these counts | GO in both encodings |

**What got worse against rev 4's print:** on the 60 generated movers, key=value x0.81 to x1.04 (byte) and x0.70 to x0.89 (utf8), worst x14.6 to x37; the synthetic log has two more slower searches in each. Eight of the 60 patterns do it, all on the VM with no forward scan. Rev 4's prototype tested the needed byte before the run there; the kit's row does not, because that byte is REQUIRED and the older row decides first (r280 F3). The test is still made, after the run, as today. The loss is by `=`, 8.75% of that file: the kind the owner accepted.

## What changed in the design

- KEEP: the rule, the kit row, the reply field, the pcrec row, the movers, the price, the record, the lists, the plants and the timing table.
- PAIR: needs KEEP; the 80 slower searches split by cause; main's ruling on the ranking text; the registry's floor.
- TABLE: needs KEEP; the five "same byte" losses, with their cause.
- SPAN: row 8, its witnesses and plants, the kit request, the figures above.
- Order, go briefings, the question, the instruments. RM is untouched.
- `docs/design/memfn/CLAUDE.md`: the design's line says rev 5.

## The owner's question

`pair-and-longer-compare` is final in the design. It starts from r280's text, and every figure and example was run again on the final rules. What moved:

| in the text | r280 | now |
|---|---|---|
| worst on real JSON | x46 | x47 (46.9) |
| the 80 slower searches | 37, 36, 5, and 2 with no cause | 37, 38 and 5 |
| the two with no cause, x1.6 at worst | said so | in the pair kind, whose worst stays x1.7 |
| `(?<=Content-Length: )\d` | faster on two real files | faster on five of seven, the same on two |
| the five searches of point 2 | "x1.7 slower at worst" | the same, and what happens is said |
| no to 1 | the table can ship | also: the lookbehind change must be counted again |

Unchanged: x1.6, 207 and 200, 80 and 146, 13 of 6,262 with 26 faster and 6 slower and x2.4, x1.27, 160 times, 30% and 16%, x1.6 and x2, x1.1 and x1.3, x1.023 and x1.02 (with the floor above), 12 billion. "x12 on JSON" is the record's word for what the owner was shown; I did not run it.

`(?<=[=:] )host` left the text: with the condition it keeps today's C.

## Checks run

- `make test-doc-lint`, `test-plan-lint`, `test-spec-history`, `test-claudemd-size`: pass (rc 0 each).
- The counts named above, all on one binary with its parts switched by environment.

**Not checked:**

- **No suite and no sabotage row ran on the corrected KEEP row or on SPAN with the condition.** That is each build's first step.
- No plant was built. `foo.*bar` and P4's two dead witnesses rest on r280.
- `mf_opt_denied` (PAIR's switch) is still not built.
- The crafted-text table of SPAN is rev 2's and was not run again; the C of the patterns behind it is unchanged on the corpus.
- The trace build shows one disagreement that is not KEEP's, with the new switch set too: `(a)\1?[0-7]{4}`, records `leads`, `rlead` and `rrest`. I did not look into it.
- TABLE's 900 movers were not counted again.
- My named-cell run used r280's copies of the files, cut a little differently from `cells3.txt`; the design's predictions stay the ones of `cells3.txt`, and the C is the same.

**For the record:** for about two minutes two of my count scripts ran together, so up to 8 processes and not 4. I stopped one by its process id and queued it.

## STATE AT HANDOFF

OWED: none

- Branch lane/looklocdes5, committed. Nothing outside `docs/` changed. No run is going.
- Rulings file: empty at launch and at every look, so no entry applied.
- Scratch: `/var/tmp/pcrec-pcrec/scratch/looklocdes5/`; what the design cites is copied to the evidence directory.
- Next: main puts the question to the owner, with the exception to D212's hold for KEEP's pcrec row beside point 3; at the go main files the kit request (KEEP's row and field, PAIR's price and switch, `mf_pos_findable`).
