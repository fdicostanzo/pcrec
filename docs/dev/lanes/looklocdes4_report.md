# looklocdes4: one cure for the dropped early test, and rev 4 of the search-choice design

Lane looklocdes4 (opus), 2026-12-22, from 01:42. Design only. Subject: `docs/design/memfn/look_locate.md` rev 4. Evidence: `docs/dev/lanes/looklocdes4_evidence/`. All figures are instruction counts, not times.

## Summary

- **One cure serves all four patterns, and SPAN's other witnesses.** It is a new unit, KEEP: the needed byte that the search would pick is always tested, unless the start scan's own byte or the needed run already implies it.
- **The premise did not hold as written:** the four do not lose the test by the same line. Three places drop it (P2's density line, P2's identity line, P3 with P4). They share one wrong question: they compare two byte rates where they should ask whether the byte is tested elsewhere. I went on, because one rule replaces the question in all three.
- **The brief's own wording of the cure helps one of the four.** In the other three the dropped byte is rated commoner than the scan's, not rarer.
- **K199 is not closed by it.** Its own text becomes linear. One `d` at the end of the text makes the attempt scan quadratic again. The fix shape in K199's entry has the same hole.
- **SPAN's kept test is deleted**, and so is pcrec's copy of the kit's "findable" rule.
- **KEEP must land after the K192 fix.** Without that fix an earlier form of it made two utf8 patterns quadratic.
- **The price is small, and not zero:** x1.005 on real files for the 29 corpus patterns it moves in byte mode, about x1.10 on texts that match every few bytes, x1.20 at worst there.
- The owner's question is final text, with KEEP's price as a third point.

## Dispositions of r278

| finding | critic ids | done | where in the design |
|---|---|---|---|
| F1 | SPAN-1 | Cured by KEEP on every row; the kept test is gone. Over 2,340 generated lookbehinds KEEP gives the round's own fixed C wherever that fix applied (408 in byte, 360 in utf8), and keeps a test in 136 and 119 more | KEEP; SPAN, the needed byte's test |
| F2 | SPAN-2, PAIR-7 | Row 8 asks pcrec's own pick; the private copy is dropped. 0 corpus patterns change; 9 of 144 generated ones do, x1.06 in the mean, x1.14 at worst, named in the question | SPAN, row 8 |
| F3 | READY-5 | PAIR's losses and go are the owner's: header, order and question say so | PAIR; Order; Question |
| F4 | READY-2 | Named cells; population with table (b) by `--analysis` on both sides, plus the 13 byte-mode movers. The x1.07 cell is `(?i)belasısın`; with KEEP on both sides its C does not move. The verdict table on the counts gives GO | Timing verdicts, Named cells, PAIR |
| F5 | READY-1, READY-6, PAIR-6 | The round's corrected text, with the `(?i:t)e +y` sentence and the "cured" remark removed and point 3 added | Question |
| F6 | PAIR-1, 3, 4, 5 | 13 and 12 movers; what the price means from three bytes up; a plant for each site; S458, S461, S1097; findings.md §4, tuning.md §2.27 and §2.28; the ranking text in memfn.h | PAIR |
| F7 | READY-3, READY-4 | run_size_term.sh is a red with its cure; other words when the switch silenced the named bundle; the new note under `-e byte` | TABLE, Code item 3, Reds, Spec hunks |
| F8 | READY-7, 8, 9 | The prior's log and its first row; floors for byte too; what `--check`, `--merge` and the renderer do with two blocks; the `description` line; x12 and x46 both stated; the wording on the pattern rule | TABLE; Registering; Answered; Non-goals |
| F9 | SPAN-3, 4, 5 | The recorded byte and the mixed needs no longer exist, so 3 and 4 need no text. A D191 addendum is listed | SPAN |
| F10 | PAIR-2 | Cured by KEEP, which lands before PAIR: 17.0 instructions a byte becomes 0.09 | KEEP; PAIR |
| F11 | - | Noted by the review; nothing here | - |

"What each go briefing must list" is in the order section, with KEEP's own line added. PAIR's price of 2 stands as main accepted it; its switch is `--memfn=no-pair-price`, and the text says how pcrec's estimate reads it.

## The general cure

**Site.** The kit's presence pick (S8 in the architecture note) and the start table's PRESENCE slot, which the note does not map. **It is a departure** and needs main's word. pcrec states nothing new; the kit chooses (D146, D157). One kit row, one pcrec row, one switch `--memfn=no-lone-byte`, no new stamp value, no abi step.

**The criterion was written at 01:44, before any count** (`cure_rule.txt`). What came after it, in order:

| form | result |
|---|---|
| A, the brief's words | cures one of four |
| C, the rule | answers, cure and SPAN hold; the price fails (21% of cells slower, x9.1 at worst), because the test carried unit 4's context |
| M, the same for the rarest byte nothing implies | 28 to 41 corpus patterns refused by an internal check |
| B, C with a bare test. Thought of after C's counts | passes all but dense matches: x1.107 and x1.128, bar x1.10 |
| **G**, B without searching the proven run again. Thought of after B's counts | chosen; its dense bar was judged on a fresh draw |

G against the bars, which did not move:

| bar | result |
|---|---|
| 1 answers | 0 differences: 114 corpus movers, 383,953 cells; 240 generated, 666,520 cells |
| 2 growth | 0 new on 1,616 texts, 74 of the generated patterns on the attempt scan; K199's own text linear |
| 3 the four patterns, K199 | each equal to the build with the test kept |
| 4 real files | byte x1.005 raw, x0.997 when a loss under 0.05 instructions a byte counts as even; utf8 x0.94; slower cells 2.0%, 0.2%, 1.8%; worst x1.26. **The JSON file passes on one reading only:** raw x1.023 and x1.027 against x1.02, and x1.008 and x1.010 by the "counts as even" sentence, whose wording can be read both ways. The mean over all byte files, bar x1.00, depends on the same reading |
| 5 dense matches | x1.076 and x1.0995 in byte, x1.088 and x1.073 in utf8; worst x1.20. The second figure is just under the bar |
| 6 SPAN without its kept test | reads as with the round's fix |

If main reads bar 4 the strict way, KEEP fails it twice: by 0.003 to 0.007 on the JSON file, which one pattern, `(?<=\x00\xff)z`, decides, and by 0.005 on the mean over all byte-mode files (x1.005, bar x1.00). I judge that no reason to refuse it, but it is main's to say.

**A constraint found on the way.** "The test stands alone, hand no start over" has to be a row of the start table. My first prototype asked the kit again from the handoff's rule, and the trace build aborted. As a row it gives the same C on all 6,262 corpus patterns in three settings.

## Losses by cause

| cause | who | size | covered by the owner's yes |
|---|---|---|---|
| the new byte is commoner in the text | SPAN, TABLE, PAIR | x8.5 at worst on the 660 searches; about x400 on text of only that byte; x46 on JSON | yes |
| a letter in both cases, priced as two | PAIR with TABLE | 36 of 660, x1.7 at worst | no: point 1 |
| the same byte, a longer compare | SPAN, PAIR with TABLE | x1.14; x1.27 in utf8; 5 of 660, x1.7 at worst; `[=:] ` lookbehinds x1.14 | no: point 2 |
| no cause found | PAIR with TABLE | 2 of 660, x1.6 at worst | no: stated in point 1 |
| one more look for a byte before each search | KEEP | 27 to 40 instructions a match | no: point 3 |

The 660 searches read the same with KEEP on: 207 slower and 200 faster with the table alone, 80 and 146 with the price.

## What changed in the design

- New unit KEEP, complete for its builder. PAIR, TABLE and SPAN follow r278. RM is untouched; it is being built.
- SPAN lost its kept test, the recorded byte, the mixed needs and the findable copy.
- KEEP has a timing verdict table of its own, since it is not a speed-up. PAIR has named cells.
- **Landing order:** RM; the K192 fix; KEEP; PAIR; SPAN; TABLE. RM can land at any time before SPAN. SPAN and TABLE can swap.
- **For main to rule:** (1) KEEP as a departure, with bar 4's reading; (2) whether the ranking text in memfn.h is a step of the kit's interface number (I lean no); (3) K199's own fix: its entry's shape and KEEP each cure a part, and neither cures a text that holds the needed byte at its end.
- `docs/design/memfn/CLAUDE.md`: the design's line says rev 4.

## Checks run

- **Suites on KEEP's prototype.** Red: run_prechecks 1, run_encoding_checks 2, test-memfn-finder 2 new lines, test-cand-oracle 1 (the new row has no witness yet). Each has its cure in the design. test-memfn-finder's hit count and test-memfn-rows are red without KEEP too.
- **Green:** test-memfn-deleg, -stamps, -rank, -forms, run_facts_checks, run_offset_skip, run_landmark_walk, run_startset_checks, run_dfa_stamps, test-fallback-table, test-registry, test-rxtsource, both blinded listings.
- **Later units counted again with KEEP on both sides:** PAIR 13 and 12 movers, SPAN 44 and 41, TABLE 902 (890 without KEEP). PAIR through the verdict table: GO.
- **SPAN's cost** on seven files again, 0 answers differ.

**Not checked:**

- No time was measured.
- KEEP's row as the design words it, one row asked per span, was not built. The prototype gets the same choice with a flag. The builder's first step is to compare the two.
- Row 8 without the findable copy was compared on the corpus and 148 lookbehinds only; SPAN's other counts were made with the copy in.
- `mf_opt_denied`, the two new switches, and every plant: not built. No sabotage row was run; that S458 and S1097 go silent is read, not seen.
- run_size_term.sh was read by the review, not run here. test-lookaround was cut at 420 s, on the build without KEEP too. test-corpus, test-vm, test-axes and mech ran on no prototype.
- KEEP's timing table was not drilled. No witness is known for PAIR's `kit_run_decide` plant.
- The random-bytes line of SPAN's cost table is rev 3's.

**A mistake of mine, for the record.** I once ran `scripts/entry`, a Python file, with `bash`, in the main tree. Its text created one empty file, `NEW`, at the main tree's root. I looked at `git status`, listed the file, and removed it by its literal path; the status was clean afterwards. I also wrote one scratch file outside my lane's directory, inside the temp root, and removed it.

## STATE AT HANDOFF

OWED: none

- Branch lane/looklocdes4, committed. Nothing outside `docs/` changed. No run is going.
- Rulings file: empty at launch and at every look, so no entry applied.
- Scratch: `/var/tmp/pcrec-pcrec/scratch/looklocdes4/`; what the design cites is copied to the evidence directory.
- Next: main rules the three points; the owner gets the question once; KEEP's go waits on the K192 fix.
