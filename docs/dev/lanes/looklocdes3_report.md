# looklocdes3: rev 3 of the search-choice and UTF-8 table design

Lane looklocdes3 (opus), 2026-12-22, 00:09 to 00:50. Design only. Subject: `docs/design/memfn/look_locate.md` rev 3. Evidence: `docs/dev/lanes/looklocdes3_evidence/`. All figures are instruction counts or load counts, not times.

## Summary

- Every finding of r277 is carried out in the text. No cure moved an answer or grew a search.
- **Premise test: passed.** `(?<=key=).*d(?:$|^)` on 8 KiB of `key=ab `: main's compiler 8,190 loads, rev 2 33.5 million, the round's fixed build 8,190.
- **RM** can go to the owner for a build go: its section is complete alone.
- **A new small unit, PAIR:** a pair of bytes is priced as two searches. The kit owns the rule. It changes the kit's pick, which the accepted architecture note leaves as it is, so **main must accept it as a departure** before SPAN and TABLE are built on it.
- **One criterion result needs main's eye:** neither of the two written criteria selects the rule by its letter. I chose it on the parts that tell the forms apart. The design says so.
- **The dropped second-byte test is cured** by one fact pcrec states; the kit does not change for it.
- **One owner question** is written, `pair-and-longer-compare`, and not asked.

## Dispositions of r277

| finding | done | where in the design |
|---|---|---|
| F1 | Row 6 does not apply where the forward scan is the attempt scan. The pattern is the row's negative test. Growth cells per row and per kind of scan: 672 pairs, 0 new growth; rev 2 grows on 26 of them, all by row 6. One sentence: SPAN avoids K199 and does not cure it | SPAN, the choice's table; Growth, by row and by kind of scan |
| F2 | Recorded as answered. Figures corrected: about 400 times on nothing but the byte, JSON 7 of 8 slower and x46, both halves' frequencies | Questions, Answered |
| F3 | Row 7 fires above 1.5 times the counted ratio. A class for one byte to a pair. Null cells by share. Rules for re-reads and repeats. Cells whose C differs in the stamp only are not timed. 47 files, each with an address and a sha256, all 32 languages among them. Named cells for the hybrid, JSON, the kept test and the pair. Drilled on 22 outcomes, the design's prediction first | Timing verdicts |
| F4 | (a) is history; "harmed" has its rule; averages, word length, "counts, not times" and the bench's other three pattern sets are stated | TABLE, What each does to ordinary text |
| F5 | Cured first; see "Losses by cause" | PAIR; SPAN, the kept test; the new question |
| F6 | One walker, two fallback policies. `req.c`'s tables take NONE, the new table LAST-ROW-UNTESTED. The restored-arm test moves into the row test. The fallback-row check lands in commit (a) | RM, Commit (a) |
| F7 | The row trace is a harness lever, `run-choice`. The guard's core test sets the engine to DFA with an empty machine and has two controls. S3677 has new text | RM, Tests and Sabotage rows |
| F8 | The four red checks and their cures are listed; `analyze/count.c` is named as product code to change | TABLE, Code item 5 and Reds |
| F9 | Reds, movers and digest re-read on (b). Sections not run are named, and a full `make test` and `make test-axes` is the first build step. Generator, identity rule, `HORS_MIN`, the wording of step 2, private use, mover list, spec list and the check's home are corrected | TABLE |
| F10 | test-memfn-deleg listed with its cure; `holds` says what it does not promise; the dead half of row 9 is gone; x3 is x9; spec texts, the switch's floor, `one-run` by name, the two fact edges and `pf_ask` are in | SPAN |

## Losses by cause

**1. One byte traded for a caseless pair.** Counts against no table, table (b), `-e utf8`.

| | today's rule | refuse a pair | price a pair at two |
|---|---|---|---|
| first draw, 440 words in 11 languages: slower / faster, mean | 158 / 100, x1.06 | 6 / 17, x0.95 | 53 / 52, x0.97 |
| first draw, 220 phrases | 54 / 90, x0.80 | 16 / 51, x0.79 | 31 / 84, x0.74 |
| second draw, 660 words and phrases | 207 / 200, x0.95 | not run | **80 / 146, x0.87** |
| English caseless phrases, utf8 | x0.20 | x1.00 | x0.20 |
| the same in byte mode, against today | | x5.4, 60 of 60 slower | x1.00 |
| byte-mode corpus patterns moved | | 23 | 15 (57 cells: 32 faster, 6 slower, worst x2.44) |

Criterion one asked that a form leave at most a tenth of today's unexplained losses. Refuse passed that and failed on English phrases; price left 44 of 94 and failed. That criterion counted a pair as one search.
Criterion two counts it as two. By it, today's rule leaves 6 unexplained and price 7, so its "a tenth" test says nothing and price does not pass it by the letter. A factor of 3 or 4 is 2% better on the mean, under the 5% bar written for it.

What is left with price, 80 of 660:

| cause | cells | worst | covered by the owner's yes |
|---|---:|---:|---|
| the pair is commoner in the text | 25 | x8.5 | yes |
| one byte to a commoner byte | 12 | x5.2 | yes |
| the pair is no commoner, but is when priced as two | 36 | x1.70 | **no** |
| old and new equally common | 5 | x1.72 | **no** |
| the pair is rarer even priced as two | 2 | x1.59 | **no**; cause not found |

**2. The second byte's test.** Cured by keeping it where it leads today. On `key=on ` and `key=` texts the loads are today's again. On 60 sampled patterns it costs x1.03 on English (worst x1.11) and x1.02 on JSON (worst x1.26), and saves x0.12 on key=value lines. No corpus pattern reaches it.

**3. The same byte, a longer compare.** Stays: x1.14 in byte mode, x1.27 in utf8, on a crafted near miss.

## What changed in the design

- RM rewritten to stand alone. PAIR is new. TABLE is (b) only, (a) as history. SPAN has new rows 6, 8 and 9, and the kept test.
- Departures from the architecture note, for main: the kit's pick (S8) changes; `req_pres_spans` (S6) states one member as required. Both sites are in the note's map.
- Order: RM, PAIR, SPAN, TABLE; the last two can swap.
- **For main to rule:** (1) accept PAIR and file its kit request; (2) a public switch for PAIR, which D195's text asks for since the change can be slower (I lean yes); (3) whether "price" stands as chosen.
- `docs/design/memfn/CLAUDE.md`: the design's line says rev 3.

## Checks run

- **Answers,** final prototype against libpcre2 at every start offset: 207 moved patterns, 204 compared, 999,732 cells, 0 differences; 3 refused by libpcre2.
- **Growth:** the grid above, 0 new.
- **Movers:** SPAN 44 in byte mode, 41 in utf8 with (b); rev 2 had 42 and 39. TABLE 898 of 5,756, and 890 with PAIR on both sides.
- **The owner's check for (b):** `ตลาด`, `日本語`, `Москва` search 0x94, 0x9E, 0xB0, with PAIR's price too.
- **Row witnesses:** each named SPAN witness was compiled and reached the row beside it, but for `denied` (one pattern), `no-rate` and the switch's own, which rev 2 checked.
- **Suites on (b)'s stand-in:** test-findings 1,566 fail lines, all four causes known; its §15 with the cure passes; pair check 11; test-rxtsource 1; test-registry green.
- **Suites with PAIR alone:** red run_prechecks (1), pair check (4), test-memfn-rows (a plant's anchor). Green: 15 others and both blinded listings, named in the design.
- **Suites on the final SPAN prototype:** red run_facts_checks (2), run_prechecks (2, one of them PAIR's), test-memfn-deleg (3), blinded listings (1 and 25). Green: run_dfa_stamps.
- **Timing table:** 22 outcomes, all eight rows reached, each as written beside it. Run on the counts it gives GO for SPAN in byte and in utf8.

**Not checked:**
- No time was measured. The noise of the timing protocol on the quiet box is unknown; its null limits are choices.
- RM's new texts were not built: the walker, the lever, the core test, S3677's planted line. No plant of any unit was built and no mech row was run.
- `analyze/count.c`'s change, the generator, the `include <default>` rule and the two new fact edges were not prototyped.
- test-corpus, test-vm, test-prefilter, test-axes and mech were not run on any prototype. test-search-pinned was stopped by the clock on PAIR.
- TABLE's verdict was not run through the timing table as one set with its 1,280 words; GO is read from its named cells and rev 2's population.
- The cost tables "Real files" and "Crafted texts" are rev 2's. The final prototype's own table stands beside them, on another list of everyday patterns.
- The Common Voice commit in the file table is D215 addendum 3's; I did not fetch it.

## STATE AT HANDOFF

OWED: none

- Branch lane/looklocdes3, committed. Nothing outside `docs/` changed. No run is going.
- Rulings file: empty at launch and at the last look, so no entry applied.
- All counting ended before 00:45.
- Scratch: `/var/tmp/pcrec-pcrec/scratch/looklocdes3/`; what the design cites is copied to the evidence directory.
- Next: main rules the three points above; RM to the owner for a build go; one critic re-checks SPAN, TABLE and PAIR; then the owner's question.
