# harness critic, r313 pairprice (code)

## Findings

All paths `docs/dev/lanes/pairprice_evidence/` unless said. My scratch: R/harness/{dry,cls,trace,lit,faults}.py. The dry run ran once through a wrapper that takes the pinned files from R/files (each held to cells3's length and hash) in place of `git archive`, with one worker. `--run` and `--count` were never run; nothing was timed.

**HARNESS-1. CONFIRMED. The addendum's question is already decided by the counts: the timing cannot give a plain GO.** Severity: design (process). Effort: none in code. Blast: landing order.
`--dry-run` prints `8 GO; OWNER 2 named cell(s) above x1.65`: `a[\18]b` on C source, counted x2.450, and `(ab|cd)e` on `e~`, counted x105.7 (drill of the named list at pair_timing.py `NAMED`). To read a plain GO the first would have to time below 0.67 of its count and the second below 0.016 of it. D221 addendum 1 says such a cell goes to the owner before landing. He has seen `x2.4 at worst` (D220 item 1), but the bar was set later (D221 add. 1). Proposal: ask him now, on the counts, so the run is not followed by a wait. `(?i)ab(?-i:c)` on English (counted x1.507) is the only other named cell near the bar: it needs a reading 1.10 times its count.

**HARNESS-2. CONFIRMED. A repeat destroys the earlier run's record.** Severity: maintenance (evidence). Effort: small. Blast: the script only.
pair_timing.py `main`: `raw = open(HERE + "/timing_raw.tsv", "w")`. The design allows two repeats after a run without a verdict, and then wants "the three null tables" sent to main; the null rows exist only in this file (timing.txt has their count, min and max). Run 2 truncates run 1's. It also truncates the file of a run that HAS a verdict, which "is never repeated": nothing refuses that. Proposal: one file per run, and refuse when a raw file with a verdict exists.

**HARNESS-3. CONFIRMED. The record does not say what was timed or how it was judged.** Severity: maintenance (evidence). Effort: small.
timing_raw.tsv holds no compiler commit or hash, no noise-rule result and no VERDICT; those are only in the temp root's timing.txt, and the commit in neither (the job never prints `PAIR_REF`'s resolved hash). A re-read cell keeps only its 27-pair ratio: the 9-pair reading that caused it is dropped. So the one place where a second reading replaces a first (row 4) leaves no trace of the first.

**HARNESS-4. CONFIRMED (code), effect SUSPECTED. counted.tsv is tied to the cell NAMES, not to the compiler.** Severity: maintenance. Effort: small.
`--run` voids only if the set of (kind, pattern, file) differs. The job builds `HEAD` of the checkout, by its own comment "the main tree once PAIR has landed", while the script and counts are read from the live tree. If a later commit changes a cell's C but not the cell list, row 7 and the "counted" column use old counts silently. Today they agree: I recounted 49 cells (all 9 named, 40 drawn) on the subject, worst relative difference 0.001. Would confirm: the same dry run on a commit that moves one cell. Proposal: store in counted.tsv a hash of each cell's two C texts, or of the set, and void on a mismatch.

**HARNESS-5. CONFIRMED. Three population cells time one executable against itself.** Severity: design, minor. Effort: small.
`(dog|cat|bird|fish)` on English, C source, web log: the C differs only in the `RX_REQ_RUN` stamp (`[62-6466][61696f][6772-74]` and `[636469][616f7273][64676874]`); the two executables are byte-identical (3 of 273 pairs). `strip` drops lines with "findings" only, as the design's sentence says ("differs in the findings stamp only is not timed"). They dilute row 6 slightly (3 of 264) and, being class `same` on real files, a noisy reading above 1.05 twice would read "4 STOP unexplained loss" on identical machine code. Proposal: count such cells as null cells, or leave them out.

**HARNESS-6. SUSPECTED. The noise rule cannot see two things that can give a false row 4.** Severity: design. Effort: small to report, the protocol itself is frozen.
(i) Null cells are the same executable twice; the judged cells are two executables. critics.md (kit, 2026-11-17) names this gap: a layout difference between builds is invisible. 109 cells can give row 4; 12 of them are counted within 0.1% of x1.000 (9 whose code differs), so for those a layout effect above 5% IS the STOP. (ii) All null cells (17 files x 3 = 51) are read before the first real cell, so noise that starts later is not seen. Would confirm: the raw file of a real run. Proposal, without touching the table: print, for a row 4 stop, whether the cell's count is within 1% of 1; and read one null per file at the end as a reported figure.

**HARNESS-7. CONFIRMED. `scanset` names the wrong set for 6 cells; no class moves today.** Severity: maintenance. Effort: one line. looklocdes3_evidence/pair.py `scanset`, last line, `[:1]`.
With `RX_REQ_RUN "none"` it takes the first `memchr` literal, so a two-byte search counts as its first byte. `(?:ab\b|ad\b)` and `ab|abc|ad` on three files, before = b and d: counted.tsv has O 0.954 / 0.881 / 0.850 (b alone), true 3.68 / 3.27 / 1.60. Recomputed, all six keep their class (new-dense or commoner) and all six gain. It is TABLE's and SPAN's helper too, where it could hide a `pair` or `rarer` cell.

**HARNESS-8. CONFIRMED. "The set the first search looks for" is not what the class uses, and by the letter the counts would give row 4.** Severity: doc (look_locate.md, "Timing verdicts"). Effort: one sentence.
I traced the first `memchr` each executable runs (546 runs). In 12 utf8 cells it is the needed-byte look, not the run's scan, which is what `scanset` reads. Read literally, `cs-phrase-10` (counted x1.199) looks first for 0xC3 on both sides, so it is `same`, on a real file, and loses: "4 STOP". By the run's scan it is new-dense (P/p to 0xC3, 2.28% to 5.07%), which explains the loss. The script's reading is the sensible one and is the one the design's own counts used; the sentence should say "the set the run's scan looks for, else the first search". The other 11 change no row by their counts.

**HARNESS-9. CONFIRMED. The counted ratios differ from the design's predicted column and nothing says why.** Severity: doc. Effort: one sentence.
`(ab|cd)e` C source 0.98 -> 0.921; `(?i)ab(?-i:c)` C source 1.29 -> 1.359; O and N of every English and C source cell in the second digit (8.96 -> 8.884, 0.05 -> 0.035 ...). Cause: the design counted `a_english` and `a_csource`, ASCII bytes only and cut at 256 KiB (pair.py `asc`), the script uses cells3's files whole (56,203 and 1,045,268 bytes). Stripping and cutting the pinned English gives the design's 8.96 / 8.75 / 1.02 / 3.38 / 1.50 exactly; C source comes close (7.20 / 7.07 / 1.12 / 3.01), so its source text was another revision as well. Row 7's limit for `(?i)ab(?-i:c)` on C source is therefore x2.04, not x1.94. The other named ratios agree to 0.01 (`a[\18]b` 2.44 -> 2.450).

**HARNESS-10. CONFIRMED. The table has no row for a reading far BELOW its count.** Severity: design, minor. Effort: one printed line.
The after side's times halved (every ratio x0.5) gives `8 GO; OWNER 1`. Swapped sides, a halved before side and an equal pair are all caught (below). Both sides share one driver, so I know no way this happens today. Proposal: print the median of timed over counted beside the verdict; no new row.

**HARNESS-11. CONFIRMED. The job's quiet gate is asked once, before the build.** Severity: maintenance, minor. pair_timing_job.sh `--ready`.
load1 < 2 and no watched application, then `make -j4` and about 2 minutes of compiles, then the timing. Nothing looks again at the start or end of the timing, and with HARNESS-6 (ii) a loader that arrives during the cells shows nowhere. Proposal: print `loadshame --present` and the load before and after the timing.

### Each verdict row against the known counts

| row | already decided? |
|---|---|
| 1 answer differs | yes, on this compiler: 0 of 273 differ in the dry run (one find-all, match count and hash of the whole-match spans; captures are not covered) |
| 2 noise | open |
| 3 class missing | yes, cannot fire: every kind and both dense classes are present |
| 4 unexplained loss | open; no cell by count. 109 cells can fire it, 12 of them counted at x1.00, next `tr-phrase-4` x0.961 and `(ab|cd)e` English x0.957 |
| 5 old-dense gain | in effect yes: the one old-dense cell is counted x0.0029, the bar is x0.2 |
| 6 population mean | in effect yes: counted x0.751 over 264 cells, the bar is x0.95 |
| 7 above 1.5 times the count | open |
| 8 GO | only with "OWNER 2" beside it (HARNESS-1) |

No outcome I constructed reads a plain GO where the design or the addendum says stop or ask, except HARNESS-10's direction, on which both are silent. The likelier harm of noise is a false row 4 STOP; it can also hide a small real loss, which the noise rule bounds.

## PROBED-AND-HELD

- **End to end.** Named `a[\18]b` on C source, population `cs-word-8`, null: before = `--memfn=no-pair-price`, after = default, one binary, `--features all -p rx`, KEEP on both sides; utf8 cells add `-e utf8 --analysis u8flat` to both sides; gcc -O2; the same driver text. The timer starts after one untimed pass and covers R find-all passes over the whole file, no file read and no process start. Null cells run the after executable on both sides through the same reader.
- **Table (b).** u8flat.txt is byte-identical to the file the design's counts used; continuation bytes 4,895 ppm, as the design says.
- **Cell set.** 708 asked = 9 named + 660 + 13 x 3; 273 move (9, 225 utf8, 39 byte). 225 and 39 are the design's numbers; means x0.761 and x0.695 against its x0.76 and x0.68; slower 60 and 6, both equal. The population hash matched. The 13 movers are the design's list; STATUS's 16 add three patterns of the branch's own tests.
- **Counts.** 49 cells recounted, worst relative difference 0.001. Every class in counted.tsv is what `klass` gives for the dry run's shares.
- **Class against execution.** First search traced on all 546 sides: 528 agree with `scanset`; the 18 others are HARNESS-8's look (15 sides) and one class walk with no `memchr` (3 sides).
- **Drill.** verdict3's 22 and the script's 13 outcomes: wrong none. Read by me: the x1.65 bar is strict, applies to named cells only (crafted ones too), is added to rows 7 and 8 and not to a STOP.
- **Planted faults, on the 273 counted cells through `judge`:** counts 8 + OWNER 2; every ratio 1.0 -> row 5; sides swapped in the reader -> row 4; before side halved -> row 4; all x1.05 to x1.49 -> row 4; gains shrunk to the power 0.3 to 0.9 -> row 8 + OWNER; crafted cell at x158 -> 8 + OWNER, at x159 -> row 7 + OWNER; `(?i)ab(?-i:c)` at x1.60 -> OWNER 2, x1.66 -> OWNER 3; one population cell at 1.5 times its count -> 8, as the rule says; null rule failed -> row 2.
- **A cell that gives up.** Read, not run: the driver exits 3, the reader raises, the script ends with no VERDICT line and the job with rc 1. It cannot read GO, but the message is a traceback and not "a search gave up". By count no cell gives up.
- **Re-reads.** Read, not run: 1.02 to 1.08 or a would-be row 4, once, 27 pairs, second reading stands; as the design.
- **Job.** Dry run: rc 0, five declarations. It builds from `git archive` of a commit, not from the working tree. No VERDICT line -> rc 1. Any verdict, a STOP included, -> rc 0; the declaration says the manager reads it, not the rc.
- Longest pool: 273 cells x 2 executables; longest text 1,048,576 bytes.

Compiles: 2 patterns x 2 by hand, plus the one permitted dry run.

## End
CRITIC COMPLETE
