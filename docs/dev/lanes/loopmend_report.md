# loopmend: the byte loop's table form: design, rule, patterns and the timing job

2026-12-26, lane loopmend. No kit or compiler code changed. **Nothing is timed yet.** The two runs are owed, and nobody has read a time or a count of speed on these patterns.

## Summary
Take `[A-Za-z0-9]`: today pcrec finds the next letter or digit by six written comparisons on every byte (gcc makes two of them). The new form looks each byte up in a 256-byte table.
Last night's study said this helps where the test has four written comparisons or more, but it saw that after the fact. This lane prepares the test that may say no:
- **the design**, `docs/design/memfn/walk_table.md`: one new row above today's in the kit's search table, today's row unchanged;
- **the rule**, `loopmend_rule.md`, committed before anything was timed: it judges three, four, five, six and seven-or-more written comparisons each on their own, and names what
  follows from each outcome (land at four, land at another number only if a held-back half confirms it, or drop);
- **170 new patterns**, none used by the study: 150 with three written comparisons or more (30 at each number) and 20 with one or two;
- **the programs, the timing job for this box, and one packed directory for the Mac.** Both compilers here build and run it; every program gives the same answers on every text.

**The price is higher than the owner was told.** About 400 bytes a pattern at four written comparisons, not about 300: 364, 396, 364, 316 and 300 at 3, 4, 5, 6 and 7 or more, worst 476.
256 of that is the table. The 300 was a median in which nearly half the patterns had seven or more, where the long chain it replaces is itself large; the study's own patterns with four
grow by 396 too, counted the same way.

## Decisions
None for the owner here. Main ruled one (R-1): the rule's mark on the median size, which failed as soon as the programs were built, is stated and not judged; the worst (512) still is. It is the rule's only
amendment, in its own commit, before any timing. Mine, open to main's veto:
- **No table shared between sites.** The brief asked for it. Counted over 7,637 patterns, with and without groups: no artifact has two byte loops, so the sharing would be code nothing reaches.
- **The option to turn it off is public**, `--memfn=no-byte-table`, because a caller can see the row slower (the study: 1.10 on a natural text, 1.23 on a made one). No bit is used.
- **The writer's other callers stay as they are**: the window's own test runs once a candidate; the loops in `generic.c` are a different loop, neither counted nor timed.
- **The other compilers can only say no**, at wider marks: clang may already make a good loop of the compares.

## Facts found on the way
- Under `-e utf8` a property such as `\p{L}` is not a window search at all (its width varies), so the property patterns here are in the byte encoding.
- 342 of those 7,637 patterns have a byte loop of four written comparisons or more without groups, 332 as built by default.
- The kit's table check already names what must change before this frame's rows may take a condition (one context type); the page follows it, and turns the refusal into a rule: a row with a condition needs the
  same row without one below it.

## Tests added
`tests/shown/search_loops.rxt`, 22 blocks, answers from libpcre2: `\d{4}`, `\d{8}`, `(\d)(\d)(\d)`, `([[:upper:]]{2})\b`, `^\d{5}(-\d{4})?$`, `(?:(x)){0}a(?1)b`, `(?m).$`, and `([.!?])\s` and `\b(\w\w)\b`, which the study also named and
no `pattern` line held. "The bench syslog pattern" fits two of the bench's: both are in (the long one from logstash, Apache-2.0, credited in the spec).

## Checks run
- `ana.py --selftest`: 14 of 14 planted outcomes, among them a wrong four, a drop, a held-back half that disagrees, a veto, a noisy run, a wrong answer, and on the veto-only compiler a wrong answer (VETO), a void file and a missing round (OWED).
- The packed bundle, unpacked in a fresh directory: 1,020 of 1,020 programs with gcc 15.2 and clang 21.1.8, no counters, no answer differs between programs or compilers (4,992 cells each). Its times were not looked at.
- The timing job's `--dry-run`: rc 0, 7,140 programs, about 13 minutes (one full round with gcc took 69 seconds).
- The new test file: all 674 cases in the harness; python agrees on every case it can judge; no undocumented refusal under `--engine=dfa`.
- `make strict` clean. Pins re-made by `scripts/regen_pins.py`: lost 0, problems 0; the source census (`run_rxtsource_tests.sh`) is green on them.
- No `make test`: no product file moved.

**Limits.** The Mac script was run on Linux only; its arm64 lines (throwing the table out of cache) are untested. `cold` on this box includes the cost of the flush itself, a little more for the row than for today's text.

## Repairs after review r387 (lane loopfix)
Before any timing, no mark moved. F1: a wrong answer on a compiler that can only veto prints `VETO: wrong answer`, a void or incomplete file `OWED`. F2: "written" comparisons, here, in the design and in the row's condition.
The bundle's README asks for a path without a space and the archive is re-packed (only that file differs). The first line of `verdict.txt` is now the whole outcome and the job prints it last. The design names four more readers.

## State at handoff
Last ruling applied: R-1. Owed, in this order:
1. **This box:** queue `docs/dev/lanes/loopmend_evidence/290-loopmend-timing.job` in a cleared window. It writes `result.tsv` and `verdict.txt` under `/var/tmp/pcrec-pcrec/scratch/loopmend/timing/`. The bundle it uses is in that
   scratch directory; if it is gone, unpack the packed one there.
2. **The Mac:** copy `loopmend_evidence/loopmend_bundle.tar.xz`, unpack, `caffeinate -s bash run.sh OUTDIR`, bring back `OUTDIR/result.tsv`. About a quarter of an hour: the samples have a fixed length, so it should take what it takes here; it never ran there.
3. **Read both as one:** `cat` the two files into one, then `python3 -B ana.py man.tsv ALL.tsv`. Every cell over 1.10 is printed with its instructions, jumps and wrong guesses; its cause (D233) is still to be written from the emitted C.
4. Then the kit's code, from the page, if the verdict lands.
