# r71time: the reading rule for R-71's hinted rotated walk (FROZEN 2026-12-31T22:17, RE-FROZEN 2026-12-31T23:12 by the kit manager, R-4: the gcc gate's reader alone)

Written 2026-12-31 by lane r71, which built the lever and the job (rulings `r71_rulings.md`, R-0: main's GO on R-71);
review r451's ruled findings applied by lane r71fix (R-1). No
time of any arm on any pattern below has been read by anyone. SEEN before it: R-70's night (its 32 gcc LOSS cells on 21
rows, r70why_report.md), r70why's hand timing of exp1 on 5 rows (cause.md section 4), and r71c's compile-only census of
exp1 over R-70's 556 rows (r71c_report.md). The form was CHOSEN on those 556 rows; the 128 fresh rows below were drawn
after the form's commit and are judged by themselves as well (R-0 item 2). This rule is R-70's frozen rule
(`r70time_rule.md`, FROZEN 2026-12-31T17:36) with its bars, marks, noise, VOID, STOP and precedence WORD FOR WORD, no
softening (R-0 item 1); what differs is named under "What differs from R-70's rule". A failed mark is a verdict. The
freeze commit writes FROZEN on the first line and pins this file's sha256, `pop.tsv`'s and the freeze time in both jobs
(`RULE_SHA`, `POP_SHA`, `NOT_BEFORE`); nothing changes after a time is read. The job's FROZEN test is a whole token on the
first line: it holds `FROZEN` and none of `NOT`, `DRAFT`, `UNFROZEN` as a token (review r444 TIMING-10), so the freeze
REWRITES the first line (e.g. `... (FROZEN 2027-01-01THH:MM, the manager)`).

## Under test
The kit's R-71 LEVER (`lane/memfn-r71`): `--memfn=walk-rotated` (memfn/src/options.def, a `pair` row OFF by default)
writes the DELEG_LMHIT site's byte loop `if (__builtin_expect(C, 1)) do lo++; while (C);` (exp1: r70why's tcheck.py
VARIANTS['exp1'], read by r71c; tuning.md §2.66), against the DEFAULT, the text before R-70 byte for byte (`while (C)
lo++;`; lane r71's identity sweep against R-70's parent 190e82816, `r71_evidence/`). R-70's form (the rotation without the
hint) is NOT timed again (R-0 item 3). **gcc 15.2 -O2 on the Linux dev box (x86) decides.** clang 21 -O2 on the same box
is timed and REPORTED (each of its losses listed), never judged. The Mac is directional and not run by this rule.

## The kit's prediction (written before the freeze, R-0 item 1)
From r71c's census (x86 gcc 15.2, exp1 over R-70's 556 rows, `r71c_evidence/linux/census_read.txt`): exp1 walks at one
taken jump a byte on all 556 rows; its STOP falls through on 209 rows and is ONE taken `jne` to the hit path on **347**
(`r71c_evidence/linux/gcc_exp1_taken_ids.txt`), where exp1 - B is +1 jump on an empty walk, 0 at one byte and negative
from two bytes on. So the kit PREDICTS, for gcc:
1. **Losses, if any, fall only on the entry-heavy `dense` and `shdense` cells** (walks of 0 to 3 bytes, 0.25-0.29 entries a
   byte, r70why finding 3) **of the taken-stop rows**; 272 of the 347 have words and so those texts (the other 75 have no
   `dense`/`shdense`). No loss on `prose log source records none shfox shmix`, and none on the 209 fall-through rows.
2. **The rows named as the likeliest losers** are the 12 of R-70's 21 night-loser rows that still stop taken under exp1:
   `Ff7b6ad8634 M11625008f3 M131b132db4 M17bc6e42cf M22fe143c0f M341144fab5 M4b37bd020a M83343ce7be Mb2d34219de Md120851a77
   Md979c74bec Me47070469d`, first among them **M131b132db4 dense** (hand-timed under exp1 at +0.37 of its +1.08 cycles a
   byte, r70why cause.md section 4) and **M341144fab5 / M83343ce7be dense** (losses at equal jump counts, not explained by
   the jumps, r70why finding 1).
3. **The 9 night losers that fall through under exp1** (`F4084ab1910 F75de44b8e0 Fa190e9e742 Fbd6dcf72ca M4510456333
   M5424f22326 M84afe98c2a M9d928b2e52 Md05ed32ade`) do NOT lose (r70why measured the loss gone on 4 of them).
4. **The fresh 128** lose, if at all, on the same shape: `dense`/`shdense` cells of fresh rows whose exp1 stop is taken
   (not censused: no fresh row is named).
5. **clang** (reported only): the entry-heavy cells may show exp1's empty-walk cost (+1 jump against B on 547 of 556 rows,
   r71c (b)); the short-subject call path is B's again (r71c (b): exp1 - B median -2 instructions), so R-70's clang
   short-subject losses are predicted gone.
A prediction is not a bar: the verdict is the marks below, whatever the prediction says.

## Population (frozen by hash)
`r71_evidence/time/pop.tsv` (`r71t.py units`), **684 rows**, one row a (pattern, arm), columns `id src set enc icase fill
words also pattern_esc`; sha256 `b981fead85c3b3a865ae2b06bffecc88251ea992e1ea3a1fad180fe34ffce1a9` (pinned in the jobs at the freeze).

| src | rows | what |
|---|---:|---|
| `14`, `fresh`, `fresh_i`, `corpus:<arm>` | 556 | R-70's frozen `r70_evidence/time/pop.tsv` VERBATIM (sha256 `8d1a30129ffb6f0513f900e6b2b8bd1972e565a789a86fe669785bd8613cbc1b`; its fill and words are R-70's; `r71t.py units` refuses another file) |
| `fresh71` | 64 | `r71_evidence/gen_pop71.py`, seed `71_2026_12_31`, R-70's grammar and flag set (default / -i / utf8 / groups off) imported from `r70_evidence/gen_pop.py` (`r71_evidence/fresh71.tsv`) |
| `fresh71_i` | 64 | `gen_pop71.py ... i`, seed `71_2026_12_31 + 1`, R-70's -i flag set (byte and utf8, groups on and off) (`r71_evidence/fresh71_i.tsv`) |

**THE DRAW** (R-0 item 2): made AFTER the form's commit `a90c5c60c`, by the committed script `gen_pop71.py` at the draw
commit `270c497a5` (REPO = a checkout at that commit), seeds `7120261231` (`71_2026_12_31`, 144 draws) and `7120261232` (`+ 1`, 168 draws); `fresh71.tsv` sha256
`bccfd2178673e16a490c5598c732695bad61325793c2e5a5a6949d98147a81eb`, `fresh71_i.tsv` sha256 `fb617289dfd91f397892cd0e9adee48d0a8728a5d95a9aadc900549be75ec80e`. A fresh row is kept only where the lever's build emits the LMHIT
exp1 loop once and the default equals it with the plain loop, and its pattern is in no tracked file AT THE DRAW COMMIT
(R-70's 556 rows are tracked there, so none repeats). As for R-70, the fresh rows are KEPT AS PINNED, never re-drawn
(re-run at a later commit the script draws a different set: the draw's own output is tracked after it). Every row is
judged; the verdict counts by `src`, and the fresh 128 by themselves (below). **No row leaves the list and no cell is
excluded after any time is read.** Cells: 684 rows x the texts each row has (`none` and `dense`/`shdense` are missing
where a pattern has no fill or no words: 127 rows have no words, 1 of them fresh, none lacks a fill), **5,902 cells a leg**, 1,150 of them on the fresh rows.

## Arms
- **ta (B)**: the job's pcrec at its DEFAULT (no `--memfn` option: the text before R-70, the identity sweep proved it).
- **tn (E)**: the same pcrec with `--memfn=walk-rotated` (exp1, the lever).
- **tb (B2)**: B again, its own copy of every timed function (the null; loopstep's twin).
One pcrec binary for all arms, so nothing but the one line differs.

## Before the timing (in the job, per row; no time is read)
`r71t.py build`: E holds the exp1 walk line exactly once, and E with it written back plain equals B byte for byte
(`census` in args.json); every arm's answers against libpcre2 on every text (the driver's `check`, every group; a BAD is a
STOP). **R-70's pre-job checks, restored (review r451 RULE-4, ruled R-1), run IN THE JOB on every one of the 684 rows,
before `build`** (`pre71.sh`, into `<leg>/pre/`, one line `pre CC COMPLETE rows 684 answers-fail A jumps-off J gated G
verdict ok|FAIL`): B's and E's answers equal under the leg's compiler with guard pages and every subject of 0 to 3
tokens (`answers71.sh`: R-70's `answers.sh` with R-71's arms, R-70's `ans.c`); and the static count (`jumps71.sh`: R-70's
`jumpsall.sh` with R-71's arms; the GATED figure is r71c's `walkstop.py`, R-70's `jumps.py` RECORDED beside it, item 11
below) gives E one taken jump a byte, GATED on the gcc leg (R-70's report:
"gcc `new` must read 1.00 on every row") and RECORDED on clang (jumps.py cannot read clang x86's exp1 code on every row:
on the Mac it gives `?` on 53 of the 128 fresh rows, `branch je before a test of the probed value`). A FAIL stops the
leg before `build`, and the reader reads `pre/pre.txt` first (a STOP naming it). Before the job (the lane, the Mac):
the same pre-checks over the 128 fresh rows on gcc-16 arm64 and clang x86-64 (`r71fix_evidence/pre_fresh.mac.txt`:
answers-fail 0, gcc-16 E 1.00 on 128 of 128), the job's own pre-checks over all 684 rows on gcc-16 and clang arm64
(answers-fail 0 on both; E 1.00 on 684 of 684 on both), and the job's build over all 684 rows on gcc-16 and clang (census and
answers, 0 not-ok; `r71fix_evidence/build.mac.txt`). A row that fails is a STOP and a finding to the kit and main; the
list does not change.

## Texts
Natural (find-all, the first 128 KB): `prose log source records`, made by r67list's `texts3.py` at its pinned commit
`dec1063a3` (the same bytes on every box: its `texts3.sha256`). Made per row (loopstep's makers): `none` 4 KB of the row's
fill (one search); `dense` 4 KB of its words, fill between (find-all); `shfox` (loopstep's fox words), `shmix` (texts3's
`short`, 4 KB), `shdense` (`dense`): subjects of 8 to 40 bytes, find-all in each. Words: up to 8 distinct matches found by
libpcre2 in the natural texts, else in seeded random strings (`r71t.py fill_words`, R-70's). A text a row cannot have is
missing and is not replaced. `shared.txt` names each text's sha256.

## Figure
Cycles a byte of text (the driver's median of 5 rounds a placement over the text's bytes). Core 6, one process at a time;
every program holds all three arms; 16 code placements (loopstep's padding); a figure is the median over the 16. A layout
during which thread 14 was over 10 % busy is run again, three times at most, then that layout is VOID (the leg STOPs).

**Each arm is called DIRECTLY.** The driver (loopstep's `drv2.c`, capnight's `drv.c` patched) gives every arm its own copy
of each timed loop and calls it with a direct call, never through one indirect call: capnight's `drv.c` favoured the first
arm by up to 3 cycles a call on short subjects (loopstep's first run, VOID for it). ta and tb are two identical arms in
every program, so the null below is the check that the driver does not favour one.

## Noise, a loss
A cell is (row, text, leg). Every figure the reader compares is a median ROUNDED TO 3 DECIMALS (the printed precision)
and compared in whole thousandths (review r444 TIMING-8): a difference exactly at 0.10 or exactly at 5 % is not "more
than" it. **Noise** of a cell: the largest difference between the medians of B and B2 over the four groups of placements
(group = placement x 4 div the placement count: placements 0-3, 4-7, 8-11, 12-15; by index, never by position).
**LOSS** (R-70's DONE WHEN, LITERALLY; review r444 TIMING-5, ruled by the kit and agreed by main, R-70's R-10; R-71 R-0 item 1:
word for word, no softening for the empty walk or for dense): E minus B is over that cell's own noise AND over 0.10
cycles a byte AND over 5 % of B. There is NO placement-group clause (loopstep's "3 of 4 groups" is not added): the listing
gives `groups k/4`, the groups whose medians meet the 0.10 and 5 % bars, and a loss held in fewer than 3 names
`suspected placement` as its cause to be read (D233); it is a LOSS all the same.
**GAIN**: the same the other way. **UNDECIDED**: over 0.10 and 5 % but within the noise.

## Marks
1. **gcc: no cell loses**: "no cell loses more than its program's own noise AND 0.10 cycles a byte AND 5 % on gcc", over
   all 684 rows and every judged text. One loss on gcc (on a text that is not VOID) is a FAIL.
2. **clang: the losses listed** (R-0 item 3): every clang cell that meets the LOSS bars is listed; clang decides nothing.
3. **The fresh rows by themselves** (R-0 item 2): the 128 rows of src `fresh71` and `fresh71_i` are judged again ALONE by
   marks 1 and 2 and the VOID rule below (their own VOID, over their own cells), on their own `COUNT <leg> FRESH` and
   `VERDICT r71 <leg> FRESH` lines and the line `VERDICT r71 FRESH FINAL`. VOID is computed PER POPULATION, so a text
   can be VOID over the 684 rows and not over the 128: a fresh-row loss on that text is `on a VOID text` in the whole
   leg and a FAIL on the FRESH line. **The FRESH line can ADD a FAIL or a VOID the whole leg lacks; it never lifts one**
   (review r451 RULE-1). The closing line reads both lines of every leg (below).
Every LOSS, `placement` and UNDECIDED cell, on each leg, is listed with B's, B2's and E's figures, the noise and the four
groups' medians; each leg prints its counts. A loss goes to the owner only with its cause read from the emitted machine
code (D233).

## Completeness (review r444 TIMING-4)
The reader reads completeness from the EXPECTED key set, never from the keys present: every row of `pop.tsv` x the texts
that row has BY ITS pop.tsv COLUMNS (`prose log source records shfox shmix` always; `none` where `fill` is not `-`;
`dense` and `shdense` where `words` is not `-`) x the arms ta, tb, tn x the 16 placements. A missing row, a missing key, a
row or key outside that set, a duplicate key, or a leg that ran another placement count is a STOP naming it. A population
with no fresh row is a STOP (the FRESH line).

## VOID, STOP and their order
- **VOID (a text on a leg):** the 95th percentile over its cells of |log(B2/B)| over log 1.03. VOID is not FAIL. A VOID
  leg (gcc or clang) is run ONCE more, unchanged; the first file is not pooled. VOID again goes to main.
- **STOP:** a pre-check that fails or is missing (`<leg>/pre/pre.txt`, read first); a census failure or a BAD answer (the leg's `build`, named as such even though the job stops before `time`); a
  VOID layout or a crashed program; the rule not FROZEN, its sha or the population's not the pinned one, or R71T_STUB set
  (the job refuses to start); an incomplete leg (above); a leg dir with no times; legs whose shared fields differ, which
  STOPs EVERY leg whatever the order they are named in; not exactly one gcc leg and one clang leg; the reader's selftest
  failing. A STOP line names its cause.
- **PRECEDENCE (review r444 TIMING-6, the kit's ruling): STOP > FAIL > VOID > HOLDS**, on each leg and on the closing
  line. FAIL is a LOSS on a text that is NOT VOID: such a FAIL stands although another text is VOID, and it is never
  re-run. A loss on a VOID text is listed (`on a VOID text`) and that text is VOID, not a FAIL.
- **BOTH LEGS (review r444 TIMING-7):** HOLDS needs both legs read and the clang losses listed. The closing line is
  `VERDICT r71 FINAL HOLDS | FAILS <n> | VOID <leg>:<texts>.. | STOP <why>`: STOP if any leg STOPs; else gcc's FAILS;
  else VOID if either leg has a VOID text (that leg is re-run once); else HOLDS. clang decides nothing else. R-71 adds
  (mark 3; review r451 RULE-1, RULE-2): the closing line reads each leg's whole line AND its FRESH line. STOP if any
  leg or any FRESH line STOPs; else **FAILS <n> if gcc's whole line OR gcc's FRESH line FAILS** (n: the distinct gcc
  cells that fail on either line; a failed mark is a verdict, and a whole-leg VOID does not mask it); else VOID
  naming, per leg, **every text VOID on its whole line or its FRESH line** (`VOID gcc:prose,shfox clang:source`; each
  leg named is re-run once); else HOLDS, which needs `VERDICT r71 FRESH FINAL HOLDS` as well.

## What the outcomes do
FINAL HOLDS (marks 1 and 3, no VOID, both legs read): the kit may flip the default to exp1 (its own ruled event: the
default flip moves the (B) FILEPIN, the pins and the spec, and `no-walk-rotated` becomes a moving deny again). gcc FAILS:
the default stays the text before R-70, the lever stays or is removed (the kit's choice), and the losses go to main with
their cause. Different matches in any arm fail it, whatever the times.

## The job (built; `r71_evidence/time/`)
- **One queue job per leg, each a LITERAL file** (review r444 TIMING-3), named as the queue takes them (R-0 item 5):
  `110-main-r71time-gcc.job` and `111-main-r71time-clang.job`, DERIVED from R-70's `r70time-gcc.job` /
  `r70time-clang.job` (diff them: the names, the tree, the paths, R71T_STUB, the pre-checks line, `expect parts=3`, `est 1700`), two real files that differ in
  their first header line and the `LEG=` line only. boxqueue runs a COPY (`$Q/.incoming/NAME.PID` for the add-time
  `--dry-run`, `$Q/running/NAME/job` for the run), so nothing comes from `$0` or the environment: the tree
  `T=/home/pcrec/projects/pcrec/worktrees/r71` (main creates it at the frozen sha and confirms it at the freeze), the out
  dir `O=/var/tmp/pcrec-pcrec/scratch/r71time` and the compiler are literals. The pin slots `RULE_SHA`, `POP_SHA` and
  `NOT_BEFORE` read `PINNED-AT-FREEZE` until the freeze commit fills them. Each runs on the Linux dev box, `boxqueue:
  not-before` the FREEZE time (R-70's R-6, which lifts the hold for this night, and R-71 R-0 item 5: no window), quiet-gated (`--ready`), gcc first, each into `O/<leg>/`. A leg is
  `pre71.sh T/build/pcrec pop.tsv O/<leg>/pre CC`, then `r71t.py build O CC 16`, then `r71t.py time O CC 16`. `--smoke` (read by no queue) prints every path and tool the leg
  reads, without the freeze checks.
- **The copy proof** (TIMING-3, under a minute, reads no clock and no figure, runs no program):
  `bash T/docs/dev/lanes/r71_evidence/time/copyrun.sh DIR` copies each job where boxqueue puts it and runs it from
  `$Q/.work`: `--smoke` finds everything, `--dry-run` refuses for the freeze only, a freeze SIMULATED in the copy prints
  the declarations, and on Linux the REAL `boxqueue add --no-start` into a scratch queue accepts each copy (boxqueue is
  Linux-only: on the Mac that stage prints SKIP); then the FROZEN token test. `copyrun: PASS` (Mac: `copyrun.mac.txt`).
- **Build of T on Linux**: `scripts/boxlock run -- make -C /home/pcrec/projects/pcrec/worktrees/r71 -j16` (plain `gcc`,
  GNU gcc 15.2), then the copy proof.
- **The pre-checks** `pre71.sh` (above, "Before the timing"): `answers71.sh` and `jumps71.sh` are R-70's
  `answers.sh` and `jumpsall.sh` with R-71's arms (`diff` them), reading R-70's `ans.c` and `jumps.py` in place.
- **The writer** `r71t.py` is R-70's `r70t.py` with R-71's arms (B at the default, E the lever), its census regex (the
  exp1 line), its population (`units`: R-70's pop.tsv verbatim plus the fresh rows) and `R71T_STUB`; the driver, texts,
  placements and timed path are R-70's unchanged (`diff` the two files).
- **The reader**: `r71t_read.py LEGDIR LEGDIR` prints per leg the listing, `COUNT`, `VERDICT r71 <leg> HOLDS | FAILS <n> |
  VOID <texts> | STOP <why>`, then per leg `COUNT <leg> FRESH ...` and `VERDICT r71 <leg> FRESH ...`, the line
  `VERDICT r71 FRESH FINAL ...`, then ONE closing line `VERDICT r71 FINAL ...` (above); exit 0 only on FINAL HOLDS. It is
  R-70's `r70t_read.py` (the VERDICT line format kept, tagged r71) plus mark 3.
- **Its selftest is built with the REAL writer** (the r429 JOB-1 lesson; review r444 TIMING-9): `r71t_read.py --selftest
  DIR` runs `r71t.py build` over THREE rows (`[0-9]*aa[bc]`, every text; R-70's groups-off -i row with no words; the first
  fresh71 row) for both compilers, then the real timed path (`stubtime`) per case with R71T_STUB's figures PER (arm, text,
  placement), and reads one case per rule and per precedence pair: R-70's 24 cases, and R-71's mark 3: a loss on the fresh
  row only (FAILS 1, `FRESH FAILS 1`), a loss on an old row only (FAILS 1, `FRESH FINAL HOLDS`), a population with no fresh
  row (STOP); R-71's pre-checks (the real `pre71.sh` over the three rows; a failed and a missing `pre.txt`: STOP); and
  review r451 RULE-3's CRAFTED populations (40 old + 20 fresh rows, where the whole leg's VOID and the fresh rows' VOID
  DIFFER, which 3 rows cannot build): a fresh FAIL under a whole-leg VOID (FAILS 1), a FRESH-only VOID named beside
  another leg's VOID, a FRESH STOP over a leg that FAILS, the fresh rows' own VOID (control: `FRESH HOLDS`), a FRESH-only
  VOID over two whole HOLDS, and FAILS counting the distinct cells of both lines. `selftest: 35 of 35` on the Mac
  (gcc-16, clang), `selftest.mac.txt`; each of mark 3's folds reversed by a mutant turns it red
  (`r71fix_evidence/mut.py`, `mut.mac.txt`). Fields compared across legs: `shared.txt` only (rule sha, population sha,
  text shas, every row's three arm-text shas).

## Leg minutes
ESTIMATE, SCALED by rows from R-70's Mac dry run (645 s a leg timed for 314 rows, R-70's rule) and loopstep's Linux rate
(1.3 s a (unit, leg)): Linux about **15 minutes of timing (684 x 1.3 s), 6 of building and about 3 of the pre-checks a
leg, about 24 minutes a leg, 48 for both**; the jobs declare `est 1700` and `cap 3600` a leg (the pre-checks over 128
rows and two compilers took under 2 minutes on the Mac at 8 shards). One VOID re-run of a leg adds about 21. Not re-measured
here (no timed path was run on the Mac by this lane: the selftest times stub figures only).

## What differs from R-70's rule (for review r451; completed by r71fix, RULE-4)
1. The arms: B is the DEFAULT (R-70's B was its deny); E is the lever `--memfn=walk-rotated` with exp1's text (R-70's N
   was its default, unhinted). The census regex is the exp1 line.
2. The population: R-70's 556 rows plus 128 fresh rows drawn after the form's commit (R-0 item 2).
3. Mark 3 and its lines (the fresh rows by themselves); the closing line reading both lines of every leg (review r451
   RULE-1, RULE-2); §Completeness's added sentence (a population with no fresh row is a STOP); the R-71 sentences of
   §BOTH LEGS; the tag `r71`.
4. The kit's prediction (written before the freeze).
5. The names: the jobs, the tree `worktrees/r71`, the out dir `r71time`, `R71T_STUB`; R-70's ruling ids written
   "R-70's R-n" (review r451 RULE-5).
6. §Before the timing: R-70 ran its pre-job checks (`jumps.py`, `answers.sh`) BEFORE the job, by the lane on the Mac and
   by main's compile-only command on Linux; R-71 runs them IN EACH JOB over all 684 rows with the leg's compiler
   (`pre71.sh`; the jumps count gated on gcc only, recorded on clang), read first by the reader, and the lane ran them on
   the Mac over the 128 fresh rows (review r451 RULE-4). The r71 lane's first draft had dropped them.
7. §What the outcomes do is R-71's own (the flip to exp1 is the kit's ruled event; R-70's outcomes were about its
   default).
8. §Leg minutes: R-70's was a MEASURED Mac dry-run wall; R-71's is an ESTIMATE scaled by rows from it and from
   loopstep's Linux rate, not re-measured (`est 1700` against R-70's 1200).
9. The opening paragraph: R-70's citation of the models its rule followed (the r67/r68/loopstep rules for the noise, the
   bars and the driver) is not repeated; this rule cites R-70's frozen rule instead, which carries it.
10. The job files: the pre-checks line and its `expect` pattern (`parts=3`), the paths `found()` checks.
11. The gcc gate's READER (R-3, lane r71gate, `r71gate_report.md`): main's gcc leg STOPPED in `pre71.sh` at 22:56 with
    no cycle read, jumps-off 3, all `?` and all from R-70's 556 (M9fdf3a8319, M3757682ad4, M577e354251: `branch jne
    before a test of the probed value`). R-70's `jumps.py` takes an x86 FALSE PROBE (a `movzb` of the next subject byte
    whose index register is the byte just loaded) for a table read and gives up when no test of it follows; r71c's
    `walkstop.py` (the census reader: jumps.py's parser and search imported, less those false probes, scoped to the
    `_search` copy, the one entry loopstep's timed driver calls; 132/132 against jumps.py in r71c's self-test) read 1.00 on those 3 rows and on all 556
    in r71c's Linux x86 gcc 15.2 census. So the gated figure is now walkstop.py's `perbyte` (`jumps.tsv` column `walk`;
    `jumps.py`'s stays, recorded); the gate's rule is unchanged (E must read 1.00 on every row, a `?` a STOP).
    `gate71_selftest.sh` holds the 3-row shape (reconstructed) and a 2-jumps-a-byte mutant that STOPs. The job files'
    `found()` lists `walkstop.py`.
    This re-freeze changes the gcc jump gate alone; the clang leg run at 55c8f075a stands (its timed arms, reader and
    population are unchanged; on clang the jump count was and stays recorded, never gated).
The texts, the figure, the driver, the noise, the LOSS/GAIN/UNDECIDED bars, completeness (but item 3's sentence), VOID,
STOP and precedence are R-70's frozen sentences word for word, but for the arm letter (N -> E), the counts (556 -> 684),
the tags (r70 -> r71, R70T -> R71T) and the ruling ids (item 5).

## Open for the freeze
1. The freeze time (the jobs' `NOT_BEFORE`) and the two shas; main's confirmation of T and O.
2. Whether the cloud's answers on the lever (make test's G2 WALKROT arm, landwalk §5, the `residlmwalk` fixture) are
   required green before the freeze.
