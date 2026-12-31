# onewriter: one writer for a DFA written as code

Lane onewriter, 2026-12-30, base lane/jitsteps (569c3ecb8). Nothing under `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed. Design: `docs/design/dfa_engine/one_writer_design.md`. Evidence: `onewriter_evidence/`.

## Answer
**The move is worth it, for nearly every pattern of this walker and not only for those with runs.** Over all 492 corpus artifacts the walker written in the group step's form is faster in 1,607 of 2,074 measured cells and slower in 5; none of the five is a class of patterns. No fact is needed to choose between old and new, so the old text can go. The design is written, in four build units, the first two moving no byte. It has one question for the owner: may it be built.

Two things would have hurt users and are answered in the design: the new text as first written pushed large patterns over the size limit and so to the other engine, and gcc needed 80 seconds on one pattern.

## Step 1: the timing
The marks were committed before any timing (a302f9c51, `VERDICT_RULE.md`). A cell is one pattern and one kind of text: one matching record repeated, 64 matching, 64 failing late, 64 failing early, all joined as one text. Arms: `t` today, `u` the same again, `l` today's jumps with only the loops added, `s` loops, one test or a `switch`, `c` the same with up to five compares. Every arm gave today's answer on 32,262,512 calls (every start of 900 made texts a pattern).

| against today | better | worse | mean change a call or text (each cell capped at 200 cycles) |
|---|---|---|---|
| `l`, loops only | 194 (235) | 52 (42) | -4.5 (-5.3) |
| **`s`, the shared writer's form** | **1,607 (1,438)** | **5 (8)** | **-23.7 (-19.5)** |
| `c`, up to five compares | 1,611 (1,460) | 5 (7) | -23.8 (-19.4) |

Last run first, the run before in brackets. Between them the trial got one matcher a set and lost the loop over starts where only one start can match.

Median cycles a call, matching texts, the quieter run (`medians.txt`):

| patterns | today | today again | loops only | shared form |
|---|---|---|---|---|
| no state stays (376 cells) | 23.0 | 23.1 | 23.2 | 14.9 |
| a state stays (79 cells) | 78.4 | 77.5 | 55.0 | 39.1 |

- **The loops are the smaller part.** They help only where a state stays. The rest comes from no longer going through a table of addresses for every byte; wrong guesses play little part in it on these short texts (under 0.1 a call without staying states, either way).
- **Marks:** `s` and `c` pass both. `l` alone passed in one run and failed in the other (7.0 % of the judged cells worse, the mark is 5 %), so adding loops to the old walker would not have been a safe half step.
- **Compares or `switch`:** no difference (0.3 cycles at most in the median). The design takes the `switch` from three ways up, as the group step has it.

**The JIT study's five patterns, with the text a compiler writes** (`study.txt`, one record repeated; its own hand-made arms in brackets): access log 1,018 to 404 cycles (425), comma fields 972 to 321 (353), lazy commas 926 to 297, words 859 to 300 (263), syslog 368 to 143 (128; syslog's today was 235 in a quieter run). On up to 2,000 different records the gains are the same.

**The cells that are worse, and why** (D233):
- `(?:^|\Gz|(?<=y))[a-z]+[^#]*\d` with utf8 (two cells, about 100 cycles): where the loop lies in memory. The same object file takes 70 or 98 cycles in two placements, with 235.7 instructions and no wrong guesses in both.
- `(?m)^a[^q]*q$` with utf8: the same. One program of the new form gave 569,000 and 1,056,000 cycles in two runs; today's text lies between 560,000 and 1,122,000.
- `^(a)(b)(?-2)$`: 3 cycles, in the noise of that call. `^(?=([ab]+)+#)..`: the VM's 20 million cycles of going back; the walker is not where the time goes.

**A fault of my own instrument, found by `u`.** In the first run the driver's first arm was 3 cycles a call faster than the same code later in the list, which made `s` look worse in 82 cells. Each arm now stands first in one placement. All three runs are kept (`verdict_run1.txt` to `verdict_run3.txt`); the rule was not changed.

## Found on the way, and used in the design
- **gcc and a loop of one round.** For `^` and `\G` the loop over starts runs once. gcc unrolls it, and with tests in place of address tables `^(?:[a-f]\d){500}$` costs 80 seconds of its time (today 1.9). Without that loop: 0.4. Shown by changing only that line. Joining the states into one step, my first guess, did not help.
- **The size limit counts code, not tables.** `^(?:[a-f]\d?){900}$` goes from 312,609 counted bytes to 545,036 and is then given to the VM, with a note. The group step's short spelling brings it to 290,674. Over the corpus the short spelling grows 11 patterns, by at most 6,896 bytes.
- **gcc's time otherwise** (`limits.txt`): up to 8 times less on long rows of single steps, up to twice as much on long rows of loops.
- **A class table nobody reads is an error under `-Werror`.** `run_codegen_tests.sh` was red on the trial for that (2 lines of one check, "OS-0b"); `run_dfa_stamps.sh` and `run_scan_edge_census.sh` were green. The part-layout suite did not run (I gave a wrong file name); the trial does not touch the layout.

## Step 2: the design in brief
- Records that hold no C text and no `Dfa`: a state says what stays, its ways on, what it writes, and what happens at the end. "A match may end here" is a write like any other (`last = at`), so ends, group edges and a start mark are one thing.
- Combined passes are shown on the owner's two patterns, and on two harder ones: two starts alive (`(\w+)=(\w+);`) and a position saved behind a possible end (`^(?:(\w+),)+`). All four fit without a new field. The machines are the tag study's model's (`model.txt`), not pcrec's.
- Main's R-1 (match-here, islands) is in section 5.
- Units: A the shared question "does this state stay"; B the records and the writer, the group step on them; C the walker, the only unit whose text moves by choice; D bodies without address tables may be copied into callers.

## What I did not check
- The short spelling was made by rewriting the trial's text and passed through gcc for syntax on all 500 patterns; it was not timed or run.
- The walker's writes that depend on the next byte are still a table read in the trial. The design puts them on the ways; unit C's timing covers it.
- Texts are made from each pattern's own machine, weighted by the bytes of this tree's prose and C. Word lists that begin with `^` are in the corpus population; long lists only in the size table.
- The box was shared: load 6 to 10 in the run in brackets, 21 to 35 in the last. The two agree on every verdict, but the cycles of the last are higher in all arms. Nothing waits for a quiet box; unit C's own timing asks for one.

**Patterns for the suite:** no wrong answer was found. Four shapes for unit C are named in the design, section 8. No question for the PCRE2 reader.

## How to run it
`python3 onewriter_evidence/mk_trial.py SCRATCH` (SCRATCH/ed must exist) makes `trial.diff`; build it with `scripts/borrowtree --patch`; then `pop.py TRIAL OUT`, `time.py OUT 0..4 15 30000`, `ana.py OUT -v`. The first two runs used the diff of commit a302f9c51.

## STATE AT HANDOFF
- OWED: none.
- Rulings file: R-1 applied.
